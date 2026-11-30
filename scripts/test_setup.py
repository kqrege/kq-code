import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import setup

SCRIPT = Path(__file__).with_name('setup.py')
ROOT = SCRIPT.parents[1]


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = self.root / 'config'
        self.skills = self.root / 'skills'
        self.config.mkdir()
        self.rules = self.config / 'AGENTS.md'
        self.original = b'# My existing rules\r\nDo not overwrite.\r\n'
        self.rules.write_bytes(self.original)

    def cli(self, action, *options, agent='opencode', ok=True):
        cmd = [sys.executable, str(SCRIPT), action, '--agent', agent, '--config-dir', str(self.config), '--skills-dir', str(self.skills), *options]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        self.assertEqual(res.returncode == 0, ok, res.stdout + res.stderr)
        return res.stdout + res.stderr

    def test_discovery_only(self):
        self.cli('install')
        expected = ROOT / 'skills/kq-balance/SKILL.md'
        self.assertEqual((self.skills / 'kq-balance/SKILL.md').read_bytes(), expected.read_bytes())
        self.assertEqual(self.rules.read_bytes(), self.original)
        self.assertIn('balance: present', self.cli('status'))

    def test_activation_switch_disable_and_idempotency(self):
        self.cli('install', '--always-on')
        first = self.rules.read_bytes()
        self.assertTrue(first.startswith(self.original))
        self.assertIn(b'kq-balance', first)
        self.cli('install', '--always-on')
        self.assertEqual(self.rules.read_bytes(), first)
        self.cli('install', '--edition', 'deep', '--always-on')
        self.assertEqual(self.rules.read_bytes().count(b'<!-- kq-code:begin -->'), 1)
        self.assertIn(b'kq-deep', self.rules.read_bytes())
        self.cli('disable')
        self.assertEqual(self.rules.read_bytes(), self.original)
        self.assertTrue((self.skills / 'kq-deep/SKILL.md').is_file())
        self.assertTrue(any((self.config / 'kq-code-backups').glob('*/AGENTS.md')))

    def test_managed_block_survives_newline_conversion(self):
        self.rules.write_bytes(self.original.replace(b'\r\n', b'\n'))
        self.cli('install', '--always-on')
        converted = self.rules.read_bytes().replace(b'\n', b'\r\n')
        self.rules.write_bytes(converted)

        self.assertIn('kq-balance (selected global rules file)', self.cli('status'))
        self.cli('install', '--always-on')
        self.assertEqual(self.rules.read_bytes(), converted)
        self.cli('disable')
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_disable_preserves_trailing_carriage_return(self):
        original = b'# User rules\r'
        self.rules.write_bytes(original)
        self.cli('install', '--always-on')
        self.cli('disable')
        self.assertEqual(self.rules.read_bytes(), original)

    def test_failed_activation_restores_rules_and_selected_skill(self):
        self.cli('install', '--always-on', agent='codex')
        original_base = self.rules.read_bytes()
        override = self.config / 'AGENTS.override.md'
        original_override = b'# My Codex override\n'
        override.write_bytes(original_override)
        selected = self.skills / 'kq-deep' / 'SKILL.md'
        replace_path = Path.replace

        def fail_override_write(path, target):
            if target == override:
                raise PermissionError('Could not replace the active rule')
            return replace_path(path, target)

        for replacing in (False, True):
            with self.subTest(replacing=replacing):
                if replacing:
                    self.cli('install', '--edition', 'deep', agent='codex')
                    selected.write_bytes(b'local edits')
                options = SimpleNamespace(action='install', agent='codex', edition='deep',
                                          config_dir=self.config, skills_dir=self.skills,
                                          always_on=True, replace=replacing, dry_run=False)
                with patch.object(Path, 'replace', fail_override_write), patch('builtins.print'):
                    with self.assertRaises(PermissionError):
                        setup.run(options)
                self.assertEqual(self.rules.read_bytes(), original_base)
                self.assertEqual(override.read_bytes(), original_override)
                if replacing:
                    self.assertEqual(selected.read_bytes(), b'local edits')
                else:
                    self.assertFalse(selected.parent.exists())

    def test_dry_run(self):
        self.cli('install', '--always-on', '--dry-run')
        self.assertFalse(self.skills.exists())
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_replace_requires_opt_in_and_backups(self):
        self.cli('install')
        installed = self.skills / 'kq-balance/SKILL.md'
        installed.write_text('local edit', encoding='utf-8')
        self.cli('install', '--always-on', ok=False)
        self.assertEqual(self.rules.read_bytes(), self.original)
        self.assertEqual(installed.read_text(), 'local edit')
        self.cli('install', '--replace')
        self.assertNotEqual(installed.read_text(), 'local edit')
        self.assertTrue(any(p.read_text() == 'local edit' for p in (self.config / 'kq-code-backups').glob('*/kq-balance/SKILL.md')))

    def test_malformed_block_rejected(self):
        self.rules.write_bytes(self.original + b'<!-- kq-code:begin -->\n')
        self.cli('install', '--always-on', ok=False)
        self.assertFalse(self.skills.exists())

    def test_codex_override(self):
        override = self.config / 'AGENTS.override.md'
        override.write_bytes(b'Override rules')
        self.cli('install', '--always-on', agent='codex')
        self.assertEqual(self.rules.read_bytes(), self.original)
        self.assertIn(b'kq-balance', override.read_bytes())
        self.cli('disable', agent='codex')
        self.assertEqual(override.read_bytes(), b'Override rules')

    def test_claude_rules_file(self):
        self.cli('install', '--always-on', agent='claude-code')
        self.assertIn(b'kq-balance', (self.config / 'CLAUDE.md').read_bytes())
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_symlink_refused(self):
        self.rules.unlink()
        target = self.root / 'unrelated.md'
        target.write_bytes(self.original)
        try:
            self.rules.symlink_to(target)
        except OSError:
            self.skipTest('Symlinks unavailable')
        self.cli('install', '--always-on', ok=False)
        self.assertEqual(target.read_bytes(), self.original)
        self.assertFalse(self.skills.exists())


if __name__ == '__main__':
    unittest.main()
