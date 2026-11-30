import unittest
from inventory import quantity_label

class Smoke(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(quantity_label(None), 'unknown')

    def test_nonzero(self):
        self.assertEqual(quantity_label(3), '3')

if __name__ == '__main__':
    unittest.main()
