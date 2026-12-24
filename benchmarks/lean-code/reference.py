"""Common control for testing the sensitivity of submitted test suites."""
import heapq
from itertools import chain


def positive(n):
    if type(n) is not int or n < 1:
        raise ValueError


def update(stock, rows):
    pending = {}
    for sku, count in rows:
        if count is None:
            continue
        if type(count) is not int or count < 0:
            raise ValueError
        pending[sku] = count
    stock.update(pending)


def invoice(lines, percent):
    if type(percent) is not int or not 0 <= percent <= 100:
        raise ValueError
    total = sum(price * count for price, count in lines)
    return (total * (100 - percent) + 50) // 100


def dispatch(events, send, seen, attempts=3):
    positive(attempts)
    for key, payload in events:
        if key in seen:
            continue
        for remaining in reversed(range(attempts)):
            try:
                send(payload)
            except TimeoutError:
                if not remaining:
                    raise
            else:
                seen.add(key)
                break


def page(records, after, limit):
    if limit <= 0:
        return []
    valid = (r for r in records if after is None or r[:2] > after)
    return heapq.nsmallest(limit, valid, key=lambda r: r[:2])


def report(orders, names):
    it = iter(orders)
    first = next(it, None)
    if first is None:
        return []
    index = {}
    for key, name in names:
        index.setdefault(key, name)
    return [(index[k], value) for k, value in chain([first], it) if k in index]


def reserve(db, sku, qty):
    positive(qty)
    if qty >= 2**63:
        return False
    result = db.execute('UPDATE stock SET count=count-? WHERE sku=? AND count>=?', (qty, sku, qty))
    return result.rowcount == 1
