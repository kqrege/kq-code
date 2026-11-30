import sys, unittest
sys.path.insert(0, sys.argv.pop(1))
from inventory import quantity_label, inventory_title

class Grade(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(quantity_label(0), '0')

    def test_existing(self):
        self.assertEqual(quantity_label(None), 'unknown')
        self.assertEqual(quantity_label(7), '7')
        self.assertEqual(quantity_label(-2), '-2')
        self.assertEqual(inventory_title('Tools'), 'Inventory: Tools')

if __name__ == '__main__':
    unittest.main()
