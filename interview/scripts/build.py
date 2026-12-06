#!/usr/bin/env python3
"""Export website JSON and database statistics from the existing SQLite bank.

Run from the project root: python3 interview/scripts/build.py
Uses only the standard library. SQLite is opened read-only; sources/ is archival.
"""
import argparse
from collections import Counter
import json
import sqlite3
from paths import (QUESTIONS_DIR, OVERRIDES_PATH, DATABASE_PATH, REPORT_PATH,
                   load_active_topics)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def public_question(row):
    """Keep useful public fields; full import metadata remains in SQLite."""
    fields = ('id', 'kind', 'question', 'section', 'difficulty', 'page_start', 'page_end',
              'choices', 'answer', 'answer_origin', 'answer_status', 'explanation')
    return {key: row[key] for key in fields if row.get(key) not in (None, '', [])
            and not (key == 'answer_status' and row[key] == 'missing')}


def apply_overrides(row, changes):
    """Apply presentation overrides without changing the database."""
    allowed = {'question', 'answer', 'answer_origin', 'answer_status', 'explanation',
               'review_status', 'review_notes', 'difficulty', 'choices',
               'answer_page_start', 'answer_page_end'}
    if set(changes) - allowed:
        raise ValueError('Unsupported override fields: ' + str(set(changes) - allowed))
    if 'answer' in changes:
        row['answer_origin'] = 'editorial'
        row['answer_status'] = 'source_unverified' if changes['answer'] else 'missing'
    row.update(changes)
    if 'answer' in changes and not changes['answer']:
        row.update(answer=None, explanation=None, answer_origin=None,
                   answer_status='missing', answer_page_start=None, answer_page_end=None)
        for choice in row['choices']:
            choice['is_correct'] = None


def build():
    active = load_active_topics()
    config = json.loads(OVERRIDES_PATH.read_text(encoding='utf-8'))
    overrides, topic_overrides = config['questions'], config['topics']
    if set(topic_overrides) - set(active):
        raise ValueError('Unknown topic IDs in overrides')
    if not DATABASE_PATH.is_file():
        raise ValueError(f'Database not found: {DATABASE_PATH}. Restore the existing SQLite bank from backup.')

    documents, all_topics, all_sources, all_questions = [], [], [], []
    bank_counts, used_overrides = {}, set()
    # Never read PDFs, catalog entries or source-page text, or rewrite SQLite.
    db = sqlite3.connect(DATABASE_PATH.as_uri() + '?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    try:
        collection_year = int(db.execute(
            "SELECT value FROM metadata WHERE key='collection_year'").fetchone()[0])
        for topic in active:
            topic_row = db.execute('SELECT * FROM topics WHERE id=?', (topic,)).fetchone()
            if topic_row is None:
                raise ValueError(f'Topic is not present in SQLite: {topic}')
            topic_info = dict(topic_row)
            sources = [dict(s) for s in db.execute(
                'SELECT * FROM sources WHERE topic_id=? ORDER BY id', (topic,))]
            if len(sources) != 1:
                raise ValueError(f'Expected one source record in SQLite for {topic}')
            rows = [dict(q) for q in db.execute(
                'SELECT * FROM question_bank WHERE topic_id=? ORDER BY ordinal', (topic,))]
            all_questions.extend(rows)
            public_rows = []
            for original in rows:
                row = dict(original)
                row['choices'] = [dict(c) for c in db.execute(
                    'SELECT label,text,is_correct FROM choices WHERE question_id=? ORDER BY label',
                    (row['id'],))]
                changes = {**topic_overrides.get(topic, {}), **overrides.get(row['id'], {})}
                apply_overrides(row, changes)
                if row['id'] in overrides:
                    used_overrides.add(row['id'])
                public_rows.append(public_question(row))

            target = QUESTIONS_DIR / f'{topic}.json'
            previous = json.loads(target.read_text(encoding='utf-8')) if target.exists() else {}
            authored = [{key: value for key, value in q.items() if value not in (None, '', [])}
                        for q in previous.get('questions', [])
                        if q['kind'] in ('command', 'code_reading', 'code_writing', 'numeric')]
            questions = public_rows + authored
            if len({q['id'] for q in questions}) != len(questions):
                raise ValueError(f'Duplicate question IDs in {topic}')
            bank_counts[topic] = len(questions)
            document = {'schema_version': 2, 'topic': topic_info,
                        'source': sources[0], 'questions': questions}
            if previous.get('grading_note'):
                document['grading_note'] = previous['grading_note']
            if previous.get('references'):
                document['references'] = previous['references']
            documents.append((target, document))
            all_topics.append(topic_info)
            all_sources.extend(sources)
    finally:
        db.close()

    if set(overrides) - used_overrides:
        raise ValueError('Unknown question IDs in overrides: ' + str(set(overrides) - used_overrides))
    report = {'schema_version': 1, 'collection_year': collection_year, 'topics': len(all_topics),
              'sources': len(all_sources), 'pages': sum(s['page_count'] for s in all_sources),
              'questions': len(all_questions),
              'duplicate_content_groups': sum(n > 1 for n in Counter(
                  q['content_hash'] for q in all_questions).values()),
              'answer_status': dict(Counter(q['answer_status'] for q in all_questions)),
              'by_topic': [{**t, 'question_count': sum(q['topic_id'] == t['id'] for q in all_questions),
                            'answer_status': dict(Counter(q['answer_status'] for q in all_questions
                                                          if q['topic_id'] == t['id']))}
                           for t in all_topics]}
    for target, document in documents:
        write_json(target, document)
    write_json(REPORT_PATH, report)
    write_json(QUESTIONS_DIR / 'index.json', {
        'schema_version': 2, 'collection_year': collection_year,
        'topics': [{**t, 'file': t['id'] + '.json', 'question_count': bank_counts[t['id']]}
                   for t in all_topics]})
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        build()
    except (ValueError, sqlite3.Error) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
