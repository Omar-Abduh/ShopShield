import os
import re
import stat
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlparse

from app import create_app, get_db, init_db


class EmailConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key', 'PUBLIC_BASE_URL': 'http://127.0.0.1:5000'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()
        self.client.get('/register')
        with self.client.session_transaction() as session:
            self.token = session['csrf_token']

    def tearDown(self):
        self.directory.cleanup()

    def register(self):
        return self.client.post('/register', data={'csrf_token': self.token, 'email': 'demo@example.com', 'password': 'a-long-password'})

    def mailbox_link(self):
        files = list((Path(self.directory.name) / 'mailbox').glob('*.eml'))
        self.assertEqual(len(files), 1)
        self.assertEqual(stat.S_IMODE(files[0].stat().st_mode), 0o600)
        match = re.search(r'http://127\.0\.0\.1:5000/verify-email#[A-Za-z0-9_-]+', files[0].read_text())
        self.assertIsNotNone(match)
        return urlparse(match.group()).fragment

    def test_new_account_requires_confirmation_and_token_is_single_use(self):
        self.assertEqual(self.register().status_code, 302)
        blocked = self.client.post('/login', data={'csrf_token': self.token, 'email': 'demo@example.com', 'password': 'a-long-password'})
        self.assertEqual(blocked.status_code, 403)
        token = self.mailbox_link()
        self.assertEqual(self.client.get('/verify-email').status_code, 200)
        self.assertEqual(self.client.post('/verify-email', data={'csrf_token': self.token, 'token': token}).status_code, 302)
        self.assertEqual(self.client.post('/verify-email', data={'csrf_token': self.token, 'token': token}).status_code, 404)
        self.assertEqual(self.client.post('/login', data={'csrf_token': self.token, 'email': 'demo@example.com', 'password': 'a-long-password'}).status_code, 302)
        self.assertEqual(self.client.get('/account').status_code, 200)

    def test_expired_link_and_missing_csrf_are_rejected(self):
        self.register()
        token = self.mailbox_link()
        self.assertEqual(self.client.post('/verify-email', data={'token': token}).status_code, 400)
        with self.app.app_context():
            get_db().execute('UPDATE email_verifications SET expires_at = 0')
            get_db().commit()
        self.assertEqual(self.client.post('/verify-email', data={'csrf_token': self.token, 'token': token}).status_code, 404)

    def test_expired_link_is_replaced_after_correct_password(self):
        self.register()
        old_token = self.mailbox_link()
        with self.app.app_context():
            get_db().execute('UPDATE email_verifications SET expires_at = 0')
            get_db().commit()
        response = self.client.post('/login', data={'csrf_token': self.token, 'email': 'demo@example.com', 'password': 'a-long-password'})
        self.assertEqual(response.status_code, 403)
        messages = list((Path(self.directory.name) / 'mailbox').glob('*.eml'))
        self.assertEqual(len(messages), 2)
        tokens = [urlparse(re.search(r'http://127\.0\.0\.1:5000/verify-email#[A-Za-z0-9_-]+', p.read_text()).group()).fragment for p in messages]
        new_token = next(token for token in tokens if token != old_token)
        self.assertEqual(self.client.post('/verify-email', data={'csrf_token': self.token, 'token': old_token}).status_code, 404)
        self.assertEqual(self.client.post('/verify-email', data={'csrf_token': self.token, 'token': new_token}).status_code, 302)

    def test_existing_legacy_account_is_preserved(self):
        from werkzeug.security import generate_password_hash
        with self.app.app_context():
            db = get_db()
            db.execute('INSERT INTO users (email, password_hash) VALUES (?, ?)', ('legacy@example.com', generate_password_hash('a-long-password', method='pbkdf2:sha256')))
            db.commit()
            init_db()
        response = self.client.post('/login', data={'csrf_token': self.token, 'email': 'legacy@example.com', 'password': 'a-long-password'})
        self.assertEqual(response.status_code, 403)
        token = self.mailbox_link()
        self.assertEqual(self.client.post('/verify-email', data={'csrf_token': self.token, 'token': token}).status_code, 302)
        self.assertEqual(self.client.post('/login', data={'csrf_token': self.token, 'email': 'legacy@example.com', 'password': 'a-long-password'}).status_code, 302)
        self.assertEqual(self.client.get('/account').status_code, 200)

    def test_request_host_does_not_change_confirmation_link(self):
        self.client.get('/register', base_url='http://attacker.example')
        with self.client.session_transaction(base_url='http://attacker.example') as session:
            csrf = session['csrf_token']
        response = self.client.post('/register', base_url='http://attacker.example', data={'csrf_token': csrf, 'email': 'demo@example.com', 'password': 'a-long-password'})
        self.assertEqual(response.status_code, 302)
        token = self.mailbox_link()
        self.assertTrue(token)

    def test_mailbox_failure_rolls_back_registration(self):
        from unittest.mock import patch
        with patch('mail_demo.write_confirmation', side_effect=OSError('unavailable')):
            response = self.register()
        self.assertEqual(response.status_code, 503)
        with self.app.app_context():
            self.assertEqual(get_db().execute('SELECT COUNT(*) FROM users').fetchone()[0], 0)

    def test_legacy_signed_in_session_requires_confirmation_after_upgrade(self):
        import hashlib
        import time
        from werkzeug.security import generate_password_hash
        with self.app.app_context():
            db = get_db()
            db.execute('INSERT INTO users (email, password_hash) VALUES (?, ?)', ('legacy@example.com', generate_password_hash('a-long-password', method='pbkdf2:sha256')))
            db.execute('INSERT INTO auth_sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)', (hashlib.sha256(b'old-token').hexdigest(), 1, int(time.time()) + 300))
            db.commit()
        with self.client.session_transaction() as session:
            session['user_id'] = 1
            session['auth_token'] = 'old-token'
        old_cookie = self.client.get_cookie('session').value
        self.assertEqual(self.client.get('/account').status_code, 302)
        self.client.get('/login')
        with self.client.session_transaction() as session:
            csrf = session['csrf_token']
        self.assertEqual(self.client.post('/login', data={'csrf_token': csrf, 'email': 'legacy@example.com', 'password': 'a-long-password'}).status_code, 403)
        token = self.mailbox_link()
        self.assertEqual(self.client.post('/verify-email', data={'csrf_token': csrf, 'token': token}).status_code, 302)
        self.client.set_cookie('session', old_cookie)
        self.assertEqual(self.client.get('/account').status_code, 302)

    def test_simultaneous_confirmation_uses_token_once(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        self.register()
        token = self.mailbox_link()
        cookie = self.client.get_cookie('session').value
        barrier = Barrier(2)

        def confirm():
            client = self.app.test_client()
            client.set_cookie('session', cookie)
            barrier.wait(timeout=5)
            return client.post('/verify-email', data={'csrf_token': self.token, 'token': token}).status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(lambda _: confirm(), range(2)))
        self.assertEqual(sorted(results), [302, 404])
