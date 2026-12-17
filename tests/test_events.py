from test_access import AccessFixture
from support_checkout import review_token
from app import get_db
from events import record


class EventTests(AccessFixture):
    def test_checkout_outcomes_and_redaction(self):
        form = {'csrf_token': 'csrf-fixture', 'password': 'secret-fixture'}
        self.assertEqual(self.a.post('/checkout', data=form).status_code, 400)
        self.a.post('/cart/add/1', data=form)
        form['review'] = review_token(self.a)
        self.assertEqual(self.a.post('/checkout', data=form).status_code, 302)
        with self.app.app_context():
            rows = get_db().execute("SELECT * FROM security_events WHERE action='checkout' ORDER BY id").fetchall()
            self.assertEqual([r['outcome'] for r in rows], ['denied', 'success'])
            self.assertEqual(len({r['correlation_id'] for r in rows}), 2)
            self.assertEqual(rows[1]['actor_id'], 1)
            self.assertIsNone(rows[1]['affected_count'])
            self.assertNotIn('fixture', str([dict(r) for r in rows]))

    def test_affected_count_validation(self):
        with self.app.app_context():
            db = get_db()
            with self.assertRaises(ValueError):
                record(db, 'sessions_revoke_others', 'success', affected_count=-1)
            with self.assertRaises(ValueError):
                record(db, 'sessions_revoke_others', 'success', affected_count='1')
