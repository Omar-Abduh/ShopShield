import os
import tempfile
import unittest

from app import create_app, init_db


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()
        self.client.get('/register')
        with self.client.session_transaction() as session:
            self.token = session['csrf_token']

    def tearDown(self):
        self.directory.cleanup()

    def test_rejects_invalid_or_overlong_email(self):
        for email in ('@', 'user@', '@example.com', 'a b@example.com', 'a' * 250 + '@example.com'):
            with self.subTest(email=email):
                response = self.client.post('/register', data={'csrf_token': self.token, 'email': email, 'password': 'a-long-password'})
                self.assertEqual(response.status_code, 200)
                self.assertIn(b'Enter a valid email', response.data)
