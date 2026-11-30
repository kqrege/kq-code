import sys, unittest
from decimal import Decimal
sys.path.insert(0, sys.argv.pop(1))
from totals import totals

class Grade(unittest.TestCase):
    def test_quotes_duplicates_and_precision(self):
        result = totals('item,amount\r\n"Tea, iced",0.1\r\n"Tea, iced",0.2\r\n Tea ,-1.25\r\n')
        self.assertEqual(result, {'Tea, iced': Decimal('0.3'), ' Tea ': Decimal('-1.25')})
        self.assertTrue(all(isinstance(v, Decimal) for v in result.values()))

    def test_empty(self):
        self.assertEqual(totals('item,amount\n'), {})

    def test_bad_rows(self):
        for s in ('', 'item,price\n', 'item,amount\nx\n', 'item,amount\nx,1,2\n', 'item,amount\n ,2\n', 'item,amount\nx,NaN\n', 'item,amount\nx,Infinity\n', 'item,amount\nx,no\n', 'item,amount\nx,\n'):
            with self.subTest(s=s), self.assertRaises(ValueError):
                totals(s)

if __name__ == '__main__':
    unittest.main()
