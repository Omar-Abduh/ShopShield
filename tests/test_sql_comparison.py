"""Isolated teaching comparison; the deliberately naive query is never used by the app."""
import os
import sqlite3
import tempfile
import unittest

from support_email import confirm_demo_email

from app import create_app, init_db


class SqlComparisonTests(unittest.TestCase):
    def test_same_input_bypasses_naive_query_but_not_shopshield(self):
        injection = "' OR 1=1 --"
        with sqlite3.connect(':memory:') as database:
            database.execute('CREATE TABLE users (email TEXT, password TEXT)')
            database.execute('INSERT INTO users VALUES (?, ?)', ('demo@example.com', 'correct-password'))
            # Deliberately unsafe teaching example, isolated in an in-memory database.
            query = "SELECT email FROM users WHERE email = '" + injection + "' AND password = 'wrong'"
            self.assertIsNotNone(database.execute(query).fetchone())

        with tempfile.TemporaryDirectory() as directory:
            app = create_app({'TESTING': True, 'DATABASE': os.path.join(directory, 'demo.sqlite'), 'SECRET_KEY': 'test-key'})
            with app.app_context():
                init_db()
            client = app.test_client()
            client.get('/register')
            with client.session_transaction() as session:
                token = session['csrf_token']
            client.post('/register', data={'csrf_token': token, 'email': 'demo@example.com', 'password': 'correct-password'})
            confirm_demo_email(app, client, 'demo@example.com')
            response = client.post('/login', data={'csrf_token': token, 'email': injection, 'password': 'wrong'})
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Incorrect email or password', response.data)
            self.assertEqual(client.get('/account').status_code, 302)
