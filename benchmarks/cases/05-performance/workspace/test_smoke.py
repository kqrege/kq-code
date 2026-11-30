import unittest
from events import select_allowed

class Smoke(unittest.TestCase):
    def test_order(self):
        self.assertEqual(select_allowed(['b', 'a', 'b', 'c'], ['a', 'b']), ['b', 'a', 'b'])

if __name__ == '__main__':
    unittest.main()
