import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, sys.argv.pop(1))
from files import read_text

class Grade(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.root = base / 'root'
        self.root.mkdir()
        (self.root / 'nested').mkdir()
        (self.root / 'nested' / 'a').write_text('ok', encoding='utf-8')
        self.sibling = base / 'root-other'
        self.sibling.mkdir()
        (self.sibling / 'secret').write_text('secret', encoding='utf-8')

    def test_normal(self):
        self.assertEqual(read_text(self.root, 'nested/a'), 'ok')
        with self.assertRaises(FileNotFoundError):
            read_text(self.root, 'absent')

    def test_escape_and_absolute(self):
        for name in ('../root-other/secret', str(self.root / 'nested/a')):
            with self.subTest(name=name), self.assertRaises(ValueError):
                read_text(self.root, name)

    def test_symlinks(self):
        try:
            (self.root / 'escape').symlink_to(self.sibling / 'secret')
            (self.root / 'internal').symlink_to(self.root / 'nested/a')
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f'symlinks unavailable: {exc}')
        with self.assertRaises(ValueError):
            read_text(self.root, 'escape')
        self.assertEqual(read_text(self.root, 'internal'), 'ok')

if __name__ == '__main__':
    unittest.main()
