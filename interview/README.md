# Interview question bank

The bank contains **95 Docker questions in one ordered list**: 35 theory questions, 20 command exercises, then 40 code-reading exercises. Data for the other nine topics has been removed for rebuilding. The entire `sources/` directory, including all 10 original PDFs and `catalog.json`, is an archive only. Scripts do not read it.

## Files

| Path | Purpose |
| --- | --- |
| `sources/` | Personal document archive; not read by scripts |
| `data/active-topics.json` | SQLite topics exported for the website; currently only `docker` |
| `data/questions/docker.json` | Unified bank: 35 imported theory questions, 20 authored command exercises and 40 code-reading exercises |
| `data/questions/index.json` | Generated topic index; currently Docker only |
| `data/overrides.json` | Website export overrides; do not modify SQLite |
| `database/interview.sqlite3` | Canonical theory question bank, with historical source metadata and page text |
| `database/schema.sql` | SQLite schema and full-text search |
| `reports/import-report.json` | Generated SQLite statistics: 1 topic, 21 archived pages, 35 questions |
| `scripts/` | Read-only SQLite export and query tools; standard library only |
| `tests/` | Database integrity, read-only export, command grading, UI behavior and legacy quiz utility tests |

The unified bank uses schema version 2. Empty answer fields, empty choices, repeated topic/source IDs, raw text and import hashes are omitted from public questions; full PDF import metadata remains in SQLite. Command records retain their reference answers and grading rules. The topic index counts all 95 questions. SQLite and import statistics count only the 35 PDF questions.

`data/questions/docker.json` is also the canonical source for authored command and code-reading exercises. Keep this file in version control: `build.py` exports theory questions from SQLite and preserves existing records with `kind: "command"` or `kind: "code_reading"`, along with documentation references. Deleting the file also deletes the authored exercises; SQLite does not contain them.

## Website

Open `../interview.html` through an HTTP server or GitHub Pages and select Docker. The practice screen shows one question at a time on the left and a numbered question navigator on the right, grouped into Theory, Commands and Code reading. Use the numbers or Previous/Next to move between questions 1–95. The active number is highlighted. On narrow screens the navigator sits below the question. Long questions and the navigator scroll independently within the screen. Change topic returns to the topic picker.

Theory questions include labeled, resizable writing spaces for self-practice. Writing and command feedback remain in the current page's question nodes when switching between questions. They are not saved to browser storage or a server, and clear when the page reloads or a topic is selected again. Code-reading exercises show a Dockerfile, Compose configuration or shell script in a syntax-highlighted, scrollable code block, followed by the same temporary writing space. They are not graded. Command exercises provide a single-line input and a **Check** button; Enter also submits. Feedback reads **Correct.** or **Incorrect. Try again.** Editing the input clears previous feedback.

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
```

Both scripts open the existing database in read-only mode and use only Python’s standard library. `build.py` reads question records, choices, answers, topics and source metadata from SQLite, then exports website JSON and database statistics. It does not change the database, parse source-page text, access `sources/`, validate PDF fingerprints or read the catalog. PDF extraction, OCR, cache handling and their dependencies have been removed; `--extract`, `--ocr` and `--cache` are no longer supported. If the database is missing, restore it from a backup.

`data/active-topics.json` selects topic IDs already present in SQLite. Adding an ID that is absent from the database produces an error; documents in `sources/` never enable or create topics.

Make permanent theory edits in SQLite. `data/overrides.json` remains available for website-only changes: the `topics` map holds shared defaults (currently `"docker": {"answer": null}`), and the `questions` map holds per-question overrides keyed by IDs such as `docker-0001`, applied after topic defaults. An override with `"answer": null` omits answers and associated fields from the exported question data. Overrides do not modify SQLite, query results or database statistics. Keep `content_hash` and `question_search` consistent when editing database questions or answers directly.

Edit command exercises directly in the `questions` array of `data/questions/docker.json`. Preserve their IDs, `kind: "command"`, command aliases and reference answers. Edit code-reading exercises in the same array, preserving their IDs, `kind: "code_reading"`, `question`, `language` (`dockerfile`, `yaml` or `sh`) and `code` fields. They have no reference answers. The original 35 theory IDs and 20 command IDs are unchanged; the 40 code-reading records follow them, and list numbering comes from array order.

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

The checks currently require Docker as the only active database topic. Update those expectations when intentionally adding new banks.
