import csv
import io
from decimal import Decimal, InvalidOperation

def totals(text):
    rows = csv.reader(io.StringIO(text))
    if next(rows, None) != ['item', 'amount']:
        raise ValueError('invalid header')
    result = {}
    for row in rows:
        if len(row) != 2 or not row[0].strip():
            raise ValueError('invalid row')
        item, raw = row
        try:
            amount = Decimal(raw)
        except InvalidOperation as exc:
            raise ValueError('invalid amount') from exc
        if not amount.is_finite():
            raise ValueError('invalid amount')
        result[item] = result.get(item, Decimal(0)) + amount
    return result
