def customer_fee(amount, premium=False):
    if amount < 0:
        raise ValueError('negative amount')
    rate = 0.02 if premium else 0.04
    return round(max(1.0, amount * rate), 2)

def partner_fee(amount, premium=True):
    if amount < 0:
        raise ValueError('negative amount')
    rate = 0.02 if premium else 0.04
    return round(max(1.0, amount * rate), 2)

def shipping_fee(weight):
    return 5 + weight * 2
