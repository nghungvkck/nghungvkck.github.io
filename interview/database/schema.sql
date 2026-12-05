PRAGMA foreign_keys = ON;

CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE topics (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    collection_year INTEGER NOT NULL
);
CREATE TABLE sources (
    id TEXT PRIMARY KEY,
    topic_id TEXT NOT NULL REFERENCES topics(id),
    path TEXT NOT NULL UNIQUE,
    sha256 TEXT NOT NULL,
    page_count INTEGER NOT NULL,
    extraction_method TEXT NOT NULL
);
CREATE TABLE source_pages (
    source_id TEXT NOT NULL REFERENCES sources(id),
    page_number INTEGER NOT NULL CHECK(page_number > 0),
    text TEXT NOT NULL,
    extraction_method TEXT NOT NULL,
    PRIMARY KEY(source_id, page_number)
);
CREATE TABLE questions (
    id TEXT PRIMARY KEY,
    topic_id TEXT NOT NULL REFERENCES topics(id),
    source_id TEXT NOT NULL REFERENCES sources(id),
    source_label TEXT NOT NULL,
    section TEXT NOT NULL,
    ordinal INTEGER NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('open_ended', 'multiple_choice', 'exercise')),
    language TEXT NOT NULL DEFAULT 'en',
    question TEXT NOT NULL CHECK(length(trim(question)) > 0),
    page_start INTEGER NOT NULL,
    page_end INTEGER NOT NULL CHECK(page_end >= page_start),
    raw_text TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    review_status TEXT NOT NULL CHECK(review_status IN ('needs_review', 'reviewed')),
    review_notes TEXT NOT NULL,
    difficulty TEXT CHECK(difficulty IN ('basic', 'intermediate', 'advanced')),
    FOREIGN KEY(source_id, page_start) REFERENCES source_pages(source_id, page_number),
    FOREIGN KEY(source_id, page_end) REFERENCES source_pages(source_id, page_number),
    UNIQUE(source_id, ordinal)
);
CREATE TABLE answers (
    question_id TEXT PRIMARY KEY REFERENCES questions(id),
    text TEXT NOT NULL CHECK(length(trim(text)) > 0),
    origin TEXT NOT NULL CHECK(origin IN ('pdf', 'editorial')),
    status TEXT NOT NULL CHECK(status IN ('source_unverified', 'incomplete', 'verified')),
    page_start INTEGER NOT NULL,
    page_end INTEGER NOT NULL CHECK(page_end >= page_start),
    explanation TEXT,
    notes TEXT NOT NULL
);
CREATE TABLE choices (
    question_id TEXT NOT NULL REFERENCES questions(id),
    label TEXT NOT NULL,
    text TEXT NOT NULL,
    is_correct INTEGER CHECK(is_correct IN (0, 1)),
    PRIMARY KEY(question_id, label)
);
CREATE INDEX questions_topic ON questions(topic_id, section);
CREATE INDEX questions_hash ON questions(content_hash);
CREATE INDEX questions_review ON questions(review_status);
CREATE VIRTUAL TABLE question_search USING fts5(
    question_id UNINDEXED, topic_id UNINDEXED, question, answer,
    tokenize='unicode61 remove_diacritics 2'
);
CREATE VIEW question_bank AS
SELECT q.*, a.text AS answer, COALESCE(a.status, 'missing') AS answer_status,
       a.origin AS answer_origin, a.page_start AS answer_page_start,
       a.page_end AS answer_page_end, a.explanation, s.path AS source_path,
       CASE WHEN q.review_status = 'reviewed' AND a.status = 'verified'
            THEN 1 ELSE 0 END AS ready_for_assessment
FROM questions q
JOIN sources s ON s.id = q.source_id
LEFT JOIN answers a ON a.question_id = q.id;
