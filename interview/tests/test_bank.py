"""Run: python -m unittest discover -s interview/tests -p 'test_*.py'"""
import contextlib
import ast
import io
import tempfile
import shutil
from unittest.mock import patch
import importlib.util
import json
from pathlib import Path
import sqlite3
import unittest
import sys

INTERVIEW_DIR=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(INTERVIEW_DIR/'scripts'))
from paths import DATABASE_PATH, QUESTIONS_DIR, load_active_topics
spec=importlib.util.spec_from_file_location('bank_build',INTERVIEW_DIR/'scripts'/'build.py')
build=importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class RebuildTests(unittest.TestCase):
    def test_rebuild_preserves_authored_exercises_and_produces_stable_unified_bank(self):
        original = json.loads((QUESTIONS_DIR/'docker.json').read_text())
        original_cv = json.loads((QUESTIONS_DIR/'cv.json').read_text())
        original_aws = json.loads((QUESTIONS_DIR/'aws.json').read_text())
        original_llm = json.loads((QUESTIONS_DIR/'llm.json').read_text())
        original_math = json.loads((QUESTIONS_DIR/'math.json').read_text())
        original_freertos = json.loads((QUESTIONS_DIR/'freertos.json').read_text())
        original_git = json.loads((QUESTIONS_DIR/'git.json').read_text())
        original_linux = json.loads((QUESTIONS_DIR/'embedded-linux.json').read_text())
        original_databases = json.loads((QUESTIONS_DIR/'databases.json').read_text())
        original_ds = json.loads((QUESTIONS_DIR/'data-science.json').read_text())
        authored = [q for q in original['questions'] if q['kind'] in ('command', 'code_reading', 'code_writing')]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            questions = root/'questions'
            questions.mkdir()
            (questions/'docker.json').write_text(json.dumps(original))
            (questions/'cv.json').write_text(json.dumps(original_cv))
            (questions/'aws.json').write_text(json.dumps(original_aws))
            (questions/'llm.json').write_text(json.dumps(original_llm))
            (questions/'data-science.json').write_text(json.dumps(original_ds))
            (questions/'databases.json').write_text(json.dumps(original_databases))
            (questions/'embedded-linux.json').write_text(json.dumps(original_linux))
            (questions/'git.json').write_text(json.dumps(original_git))
            (questions/'math.json').write_text(json.dumps(original_math))
            (questions/'freertos.json').write_text(json.dumps(original_freertos))
            shutil.copyfile(DATABASE_PATH, root/'bank.sqlite3')
            database_before = (root/'bank.sqlite3').read_bytes()
            original_open = Path.open
            original_connect = sqlite3.connect

            def archive_not_available(path, *args, **kwargs):
                if path.is_relative_to(INTERVIEW_DIR/'sources'):
                    raise AssertionError('The source archive must not be accessed')
                return original_open(path, *args, **kwargs)

            def connect_without_source_pages(*args, **kwargs):
                db = original_connect(*args, **kwargs)
                db.set_authorizer(lambda action, table, *unused:
                                  sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_READ
                                  and table == 'source_pages' else sqlite3.SQLITE_OK)
                return db
            with patch.multiple(build, QUESTIONS_DIR=questions,
                                DATABASE_PATH=root/'bank.sqlite3', REPORT_PATH=root/'report.json'), \
                    patch.object(Path, 'open', archive_not_available), \
                    patch.object(sqlite3, 'connect', connect_without_source_pages):
                with contextlib.redirect_stdout(io.StringIO()):
                    build.build()
                    first = (questions/'docker.json').read_bytes()
                    first_cv = (questions/'cv.json').read_bytes()
                    first_aws = (questions/'aws.json').read_bytes()
                    first_llm = (questions/'llm.json').read_bytes()
                    first_ds = (questions/'data-science.json').read_bytes()
                    build.build()
                self.assertEqual(first, (questions/'docker.json').read_bytes())
                self.assertEqual(first_cv, (questions/'cv.json').read_bytes())
                self.assertEqual(first_aws, (questions/'aws.json').read_bytes())
            self.assertEqual(json.loads((questions/'databases.json').read_text()), original_databases)
            self.assertEqual(json.loads((questions/'embedded-linux.json').read_text()), original_linux)
            self.assertEqual(json.loads((questions/'git.json').read_text()), original_git)
            self.assertEqual(json.loads((questions/'freertos.json').read_text()), original_freertos)
            self.assertEqual(json.loads((questions/'math.json').read_text()), original_math)
            self.assertEqual({t['id']: t['question_count'] for t in json.loads((questions/'index.json').read_text())['topics']}['git'], 50)
            self.assertEqual(database_before, (root/'bank.sqlite3').read_bytes())
            rebuilt = json.loads(first)
            self.assertEqual(len(rebuilt['questions']), 105)
            self.assertEqual([q for q in rebuilt['questions'] if q['kind'] in ('command', 'code_reading', 'code_writing')], authored)
            self.assertEqual(rebuilt['references'], original['references'])
            index = json.loads((questions/'index.json').read_text())
            self.assertEqual(index['topics'][0]['question_count'], 105)
            self.assertEqual(json.loads(first_cv), original_cv)
            self.assertEqual(index['topics'][1]['question_count'], 90)
            self.assertEqual(json.loads(first_ds), original_ds)
            self.assertEqual(first_ds, (questions/'data-science.json').read_bytes())
            self.assertEqual(index['topics'][4]['question_count'], 181)
            self.assertEqual(json.loads(first_llm), original_llm)
            self.assertEqual(first_llm, (questions/'llm.json').read_bytes())
            self.assertEqual(index['topics'][3]['question_count'], 201)
            self.assertEqual(json.loads(first_aws), original_aws)
            self.assertEqual(index['topics'][2]['question_count'], 120)
            self.assertEqual(json.loads((root/'report.json').read_text())['questions'], 667)

    def test_export_uses_database_edits_and_keeps_overrides_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database = root/'bank.sqlite3'
            shutil.copyfile(DATABASE_PATH, database)
            with sqlite3.connect(database) as db:
                db.execute("UPDATE questions SET question='Edited in SQLite?' WHERE id='docker-0001'")
            before = database.read_bytes()
            overrides = root/'overrides.json'
            overrides.write_text(json.dumps({'topics': {}, 'questions': {
                'docker-0002': {'question': 'Presentation override?'}}}))
            with patch.multiple(build, QUESTIONS_DIR=root/'questions', DATABASE_PATH=database,
                                OVERRIDES_PATH=overrides, REPORT_PATH=root/'report.json'):
                with contextlib.redirect_stdout(io.StringIO()):
                    build.build()
            questions = json.loads((root/'questions/docker.json').read_text())['questions']
            self.assertEqual(questions[0]['question'], 'Edited in SQLite?')
            self.assertEqual(questions[1]['question'], 'Presentation override?')
            self.assertEqual(database.read_bytes(), before)

    def test_missing_database_is_not_created(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory)/'missing.sqlite3'
            with patch.object(build, 'DATABASE_PATH', database):
                with self.assertRaisesRegex(ValueError, 'Database not found'):
                    build.build()
            self.assertFalse(database.exists())

    def test_unknown_topic_does_not_write_exports(self):
        with tempfile.TemporaryDirectory() as directory:
            questions = Path(directory)/'questions'
            with patch.multiple(build, QUESTIONS_DIR=questions), \
                    patch.object(build, 'load_active_topics', return_value=['docker', 'unknown']):
                with self.assertRaisesRegex(ValueError, 'Topic is not present in SQLite'):
                    build.build()
            self.assertFalse(questions.exists())


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=sqlite3.connect(DATABASE_PATH.as_uri()+'?mode=ro',uri=True)
        cls.db.row_factory=sqlite3.Row

    @classmethod
    def tearDownClass(cls):cls.db.close()

    def test_integrity_and_source_metadata(self):
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(),[])
        for s in self.db.execute('SELECT * FROM sources'):
            self.assertRegex(s['sha256'], r'^[0-9a-f]{64}$')
            self.assertEqual(self.db.execute('SELECT COUNT(*) FROM source_pages WHERE source_id=?',
                                           (s['id'],)).fetchone()[0],s['page_count'])

    def test_active_topics_have_questions(self):
        counts=dict(self.db.execute('SELECT topic_id,COUNT(*) FROM questions GROUP BY topic_id'))
        self.assertEqual(set(counts), set(load_active_topics()) - {'embedded-linux', 'git', 'math'})
        linux = json.loads((QUESTIONS_DIR/'embedded-linux.json').read_text())
        self.assertEqual(len(linux['questions']), 200)
        self.assertTrue(all(n>0 for n in counts.values()))
        # Documentary counts for complete interview collections; detect TOC/list pollution.
        for topic,n in [('docker',35), ('cv',60), ('aws',100), ('llm',151), ('data-science',181), ('databases',50), ('freertos',90)]:
            self.assertEqual(counts[topic],n,topic)

    def test_answer_page_references_are_valid(self):
        rows=self.db.execute('''SELECT q.id,a.page_start,a.page_end,s.page_count FROM answers a
            JOIN questions q ON q.id=a.question_id JOIN sources s ON s.id=q.source_id''')
        for r in rows:
            self.assertTrue(1<=r['page_start']<=r['page_end']<=r['page_count'],r['id'])

    def test_only_enabled_topic_data_remains(self):
        self.assertEqual({r[0] for r in self.db.execute('SELECT id FROM topics')}, {'docker', 'cv', 'aws', 'llm', 'data-science', 'databases', 'embedded-linux', 'git', 'freertos', 'math'})
        self.assertEqual({r[0] for r in self.db.execute('SELECT topic_id FROM sources')}, {'docker', 'cv', 'aws', 'llm', 'data-science', 'databases', 'embedded-linux', 'git', 'freertos', 'math'})
        self.assertEqual({p.name for p in QUESTIONS_DIR.glob('*.json')}, {'docker.json', 'cv.json', 'aws.json', 'llm.json', 'data-science.json', 'databases.json', 'embedded-linux.json', 'git.json', 'freertos.json', 'math.json', 'index.json'})
        self.assertFalse((INTERVIEW_DIR/'data/extracted').exists())
        self.assertFalse((INTERVIEW_DIR/'data/practice').exists())
        overrides = json.loads((INTERVIEW_DIR/'data/overrides.json').read_text())
        self.assertTrue(set(overrides['topics']) == {'docker'})

    def test_docker_keeps_questions_without_answers(self):
        data=json.loads((QUESTIONS_DIR/'docker.json').read_text())
        original=self.db.execute("SELECT question FROM questions WHERE topic_id='docker' ORDER BY ordinal").fetchall()
        self.assertEqual(len(data['questions']), 105)
        self.assertEqual(len({q['id'] for q in data['questions']}), 105)
        theory = [q for q in data['questions'] if q['kind'] == 'open_ended']
        self.assertEqual([q['question'] for q in theory],
                         [q['question'] for q in original])
        for q in theory:
            self.assertIsNone(q.get('answer'))
            self.assertIsNone(q.get('explanation'))
            self.assertNotIn('source_answer',q)
            self.assertNotIn('answer_status', q)
            self.assertIsNone(q.get('answer_page_start'))
            self.assertIsNone(q.get('answer_page_end'))
        self.assertEqual(self.db.execute('''SELECT COUNT(*) FROM answers a
            JOIN questions q ON q.id=a.question_id WHERE q.topic_id='docker' ''').fetchone()[0],0)
        self.assertEqual(self.db.execute('''SELECT COUNT(*) FROM questions
            WHERE topic_id='docker' AND raw_text != question''').fetchone()[0],0)
        self.assertTrue(all(not r[0].strip() for r in self.db.execute(
            "SELECT answer FROM question_search WHERE topic_id='docker'")))

    def test_json_matches_database(self):
        count=0
        for t in self.db.execute('SELECT id FROM topics'):
            data=json.loads((QUESTIONS_DIR/(t[0]+'.json')).read_text())
            for q in data['questions']:
                if q['kind'] in ('command', 'code_reading', 'code_writing', 'numeric'):
                    continue
                row=self.db.execute('SELECT * FROM question_bank WHERE id=?',(q['id'],)).fetchone()
                self.assertEqual(q['question'],row['question'])
                self.assertEqual(q.get('answer'),row['answer'])
                self.assertEqual(q.get('answer_status', 'missing'),row['answer_status'])
                count+=1
        self.assertEqual(count,self.db.execute('SELECT COUNT(*) FROM questions').fetchone()[0])

    def test_embedded_linux_command_bank_has_sections_and_valid_shell_syntax(self):
        import subprocess
        from collections import Counter
        bank = json.loads((QUESTIONS_DIR/'embedded-linux.json').read_text())
        questions = bank['questions']
        self.assertEqual(len(questions), 200)
        self.assertEqual(len({q['id'] for q in questions}), 200)
        self.assertEqual(len({q['question'] for q in questions}), 200)
        self.assertEqual(sorted(Counter(q['section'] for q in questions).values()), [20] * 10)
        self.assertEqual({q['difficulty'] for q in questions}, {'basic', 'intermediate', 'advanced'})
        for q in questions:
            self.assertEqual(q['kind'], 'command')
            self.assertEqual(q['grading'], 'shell_exact')
            self.assertTrue(q['answers'])
            for answer in q['answers']:
                result = subprocess.run(['bash', '--noprofile', '--norc', '-n'],
                                        input=answer, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, (q['id'], result.stderr))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM questions WHERE topic_id='embedded-linux'").fetchone()[0], 0)

    def test_database_bank_and_shared_relational_fixture(self):
        data = json.loads((QUESTIONS_DIR/'databases.json').read_text())
        self.assertEqual(len(data['questions']), 70)
        self.assertEqual(len({q['id'] for q in data['questions']}), 70)
        theory, exercises = data['questions'][:50], data['questions'][50:]
        self.assertTrue(all(q['kind'] == 'open_ended' for q in theory))
        self.assertEqual(len({q['section'] for q in theory}), 8)
        fixture = (INTERVIEW_DIR/'data/sql/shop.sql').read_text()
        for q in data['questions']:
            for field in ('answer', 'answers', 'choices', 'explanation'):
                self.assertNotIn(field, q)
        for q in exercises:
            self.assertEqual(q['kind'], 'code_writing')
            self.assertEqual(q['language'], 'sql')
            self.assertEqual(q['code'], fixture)
        with sqlite3.connect(':memory:') as db:
            db.executescript(fixture)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])
            self.assertEqual(db.execute('SELECT COUNT(*) FROM customers').fetchone()[0], 6)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM orders').fetchone()[0], 10)
            self.assertEqual(db.execute("SELECT SUM(quantity*unit_price) FROM order_items JOIN orders USING(order_id) WHERE status='paid'").fetchone()[0], 520)

    def test_complete_file_writing_exercises_survive_export(self):
        data = json.loads((QUESTIONS_DIR/'docker.json').read_text())
        exercises = [q for q in data['questions'] if q['kind'] == 'code_writing']
        self.assertEqual([q['id'] for q in exercises],
                         [f'docker-write-{i:03}' for i in range(1, 11)])
        for question in exercises:
            self.assertTrue(question['question'].startswith('Write a complete'))
            for field in ('answer', 'answers', 'choices', 'explanation'):
                self.assertNotIn(field, question)

    def test_code_reading_exercises_have_snippets_and_no_grading_answers(self):
        data = json.loads((QUESTIONS_DIR/'docker.json').read_text())
        exercises = [q for q in data['questions'] if q['kind'] == 'code_reading']
        self.assertEqual(len(exercises), 40)
        self.assertEqual({q['language'] for q in exercises}, {'dockerfile', 'yaml', 'sh'})
        for q in exercises:
            self.assertTrue(q['question'].strip(), q['id'])
            self.assertGreater(len(q['code'].splitlines()), 2, q['id'])
            self.assertNotIn('answers', q)
            self.assertNotIn('answer', q)

    def test_search_is_populated_and_usable(self):
        count=self.db.execute('SELECT COUNT(*) FROM question_search').fetchone()[0]
        self.assertEqual(count,self.db.execute('SELECT COUNT(*) FROM questions').fetchone()[0])
        self.assertGreater(self.db.execute("SELECT COUNT(*) FROM question_search WHERE question_search MATCH 'docker'").fetchone()[0],0)

    def test_aws_has_editorial_mcqs_with_source_provenance_and_boto3_exercises(self):
        import hashlib
        from collections import Counter
        data = json.loads((QUESTIONS_DIR/'aws.json').read_text())
        self.assertEqual(len(data['questions']), 120)
        self.assertEqual(len({q['id'] for q in data['questions']}), 120)
        mcqs, exercises = data['questions'][:100], data['questions'][100:]
        audit = json.loads((INTERVIEW_DIR/'reports/aws-editorial-review.json').read_text())
        self.assertEqual(len(audit['questions']), 100)
        labels = []
        source_numbers = []
        for index, q in enumerate(mcqs, 1):
            self.assertEqual(q['id'], f'aws-{index:04d}')
            self.assertEqual(q['kind'], 'multiple_choice')
            self.assertEqual([c['label'] for c in q['choices']], list('abcd'))
            self.assertEqual(len({c['text'] for c in q['choices']}), 4)
            self.assertTrue(all(c['is_correct'] in (0, 1) for c in q['choices']))
            correct = [c for c in q['choices'] if c['is_correct'] == 1]
            self.assertEqual(len(correct), 1)
            self.assertEqual(correct[0]['text'], q['answer'])
            labels.append(correct[0]['label'])
            self.assertTrue(q['explanation'].strip())
            self.assertEqual(q['answer_origin'], 'editorial')
            self.assertEqual(q['answer_status'], 'verified')
            row = self.db.execute('SELECT * FROM questions WHERE id=?', (q['id'],)).fetchone()
            source_numbers.append(int(row['source_label'][1:]))
            self.assertTrue(row['raw_text'].startswith(row['source_label']+')'))
            self.assertTrue(1 <= q['page_start'] <= q['page_end'] <= 37)
            self.assertEqual(row['content_hash'], hashlib.sha256(q['question'].encode()).hexdigest())
            notes = json.loads(row['review_notes'])
            self.assertTrue(notes['references'])
            self.assertTrue(all(url in data['references'] for url in notes['references']))
            self.assertEqual(audit['questions'][index-1]['source_label'], row['source_label'])
            search = self.db.execute('SELECT question,answer FROM question_search WHERE question_id=?', (q['id'],)).fetchone()
            self.assertEqual(tuple(search), (q['question'], q['answer']))
        self.assertEqual(source_numbers, sorted(set(source_numbers)))
        self.assertEqual(Counter(labels), dict.fromkeys('abcd', 25))
        self.assertEqual(len({q['code'] for q in exercises}), 20)
        self.assertTrue({'S3', 'DynamoDB', 'SQS', 'EC2', 'Lambda', 'STS', 'KMS', 'RDS'} <= {q['section'] for q in exercises})
        for index, q in enumerate(exercises, 1):
            self.assertEqual(q['id'], f'aws-code-{index:04d}')
            self.assertEqual(q['kind'], 'code_reading')
            self.assertEqual(q['language'], 'python')
            self.assertTrue(q['question'].strip())
            ast.parse(q['code'])
            self.assertIn('import boto3', q['code'])
            for key in ('answer', 'answers', 'choices', 'grading'):
                self.assertNotIn(key, q)

    def test_cv_has_sixty_open_prompts_and_thirty_ungraded_python_exercises(self):
        data = json.loads((QUESTIONS_DIR/'cv.json').read_text())
        self.assertEqual(len(data['questions']), 90)
        self.assertEqual(len({q['id'] for q in data['questions']}), 90)
        import hashlib
        theory, exercises = data['questions'][:60], data['questions'][60:]
        audit = json.loads((INTERVIEW_DIR/'reports/cv-editorial-review.json').read_text())
        self.assertEqual(len(audit['questions']), 60)
        self.assertEqual(len({q['section'] for q in theory}), 6)
        for index, q in enumerate(theory, 1):
            self.assertEqual(q['id'], f'cv-{index:04d}')
            self.assertEqual(q['kind'], 'open_ended')
            for key in ('choices', 'answer', 'answers', 'explanation', 'answer_status', 'grading'):
                self.assertNotIn(key, q)
            row = self.db.execute('SELECT * FROM questions WHERE id=?', (q['id'],)).fetchone()
            self.assertEqual(row['raw_text'], q['question'])
            self.assertEqual(row['content_hash'], hashlib.sha256(q['question'].encode()).hexdigest())
            search = self.db.execute('SELECT question,answer FROM question_search WHERE question_id=?', (q['id'],)).fetchone()
            self.assertEqual(tuple(search), (q['question'], ''))
            self.assertEqual(audit['questions'][index-1]['question'], q['question'])
        for table in ('answers', 'choices'):
            self.assertEqual(self.db.execute(f"SELECT COUNT(*) FROM {table} WHERE question_id IN (SELECT id FROM questions WHERE topic_id='cv')").fetchone()[0], 0)
        prompts = ' '.join(q['question'] for q in theory)
        for concept in ('ResNet', 'MobileNetV2', 'Vision Transformer', 'YOLO', 'U-Net', 'Canny', 'CTC'):
            self.assertIn(concept, prompts)
        self.assertEqual(sum(q['section'] == 'OpenCV' for q in exercises), 15)
        self.assertEqual(sum(q['section'] == 'PyTorch' for q in exercises), 15)
        for q in exercises:
            self.assertEqual(q['kind'], 'code_reading')
            self.assertEqual(q['language'], 'python')
            self.assertTrue(q['question'].strip())
            ast.parse(q['code'])
            for key in ('answer', 'answers', 'choices', 'explanation', 'grading'):
                self.assertNotIn(key, q)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM question_search WHERE topic_id='cv'").fetchone()[0], 60)

    def test_llm_open_questions_code_and_source_audit(self):
        import hashlib
        import re
        from collections import Counter
        data = json.loads((QUESTIONS_DIR/'llm.json').read_text())
        theory, code = data['questions'][:151], data['questions'][151:]
        self.assertEqual(len(data['questions']), 201)
        self.assertEqual(len({q['id'] for q in data['questions']}), 201)
        audit = json.loads((INTERVIEW_DIR/'reports/llm-import-review.json').read_text())
        self.assertEqual(audit['input_count'], 151)
        self.assertEqual(audit['exact_duplicate_groups'], [])
        self.assertEqual(len(audit['editorial_completions']), 6)
        prompts = [re.sub(r'[^\w]+', ' ', q['question'].casefold()).strip() for q in theory]
        self.assertEqual(len(set(prompts)), 151)
        self.assertEqual(len({q['section'] for q in theory}), 15)
        for index, q in enumerate(theory, 1):
            self.assertEqual(q['id'], f'llm-{index:04d}')
            self.assertEqual(q['kind'], 'open_ended')
            self.assertNotIn('...', q['question'])
            row = self.db.execute('SELECT * FROM questions WHERE id=?', (q['id'],)).fetchone()
            self.assertEqual(row['content_hash'], hashlib.sha256(q['question'].encode()).hexdigest())
            search = self.db.execute('SELECT question,answer FROM question_search WHERE question_id=?', (q['id'],)).fetchone()
            self.assertEqual(tuple(search), (q['question'], ''))
        self.assertEqual(Counter(q['section'] for q in code), {
            'LangChain': 15, 'LangGraph': 15, 'Transformers, Datasets & PEFT': 10,
            'Sentence Transformers': 5, 'Tokenization & NLP': 5})
        self.assertEqual(len({q['code'] for q in code}), 50)
        for index, q in enumerate(code, 1):
            self.assertEqual(q['id'], f'llm-code-{index:04d}')
            self.assertEqual(q['kind'], 'code_reading')
            self.assertEqual(q['language'], 'python')
            ast.parse(q['code'])
        for q in data['questions']:
            for key in ('answer', 'answers', 'choices', 'grading', 'explanation'):
                self.assertNotIn(key, q)
        for table in ('answers', 'choices'):
            self.assertEqual(self.db.execute(f"SELECT COUNT(*) FROM {table} WHERE question_id IN (SELECT id FROM questions WHERE topic_id='llm')").fetchone()[0], 0)

    def test_docker_editorial_review_and_runtime_env_snippet(self):
        import os
        import subprocess
        data = json.loads((QUESTIONS_DIR/'docker.json').read_text())
        bank = {q['id']: q for q in data['questions']}
        review = json.loads((INTERVIEW_DIR/'reports/docker-editorial-review.json').read_text())
        self.assertEqual(len(review['changes']), 29)
        self.assertTrue(all(change['id'] in bank for change in review['changes']))
        # Execute only the shell printf from the example, never Docker or image code.
        command = json.loads(bank['docker-code-013']['code'].splitlines()[-1].removeprefix('CMD '))
        for app_env in ('production', 'staging'):
            env = {**os.environ, 'APP_VERSION': '2.4', 'APP_ENV': app_env}
            output = subprocess.run(command, env=env, check=True, capture_output=True, text=True).stdout
            self.assertEqual(output, f'2.4 {app_env}\n')
        self.assertIn('--memory-swap=256m', bank['docker-code-008']['code'])
        self.assertIn('redis-cli fail', bank['docker-code-006']['question'])
        self.assertNotIn(['docker', 'buildx', 'build'], bank['docker-command-013']['commands'])

    def test_data_science_preserves_all_source_entries_as_open_prompts(self):
        import hashlib
        from collections import Counter
        data = json.loads((QUESTIONS_DIR/'data-science.json').read_text())
        questions = data['questions']
        self.assertEqual(len(questions), 181)
        self.assertEqual(len({q['id'] for q in questions}), 181)
        self.assertEqual(list(Counter(q['section'] for q in questions).values()), [8, 27, 12, 31, 31, 27, 45])
        audit = json.loads((INTERVIEW_DIR/'reports/data-science-import-review.json').read_text())
        self.assertEqual(audit['input_count'], 181)
        self.assertEqual(len(audit['duplicate_groups']), 3)
        for index, q in enumerate(questions, 1):
            self.assertEqual(q['id'], f'data-science-{index:04d}')
            self.assertEqual(q['kind'], 'open_ended')
            self.assertTrue(q['question'].strip())
            for key in ('choices', 'answer', 'answers', 'explanation', 'grading', 'answer_status'):
                self.assertNotIn(key, q)
            row = self.db.execute('SELECT * FROM questions WHERE id=?', (q['id'],)).fetchone()
            self.assertEqual(row['content_hash'], hashlib.sha256(q['question'].encode()).hexdigest())
            self.assertTrue(row['raw_text'].strip())
            search = self.db.execute('SELECT question,answer FROM question_search WHERE question_id=?', (q['id'],)).fetchone()
            self.assertEqual(tuple(search), (q['question'], ''))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM questions WHERE topic_id='data-science' AND source_label='Q52'").fetchone()[0], 1)
        for table in ('answers', 'choices'):
            self.assertEqual(self.db.execute(f"SELECT COUNT(*) FROM {table} WHERE question_id IN (SELECT id FROM questions WHERE topic_id='data-science')").fetchone()[0], 0)


if __name__=='__main__':unittest.main()
