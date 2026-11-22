import os
import tempfile
import unittest

from support_email import confirm_demo_email

from app import create_app, init_db


class AccountSecurityTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with app.app_context():
            init_db()
        self.client = app.test_client()
        self.client.get('/register')
        with self.client.session_transaction() as session:
            self.token = session['csrf_token']
        for email in ('one@example.com', 'two@example.com'):
            self.client.post('/register', data={'csrf_token': self.token, 'email': email, 'password': 'a-long-password'})
            confirm_demo_email(app, self.client, email)

    def tearDown(self):
        self.directory.cleanup()

    def test_sql_like_login_does_not_bypass_password(self):
        response = self.client.post('/login', data={'csrf_token': self.token, 'email': "' OR 1=1 --", 'password': 'wrong'})
        self.assertIn(b'Incorrect email or password', response.data)
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_account_shows_only_signed_in_user(self):
        self.client.post('/login', data={'csrf_token': self.token, 'email': 'one@example.com', 'password': 'a-long-password'})
        response = self.client.get('/account')
        self.assertIn(b'one@example.com', response.data)
        self.assertNotIn(b'two@example.com', response.data)
