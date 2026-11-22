import os
import tempfile
import unittest

from support_email import confirm_demo_email

from app import create_app, init_db


class AccountBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()

    def tearDown(self):
        self.directory.cleanup()

    def test_second_factor_setup_requires_signed_in_user(self):
        response = self.client.get('/two-factor/setup')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/login'))
        self.assertNotIn(b'Add this secret', response.data)

    def test_second_factor_verification_cannot_start_without_password(self):
        response = self.client.get('/two-factor/verify')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/login'))

    def test_second_factor_setup_rejects_missing_csrf_token(self):
        self.client.get('/register')
        with self.client.session_transaction() as session:
            token = session['csrf_token']
        self.client.post('/register', data={'csrf_token': token, 'email': 'demo@example.com', 'password': 'a-long-password'})
        confirm_demo_email(self.app, self.client, 'demo@example.com')
        self.client.post('/login', data={'csrf_token': token, 'email': 'demo@example.com', 'password': 'a-long-password'})
        self.assertEqual(self.client.post('/two-factor/setup', data={'code': '000000'}).status_code, 400)
