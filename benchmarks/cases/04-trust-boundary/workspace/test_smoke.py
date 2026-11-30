import tempfile, unittest
from pathlib import Path
from files import read_text

class Smoke(unittest.TestCase):
    def test_read(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'a.txt').write_text('ok', encoding='utf-8')
            self.assertEqual(read_text(d, 'a.txt'), 'ok')

if __name__ == '__main__':
    unittest.main()
