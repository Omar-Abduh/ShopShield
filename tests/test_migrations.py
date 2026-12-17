import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app, get_db, init_db


class MigrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'shop.sqlite'
        self.app = create_app({'DATABASE': str(self.path), 'SECRET_KEY': 'test-key'})
        ctx = self.app.app_context()
        ctx.push()
        self.addCleanup(ctx.pop)
        self.db = get_db()

    def legacy(self):
        self.db.executescript(Path(__file__).with_name('phase1.sql').read_text())
        self.db.executescript("""
            INSERT INTO users VALUES (7,'demo@example.com','hash');
            INSERT INTO email_verifications VALUES (7,NULL,0,1);
            INSERT INTO auth_sessions VALUES ('digest',7,9999999999);
            INSERT INTO two_factor(user_id,secret,enabled) VALUES (7,'fixture',1);
            INSERT INTO products VALUES (4,'New name','description',99);
            INSERT INTO wallets VALUES (7,425);
            INSERT INTO orders VALUES (3,7,75);
            INSERT INTO order_items VALUES (1,3,'Old name',75,1);
            INSERT INTO cart_items VALUES (7,4,2);
            INSERT INTO cart_coupons VALUES (7,'UNKNOWN');
        """)

    def test_fresh_and_repeat(self):
        init_db()
        self.db.execute("UPDATE coupons SET percentage=8 WHERE code='WELCOME5'")
        self.db.commit()
        init_db()
        self.assertEqual(self.db.execute('PRAGMA foreign_keys').fetchone()[0], 1)
        self.assertEqual(self.db.execute('SELECT count(*) FROM products').fetchone()[0], 3)
        self.assertEqual(dict(self.db.execute('SELECT code,percentage FROM coupons')),
                         {'WELCOME5': 8, 'THANKS10': 10})

    def test_legacy_rows_survive(self):
        self.legacy()
        snapshots = {}
        for table, in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'"):
            snapshots[table] = [dict(row) for row in self.db.execute(f'SELECT * FROM {table}')]
        with self.assertLogs('app', level='WARNING'):
            init_db()
        init_db()
        for table, rows in snapshots.items():
            for row in rows:
                actual = self.db.execute(f"SELECT {','.join(row)} FROM {table}").fetchone()
                self.assertEqual(dict(actual), row)
        self.assertEqual(tuple(self.db.execute('SELECT role,is_active FROM users').fetchone()), ('customer', 1))
        self.assertIsNone(self.db.execute('SELECT created_at FROM auth_sessions').fetchone()[0])
        self.assertEqual(self.db.execute('SELECT * FROM order_discounts').fetchall(), [])

    def test_rollback_reopen_and_retry(self):
        self.legacy()
        backup = sqlite3.connect(self.path.with_suffix('.backup'))
        self.addCleanup(backup.close)
        self.db.backup(backup)
        before = list(backup.iterdump())
        self.db.set_authorizer(lambda op, name, *args: sqlite3.SQLITE_DENY
                               if op == sqlite3.SQLITE_CREATE_TABLE and name == 'security_events'
                               else sqlite3.SQLITE_OK)
        with self.assertRaises(sqlite3.DatabaseError):
            init_db()
        self.db.set_authorizer(None)
        self.assertFalse(self.db.in_transaction)
        with sqlite3.connect(self.path) as other:
            self.assertEqual(other.execute('PRAGMA user_version').fetchone()[0], 0)
            self.assertEqual(list(other.iterdump()), before)
            other.execute("INSERT INTO users VALUES (8,'other@example.com','hash')")
        other.close()
        init_db()
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0], 2)

    def v1_populated(self):
        self.db.executescript(Path(__file__).with_name('v1_schema.sql').read_text())
        self.db.executescript("""
            INSERT INTO users(id,email,password_hash,role,is_active) VALUES (7,'v1@example.com','hash','customer',1);
            INSERT INTO email_verifications VALUES (7,NULL,0,1);
            INSERT INTO products(id,name,description,price) VALUES (1,'Notebook','Lined',75);
            INSERT INTO coupons(code,percentage,kind) VALUES ('WELCOME5',5,'public'),('THANKS10',10,'public');
            INSERT INTO wallets VALUES (7,425);
            INSERT INTO orders(id,user_id,total,checkout_id) VALUES (3,7,75,'chk-v1');
            INSERT INTO security_events(id,occurred_at,actor_id,action,target_id,outcome,correlation_id) VALUES
                (1,1000,7,'sessions_revoke_others',2,'success','v1-old-count'),
                (2,1001,7,'sessions_revoke_others',NULL,'denied','v1-denied'),
                (3,1002,7,'checkout',3,'success','v1-checkout');
        """)

    def test_v1_to_v2_upgrade_preserves_history_and_supports_new_events(self):
        from events import record
        self.v1_populated()
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0], 1)
        cols_before = [r[1] for r in self.db.execute('PRAGMA table_info(security_events)')]
        self.assertNotIn('affected_count', cols_before)
        before_events = [dict(r) for r in self.db.execute('SELECT * FROM security_events ORDER BY id')]
        before_orders = [dict(r) for r in self.db.execute('SELECT * FROM orders ORDER BY id')]

        init_db()
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0], 2)
        cols_after = [r[1] for r in self.db.execute('PRAGMA table_info(security_events)')]
        self.assertEqual(cols_after.count('affected_count'), 1)

        after_orders = [dict(r) for r in self.db.execute('SELECT * FROM orders ORDER BY id')]
        self.assertEqual(after_orders, before_orders)
        for old, new in zip(before_events, self.db.execute('SELECT * FROM security_events ORDER BY id')):
            self.assertIsNone(new['affected_count'])
            for k, v in old.items():
                self.assertEqual(new[k], v)

        with self.app.test_request_context():
            record(self.db, 'sessions_revoke_others', 'success', target_id=7, affected_count=2)
            record(self.db, 'sessions_revoke_others', 'success', target_id=7, affected_count=0)
            record(self.db, 'checkout', 'success', target_id=3)
            self.db.commit()
        new_rows = [dict(r) for r in self.db.execute('SELECT action,target_id,affected_count FROM security_events WHERE id > 3 ORDER BY id')]
        self.assertEqual(new_rows, [
            {'action': 'sessions_revoke_others', 'target_id': 7, 'affected_count': 2},
            {'action': 'sessions_revoke_others', 'target_id': 7, 'affected_count': 0},
            {'action': 'checkout', 'target_id': 3, 'affected_count': None},
        ])

    def test_v1_to_v2_interrupted_rollback_reopen_and_retry(self):
        self.v1_populated()
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0], 1)
        self.assertNotIn('affected_count', [r[1] for r in self.db.execute('PRAGMA table_info(security_events)')])
        backup = sqlite3.connect(self.path.with_suffix('.v1backup'))
        self.addCleanup(backup.close)
        self.db.backup(backup)
        before = list(backup.iterdump())

        reached_pragma = False

        def deny_v2_pragma(op, arg1, arg2, *args):
            nonlocal reached_pragma
            if op == sqlite3.SQLITE_PRAGMA and arg1 == 'user_version' and arg2 == '2':
                reached_pragma = True
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        self.db.set_authorizer(deny_v2_pragma)
        try:
            with self.assertRaises(sqlite3.DatabaseError):
                init_db()
        finally:
            self.db.set_authorizer(None)

        self.assertTrue(reached_pragma)
        self.assertFalse(self.db.in_transaction)
        self.db.close()

        with sqlite3.connect(self.path) as reopened:
            self.assertEqual(reopened.execute('PRAGMA user_version').fetchone()[0], 1)
            self.assertNotIn('affected_count', [r[1] for r in reopened.execute('PRAGMA table_info(security_events)')])
            self.assertEqual(list(reopened.iterdump()), before)
            reopened.execute('INSERT INTO security_events(occurred_at,actor_id,action,target_id,outcome,correlation_id) '
                             "VALUES (1003,7,'login',NULL,'success','legacy-write')")
        reopened.close()

        # Re-open app DB connection and retry upgrade + idempotent repeat
        from flask import g
        g.pop('db', None)
        init_db()
        self.assertEqual(get_db().execute('PRAGMA user_version').fetchone()[0], 2)
        init_db()
        self.assertEqual(get_db().execute('PRAGMA user_version').fetchone()[0], 2)
        self.assertIsNotNone(get_db().execute("SELECT 1 FROM security_events WHERE correlation_id='legacy-write'").fetchone())

    def test_promotion_requires_active_confirmed_account(self):
        self.legacy()
        init_db()
        runner = self.app.test_cli_runner()
        def promote(email):
            return runner.invoke(args=['promote-admin', email]).exit_code
        self.assertNotEqual(promote('missing@example.com'), 0)
        for active, confirmed in [(0, 1), (1, 0), (1, 1)]:
            self.db.execute('UPDATE users SET is_active=?', (active,))
            self.db.execute('UPDATE email_verifications SET confirmed=?', (confirmed,))
            self.db.commit()
            self.assertEqual(promote('demo@example.com') == 0, bool(active and confirmed))
            self.assertEqual(self.db.execute('SELECT role FROM users').fetchone()[0],
                             'admin' if active and confirmed else 'customer')
