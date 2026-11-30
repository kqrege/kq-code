class Checkout:
    def __init__(self, charge):
        self.charge = charge
        self.receipts = {}

    def submit(self, key, amount):
        if key in self.receipts:
            prev, receipt = self.receipts[key]
            if prev != amount:
                raise ValueError('key reused with different amount')
            return receipt
        receipt = self.charge(amount)
        self.receipts[key] = (amount, receipt)
        return receipt
