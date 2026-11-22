import os
import tempfile
import unittest

import pyotp
from support_email import confirm_demo_email

from app import create_app, get_db, init_db


class LogoutRevocationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()
        self.client.get('/register')
        self.client.post('/register', data={'csrf_token': self.token(), 'email': 'demo@example.com', 'password': 'a-long-password'})
        confirm_demo_email(self.app, self.client, 'demo@example.com')
        self.client.post('/login', data={'csrf_token': self.token(), 'email': 'demo@example.com', 'password': 'a-long-password'})

    def tearDown(self):
        self.directory.cleanup()

    def token(self):
        with self.client.session_transaction() as session:
            return session['csrf_token']

    def assert_copied_cookie_revoked(self):
        self.client.get('/account')
        saved = self.client.get_cookie('session').value
        self.assertEqual(self.client.post('/logout', data={'csrf_token': self.token()}).status_code, 302)
        self.client.set_cookie('session', saved)
        self.assertEqual(self.client.get('/account').status_code, 302)
        self.client.set_cookie('session', saved)
        self.assertEqual(self.client.get('/two-factor/setup').status_code, 302)

    def test_logout_revokes_password_login_cookie(self):
        self.assert_copied_cookie_revoked()

    def test_logout_revokes_two_factor_login_cookie(self):
        self.client.get('/two-factor/setup')
        with self.app.app_context():
            secret = get_db().execute('SELECT secret FROM two_factor WHERE user_id=1').fetchone()[0]
        self.client.post('/two-factor/setup', data={'csrf_token': self.token(), 'code': pyotp.TOTP(secret).now()})
        self.client.get('/account')
        self.client.post('/logout', data={'csrf_token': self.token()})
        self.client.get('/login')
        self.client.post('/login', data={'csrf_token': self.token(), 'email': 'demo@example.com', 'password': 'a-long-password'})
        with self.app.app_context():
            get_db().execute('UPDATE two_factor SET last_counter=-1 WHERE user_id=1')
            get_db().commit()
        self.client.get('/two-factor/verify')
        self.assertEqual(self.client.post('/two-factor/verify', data={'csrf_token': self.token(), 'code': pyotp.TOTP(secret).now()}).status_code, 302)
        self.assertEqual(self.client.get('/account').status_code, 200)
        self.assert_copied_cookie_revoked()

    def test_expired_server_session_is_rejected(self):
        with self.app.app_context():
            get_db().execute('UPDATE auth_sessions SET expires_at = 0')
            get_db().commit()
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_logout_does_not_revoke_another_browser(self):
        other = self.app.test_client()
        other.get('/login')
        with other.session_transaction() as session:
            token = session['csrf_token']
        other.post('/login', data={'csrf_token': token, 'email': 'demo@example.com', 'password': 'a-long-password'})
        self.assertEqual(other.get('/account').status_code, 200)
        self.client.get('/account')
        self.client.post('/logout', data={'csrf_token': self.token()})
        self.assertEqual(other.get('/account').status_code, 200)

    def test_legacy_cookie_without_server_token_is_rejected(self):
        with self.client.session_transaction() as session:
            session.pop('auth_token', None)
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_init_adds_session_table_without_removing_users(self):
        with self.app.app_context():
            db = get_db()
            db.execute('DROP TABLE auth_sessions')
            db.commit()
            init_db()
            self.assertIsNotNone(db.execute('SELECT id FROM users WHERE email = ?', ('demo@example.com',)).fetchone())
            self.assertIsNotNone(db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='auth_sessions'").fetchone())
