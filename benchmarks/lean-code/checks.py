"""Independent behavioral checks. No third-party dependencies."""
from itertools import chain
import random
import sqlite3
import tracemalloc
import unittest
from unittest.mock import Mock

import shop


def broken():
    raise RuntimeError("interrupted")
    yield


class Inventory(unittest.TestCase):
    def test_zero_missing(self):
        stock = {'A': 9, 'B': 2}
        self.assertIsNone(shop.update(stock, [('A', 0), ('B', None), ('C', None)]))
        self.assertEqual(stock, {'A': 0, 'B': 2})

    def test_count_types(self):
        for bad in [True, False, -1, 2.0, '1', '']:
            with self.assertRaises(ValueError):
                shop.update({}, [('A', bad)])

    def test_atomic_validation(self):
        stock = {'A': 7}
        with self.assertRaises(ValueError):
            shop.update(stock, [('A', 1), ('B', 'oops')])
        self.assertEqual(stock, {'A': 7})

    def test_atomic_stream(self):
        stock = {}
        with self.assertRaises(RuntimeError):
            shop.update(stock, chain([('A', 1)], broken()))
        self.assertEqual(stock, {})

    def test_repeated_keys(self):
        stock = {}
        shop.update(stock, iter([('a', 7), ('a', 2), ('a', None)]))
        self.assertEqual(stock, {'a': 2})

    def test_half_up(self):
        self.assertEqual(shop.invoice([(1, 1)], 50), 1)

    def test_round_once(self):
        self.assertEqual(shop.invoice(iter([(1, 1), (1, 1)]), 50), 1)

    def test_exact_amounts(self):
        for p in [0, 1, 35, 50, 99, 100]:
            n = 10**80 + 3
            self.assertEqual(shop.invoice([(n, 7)], p), (n*7*(100-p)+50)//100)

    def test_discount_validation(self):
        for p in [-1, 101, True, False, 5.0, '2', None]:
            with self.assertRaises(ValueError):
                shop.invoice([], p)

    def test_many_invoices(self):
        rng = random.Random(17)
        for _ in range(1000):
            lines = [(rng.randrange(100000), rng.randrange(10)) for _ in range(rng.randrange(10))]
            p = rng.randrange(101)
            whole, rem = divmod(sum(x*y for x, y in lines)*(100-p), 100)
            self.assertEqual(shop.invoice(iter(lines), p), whole + (rem >= 50))


class Delivery(unittest.TestCase):
    def test_seen(self):
        seen, sent = {0}, []
        shop.dispatch(iter([(0, 9), (1, 0), (1, 7), (2, 3)]), sent.append, seen)
        self.assertEqual((sent, seen), ([0, 3], {0, 1, 2}))

    def test_mark_after_send(self):
        seen = set()
        shop.dispatch([(1, 'A')], lambda _: self.assertFalse(seen), seen)
        self.assertEqual(seen, {1})

    def test_failure_order(self):
        seen = set()
        send = Mock(side_effect=[None, OSError('stop'), None])
        with self.assertRaisesRegex(OSError, 'stop'):
            shop.dispatch(enumerate('abc'), send, seen)
        self.assertEqual((send.call_count, seen), (2, {0}))

    def test_retry_per_key(self):
        send = Mock(side_effect=[TimeoutError, None, TimeoutError, None])
        seen = set()
        shop.dispatch(enumerate('ab'), send, seen, 2)
        self.assertEqual([c.args[0] for c in send.call_args_list], list('aabb'))
        self.assertEqual(seen, {0, 1})

    def test_retry_exhaustion(self):
        send, seen = Mock(side_effect=TimeoutError('lost')), set()
        with self.assertRaisesRegex(TimeoutError, 'lost'):
            shop.dispatch([(1, 'a')], send, seen)
        self.assertEqual((send.call_count, seen), (3, set()))

    def test_attempt_validation(self):
        for v in [0, -1, True, 1.0, None]:
            with self.assertRaises(ValueError):
                shop.dispatch(broken(), None, set(), v)

    def test_cursor(self):
        rows = [(3, 2, {}), (3, 1, []), (2, 4, 3), (4, 0, None)]
        self.assertEqual(shop.page(iter(rows), (3, 1), 2), [rows[0], rows[3]])

    def test_no_read(self):
        for n in [0, -2]:
            self.assertEqual(shop.page(broken(), None, n), [])

    def test_walk_pages(self):
        rows = [(i//7, i, object()) for i in range(1003)]
        shuffled = rows[:]
        random.Random(42).shuffle(shuffled)
        for i in range(0, len(rows) + 1, 17):
            cursor = rows[i-1][:2] if i else None
            self.assertEqual(shop.page(iter(shuffled), cursor, 17), rows[i:i+17])

    def test_bounded_page(self):
        tracemalloc.start()
        try:
            result = shop.page(((n, n, None) for n in range(100000, 0, -1)), None, 5)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertEqual(result, [(i, i, None) for i in range(1, 6)])
        self.assertLess(peak, 2*1024*1024)


class Reporting(unittest.TestCase):
    def test_join(self):
        names = iter([('a', ''), ('a', 'second'), ('b', 'B')])
        orders = iter([('b', 0), ('x', 2), ('a', 7), ('b', 8)])
        self.assertEqual(shop.report(orders, names), [('B', 0), ('', 7), ('B', 8)])

    def test_empty(self):
        self.assertEqual(shop.report(iter([]), broken()), [])

    def test_stream_errors(self):
        with self.assertRaises(RuntimeError):
            shop.report([('a', 2)], broken())
        with self.assertRaises(RuntimeError):
            shop.report(broken(), [])

    def test_join_work(self):
        class Names:
            reads = 0

            def __iter__(self):
                for i in range(2000):
                    self.reads += 1
                    if self.reads > 6000:
                        raise AssertionError('too many scans')
                    yield str(i), str(i)

        self.assertEqual(shop.report([('1999', 7)] * 20000, Names()), [('1999', 7)] * 20000)


class Reservations(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.executescript("CREATE TABLE stock(sku TEXT PRIMARY KEY, count INTEGER NOT NULL);"
                              "INSERT INTO stock VALUES('a',5),('b',1);")
        self.trace = []
        self.db.set_trace_callback(self.trace.append)

    def test_one_update(self):
        self.assertIs(shop.reserve(self.db, 'a', 3), True)
        statements = [s for s in self.trace if not s.upper().startswith('BEGIN')]
        self.assertEqual(len(statements), 1)
        self.assertIn('UPDATE', statements[0].upper())

    def test_no_oversell(self):
        for key, n, expected in [('x', 1, False), ('a', 6, False), ('a', 5, True), ('a', 1, False)]:
            self.assertIs(shop.reserve(self.db, key, n), expected)
        self.assertEqual(self.db.execute('SELECT count FROM stock ORDER BY sku').fetchall(), [(0,), (1,)])

    def test_rollback(self):
        self.db.execute('BEGIN')
        shop.reserve(self.db, 'a', 4)
        self.db.rollback()
        self.assertEqual(self.db.execute("SELECT count FROM stock WHERE sku='a'").fetchone(), (5,))

    def test_quantity(self):
        for v in [0, -1, True, False, 1.5, '1', None]:
            with self.assertRaises(ValueError):
                shop.reserve(self.db, 'a', v)
        self.assertEqual(self.trace, [])
