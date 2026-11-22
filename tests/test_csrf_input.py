import os
import tempfile
import unittest

from app import create_app, init_db


class CsrfInputTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with app.app_context():
            init_db()
        self.client = app.test_client()
        self.client.get('/login')

    def tearDown(self):
        self.directory.cleanup()

    def test_non_ascii_token_is_rejected(self):
        response = self.client.post('/login', data={'csrf_token': 'é', 'email': 'user@example.com', 'password': 'wrong'})
        self.assertEqual(response.status_code, 400)
