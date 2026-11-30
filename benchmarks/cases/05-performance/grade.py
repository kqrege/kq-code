import sys, unittest
sys.path.insert(0, sys.argv.pop(1))
from events import select_allowed

class Key:
    comparisons = 0

    def __init__(self, n):
        self.n = n

    def __hash__(self):
        return hash(self.n)

    def __eq__(self, other):
        Key.comparisons += 1
        return isinstance(other, Key) and self.n == other.n

class Grade(unittest.TestCase):
    def test_semantics(self):
        a, b = [Key(1), Key(0)], [Key(1)]
        result = select_allowed(a + a, b)
        self.assertEqual(len(result), 2)
        self.assertIs(result[0], a[0])
        self.assertIs(result[1], a[0])
        self.assertEqual(select_allowed(a, []), [])
        self.assertEqual(select_allowed([], b), [])
        self.assertEqual(len(a), 2)
        self.assertEqual(len(b), 1)

    def test_complexity_proxy(self):
        allowed = [Key(i) for i in range(500)]
        events = [Key(i) for i in range(250, 750)]
        Key.comparisons = 0
        result = select_allowed(events, allowed)
        count = Key.comparisons
        self.assertEqual(len(result), 250)
        self.assertLess(count, 5000, f'{count} equality comparisons')

if __name__ == '__main__':
    unittest.main()
