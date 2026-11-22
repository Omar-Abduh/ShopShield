"""Isolated teaching comparison; the naive example is not an application route."""
import os
import tempfile
import unittest

import pyotp
from support_email import confirm_demo_email

from app import create_app, get_db, init_db


class TwoFactorComparisonTests(unittest.TestCase):
    def test_swapping_account_after_password_does_not_switch_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            app = create_app({'TESTING': True, 'DATABASE': os.path.join(directory, 'demo.sqlite'), 'SECRET_KEY': 'test-key'})
            with app.app_context():
                init_db()
            client = app.test_client()
            client.get('/register')
            with client.session_transaction() as session:
                token = session['csrf_token']
            for email in ('alice@example.com', 'bob@example.com'):
                client.post('/register', data={'csrf_token': token, 'email': email, 'password': 'a-long-password'})
                confirm_demo_email(app, client, email)
            alice_secret = pyotp.random_base32()
            bob_secret = pyotp.random_base32()
            while pyotp.TOTP(alice_secret).now() == pyotp.TOTP(bob_secret).now():
                bob_secret = pyotp.random_base32()
            with app.app_context():
                db = get_db()
                db.executemany('INSERT INTO two_factor (user_id, secret, enabled) VALUES (?, ?, 1)', [(1, alice_secret), (2, bob_secret)])
                db.commit()
            alice_code = pyotp.TOTP(alice_secret).now()
            bob_code = pyotp.TOTP(bob_secret).now()
            # Naive example: verification trusts the account identifier supplied by the browser.
            naive_accounts = {'alice': alice_code, 'bob': bob_code}
            chosen_account = 'bob'
            naive_result = chosen_account if naive_accounts.get(chosen_account) == bob_code else None
            self.assertEqual(naive_result, 'bob')

            login = client.post('/login', data={'csrf_token': token, 'email': 'alice@example.com', 'password': 'a-long-password'})
            self.assertTrue(login.location.endswith('/two-factor/verify'))
            client.get('/two-factor/verify')
            with client.session_transaction() as session:
                token = session['csrf_token']
            swapped = client.post('/two-factor/verify', data={'csrf_token': token, 'user_id': '2', 'code': bob_code})
            self.assertEqual(swapped.status_code, 400)
            self.assertEqual(client.get('/account').status_code, 302)
            valid = client.post('/two-factor/verify', data={'csrf_token': token, 'user_id': '2', 'code': alice_code})
            self.assertEqual(valid.status_code, 302)
            self.assertIn(b'alice@example.com', client.get('/account').data)
