import os
import tempfile
import unittest

import pyotp
from support_email import confirm_demo_email

from app import create_app, get_db, init_db


class TwoFactorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()
        self.client.get('/register')
        token = self.token()
        self.client.post('/register', data={'csrf_token': token, 'email': 'user@example.com', 'password': 'a-long-password'})
        confirm_demo_email(self.app, self.client, 'user@example.com')
        self.client.post('/login', data={'csrf_token': token, 'email': 'user@example.com', 'password': 'a-long-password'})

    def tearDown(self):
        self.directory.cleanup()

    def token(self):
        with self.client.session_transaction() as session:
            return session['csrf_token']

    def test_setup_requires_a_login_and_correct_code(self):
        self.assertEqual(self.client.get('/two-factor/setup').status_code, 200)
        with self.app.app_context():
            secret = get_db().execute('SELECT secret FROM two_factor WHERE user_id = 1').fetchone()[0]
        token = self.token()
        wrong = '000000' if pyotp.TOTP(secret).now() != '000000' else '111111'
        result = self.client.post('/two-factor/setup', data={'csrf_token': token, 'code': wrong})
        self.assertEqual(result.status_code, 200)
        result = self.client.post('/two-factor/setup', data={'csrf_token': token, 'code': pyotp.TOTP(secret).now()})
        self.assertEqual(result.status_code, 302)
        with self.app.app_context():
            self.assertEqual(get_db().execute('SELECT enabled FROM two_factor WHERE user_id = 1').fetchone()[0], 1)

    def enable_factor(self):
        self.client.get('/two-factor/setup')
        with self.app.app_context():
            secret = get_db().execute('SELECT secret FROM two_factor WHERE user_id = 1').fetchone()[0]
        self.client.post('/two-factor/setup', data={'csrf_token': self.token(), 'code': pyotp.TOTP(secret).now()})
        self.client.get('/account')
        self.client.post('/logout', data={'csrf_token': self.token()})
        self.client.get('/login')
        return secret

    def start_login(self):
        return self.client.post('/login', data={'csrf_token': self.token(), 'email': 'user@example.com', 'password': 'a-long-password'})

    def test_pending_login_cannot_access_account_or_reuse_setup_code(self):
        secret = self.enable_factor()
        response = self.start_login()
        self.assertTrue(response.location.endswith('/two-factor/verify'))
        self.assertEqual(self.client.get('/account').status_code, 302)
        self.client.get('/two-factor/verify')
        response = self.client.post('/two-factor/verify', data={'csrf_token': self.token(), 'code': pyotp.TOTP(secret).now(), 'user_id': '2'})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_guess_limit_survives_a_new_password_login(self):
        secret = self.enable_factor()
        self.start_login()
        self.client.get('/two-factor/verify')
        wrong = '000000' if pyotp.TOTP(secret).now() != '000000' else '111111'
        for _ in range(5):
            self.client.post('/two-factor/verify', data={'csrf_token': self.token(), 'code': wrong})
        self.client.get('/login')
        self.start_login()
        self.client.get('/two-factor/verify')
        response = self.client.post('/two-factor/verify', data={'csrf_token': self.token(), 'code': wrong})
        self.assertTrue(response.status_code in (302, 429))

    def test_valid_code_authenticates_only_the_password_checked_account(self):
        secret = self.enable_factor()
        self.start_login()
        with self.app.app_context():
            # Represent a later time step without waiting for a wall-clock boundary.
            get_db().execute('UPDATE two_factor SET last_counter = -1 WHERE user_id = 1')
            get_db().commit()
        self.client.get('/two-factor/verify')
        response = self.client.post('/two-factor/verify', data={'csrf_token': self.token(), 'code': pyotp.TOTP(secret).now(), 'user_id': '999'})
        self.assertEqual(response.status_code, 302)
        self.assertIn(b'user@example.com', self.client.get('/account').data)
        self.assertEqual(self.client.get('/two-factor/verify').status_code, 302)

    def test_expired_challenge_requires_new_login(self):
        secret = self.enable_factor()
        self.start_login()
        with self.app.app_context():
            get_db().execute('UPDATE challenges SET expires = 0')
            get_db().commit()
        self.client.get('/two-factor/verify')
        response = self.client.post('/two-factor/verify', data={'csrf_token': self.token(), 'code': pyotp.TOTP(secret).now()})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/login'))
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_cancel_consumes_pending_challenge(self):
        self.enable_factor()
        self.start_login()
        self.client.get('/two-factor/verify')
        self.assertEqual(self.client.post('/logout').status_code, 400)
        self.assertEqual(self.client.post('/logout', data={'csrf_token': self.token()}).status_code, 302)
        with self.app.app_context():
            self.assertFalse(get_db().execute('SELECT 1 FROM challenges').fetchone())
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_enrollment_renews_session_and_hides_seed(self):
        self.client.get('/two-factor/setup')
        old = self.client.get_cookie('session').value
        with self.app.app_context():
            secret = get_db().execute('SELECT secret FROM two_factor').fetchone()[0]
        self.client.post('/two-factor/setup', data={'csrf_token': self.token(), 'code': pyotp.TOTP(secret).now()})
        self.assertEqual(self.client.get('/account').status_code, 200)
        self.assertNotIn(secret.encode(), self.client.get('/two-factor/setup', follow_redirects=True).data)
        self.client.set_cookie('session', old)
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_repeat_login_and_promotion_retire_old_sessions(self):
        self.client.get('/login')
        old = self.client.get_cookie('session').value
        self.start_login()
        other = self.app.test_client()
        other.set_cookie('session', old)
        self.assertEqual(other.get('/account').status_code, 302)
        self.assertEqual(self.client.get('/account').status_code, 200)
        result = self.app.test_cli_runner().invoke(args=['promote-admin', 'user@example.com'])
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(self.client.get('/admin').status_code, 302)

    def test_cookie_policy_and_private_responses(self):
        for path in ('/account', '/login', '/orders', '/cart', '/two-factor/setup'):
            self.assertTrue(self.client.get(path).cache_control.no_store, path)
        self.assertEqual(self.app.permanent_session_lifetime.total_seconds(), 8 * 3600)
        for scheme in ('https', 'http'):
            app = create_app({'SECRET_KEY': 'test-key', 'PUBLIC_BASE_URL': scheme + '://example.test'})
            cookie = app.test_client().get('/login').headers['Set-Cookie']
            self.assertIn('HttpOnly', cookie)
            self.assertIn('SameSite=Lax', cookie)
            self.assertEqual('Secure' in cookie, scheme == 'https')
