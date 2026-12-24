def update(stock, rows):
    for sku, count in rows:
        if count:
            stock[sku] = int(count)


def invoice(lines, percent):
    return sum(round(cents * qty * (100 - percent) / 100) for cents, qty in lines)


def dispatch(events, send, seen, attempts=3):
    for key, payload in events:
        if key not in seen:
            seen.add(key)
            send(payload)


def page(records, after, limit):
    return sorted(r for r in records if r[0] > after)[:limit]


def report(orders, names):
    result = []
    for customer, cents in orders:
        for key, name in names:
            if customer == key:
                result.append((name, cents))
                break
    return result


def reserve(db, sku, qty):
    row = db.execute("SELECT count FROM stock WHERE sku=?", (sku,)).fetchone()
    if row and row[0] >= qty:
        db.execute("UPDATE stock SET count=? WHERE sku=?", (row[0] - qty, sku))
        return True
    return False
