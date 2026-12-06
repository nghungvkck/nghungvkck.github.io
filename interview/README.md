# Interview question bank

The bank has eight active topics, each with one ordered list:

| Topic | Questions in SQLite | Authored exercises in JSON | Website total |
| --- | --- | --- | --- |
| Docker | 35 theory questions | 20 command exercises + 40 code-reading exercises + 10 complete-file writing exercises | 105 |
| Computer Vision (`cv`) | 60 editorial open-ended architecture/algorithm questions | 30 code-reading exercises: 15 OpenCV + 15 PyTorch | 90 |
| AWS (`aws`) | 100 editorial multiple-choice questions selected from AWS.pdf | 20 Python/Boto3 coding exercises | 120 |
| LLM & NLP (`llm`) | 151 user-supplied open-ended interview questions | 50 Python library code-reading/debugging/completion exercises | 201 |
| Data Science (`data-science`) | 181 user-supplied open-ended questions | None | 181 |
| Databases (`databases`) | 50 user-supplied open-ended questions | 20 SQL query-writing exercises | 70 |
| Embedded Linux (`embedded-linux`) | 0 (topic/source metadata only) | 200 graded command exercises across 10 sections | 200 |
| Git (`git`) | 0 (topic/source metadata only) | 50 graded multiline command workflows across 5 sections | 50 |

The CV theory bank contains 60 editorial open-ended prompts rewritten from the former multiple-choice slots. Broad goals, everyday applications and repeated trivia have been replaced with architecture and algorithm questions: image processing, CNN layers, backbones and attention, detection, segmentation, training and inference. Each of the six sections has 10 prompts. IDs `cv-0001`–`cv-0060` retain their old slots but no longer reproduce the PDF questions. `reports/cv-editorial-review.json` records the previous and replacement prompts. Choices, answer keys and explanations have been removed from active CV SQLite records and public JSON; search records contain no answers. Original PDF text remains archival in the 25 source pages; page ranges on rewritten prompts refer to the previous source slots, not evidence for the new prompt. No written PDF sections are imported. AWS uses newly authored answers rather than the PDF answer key. Other topics remain disabled. The entire `sources/` directory, including the PDFs and `catalog.json`, is an archive only. Scripts do not read it.

## Files

| Path | Purpose |
| --- | --- |
| `sources/` | Personal document archive; not read by scripts |
| `data/active-topics.json` | SQLite topics exported for the website: `docker`, `cv`, `aws`, `llm`, `data-science`, `databases` `embedded-linux` and `git` |
| `data/questions/docker.json` | Unified bank: 35 imported theory questions, 20 authored command exercises 40 code-reading exercises and 10 complete-file writing exercises |
| `data/questions/cv.json` | Unified bank: 60 editorial open-ended questions and 30 authored Python code-reading exercises |
| `data/questions/aws.json` | Unified bank: 100 editorial multiple-choice questions and 20 authored Boto3 coding exercises |
| `data/questions/llm.json` | Unified LLM bank: 151 open-ended questions + 50 Python code exercises |
| `reports/llm-import-review.json` | Normalized duplicate check, related-question review, and six explicit editorial completions |
| `data/questions/data-science.json` | 181 ungraded writing prompts across seven source sections |
| `reports/data-science-import-review.json` | Source counts, duplicate groups and open-question editorial changes |
| `data/questions/index.json` | Generated topic index with all eight website totals |
| `data/overrides.json` | Website export overrides; do not modify SQLite |
| `database/interview.sqlite3` | Canonical imported question bank, with source metadata, page text, choices and available answers |
| `database/schema.sql` | SQLite schema and full-text search |
| `reports/import-report.json` | Generated SQLite statistics: 8 topics, 128 source units (83 PDF pages + 45 logical sections), 577 database questions |
| `reports/cv-editorial-review.json` | Previous and replacement CV prompts, preserving the rewrite history |
| `reports/aws-editorial-review.json` | Selection provenance: original AWS question labels, page ranges and official documentation references |
| `scripts/` | Read-only SQLite export and query tools; standard library only |
| `tests/` | Database integrity, read-only export, command grading, UI behavior and legacy quiz utility tests |

The unified bank uses schema version 2. Empty answer fields, empty choices, repeated topic/source IDs, raw text and import hashes are omitted from public questions; full PDF import metadata remains in SQLite. Command records retain their reference answers and grading rules. CV theory records are `open_ended` and contain no choices, answers or explanations. The topic index counts all 1017 website questions. SQLite and import statistics count only the 577 database questions (including 60 rewritten CV prompts and 100 rewritten AWS MCQs).

Each topic's `data/questions/<topic>.json` is also the canonical source for its authored command and code-reading exercises. Keep all eight topic files in version control: `build.py` exports imported questions from SQLite and preserves existing records with `kind: "command"`, `kind: "code_reading"` or `kind: "code_writing"`, along with documentation references. Deleting a topic file also deletes its authored exercises; SQLite does not contain them.

## Website

Open `../interview.html` through an HTTP server or GitHub Pages and select any of the eight topics. The practice screen shows one question at a time on the left and a numbered question navigator on the right. Docker groups questions into Theory (1–35), Commands (36–55) Code reading (56–95) and Write complete files (96–105). Computer Vision groups them into Theory (1–60) and Code reading (61–90). AWS groups them into Multiple choice (1–100) and Code reading (101–120). LLM & NLP groups questions into Theory (1–151) and Code reading (152–201). Data Science contains Theory questions 1–181. Use the numbers or Previous/Next to move between questions. The active number is highlighted. On narrow screens the navigator sits below the question. Long questions and the navigator scroll independently within the screen. Change topic returns to the topic picker.

Theory questions include labeled, resizable writing spaces for self-practice. Writing and command feedback remain in the current page's question nodes when switching between questions. They are not saved to browser storage or a server, and clear when the page reloads or a topic is selected again. Code-reading exercises show a Dockerfile, Compose configuration or shell script in a syntax-highlighted, scrollable code block, followed by the same temporary writing space. They are not graded. Command exercises provide a single-line input and a **Check** button; Enter also submits. Feedback reads **Correct.** or **Incorrect. Try again.** Editing the input clears previous feedback.

AWS multiple-choice questions use four radio options labeled A–D. Only one option can be selected. Selecting an option immediately shows **Correct.** or **Incorrect. Try again.**, with no Check button. Changing a selection immediately updates the result. No result is shown before selecting an answer. Choices and feedback persist when navigating within the current topic and reset when selecting a topic again or reloading.

CV theory questions use the same temporary, ungraded writing spaces as Docker, without radio options or correctness feedback. CV code-reading exercises show highlighted Python and a temporary free-text writing space. They cover OpenCV image processing and PyTorch image preprocessing, CNN shapes, losses, training, inference and model state. They have no reference answers, checks or grading. Snippets are displayed as text and never executed by the website. Python highlighting uses the vendored Prism 1.30.0 Python grammar in `../js/vendor/prism-python.mjs` with the existing MIT license. Official OpenCV and PyTorch documentation links are kept in the CV bank's `references` array.

AWS selects 100 distinct questions from the 250-question, 37-page `sources/AWS.pdf`, retaining PDF order and original labels in SQLite. Prompts, four choices, answer keys and explanations are editorial rewrites in English, consistent with the existing banks. They cover cloud foundations, EC2, storage, VPC networking, IAM/security, databases, messaging, monitoring, scaling and content delivery. The answer positions are balanced across A–D. Duplicate material and brittle numeric quota questions were omitted. Source mistakes are corrected, including S3 object recovery versus bucket deletion, IAM roles, Auto Scaling group capacity settings, readable versus non-readable RDS standbys, Route 53 external targets and CloudFront custom origins.

AWS answers have `origin: "editorial"` and `status: "verified"` after a documentation review dated 2026-12-05. The original PDF answers remain unverified archival text in `source_pages` and `questions.raw_text`, separate from the grading key. All 37 AWS pages are archived. `reports/aws-editorial-review.json` maps every MCQ to its source label, page range and official references. SQLite `review_notes` and answer notes retain those references too. The public bank retains explanations and official documentation links in `references`; the practice UI shows immediate correctness feedback for AWS choices.

The 20 AWS coding exercises use Python/Boto3 for credential discovery, S3 uploads/pagination/presigned URLs/error handling/JSON reads, DynamoDB conditional writes/queries/atomic updates, SQS polling/acknowledgment/FIFO groups, SNS publication, EC2 inventory/dry-run permissions, Lambda invocation, CloudWatch metrics, STS role assumption, KMS encryption and RDS inventory. They ask learners to explain, debug or complete code in the temporary writing space. Intentional bugs are identified in their prompts. These exercises are ungraded and have no reference solutions, matching the existing Code reading mode. The website displays snippets without executing them or connecting to AWS. No AWS account or credentials are needed to practice in the browser. Running adapted snippets elsewhere requires Boto3, suitable credentials, permissions and the referenced resources.

The LLM bank preserves the 151 numbered questions and 15 chapter groups supplied by the user. All are ungraded writing prompts without choices, answer keys, explanations or reference solutions. Exact duplicate detection uses Unicode case folding and punctuation/whitespace normalization; no exact duplicates were found. A lexical similarity scan (SequenceMatcher threshold 0.72) and editorial review flag related questions such as 43/83 (few-shot learning) and 115/121 (fine-tuning decisions), which remain because they ask different angles. This is not an exhaustive semantic-equivalence proof. The report records the review and the six incomplete source items (4, 13, 26, 27, 111, 113). Their public prompts are editorial completions, not recovered original wording; SQLite retains original text and marks these records `needs_review`.

`interview/sources/llm-interview.txt` archives the unchanged pasted text. Its SQLite source uses `extraction_method: "user_text_sections"`: source units 1–15 correspond to chapters 2–16, not physical pages. `reports/import-report.json` retains the legacy `pages` field, now totaling 83 PDF pages plus these 15 logical sections. The source archive is never read by the exporter.

The 50 LLM code exercises comprise 15 LangChain, 15 LangGraph, 10 Transformers/Datasets/PEFT, 5 Sentence Transformers and 5 tiktoken/spaCy exercises. They cover runnable composition, message history, tool calls, structured outputs, retrieval, state reducers, routing, checkpointing, interrupts, fan-out, tokenization, generation, LoRA and embedding pipelines. Prompts identify intentionally faulty code and supplied objects such as `llm`, `builder` or `tokenizer`. Some tasks intentionally require completing graph wiring or surrounding application setup. All snippets pass Python syntax checks; third-party runtime execution and paid model calls are not part of validation. The website only displays snippets. Official documentation URLs are stored in the bank's `references` array; API review date: 2026-12-06, targeting LangChain/LangGraph 1.x patterns and the linked library documentation. These are study snippets, not a pinned executable environment. No packages, model downloads, credentials or external API calls are needed to practice in the browser.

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
rtk proxy python3 interview/scripts/query.py --topic llm --limit 5
```

Both scripts open the existing database in read-only mode and use only Python’s standard library. `build.py` reads question records, choices, answers, topics and source metadata from SQLite, then exports website JSON and database statistics. It does not change the database, parse source-page text, access `sources/`, validate PDF fingerprints or read the catalog. PDF extraction, OCR, cache handling and their dependencies have been removed; `--extract`, `--ocr` and `--cache` are no longer supported. If the database is missing, restore it from a backup.

`data/active-topics.json` selects topic IDs already present in SQLite. Adding an ID that is absent from the database produces an error; documents in `sources/` never enable or create topics.

Make permanent imported-question edits in SQLite. `data/overrides.json` remains available for website-only changes: the `topics` map holds shared defaults (currently `"docker": {"answer": null}`), and the `questions` map holds per-question overrides keyed by IDs such as `docker-0001`, applied after topic defaults. An override with `"answer": null` omits answers and associated fields from the exported question data. Do not apply this override to AWS multiple-choice questions, which need their answer keys for checking. Overrides do not modify SQLite, query results or database statistics. Keep `content_hash` and `question_search` consistent when editing database questions or answers directly.

Edit command exercises directly in the `questions` array of `data/questions/docker.json`. Preserve their IDs, `kind: "command"`, command aliases and reference answers. Edit code-reading exercises in the relevant topic array, preserving their IDs, `kind: "code_reading"`, `question`, `language` (`dockerfile`, `yaml`, `sh` or `python`) and `code` fields. They have no reference answers. The original Docker IDs are unchanged. CV uses `cv-0001`–`cv-0060` for editorial theory prompts and `cv-code-0001`–`cv-code-0030` for authored exercises. AWS uses `aws-0001`–`aws-0100` for editorial MCQs and `aws-code-0001`–`aws-code-0020` for Boto3 exercises. Edit AWS coding exercises directly in `data/questions/aws.json`. List numbering comes from array order.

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

The checks require all eight configured topics, including metadata-only Embedded Linux and Git. They cover SQLite integrity, CV answer-free theory prompts and AWS choice keys, AWS editorial provenance and balanced keys, Python snippet syntax, stable read-only exports that preserve authored exercises, Docker command grading, multiple-choice interaction, navigation and temporary writing state. Update those expectations when intentionally adding new banks.

LLM theory uses `llm-0001`–`llm-0151` in SQLite. Edit authored library exercises directly in `data/questions/llm.json`, preserving IDs `llm-code-0001`–`llm-code-0050`, Python snippets and `kind: "code_reading"`. The exporter preserves them across rebuilds. Tests cover the 151/50 split, duplicate-normalized prompts, source audit, answer-free records, snippet syntax, LLM navigation and temporary writing state.

Data Science preserves all 181 source entries: Statistics 8, Data Science 27, Data Analysis 12, Machine Learning 31, Deep Learning 31, Miscellaneous 27 (including extra Q52), and NLP 45 (despite the source description saying 44). Unique IDs `data-science-0001`–`data-science-0181` follow source appearance. Original labels, including repeated NLP 44, are retained in SQLite. Three normalized duplicate groups are retained intentionally because the user requested all questions. The unchanged paste is archived at `sources/data-science-interview.txt`; its seven logical sections occupy `source_pages` 1–7, not physical pages. The legacy report `pages` total is now 83 PDF pages + 22 text sections = 105.

All Data Science records are `open_ended`, with no choices, answer keys or grading. NLP prompts that referred to absent options or true/false choices are rewritten as self-contained explanation questions. Missing matrix/rule expressions and the undefined NES acronym are explicitly acknowledged rather than invented. The TensorFlow preference question is reframed as a contextual comparison. SQLite keeps original wording in `raw_text`; edited records have `needs_review` status, with all changes in `reports/data-science-import-review.json`. This import does not verify the factual premises of every user-supplied question. The same temporary writing behavior applies: text survives question navigation but resets when reselecting a topic or reloading. Tests cover the counts, source labels, no-answer records, stable export and UI navigation.

```bash
rtk proxy python3 interview/scripts/query.py --topic data-science --limit 5
```

Docker editorial review (2026-12-06): all 95 records were inspected and 29 changed (21 theory, one command exercise and seven code-reading exercises). Vague prompts were scoped to explain mechanisms; save/load versus export/import, persistence, restart policies, platform assumptions and Compose readiness were clarified. Theory slot 31 now covers resolved Compose configuration rather than file-format trivia. `reports/docker-editorial-review.json` records previous values, replacements and official references; existing page ranges refer to original source slots. SQLite theory text, hashes and search are synchronized. The build exercise retains `docker build` and `docker image build` aliases; bare `buildx build` is excluded because local image availability depends on its driver/output settings. Code corrections cover Redis readiness, explicit memory/swap assumptions, ARG/ENV quoting, complete entrypoint overrides, secret exposure, writable mount assumptions and signal races. Tests execute only the isolated printf example for quote/variable behavior, without building images or starting Docker containers.

Docker complete-file writing exercises use IDs `docker-write-001`–`docker-write-010` and `kind: "code_writing"`. Edit them directly in `data/questions/docker.json`; the exporter preserves them. They ask for complete Dockerfiles, .dockerignore files, Nginx configuration and Compose stacks, including development, persistence, healthchecks, secrets and runtime restrictions. The UI provides a larger temporary writing space, with filenames separating multiple files. There are no reference answers, grading or execution. Docker now has 105 questions and the website has 1017; SQLite still contains 577 questions.

Databases contains 50 theory prompts (`databases-0001`–`databases-0050`) in SQLite and 20 authored query exercises (`databases-sql-001`–`databases-sql-020`) in `data/questions/databases.json`. Theory prompts preserve the supplied English wording: 1–15 come from the pasted text, 16–50 are transcribed from the supplied screenshots. The original paste (including unverified explanations) is archived in `sources/databases-interview.txt`; `sources/databases-screenshot-transcription.txt` contains the 50-question transcription. No source explanations or answers are published. Eight source units are logical sections, not PDF pages. See `reports/databases-import-review.json` for provenance.

The Databases screen groups Theory (1–50) and SQL query practice (51–70). Each SQL exercise is `code_writing` with `language: "sql"` and a displayed `code` fixture, followed by a 16-row writing space. The shared SQLite 3 fixture in `data/sql/shop.sql` defines customers, orders, order_items and products, with foreign keys and sample rows. The fixture is repeated in each exercise so it is self-contained; keep those copies synchronized when editing. Queries cover joins, anti-joins, aggregation, HAVING, subqueries, CTEs, window functions and relational division. Each exercise starts from unchanged data. Revenue rules, output columns, tie handling and ordering are specified per prompt. There are no reference solutions, execution, grading or persistent answer storage. SQL is displayed safely as plain code text. The exporter preserves these authored exercises. The website now has 1017 questions across eight topics; SQLite has 577 and JSON adds 440 exercises.

Embedded Linux contains 200 command exercises (`embedded-linux-cmd-001`–`embedded-linux-cmd-200`), 20 in each of the ten requested sections. Its canonical questions and reference answers are in `data/questions/embedded-linux.json`; all have `kind: "command"` and `grading: "shell_exact"`. SQLite holds the topic, source metadata and ten archival logical sections, with zero imported questions for this authored-only topic. The exporter preserves all 200 JSON exercises, references and the bank's `grading_note`; keep this topic file in version control. The archive `sources/embedded-linux-commands.json` records the authored bank at creation; it is not read by scripts. Provenance and validation are recorded in `reports/embedded-linux-review.json`.

The website groups Embedded Linux navigation by section, with questions 1–20 Linux Fundamentals, 21–40 File System & Directory Structure, 41–60 Process & Thread Management, 61–80 File Permissions & Ownership, 81–100 Service & System Management, 101–120 Shell & Bash Scripting, 121–140 Network, 141–160 Hardware & Embedded Linux, 161–180 Package Management & Docker, and 181–200 Troubleshooting & Debugging. Every question provides a command input and Check button; Enter submits, editing clears feedback, navigation preserves input/feedback and topic reselection or reload clears them.

Embedded Linux checks compare listed reference forms, ignoring leading/trailing whitespace and spaces/tabs between words while preserving quoting, escapes, redirections, operators and option order. This is a constrained text comparison, not proof of semantic shell equivalence: another valid command can be rejected unless an accepted variant is added to `answers`. The prompt requests tools and flag forms to make those expectations concrete. One-line Bash statements, pipes and redirections are supported as text; multiline input is rejected. Docker's existing flag/alias-aware checker is unchanged. User input is never passed to a shell or executed. Do not conflate shell statements that differ in quoting or redirection order when adding variants.

Exercises assume GNU/Linux unless they explicitly specify systemd, BusyBox init scripts, Debian/Ubuntu apt, Alpine apk, opkg, libgpiod 2.x or optional diagnostics. Permissions and hypothetical devices are specified in the relevant prompts. Difficulty labels are relative within each section. Shell syntax is checked with `bash -n` only; tools are not run against services, devices, package managers, Docker or a target board. Tests cover all reference forms, negative grading cases, 200-question browser interactions, ten navigation groups, temporary state and export preservation. The website has 1017 questions; SQLite still holds 577 imported questions plus metadata for eight topics, and JSON holds 440 authored exercises.

Embedded Linux editorial review (2026-12-06): all 200 prompts and their accepted answers were reviewed; 59 prompts were clarified for intent, permissions, file/process state, service prerequisites and output semantics. Clarifications include HOME expansion, Bash error-handling exceptions, ACL inheritance, DNS CNAME output and the initial since-boot reports from vmstat/iostat. IDs, section counts and accepted answers are unchanged. The repeated grading notice is removed from the question UI. Before/after prompts and documentation references are in `reports/embedded-linux-review.json`.


## Git command workflows

Git has 50 authored tasks (`git-task-001`–`git-task-050`) in `data/questions/git.json`, grouped into Setup & Commits (1–10), Branches & Merging (11–20), Remotes & Collaboration (21–30), Recovery & Stashing (31–40), and History & Advanced Workflows (41–50). Each task specifies its initial state, goal and step order, and requires two to five Git commands. Prompts use English consistently with the existing banks. Assume a Git version supporting `init -b`, `switch` and `restore`; remote URLs and abbreviated commit IDs describe hypothetical lab fixtures.

Records have `kind: "command"`, `grading: "git_sequence"`, and `steps`, an ordered array of accepted-command arrays. `answers` contains the canonical multiline sequence. Keep these fields synchronized. Edit the live JSON directly; the read-only exporter preserves it, including steps and references. SQLite stores only topic/source metadata and five archival logical sections, with zero imported Git questions. `sources/git-workflows.json` is a creation archive and is not read by scripts.

The UI uses an eight-row resizable textarea and a Check button. Enter inserts a newline. Navigation retains input/feedback; reselecting the topic or reloading clears them. Checking requires one command per nonblank line in task order. It ignores blank lines, CRLF versus LF, inter-word whitespace and equivalent literal quote styles. Argument values, spacing within values and option order must match a declared step variant. Common alternatives such as switch/checkout, status --short/-s and diff --staged/--cached are declared where applicable. This is constrained text matching, not Git state simulation; another valid workflow can be rejected. Shell chains, comments, command substitutions and extra commands are rejected. No commands run in the browser and no account or repository is required to practice.

Tests cover every canonical sequence and declared step variant, missing/reordered/extra steps, quote handling, all 50 UI tasks, temporary state and stable export. Additional integration tests execute selected workflows only in disposable local repositories, checking identity, selective commits, index-only removal, fast-forward merges, squash commits, restore, soft/mixed resets, stash round trips and worktree cleanup. They never modify the project repository or contact remotes. See `reports/git-review.json` for scope and limitations. The website total is 1017: 577 imported questions and 440 authored exercises across eight topics.
