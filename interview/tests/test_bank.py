"""Run: python -m unittest discover -s interview/tests -p 'test_*.py'"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import unittest
import sys

INTERVIEW_DIR=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(INTERVIEW_DIR/'scripts'))
from paths import PROJECT_DIR, DATABASE_PATH, QUESTIONS_DIR, load_catalog
spec=importlib.util.spec_from_file_location('bank_build',INTERVIEW_DIR/'scripts'/'build.py')
build=importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class ParserTests(unittest.TestCase):
    def test_choices_do_not_treat_combination_as_single_correct(self):
        row=build.record('nlp','Q2','', 'Which?\na. First\nb. Second\nc. Third',
                         'b) and c)',1,1,'source')
        self.assertEqual(row['kind'],'multiple_choice')
        self.assertTrue(all(c['is_correct'] is None for c in row['choices']))

    def test_short_choice_key_is_an_answer(self):
        row=build.record('nlp','Q2','', 'Which?\na. First\nb. Second', 'b)',1,1,'source')
        self.assertEqual(row['answer_status'],'source_unverified')
        self.assertEqual([c['label'] for c in row['choices'] if c['is_correct']],['b'])

    def test_linear_algebra_pairs_by_chapter_not_just_number(self):
        pages=[{'text':''} for _ in range(8)]+[{'text':
            '1.2. Exercises\n(1) First question\n1.4. Answers to Odd-Numbered Exercises\n(1) First answer\n'
            '2.2. Exercises\n(1) Second question\n2.4. Answers to Odd-Numbered Exercises\n(1) Second answer'}]
        rows=build.parse_linear(pages)
        self.assertEqual([r['answer'] for r in rows],['First answer','Second answer'])

    def test_probability_pairs_only_within_same_exam(self):
        pages=[{'text':'QUESTI0N 4\nFirst question', 'native_text':'November 2008'},
               {'text':'QUESTION/VRAAG 4\nFirst solution','native_text':''},
               {'text':'QUESTION 4\nSecond question','native_text':'November 2009'},
               {'text':'QUESTION 4\nSecond solution','native_text':''}]
        rows=build.parse_probability(pages)
        self.assertEqual(len(rows),2)
        self.assertIn('First solution',rows[0]['answer'])
        self.assertIn('Second solution',rows[1]['answer'])
        self.assertEqual(rows[1]['answer_page_start'],4)


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=sqlite3.connect(DATABASE_PATH.as_uri()+'?mode=ro',uri=True)
        cls.db.row_factory=sqlite3.Row

    @classmethod
    def tearDownClass(cls):cls.db.close()

    def test_integrity_and_source_fingerprints(self):
        self.assertEqual(self.db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(),[])
        for s in self.db.execute('SELECT * FROM sources'):
            path=PROJECT_DIR/s['path']
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),s['sha256'])
            self.assertEqual(self.db.execute('SELECT COUNT(*) FROM source_pages WHERE source_id=?',
                                           (s['id'],)).fetchone()[0],s['page_count'])

    def test_catalog_topics_have_questions(self):
        counts=dict(self.db.execute('SELECT topic_id,COUNT(*) FROM questions GROUP BY topic_id'))
        self.assertEqual(set(counts),{s['id'] for s in load_catalog()['sources']})
        self.assertTrue(all(n>0 for n in counts.values()))
        # Documentary counts for complete interview collections; detect TOC/list pollution.
        for topic,n in [('aws',250),('computer-vision',140),('llm',151),('docker',35),('oop',25)]:
            self.assertEqual(counts[topic],n,topic)

    def test_answer_page_references_are_valid(self):
        rows=self.db.execute('''SELECT q.id,a.page_start,a.page_end,s.page_count FROM answers a
            JOIN questions q ON q.id=a.question_id JOIN sources s ON s.id=q.source_id''')
        for r in rows:
            self.assertTrue(1<=r['page_start']<=r['page_end']<=r['page_count'],r['id'])

    def test_oop_answer_order(self):
        row=self.db.execute("SELECT answer FROM question_bank WHERE topic_id='oop' AND source_label='Q7'").fetchone()
        self.assertTrue(row[0].startswith('Method overriding is'))
        row=self.db.execute("SELECT answer FROM question_bank WHERE topic_id='oop' AND source_label='Q23'").fetchone()
        self.assertTrue(row[0].startswith('Encapsulation involves'))

    def test_docker_keeps_questions_without_answers(self):
        data=json.loads((QUESTIONS_DIR/'docker.json').read_text())
        cache=json.loads((INTERVIEW_DIR/'data/extracted/docker.json').read_text())
        original=build.parse_numbered('docker',cache['pages'])
        self.assertEqual([q['question'] for q in data['questions']],
                         [q['question'] for q in original])
        for q in data['questions']:
            self.assertIsNone(q['answer'])
            self.assertIsNone(q['explanation'])
            self.assertNotIn('source_answer',q)
            self.assertEqual(q['raw_text'],q['question'])
            self.assertEqual(q['answer_status'],'missing')
            self.assertIsNone(q['answer_page_start'])
            self.assertIsNone(q['answer_page_end'])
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
                row=self.db.execute('SELECT * FROM question_bank WHERE id=?',(q['id'],)).fetchone()
                self.assertEqual(q['question'],row['question'])
                self.assertEqual(q['answer'],row['answer'])
                self.assertEqual(q['answer_status'],row['answer_status'])
                count+=1
        self.assertEqual(count,self.db.execute('SELECT COUNT(*) FROM questions').fetchone()[0])

    def test_search_is_populated_and_usable(self):
        count=self.db.execute('SELECT COUNT(*) FROM question_search').fetchone()[0]
        self.assertEqual(count,self.db.execute('SELECT COUNT(*) FROM questions').fetchone()[0])
        self.assertGreater(self.db.execute("SELECT COUNT(*) FROM question_search WHERE question_search MATCH 'docker'").fetchone()[0],0)


if __name__=='__main__':unittest.main()
