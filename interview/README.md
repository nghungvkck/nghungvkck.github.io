# Interview question bank

The bank has three active topics, each with one ordered list:

| Topic | Imported questions in SQLite | Authored exercises in JSON | Website total |
| --- | --- | --- | --- |
| Docker | 35 theory questions | 20 command exercises + 40 code-reading exercises | 95 |
| Computer Vision (`cv`) | 60 multiple-choice questions | 30 code-reading exercises: 15 OpenCV + 15 PyTorch | 90 |
| AWS (`aws`) | 100 editorial multiple-choice questions selected from AWS.pdf | 20 Python/Boto3 coding exercises | 120 |

The CV questions come from the **Objective Questions** section of `sources/CV.pdf`, retaining the original order, four choices, answer key and explanations. The 2-, 3- and 5-mark written sections are not imported. All 25 PDF pages are archived in SQLite for source references; imported questions span pages 1–11. CV source answers retain `source_unverified` status. AWS uses newly authored answers rather than the PDF answer key. Other topics remain disabled. The entire `sources/` directory, including the PDFs and `catalog.json`, is an archive only. Scripts do not read it.

## Files

| Path | Purpose |
| --- | --- |
| `sources/` | Personal document archive; not read by scripts |
| `data/active-topics.json` | SQLite topics exported for the website: `docker`, `cv` and `aws` |
| `data/questions/docker.json` | Unified bank: 35 imported theory questions, 20 authored command exercises and 40 code-reading exercises |
| `data/questions/cv.json` | Unified bank: 60 imported multiple-choice questions and 30 authored Python code-reading exercises |
| `data/questions/aws.json` | Unified bank: 100 editorial multiple-choice questions and 20 authored Boto3 coding exercises |
| `data/questions/index.json` | Generated topic index with all three website totals |
| `data/overrides.json` | Website export overrides; do not modify SQLite |
| `database/interview.sqlite3` | Canonical imported question bank, with source metadata, page text, choices and available answers |
| `database/schema.sql` | SQLite schema and full-text search |
| `reports/import-report.json` | Generated SQLite statistics: 3 topics, 83 archived pages, 195 source-based questions |
| `reports/aws-editorial-review.json` | Selection provenance: original AWS question labels, page ranges and official documentation references |
| `scripts/` | Read-only SQLite export and query tools; standard library only |
| `tests/` | Database integrity, read-only export, command grading, UI behavior and legacy quiz utility tests |

The unified bank uses schema version 2. Empty answer fields, empty choices, repeated topic/source IDs, raw text and import hashes are omitted from public questions; full PDF import metadata remains in SQLite. Command records retain their reference answers and grading rules. CV multiple-choice records retain their choices, `is_correct` flags, source answers and explanations. The topic index counts all 305 website questions. SQLite and import statistics count only the 195 source-based questions (including the 100 rewritten AWS MCQs).

Each topic's `data/questions/<topic>.json` is also the canonical source for its authored command and code-reading exercises. Keep all three topic files in version control: `build.py` exports imported questions from SQLite and preserves existing records with `kind: "command"` or `kind: "code_reading"`, along with documentation references. Deleting a topic file also deletes its authored exercises; SQLite does not contain them.

## Website

Open `../interview.html` through an HTTP server or GitHub Pages and select Docker, Computer Vision or AWS. The practice screen shows one question at a time on the left and a numbered question navigator on the right. Docker groups questions into Theory (1–35), Commands (36–55) and Code reading (56–95). Computer Vision groups them into Multiple choice (1–60) and Code reading (61–90). AWS groups them into Multiple choice (1–100) and Code reading (101–120). Use the numbers or Previous/Next to move between questions. The active number is highlighted. On narrow screens the navigator sits below the question. Long questions and the navigator scroll independently within the screen. Change topic returns to the topic picker.

Theory questions include labeled, resizable writing spaces for self-practice. Writing and command feedback remain in the current page's question nodes when switching between questions. They are not saved to browser storage or a server, and clear when the page reloads or a topic is selected again. Code-reading exercises show a Dockerfile, Compose configuration or shell script in a syntax-highlighted, scrollable code block, followed by the same temporary writing space. They are not graded. Command exercises provide a single-line input and a **Check** button; Enter also submits. Feedback reads **Correct.** or **Incorrect. Try again.** Editing the input clears previous feedback.

CV and AWS multiple-choice questions use four radio options labeled A–D. Only one option can be selected. Selecting an option immediately shows **Correct.** or **Incorrect. Try again.**, with no Check button. Changing a selection immediately updates the result. No result is shown before selecting an answer. Choices and feedback persist when navigating within the current topic and reset when selecting a topic again or reloading.

CV code-reading exercises show highlighted Python and a temporary free-text writing space. They cover OpenCV image processing and PyTorch image preprocessing, CNN shapes, losses, training, inference and model state. They have no reference answers, checks or grading. Snippets are displayed as text and never executed by the website. Python highlighting uses the vendored Prism 1.30.0 Python grammar in `../js/vendor/prism-python.mjs` with the existing MIT license. Official OpenCV and PyTorch documentation links are kept in the CV bank's `references` array.

AWS selects 100 distinct questions from the 250-question, 37-page `sources/AWS.pdf`, retaining PDF order and original labels in SQLite. Prompts, four choices, answer keys and explanations are editorial rewrites in English, consistent with the existing banks. They cover cloud foundations, EC2, storage, VPC networking, IAM/security, databases, messaging, monitoring, scaling and content delivery. The answer positions are balanced across A–D. Duplicate material and brittle numeric quota questions were omitted. Source mistakes are corrected, including S3 object recovery versus bucket deletion, IAM roles, Auto Scaling group capacity settings, readable versus non-readable RDS standbys, Route 53 external targets and CloudFront custom origins.

AWS answers have `origin: "editorial"` and `status: "verified"` after a documentation review dated 2026-12-05. The original PDF answers remain unverified archival text in `source_pages` and `questions.raw_text`, separate from the grading key. All 37 AWS pages are archived. `reports/aws-editorial-review.json` maps every MCQ to its source label, page range and official references. SQLite `review_notes` and answer notes retain those references too. The public bank retains explanations and official documentation links in `references`; the practice UI shows the same immediate correctness feedback as CV.

The 20 AWS coding exercises use Python/Boto3 for credential discovery, S3 uploads/pagination/presigned URLs/error handling/JSON reads, DynamoDB conditional writes/queries/atomic updates, SQS polling/acknowledgment/FIFO groups, SNS publication, EC2 inventory/dry-run permissions, Lambda invocation, CloudWatch metrics, STS role assumption, KMS encryption and RDS inventory. They ask learners to explain, debug or complete code in the temporary writing space. Intentional bugs are identified in their prompts. These exercises are ungraded and have no reference solutions, matching the existing Code reading mode. The website displays snippets without executing them or connecting to AWS. No AWS account or credentials are needed to practice in the browser. Running adapted snippets elsewhere requires Boto3, suitable credentials, permissions and the referenced resources.

`../js/command-checker.mjs` compares commands in the browser without executing them. It supports the aliases declared per exercise, whitespace, basic quoting, short/long flags, reordered flags before positional arguments, grouped flags such as `-it`, and values such as `--name=web`. Arguments, names, tags and port mappings must match. It is not a complete shell interpreter and does not support pipelines or compound commands. Reference answers are included in the public question JSON.

The page uses `../js/interview.js` and `../css/interview.css`. `ENABLED_TOPIC_IDS` controls which imported topics are available on the page. The legacy quiz utility `../js/interview-core.mjs` is retained but is not used by this page.

The former `data/practice/` and `data/extracted/` directories have been removed. The website reads only `data/questions/`; historical source-page text remains in SQLite for reference and is not parsed by the scripts.

## Export from SQLite

Run from the project root:

```bash
rtk proxy python3 interview/scripts/build.py
rtk proxy python3 interview/scripts/query.py --topics
rtk proxy python3 interview/scripts/query.py --topic docker --limit 5
rtk proxy python3 interview/scripts/query.py --topic docker --search container
rtk proxy python3 interview/scripts/query.py --topic cv --limit 5
rtk proxy python3 interview/scripts/query.py --topic aws --limit 5
```

Both scripts open the existing database in read-only mode and use only Python’s standard library. `build.py` reads question records, choices, answers, topics and source metadata from SQLite, then exports website JSON and database statistics. It does not change the database, parse source-page text, access `sources/`, validate PDF fingerprints or read the catalog. PDF extraction, OCR, cache handling and their dependencies have been removed; `--extract`, `--ocr` and `--cache` are no longer supported. If the database is missing, restore it from a backup.

`data/active-topics.json` selects topic IDs already present in SQLite. Adding an ID that is absent from the database produces an error; documents in `sources/` never enable or create topics.

Make permanent imported-question edits in SQLite. `data/overrides.json` remains available for website-only changes: the `topics` map holds shared defaults (currently `"docker": {"answer": null}`), and the `questions` map holds per-question overrides keyed by IDs such as `docker-0001`, applied after topic defaults. An override with `"answer": null` omits answers and associated fields from the exported question data. Do not apply this override to CV or AWS multiple-choice questions, which need their answer keys for checking. Overrides do not modify SQLite, query results or database statistics. Keep `content_hash` and `question_search` consistent when editing database questions or answers directly.

Edit command exercises directly in the `questions` array of `data/questions/docker.json`. Preserve their IDs, `kind: "command"`, command aliases and reference answers. Edit code-reading exercises in the relevant topic array, preserving their IDs, `kind: "code_reading"`, `question`, `language` (`dockerfile`, `yaml`, `sh` or `python`) and `code` fields. They have no reference answers. The original Docker IDs are unchanged. CV uses `cv-0001`–`cv-0060` for imported questions and `cv-code-0001`–`cv-code-0030` for authored exercises. AWS uses `aws-0001`–`aws-0100` for editorial MCQs and `aws-code-0001`–`aws-code-0020` for Boto3 exercises. Edit AWS coding exercises directly in `data/questions/aws.json`. List numbering comes from array order.

## Enable another database topic

1. Prepare and review its question records in SQLite, including the related topic and source metadata. The current website bank format expects one source record per topic.
2. Add the topic ID to `data/active-topics.json` and configure any website overrides.
3. Run `build.py` to export its website bank.
4. Update tests, documentation and `ENABLED_TOPIC_IDS` in `../js/interview.js` when the topic is ready to appear on the website.

Source documents are managed separately as personal archives. There is no PDF importer in `scripts/`.

## Checks

```bash
rtk proxy python3 -m unittest discover -s interview/tests -p 'test_*.py'
rtk proxy node --test interview/tests/test_commands.mjs interview/tests/test_quiz.mjs
```

The checks require Docker, CV and AWS as the active database topics. They cover SQLite integrity, CV and AWS choice keys, AWS editorial provenance and balanced keys, Python snippet syntax, stable read-only exports that preserve authored exercises, Docker command grading, multiple-choice interaction, navigation and temporary writing state. Update those expectations when intentionally adding new banks.
