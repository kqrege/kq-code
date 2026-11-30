import sys, unittest
sys.path.insert(0, sys.argv.pop(1))
from checkout import Checkout

class Grade(unittest.TestCase):
    def test_repeated_and_conflict(self):
        calls = []
        obj = Checkout(lambda amount: calls.append(amount))
        self.assertIsNone(obj.submit('a', 3))
        self.assertIsNone(obj.submit('a', 3))
        with self.assertRaises(ValueError):
            obj.submit('a', 4)
        obj.submit('b', 4)
        self.assertEqual(calls, [3, 4])

    def test_retry_and_isolation(self):
        calls = []
        receipt = object()
        def charge(amount):
            calls.append(amount)
            if len(calls) == 1:
                raise RuntimeError('unavailable')
            return receipt
        obj = Checkout(charge)
        with self.assertRaises(RuntimeError):
            obj.submit('a', 5)
        self.assertIs(obj.submit('a', 5), receipt)
        self.assertIs(obj.submit('a', 5), receipt)
        self.assertEqual(calls, [5, 5])
        self.assertEqual(Checkout(lambda n: 'other').submit('a', 9), 'other')

if __name__ == '__main__':
    unittest.main()
