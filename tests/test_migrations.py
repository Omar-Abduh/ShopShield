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

    def test_v1_to_v2_upgrade_preserves_legacy_events_and_rolls_back(self):
        self.legacy()
        init_db()
        # Simulate a v1 database before v2 migration
        self.db.execute('INSERT INTO security_events (occurred_at, actor_id, action, target_id, outcome, correlation_id) '
                        "VALUES (1000, 7, 'sessions_revoke_others', 2, 'success', 'legacy-corr')")
        self.db.execute('PRAGMA user_version = 1')
        self.db.commit()
        init_db()
        self.assertEqual(self.db.execute('PRAGMA user_version').fetchone()[0], 2)
        row = self.db.execute('SELECT target_id, affected_count FROM security_events WHERE correlation_id=?', ('legacy-corr',)).fetchone()
        self.assertEqual(row['target_id'], 2)
        self.assertIsNone(row['affected_count'])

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
