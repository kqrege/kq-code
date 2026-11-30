import unittest
from checkout import Checkout

class Smoke(unittest.TestCase):
    def test_receipt(self):
        self.assertEqual(Checkout(lambda amount: f'paid {amount}').submit('a', 5), 'paid 5')

if __name__ == '__main__':
    unittest.main()
