import ast, inspect, sys, unittest
from pathlib import Path
sys.path.insert(0, sys.argv.pop(1))
import fees

class Grade(unittest.TestCase):
    def test_contract(self):
        self.assertEqual(str(inspect.signature(fees.customer_fee)), '(amount, premium=False)')
        self.assertEqual(str(inspect.signature(fees.partner_fee)), '(amount, premium=True)')
        for f, default in ((fees.customer_fee, False), (fees.partner_fee, True)):
            for amount in (0, 1, 25, 50, 123.456, 1000):
                for premium in (True, False):
                    self.assertEqual(f(amount=amount, premium=premium), round(max(1.0, amount * (0.02 if premium else 0.04)), 2))
                self.assertEqual(f(amount), round(max(1.0, amount * (0.02 if default else 0.04)), 2))
                self.assertIs(type(f(amount)), float)
            with self.assertRaisesRegex(ValueError, 'negative amount'):
                f(-1)
        self.assertEqual(fees.shipping_fee(3), 11)

    def test_single_computation(self):
        tree = ast.parse(Path(fees.__file__).read_text(encoding='utf-8'))
        rates = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value in (0.02, 0.04)]
        self.assertLessEqual(len(rates), 2, 'fee rates should be defined once')

if __name__ == '__main__':
    unittest.main()
