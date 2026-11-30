import unittest
from fees import customer_fee, partner_fee

class Smoke(unittest.TestCase):
    def test_default(self):
        self.assertEqual(customer_fee(100), 4.0)
        self.assertEqual(partner_fee(100), 2.0)

if __name__ == '__main__':
    unittest.main()
