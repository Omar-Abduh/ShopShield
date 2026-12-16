import tempfile
import unittest
from pathlib import Path

from app import create_app, get_db, init_db, start_authenticated_session


class AccessFixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = create_app({'TESTING': True, 'DATABASE': str(Path(temp.name) / 'test.db'), 'SECRET_KEY': 'test'})
        with self.app.app_context():
            init_db()
            db = get_db()
            for uid in (1, 2, 3):
                db.execute("INSERT INTO users(id,email,password_hash,role) VALUES (?, ?, 'hash', ?)",
                           (uid, f'{uid}@example.com', 'admin' if uid == 3 else 'customer'))
                db.execute('INSERT INTO email_verifications VALUES (?, NULL, 0, 1)', (uid,))
            db.commit()
        self.a, self.b, self.admin = [self.client_for(uid) for uid in (1, 2, 3)]

    def client_for(self, uid):
        from flask import session
        client = self.app.test_client()
        with self.app.test_request_context():
            start_authenticated_session(get_db(), uid)
            with client.session_transaction() as state:
                state.update(session, csrf_token='csrf-fixture')
        return client


class AccessTests(AccessFixture):
    def test_disabled_account_loses_access(self):
        with self.app.app_context():
            db = get_db()
            db.execute('UPDATE users SET is_active=0 WHERE id=1')
            db.commit()
        self.assertEqual(self.a.get('/cart').status_code, 302)
        self.assertEqual(self.b.get('/cart').status_code, 200)

    def test_live_roles_and_revocation(self):
        from access import admin_required, set_active

        @self.app.post('/test/disable')
        @admin_required
        def disable():
            set_active(get_db(), 1, False)
            return '', 204

        def attempt(client):
            return client.post('/test/disable', data={'csrf_token': 'csrf-fixture'}).status_code

        self.assertEqual(attempt(self.b), 403)
        with self.app.app_context():
            db = get_db()
            db.execute("INSERT INTO challenges VALUES ('pending',1,9999999999,0)")
            db.execute("UPDATE users SET role='customer' WHERE id=3")
            db.commit()
        self.assertEqual(attempt(self.admin), 403)
        self.assertEqual(self.a.get('/account').status_code, 200)
        with self.app.app_context():
            db = get_db()
            db.execute("UPDATE users SET role='admin' WHERE id=3")
            db.commit()
        self.assertEqual(attempt(self.admin), 204)
        with self.app.app_context():
            db = get_db()
            self.assertFalse(db.execute('SELECT * FROM challenges').fetchall())
            self.assertFalse(db.execute('SELECT * FROM auth_sessions WHERE user_id=1').fetchall())
            db.execute('UPDATE users SET is_active=1 WHERE id=1')
            db.commit()
        self.assertEqual(self.a.get('/account').status_code, 302)

    def test_disabled_account_cannot_finish_pending_challenge(self):
        import pyotp
        from two_factor import start_challenge
        client = self.app.test_client()
        with self.app.app_context():
            db = get_db()
            secret = pyotp.random_base32()
            db.execute('INSERT INTO two_factor(user_id,secret,enabled) VALUES (1,?,1)', (secret,))
            challenge = start_challenge(db, 1)
            db.execute('UPDATE users SET is_active=0 WHERE id=1')
            db.commit()
        with client.session_transaction() as state:
            state.update(two_factor_challenge=challenge, csrf_token='csrf-fixture')
        self.assertEqual(client.get('/orders').status_code, 302)
        result = client.post('/two-factor/verify', data={'csrf_token': 'csrf-fixture', 'code': pyotp.TOTP(secret).now()})
        self.assertEqual(result.location, '/login')
        with self.app.app_context():
            self.assertEqual(get_db().execute('SELECT last_counter FROM two_factor').fetchone()[0], -1)
