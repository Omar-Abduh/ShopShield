import os
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pyotp
from werkzeug.security import generate_password_hash

from app import create_app, get_db, init_db, start_authenticated_session
from support_email import confirm_demo_email


class SessionManagementTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.app = create_app({
            'TESTING': True,
            'DATABASE': os.path.join(self.directory.name, 'sessions.sqlite'),
            'SECRET_KEY': 'test-session-secret',
        })
        with self.app.app_context():
            init_db()
        self.password = 'a-strong-demo-password'
        self.a1 = self._register_and_login('alice@example.com')
        self.a2 = self._login_new_client('alice@example.com')
        self.b1 = self._register_and_login('bob@example.com')

    def tearDown(self):
        self.directory.cleanup()

    def _csrf(self, client):
        with client.session_transaction() as state:
            if 'csrf_token' not in state:
                state['csrf_token'] = 'csrf-fixture'
            return state['csrf_token']

    def _register_and_login(self, email):
        client = self.app.test_client()
        client.get('/register')
        client.post('/register', data={'csrf_token': self._csrf(client), 'email': email, 'password': self.password})
        confirm_demo_email(self.app, client, email)
        res = client.post('/login', data={'csrf_token': self._csrf(client), 'email': email, 'password': self.password})
        self.assertEqual(res.status_code, 302)
        return client

    def _login_new_client(self, email):
        client = self.app.test_client()
        client.get('/login')
        res = client.post('/login', data={'csrf_token': self._csrf(client), 'email': email, 'password': self.password})
        self.assertEqual(res.status_code, 302)
        return client

    def test_access_guards_anonymous_pending_mfa_and_disabled(self):
        guest = self.app.test_client()
        self.assertEqual(guest.get('/account/sessions').status_code, 302)
        self.assertEqual(guest.post('/account/sessions/revoke-others', data={'csrf_token': self._csrf(guest), 'confirm': 'yes'}).status_code, 302)

        # Pending MFA session cannot access /account/sessions
        with self.app.app_context():
            db = get_db()
            secret = pyotp.random_base32()
            db.execute('INSERT INTO two_factor(user_id, secret, enabled) VALUES (1, ?, 1)', (secret,))
            db.commit()
        pending = self.app.test_client()
        pending.get('/login')
        res = pending.post('/login', data={'csrf_token': self._csrf(pending), 'email': 'alice@example.com', 'password': self.password})
        self.assertEqual(res.location, '/two-factor/verify')
        self.assertEqual(pending.get('/account/sessions').status_code, 302)
        self.assertEqual(pending.post('/account/sessions/revoke-others', data={'csrf_token': self._csrf(pending), 'confirm': 'yes'}).status_code, 302)

        # Disabled account loses access
        a1_token = self._csrf(self.a1)
        with self.app.app_context():
            db = get_db()
            db.execute('UPDATE users SET is_active=0 WHERE id=1')
            db.commit()
        self.assertEqual(self.a1.get('/account/sessions').status_code, 302)
        self.assertEqual(self.a1.post('/account/sessions/revoke-others', data={'csrf_token': a1_token, 'confirm': 'yes'}).status_code, 400)

    def test_session_listing_excludes_expired_and_other_users_and_hides_hashes(self):
        now = int(time.time())
        with self.app.app_context():
            db = get_db()
            # Insert an expired session for Alice and a legacy session (NULL created_at) for Alice
            db.execute('INSERT INTO auth_sessions (token_hash, user_id, expires_at, created_at, last_verified_at) '
                       'VALUES (?, 1, ?, ?, ?)', ('expired-hash-should-not-show', now - 10, now - 1000, now - 1000))
            db.execute('INSERT INTO auth_sessions (token_hash, user_id, expires_at, created_at, last_verified_at) '
                       'VALUES (?, 1, ?, NULL, NULL)', ('legacy-hash-should-not-show', now + 3600))
            db.commit()
            hashes = [r[0] for r in db.execute('SELECT token_hash FROM auth_sessions').fetchall()]

        page = self.a1.get('/account/sessions')
        self.assertEqual(page.status_code, 200)
        body = page.data.decode()
        self.assertIn('Current session', body)
        self.assertIn('Unknown (legacy session)', body)
        self.assertEqual(body.count('Session'), body.count('Session'))
        for h in hashes:
            self.assertNotIn(h, body)
        # Bob's session should not be counted; Alice has a1, a2, and legacy (3 active)
        self.assertIn('3 active sessions', body)

    def test_revoke_others_scenario_and_repeat_and_event_redaction(self):
        # Account page links to sessions
        self.assertIn(b'/account/sessions', self.a1.get('/account').data)

        # A1 revokes other sessions
        res = self.a1.post('/account/sessions/revoke-others',
                           data={'csrf_token': self._csrf(self.a1), 'confirm': 'yes'},
                           follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Signed out 1 other session.', res.data)

        # A1 remains authenticated; A2 loses access; B1 remains authenticated
        self.assertEqual(self.a1.get('/account').status_code, 200)
        self.assertEqual(self.a2.get('/account').status_code, 302)
        self.assertEqual(self.b1.get('/account').status_code, 200)

        # Repeating revocation returns zero affected sessions
        repeat = self.a1.post('/account/sessions/revoke-others',
                              data={'csrf_token': self._csrf(self.a1), 'confirm': 'yes'},
                              follow_redirects=True)
        self.assertEqual(repeat.status_code, 200)
        self.assertIn(b'No other active sessions were found.', repeat.data)

        # Event recorded with count and no hashes/secrets
        with self.app.app_context():
            db = get_db()
            events = db.execute("SELECT * FROM security_events WHERE action='sessions_revoke_others' ORDER BY id").fetchall()
            self.assertEqual(len(events), 2)
            self.assertEqual(events[0]['outcome'], 'success')
            self.assertEqual(events[0]['target_id'], 1)
            self.assertEqual(events[1]['target_id'], 0)
            hashes = [r[0] for r in db.execute('SELECT token_hash FROM auth_sessions').fetchall()]
            for h in hashes:
                self.assertNotIn(h, str([dict(e) for e in events]))

    def test_csrf_and_confirmation_required(self):
        # Missing CSRF
        self.assertEqual(self.a1.post('/account/sessions/revoke-others', data={'confirm': 'yes'}).status_code, 400)
        # Invalid CSRF
        self.assertEqual(self.a1.post('/account/sessions/revoke-others', data={'csrf_token': 'bad', 'confirm': 'yes'}).status_code, 400)
        # Missing confirmation
        self.assertEqual(self.a1.post('/account/sessions/revoke-others', data={'csrf_token': self._csrf(self.a1)}).status_code, 400)
        # A2 still active
        self.assertEqual(self.a2.get('/account').status_code, 200)

    def test_stale_authentication_requires_password_and_mfa_reconfirmation(self):
        now = int(time.time())
        with self.app.app_context():
            db = get_db()
            db.execute('UPDATE auth_sessions SET last_verified_at=? WHERE user_id=1', (now - 1000,))
            db.commit()

        # Stale without password -> 400
        self.assertEqual(self.a1.post('/account/sessions/revoke-others',
                                      data={'csrf_token': self._csrf(self.a1), 'confirm': 'yes'}).status_code, 400)
        # Wrong password -> 400
        self.assertEqual(self.a1.post('/account/sessions/revoke-others',
                                      data={'csrf_token': self._csrf(self.a1), 'confirm': 'yes', 'password': 'wrong'}).status_code, 400)
        self.assertEqual(self.a2.get('/account').status_code, 200)

        # Enable TOTP for Alice
        secret = pyotp.random_base32()
        with self.app.app_context():
            db = get_db()
            db.execute('INSERT INTO two_factor(user_id, secret, enabled, last_counter) VALUES (1, ?, 1, -1)', (secret,))
            db.commit()

        # Correct password but missing/wrong MFA -> 400
        self.assertEqual(self.a1.post('/account/sessions/revoke-others',
                                      data={'csrf_token': self._csrf(self.a1), 'confirm': 'yes',
                                            'password': self.password, 'code': '000000'}).status_code, 400)
        self.assertEqual(self.a2.get('/account').status_code, 200)

        # Correct password and valid MFA -> succeeds and refreshes last_verified_at
        valid_code = pyotp.TOTP(secret).at(int(time.time()))
        ok = self.a1.post('/account/sessions/revoke-others',
                          data={'csrf_token': self._csrf(self.a1), 'confirm': 'yes',
                                'password': self.password, 'code': valid_code},
                          follow_redirects=True)
        self.assertEqual(ok.status_code, 200)
        self.assertIn(b'Signed out 1 other session.', ok.data)
        self.assertEqual(self.a2.get('/account').status_code, 302)

        with self.app.app_context():
            db = get_db()
            refreshed = db.execute('SELECT last_verified_at FROM auth_sessions WHERE user_id=1').fetchone()[0]
            self.assertGreaterEqual(refreshed, now)

    def test_concurrent_revocation_is_safe(self):
        a3 = self._login_new_client('alice@example.com')
        token = self._csrf(self.a1)
        cookie = self.a1.get_cookie('session').value
        barrier = Barrier(2)

        def submit():
            client = self.app.test_client()
            client.set_cookie('session', cookie)
            barrier.wait(timeout=5)
            return client.post('/account/sessions/revoke-others',
                               data={'csrf_token': token, 'confirm': 'yes'}).status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(lambda _: submit(), range(2)))
        self.assertEqual(results, [302, 302])
        self.assertEqual(self.a1.get('/account').status_code, 200)
        self.assertEqual(self.a2.get('/account').status_code, 302)
        self.assertEqual(a3.get('/account').status_code, 302)
