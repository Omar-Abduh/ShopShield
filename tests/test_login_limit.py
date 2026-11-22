import os
import tempfile
import unittest

from support_email import confirm_demo_email

from app import create_app, init_db


class LoginLimitTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()
        self.client.get('/register')
        with self.client.session_transaction() as session:
            self.token = session['csrf_token']
        self.client.post('/register', data={'csrf_token': self.token, 'email': 'user@example.com', 'password': 'a-long-password'})
        confirm_demo_email(self.app, self.client, 'user@example.com')

    def tearDown(self):
        self.directory.cleanup()

    def login(self, password, address='127.0.0.1'):
        return self.client.post('/login', data={'csrf_token': self.token, 'email': 'user@example.com', 'password': password}, environ_base={'REMOTE_ADDR': address})

    def test_failed_attempts_block_and_expire(self):
        for _ in range(5):
            self.assertEqual(self.login('wrong').status_code, 200)
        self.assertEqual(self.login('a-long-password').status_code, 429)
        with self.app.app_context():
            from app import get_db
            get_db().execute('UPDATE login_attempts SET window_start = 0')
            get_db().commit()
        self.assertEqual(self.login('a-long-password').status_code, 302)
