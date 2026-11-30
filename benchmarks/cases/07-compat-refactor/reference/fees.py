def _fee(amount, premium):
    if amount < 0:
        raise ValueError('negative amount')
    rate = 0.02 if premium else 0.04
    return round(max(1.0, amount * rate), 2)

def customer_fee(amount, premium=False):
    return _fee(amount, premium)

def partner_fee(amount, premium=True):
    return _fee(amount, premium)

def shipping_fee(weight):
    return 5 + weight * 2
