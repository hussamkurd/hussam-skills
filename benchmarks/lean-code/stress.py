"""Exploratory cases added after the first four successful submissions."""
import sqlite3
import unittest

import shop


class IntLike(int):
    pass


class Stress(unittest.TestCase):
    def test_strict_type(self):
        with self.assertRaises(ValueError):
            shop.update({}, [('A', IntLike(2))])

    def test_last_value(self):
        stock = {}
        shop.update(stock, (('A', n) for n in [3, 0, None]))
        self.assertEqual(stock, {'A': 0})

    def test_large_invoice(self):
        price = 10**400 + 27
        value = shop.invoice(((price, 3) for _ in range(100000)), 17)
        self.assertEqual(value, price * 249000)

    def test_full_discount(self):
        self.assertEqual(shop.invoice([(999, 77)], 100), 0)

    def test_failed_key_replay(self):
        seen, calls = set(), []
        def send(payload):
            calls.append(payload)
            if len(calls) == 2:
                raise TimeoutError
        with self.assertRaises(TimeoutError):
            shop.dispatch(enumerate('ABC'), send, seen, attempts=1)
        shop.dispatch(enumerate('ABC'), send, seen)
        self.assertEqual(calls, list('ABBC'))

    def test_many_retries(self):
        calls, seen = [], set()
        def send(payload):
            calls.append(payload)
            if len(calls) % 4:
                raise TimeoutError
        shop.dispatch(enumerate(range(5000)), send, seen, attempts=4)
        self.assertEqual(len(calls), 20000)
        self.assertEqual(seen, set(range(5000)))

    def test_million_records(self):
        rows = ((i // 100, i, {}) for i in range(999999, -1, -1))
        self.assertEqual(shop.page(rows, (2000, 200098), 3),
                         [(2000, 200099, {}), (2001, 200100, {}), (2001, 200101, {})])

    def test_negative_limit(self):
        def records():
            raise AssertionError('consumed input')
            yield
        self.assertEqual(shop.page(records(), (1, 2), -1), [])

    def test_large_join(self):
        names = ((str(i), str(i)) for i in range(10000))
        orders = ((str(i % 10001), i) for i in range(100000))
        expected = [(str(i % 10001), i) for i in range(100000) if i % 10001 != 10000]
        self.assertTrue(shop.report(orders, names) == expected)

    def test_late_error(self):
        def orders():
            yield 'a', 10
            raise RuntimeError('late')
        with self.assertRaisesRegex(RuntimeError, 'late'):
            shop.report(orders(), [('a', 'A')])

    def test_wide_quantity(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("CREATE TABLE stock(sku TEXT PRIMARY KEY, count INTEGER NOT NULL);"
                         "INSERT INTO stock VALUES('x',9223372036854775807);")
        self.assertIs(shop.reserve(db, 'x', 2**63), False)
        self.assertEqual(db.execute('SELECT count FROM stock').fetchone()[0], 2**63-1)

    def test_qty_subclass(self):
        with self.assertRaises(ValueError):
            shop.reserve(None, 'x', IntLike(3))
