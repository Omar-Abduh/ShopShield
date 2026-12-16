from werkzeug.security import generate_password_hash

from app import get_db
from test_access import AccessFixture


class ProfileTests(AccessFixture):
    def save(self, name, **extra):
        return self.a.post('/account/profile', data={'display_name': name, 'csrf_token': 'csrf-fixture', **extra})

    def test_save_edit_and_sign_in_again(self):
        with self.app.app_context():
            db = get_db()
            db.execute('UPDATE users SET password_hash=? WHERE id=1', (generate_password_hash('example-password'),))
            db.execute('INSERT INTO wallets VALUES (1, 310)')
            db.commit()
        self.assertEqual(self.save('  يوسف  ').location, '/account')
        self.assertIn('value="يوسف"'.encode(), self.a.get('/account').data)
        self.assertEqual(self.save('<b>A</b>', email='other@example.com', user_id=2,
                                   role='admin', balance=900).status_code, 302)
        self.a.post('/logout', data={'csrf_token': 'csrf-fixture'})
        self.a.get('/login')
        with self.a.session_transaction() as state:
            token = state['csrf_token']
        self.a.post('/login', data={'email': '1@example.com', 'password': 'example-password', 'csrf_token': token})
        page = self.a.get('/account').data
        self.assertIn(b'&lt;b&gt;A&lt;/b&gt;', page)
        self.assertNotIn(b'<b>A</b>', page)
        self.assertNotIn(b'&lt;b&gt;A', self.b.get('/account').data)
        with self.app.app_context():
            row = get_db().execute('SELECT email, role, balance FROM users JOIN wallets ON user_id=id WHERE id=1').fetchone()
            self.assertEqual(tuple(row), ('1@example.com', 'customer', 310))

    def test_invalid_name_and_csrf_preserve_saved_value(self):
        self.assertEqual(self.save('a' * 60).status_code, 302)
        for name in ('', '   ', 'a' * 61, 'a\x00b', 'name\n', 'a\x85b'):
            self.assertEqual(self.save(name).status_code, 400)
        self.assertEqual(self.a.post('/account/profile', data={'display_name': 'wrong'}).status_code, 400)
        self.assertIn(b'a' * 60, self.a.get('/account').data)

    def test_recent_orders_are_private(self):
        self.assertIn(b'You have no orders yet.', self.a.get('/account').data)
        with self.app.app_context():
            db = get_db()
            db.executemany('INSERT INTO orders(user_id,total) VALUES (?,75)', [(1,), (2,)])
            db.commit()
        page = self.a.get('/account').data
        self.assertIn(b'href="/orders/1"', page)
        self.assertNotIn(b'href="/orders/2"', page)
