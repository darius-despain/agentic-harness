import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'harness/install_project.py'
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location("install_project", SCRIPT)
install_project = importlib.util.module_from_spec(spec)
spec.loader.exec_module(install_project)
sys.path.pop(0)


class ProjectInstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_install(self, apply=True, success=True, with_context=False):
        cmd = [sys.executable, '-B', str(SCRIPT), str(self.root), '--project', 'fixture']
        if apply:
            cmd.append('--apply')
        if with_context:
            cmd.append('--with-context')
        result = subprocess.run(cmd, cwd='/tmp', capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result

    def test_preview_roundtrip_and_idempotence(self):
        self.assertTrue(json.loads(self.run_install(apply=False).stdout)['changes'])
        self.assertEqual(list(self.root.iterdir()), [])
        self.run_install()
        base = [sys.executable, str(self.root/'harness/audit.py'), '--config', str(self.root/'harness-config.json')]
        record = self.root/'record.json'
        record.write_text(json.dumps(dict(session_id='installer-fixture', workflow_insights=['fixture'],
                                         changes_made=[], validation=[], blockers=[], source_references=[])))
        subprocess.run(base+['log','--record',str(record)],check=True,capture_output=True)
        audit=json.loads(subprocess.run(base+['audit'],check=True,capture_output=True,text=True).stdout)
        self.assertEqual(audit['findings'][0]['session_count'],1)
        before={str(p.relative_to(self.root)):p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(json.loads(self.run_install().stdout)['changes'],[])
        after={str(p.relative_to(self.root)):p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before,after)

    def test_preserves_existing_config_and_ignore(self):
        (self.root/'.gitignore').write_text('user-rule')
        self.run_install()
        self.assertTrue((self.root/'.gitignore').read_text().startswith('user-rule\n'))
        path=self.root/'harness-config.json'
        data=json.loads(path.read_text())
        data['max_age_days']=17
        path.write_text(json.dumps(data))
        original=path.read_bytes()
        self.run_install()
        self.assertEqual(path.read_bytes(),original)

    def test_literal_gitignore_paths(self):
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        self.run_install()
        config_path = self.root / 'harness-config.json'
        config = json.loads(config_path.read_text())
        paths = ('notes[private]', 'reports*?\\literal')
        config.update(session_persistence_dir=paths[0], audit_output_dir=paths[1])
        config_path.write_text(json.dumps(config))
        self.run_install()
        for directory in paths:
            result = subprocess.run(['git', '-C', str(self.root), 'check-ignore',
                                     '--quiet', '--', directory + '/entry.jsonl'])
            self.assertEqual(result.returncode, 0, directory)
        for sibling in ('notesp', 'reportsXXliteral', 'notesprivate'):
            result = subprocess.run(['git', '-C', str(self.root), 'check-ignore',
                                     '--quiet', '--', sibling + '/entry.jsonl'])
            self.assertEqual(result.returncode, 1, sibling)
        self.assertEqual(json.loads(self.run_install().stdout)['changes'], [])

    def test_line_break_paths_fail_without_changes(self):
        self.run_install()
        config_path = self.root / 'harness-config.json'
        config = json.loads(config_path.read_text())
        for line_break in ('\n', '\r'):
            with self.subTest(line_break=repr(line_break)):
                config['session_persistence_dir'] = 'notes' + line_break + 'private'
                config_path.write_text(json.dumps(config))
                before = {str(p.relative_to(self.root)): p.read_bytes()
                          for p in self.root.rglob('*') if p.is_file()}
                self.run_install(success=False)
                self.assertEqual(before, {str(p.relative_to(self.root)): p.read_bytes()
                                         for p in self.root.rglob('*') if p.is_file()})
                self.assertFalse((self.root / config['session_persistence_dir']).exists())

    def test_conflicting_cli_fails_without_changes(self):
        (self.root/'harness').mkdir()
        (self.root/'harness/audit.py').write_text('existing user code')
        self.run_install(success=False)
        self.assertEqual((self.root/'harness/audit.py').read_text(),'existing user code')
        self.assertFalse((self.root/'harness-config.json').exists())

    def test_nested_legacy_config_requires_migration(self):
        (self.root/'harness').mkdir()
        (self.root/'harness/harness-config.json').write_text('{}')
        self.run_install(success=False)
        self.assertFalse((self.root/'harness/audit.py').exists())

    def test_symlink_targets_are_not_modified(self):
        with tempfile.TemporaryDirectory() as outside:
            (self.root/'harness').symlink_to(outside, target_is_directory=True)
            self.run_install(success=False)
            self.assertEqual(list(Path(outside).iterdir()),[])

    def test_escaping_journal_rejected_before_writes(self):
        with tempfile.TemporaryDirectory() as outside:
            (self.root/'conversations').symlink_to(outside, target_is_directory=True)
            self.run_install(success=False)
            self.assertFalse((self.root/'harness').exists())
            self.assertEqual(list(Path(outside).iterdir()),[])

    def test_ignore_directory_function(self):
        self.assertEqual(install_project.ignore_directory(Path('simple')), '/simple/')
        self.assertEqual(install_project.ignore_directory(Path('nested/dir')), '/nested/dir/')
        self.assertEqual(install_project.ignore_directory(Path('path/with*')), '/path/with\\*/')
        self.assertEqual(install_project.ignore_directory(Path('path/with?')), '/path/with\\?/')
        self.assertEqual(install_project.ignore_directory(Path('path/with[abc]')), '/path/with\\[abc\\]/')
        self.assertEqual(install_project.ignore_directory(Path('path/with\\backslash')), '/path/with\\\\backslash/')

        with self.assertRaises(ValueError) as context:
            install_project.ignore_directory(Path('path/with\nbreak'))
        self.assertIn('cannot contain line breaks', str(context.exception))

        with self.assertRaises(ValueError) as context:
            install_project.ignore_directory(Path('path/with\rbreak'))
        self.assertIn('cannot contain line breaks', str(context.exception))

    @patch('sys.stderr', new_callable=io.StringIO)
    def test_main_prints_installation_error(self, mock_stderr):
        with patch.object(install_project, 'install', side_effect=ValueError('mock error')):
            with patch('sys.argv', ['install_project.py', str(self.root), '--project', 'fixture']):
                result = install_project.main()
                self.assertEqual(result, 1)
                self.assertIn('Installation error: mock error', mock_stderr.getvalue())


    def test_with_context_preview_apply_and_idempotence(self):
        preview = json.loads(self.run_install(apply=False, with_context=True).stdout)
        self.assertIn('create AGENTS.md', preview['changes'])
        self.assertIn('create docs/specs/active/', preview['changes'])
        self.assertEqual(list(self.root.iterdir()), [])
        self.run_install(with_context=True)
        for rel in (
            'AGENTS.md',
            'docs/roadmap/ROADMAP.md',
            'docs/domain/GLOSSARY.md',
            'docs/domain/ARCHITECTURE.md',
            'docs/adr/README.md',
            'docs/specs/TEMPLATE.md',
            'docs/specs/TEMPLATE.feature',
        ):
            self.assertTrue((self.root / rel).is_file(), rel)
        for rel_dir in ('docs/specs/active', 'docs/specs/ideas', 'docs/specs/archive'):
            self.assertTrue((self.root / rel_dir).is_dir(), rel_dir)
        ignore_lines = (self.root / '.gitignore').read_text().splitlines()
        self.assertIn('/.harness/local.json', ignore_lines)
        self.assertIn('/AGENTS.local.md', ignore_lines)
        before = {str(p.relative_to(self.root)): p.read_bytes()
                  for p in self.root.rglob('*') if p.is_file()}
        rerun = json.loads(self.run_install(with_context=True).stdout)
        self.assertEqual(rerun['changes'], [])
        after = {str(p.relative_to(self.root)): p.read_bytes()
                 for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def test_with_context_preserves_existing_context_files(self):
        (self.root / 'AGENTS.md').write_text('custom agents router\n')
        (self.root / 'docs/roadmap').mkdir(parents=True)
        (self.root / 'docs/roadmap/ROADMAP.md').write_text('custom roadmap\n')
        self.run_install(with_context=True)
        self.assertEqual((self.root / 'AGENTS.md').read_text(), 'custom agents router\n')
        self.assertEqual((self.root / 'docs/roadmap/ROADMAP.md').read_text(), 'custom roadmap\n')
        self.assertTrue((self.root / 'docs/domain/GLOSSARY.md').is_file())
        self.assertTrue((self.root / 'docs/specs/TEMPLATE.md').is_file())

    def test_with_context_rejects_symlink_targets_before_writes(self):
        with tempfile.TemporaryDirectory() as outside:
            (self.root / 'docs').symlink_to(outside, target_is_directory=True)
            self.run_install(with_context=True, success=False)
            self.assertFalse((self.root / 'harness').exists())
            self.assertFalse((self.root / 'AGENTS.md').exists())
            self.assertEqual(list(Path(outside).iterdir()), [])
        with tempfile.TemporaryDirectory() as outside_file_dir:
            root2 = Path(tempfile.mkdtemp())
            self.addCleanup(lambda: __import__('shutil').rmtree(root2, ignore_errors=True))
            outside_file = Path(outside_file_dir) / 'AGENTS.md'
            outside_file.write_text('external\n')
            (root2 / 'AGENTS.md').symlink_to(outside_file)
            result = subprocess.run(
                [sys.executable, '-B', str(SCRIPT), str(root2), '--project', 'fixture', '--apply', '--with-context'],
                cwd='/tmp', capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertFalse((root2 / 'harness').exists())
            self.assertFalse((root2 / 'docs').exists())
            self.assertEqual(outside_file.read_text(), 'external\n')


    def test_with_context_rejects_config_dir_collision_before_writes(self):
        config_path = self.root / 'harness-config.json'
        for bad_dir in ('AGENTS.md', 'AGENTS.md/reports', 'docs/roadmap/ROADMAP.md'):
            with self.subTest(bad_dir=bad_dir):
                config_path.write_text(json.dumps({
                    'template_version': '2.0',
                    'project': 'fixture',
                    'session_persistence_dir': 'conversations',
                    'audit_output_dir': bad_dir,
                    'max_age_days': 30,
                    'minimum_sessions': 2,
                }))
                self.run_install(apply=False, with_context=True, success=False)
                self.run_install(apply=True, with_context=True, success=False)
                self.assertFalse((self.root / 'harness').exists())
                self.assertFalse((self.root / '.gitignore').exists())
                self.assertFalse((self.root / 'AGENTS.md').exists())
                self.assertFalse((self.root / 'docs').exists())
                self.assertFalse((self.root / 'conversations').exists())


if __name__ == '__main__':
    unittest.main()
