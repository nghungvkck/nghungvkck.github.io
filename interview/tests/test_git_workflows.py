"""Validate authored Git workflows against disposable local repositories, never the project repo."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest
from collections import Counter

BANK = json.loads((Path(__file__).resolve().parents[1] / 'data/questions/git.json').read_text())


class GitWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.env = {**os.environ, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
                    'GIT_AUTHOR_NAME': 'Test', 'GIT_AUTHOR_EMAIL': 'test@example.com',
                    'GIT_COMMITTER_NAME': 'Test', 'GIT_COMMITTER_EMAIL': 'test@example.com',
                    'GIT_TERMINAL_PROMPT': '0', 'GIT_EDITOR': 'true', 'GIT_SEQUENCE_EDITOR': 'true'}
        for key in list(self.env):
            if key.startswith(('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_CONFIG_COUNT', 'GIT_CONFIG_KEY_', 'GIT_CONFIG_VALUE_')):
                del self.env[key]

    def git(self, *args):
        return subprocess.run(['git', *args], cwd=self.repo, env=self.env,
                              text=True, capture_output=True, check=True).stdout.strip()

    def write(self, path, text):
        p = self.repo / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def base(self):
        self.git('init', '-b', 'main')
        self.write('README.md', 'base\n')
        self.write('src/app.py', 'base\n')
        self.git('add', '.')
        self.git('commit', '-m', 'Base')

    def run_task(self, number):
        for line in BANK['questions'][number - 1]['answers'][0].splitlines():
            tokens = shlex.split(line)
            self.assertEqual(tokens[0], 'git')
            self.git(*tokens[1:])

    def test_bank_structure_and_shell_syntax(self):
        qs = BANK['questions']
        self.assertEqual(len(qs), 50)
        self.assertEqual(len({q['question'] for q in qs}), 50)
        self.assertEqual([q['id'] for q in qs], [f'git-task-{n:03}' for n in range(1, 51)])
        self.assertEqual(sorted(Counter(q['section'] for q in qs).values()), [10] * 5)
        for q in qs:
            self.assertEqual(q['kind'], 'command')
            self.assertEqual(q['grading'], 'git_sequence')
            self.assertGreaterEqual(len(q['steps']), 2)
            self.assertEqual(q['answers'][0], '\n'.join(step[0] for step in q['steps']))
            for step in q['steps']:
                for answer in step:
                    self.assertEqual(shlex.split(answer)[0], 'git')
                    result = subprocess.run(['bash', '--noprofile', '--norc', '-n'],
                                            input=answer, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0, (q['id'], result.stderr))

    def test_initial_commit_has_identity_and_requested_branch(self):
        self.write('README.md', 'new\n')
        self.run_task(1)
        self.assertEqual(self.git('branch', '--show-current'), 'main')
        self.assertEqual(self.git('config', '--local', 'user.name'), 'Linh')
        self.assertEqual(self.git('log', '-1', '--format=%s'), 'Initial commit')
        self.assertEqual(self.git('ls-files'), 'README.md')

    def test_selective_commit_leaves_other_edits_unstaged(self):
        self.base()
        self.write('README.md', 'docs\n')
        self.write('src/app.py', 'edited\n')
        self.run_task(3)
        self.assertEqual(self.git('show', 'HEAD:src/app.py'), 'base')
        self.assertEqual(self.git('show', 'HEAD:README.md'), 'docs')
        self.assertEqual(self.git('diff', '--name-only'), 'src/app.py')

    def test_remove_cached_keeps_local_environment_file(self):
        self.base()
        self.write('.env', 'DEMO=1\n')
        self.git('add', '.env')
        self.git('commit', '-m', 'Track demo env')
        self.write('.gitignore', '.env\n')
        self.run_task(8)
        self.assertTrue((self.repo / '.env').is_file())
        self.assertNotIn('.env', self.git('ls-files').splitlines())
        self.assertEqual(self.git('status', '--porcelain'), '')

    def test_fast_forward_and_safe_branch_deletion(self):
        self.base()
        self.git('switch', '-c', 'feature/docs')
        self.write('README.md', 'docs\n')
        self.git('commit', '-am', 'Docs')
        tip = self.git('rev-parse', 'HEAD')
        self.run_task(12)
        self.assertEqual(self.git('rev-parse', 'main'), tip)
        self.assertEqual(self.git('branch', '--show-current'), 'main')
        self.assertNotIn('feature/docs', self.git('branch', '--list'))

    def test_squash_preserves_single_parent(self):
        self.base()
        base = self.git('rev-parse', 'HEAD')
        self.git('switch', '-c', 'feature/search')
        self.write('search.py', 'search\n')
        self.git('add', 'search.py')
        self.git('commit', '-m', 'Search')
        self.git('switch', 'main')
        self.run_task(17)
        self.assertEqual(self.git('rev-parse', 'HEAD^'), base)
        self.assertEqual(len(self.git('rev-list', '--parents', '-1', 'HEAD').split()), 2)
        self.assertIn('search.py', self.git('ls-files').splitlines())

    def test_unstage_and_restore_preserve_or_discard_as_requested(self):
        self.base()
        self.write('src/app.py', 'edited\n')
        self.git('add', 'src/app.py')
        self.run_task(31)
        self.assertEqual(self.git('diff', '--cached'), '')
        self.assertEqual((self.repo / 'src/app.py').read_text(), 'edited\n')
        self.git('add', 'src/app.py')
        self.write('src/app.py', 'second edit\n')
        self.run_task(33)
        self.assertEqual(self.git('status', '--porcelain'), '')
        self.assertEqual((self.repo / 'src/app.py').read_text(), 'base\n')

    def test_soft_and_mixed_reset_keep_changes_in_correct_place(self):
        for number in (34, 35):
            with self.subTest(task=number):
                self.repo = self.root / str(number)
                self.repo.mkdir()
                self.base()
                self.write('README.md', 'new\n')
                self.git('commit', '-am', 'New')
                self.run_task(number)
                self.assertEqual(self.git('log', '-1', '--format=%s'), 'Base')
                self.assertEqual((self.repo / 'README.md').read_text(), 'new\n')
                self.assertEqual(self.git('diff', '--cached', '--name-only'), 'README.md' if number == 34 else '')
                self.assertEqual(self.git('diff', '--name-only'), '' if number == 34 else 'README.md')

    def test_stash_round_trip_keeps_tracked_and_untracked_edits(self):
        self.base()
        self.git('switch', '-c', 'feature/ui')
        self.write('README.md', 'ui\n')
        self.write('new.txt', 'untracked\n')
        self.run_task(37)
        self.assertEqual(self.git('branch', '--show-current'), 'feature/ui')
        self.assertEqual((self.repo / 'README.md').read_text(), 'ui\n')
        self.assertTrue((self.repo / 'new.txt').exists())
        self.assertEqual(self.git('stash', 'list'), '')

    def test_worktree_removal_preserves_branch(self):
        self.base()
        self.run_task(45)
        self.assertFalse((self.root / 'hotfix').exists())
        self.assertEqual(self.git('rev-parse', 'hotfix'), self.git('rev-parse', 'main'))
