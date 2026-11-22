import os
import tempfile
import unittest

from support_email import confirm_demo_email

from app import create_app, init_db


class ShopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.temp.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def token(self):
        self.client.get('/register')
        with self.client.session_transaction() as session:
            return session['csrf_token']

    def test_register_login_and_private_account(self):
        self.assertEqual(self.client.get('/account').status_code, 302)
        token = self.token()
        response = self.client.post('/register', data={'csrf_token': token, 'email': 'test@example.com', 'password': 'a-long-password'})
        self.assertEqual(response.status_code, 302)
        confirm_demo_email(self.app, self.client, 'test@example.com')
        response = self.client.post('/login', data={'csrf_token': token, 'email': 'test@example.com', 'password': 'a-long-password'})
        self.assertEqual(response.status_code, 302)
        self.assertIn(b'test@example.com', self.client.get('/account').data)

    def test_rejects_post_without_csrf_token(self):
        self.assertEqual(self.client.post('/register', data={'email': 'test@example.com', 'password': 'a-long-password'}).status_code, 400)

    def test_catalogue_search_and_missing_product(self):
        self.assertIn(b'Notebook', self.client.get('/?q=Notebook').data)
        self.assertNotIn(b'Notebook', self.client.get('/?q=missing').data)
        self.assertEqual(self.client.get('/product/9999').status_code, 404)

    def test_password_is_hashed_and_logout_requires_csrf(self):
        token = self.token()
        self.client.post('/register', data={'csrf_token': token, 'email': 'test@example.com', 'password': 'a-long-password'})
        confirm_demo_email(self.app, self.client, 'test@example.com')
        with self.app.app_context():
            from app import get_db
            stored = get_db().execute('SELECT password_hash FROM users').fetchone()[0]
        self.assertNotEqual(stored, 'a-long-password')
        self.client.post('/login', data={'csrf_token': token, 'email': 'test@example.com', 'password': 'a-long-password'})
        self.assertEqual(self.client.post('/logout').status_code, 400)
        self.client.get('/account')
        with self.client.session_transaction() as session:
            logout_token = session['csrf_token']
        self.assertEqual(self.client.post('/logout', data={'csrf_token': logout_token}).status_code, 302)
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_search_input_is_escaped(self):
        response = self.client.get('/?q=%3Cscript%3Ealert(1)%3C/script%3E')
        self.assertNotIn(b'<script>alert(1)</script>', response.data)
        self.assertIn(b'&lt;script&gt;', response.data)

    def test_bad_login_does_not_sign_user_in(self):
        token = self.token()
        response = self.client.post('/login', data={'csrf_token': token, 'email': "' OR 1=1 --", 'password': 'wrong'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get('/account').status_code, 302)


if __name__ == '__main__':
    unittest.main()
