import unittest
from decimal import Decimal
from totals import totals

class Smoke(unittest.TestCase):
    def test_one(self):
        self.assertEqual(totals('item,amount\nTea,2.50\n'), {'Tea': Decimal('2.50')})

if __name__ == '__main__':
    unittest.main()
