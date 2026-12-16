from concurrent.futures import ThreadPoolExecutor

from support_checkout import review_token
from app import get_db
from test_access import AccessFixture


class NewsletterTests(AccessFixture):
    def post(self, client, path='/account/newsletter', **data):
        if path == '/checkout':
            data['review'] = review_token(client)
        return client.post(path, data={'csrf_token': 'csrf-fixture', **data})

    def rows(self, sql):
        with self.app.app_context():
            return [tuple(row) for row in get_db().execute(sql)]

    def test_signup_concurrency_and_csrf(self):
        self.assertEqual(self.a.post('/account/newsletter').status_code, 400)
        self.assertEqual(self.rows('SELECT * FROM newsletter_subscriptions'), [])
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(self.post, [self.a, self.client_for(1)]))
        self.assertEqual([r.status_code for r in results], [302, 302])
        self.assertEqual(self.rows('SELECT user_id FROM newsletter_subscriptions'), [(1,)])
        self.assertEqual(self.rows("SELECT percentage FROM coupons WHERE kind='private'"), [(10,)])
        self.assertEqual(self.rows('SELECT user_id FROM reward_grants'), [(1,)])

    def test_interrupted_issuance_rolls_back(self):
        self.rows("CREATE TRIGGER stop BEFORE INSERT ON reward_grants BEGIN SELECT RAISE(ABORT,'stop'); END")
        self.assertEqual(self.post(self.a).status_code, 503)
        self.assertEqual(self.rows('SELECT * FROM newsletter_subscriptions'), [])
        self.assertEqual(self.rows("SELECT code FROM coupons WHERE kind='private'"), [])

    def test_private_reward_lifecycle(self):
        self.assertEqual(self.post(self.a).status_code, 302)
        code = self.rows('SELECT code FROM reward_grants')[0][0]
        self.assertIn(code.encode(), self.a.get('/account').data)
        self.assertNotIn(code.encode(), self.b.get('/account').data)
        self.post(self.b, '/cart/add/1')
        self.assertEqual(self.post(self.b, '/cart/coupon', code=code).status_code, 400)
        self.post(self.a, '/cart/add/1', quantity=10)
        self.assertEqual(self.post(self.a, '/cart/coupon', code=code).status_code, 302)
        coupon_id = self.rows('SELECT rowid FROM cart_coupons')[0][0]
        self.assertEqual(self.post(self.a, '/cart/coupon', action='remove', coupon_id=coupon_id).status_code, 302)
        self.assertEqual(self.post(self.a, '/cart/coupon', code=code).status_code, 302)
        self.assertEqual(self.post(self.a, '/checkout').status_code, 400)
        self.assertEqual(self.rows('SELECT redeemed_order_id FROM reward_grants'), [(None,)])
        self.post(self.a, '/cart/items/1', action='update', quantity=1)
        for public in ('WELCOME5', 'THANKS10'):
            self.post(self.a, '/cart/coupon', code=public)
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda c: self.post(c, '/checkout'), [self.a, self.client_for(1)]))
        self.assertEqual(sorted(r.status_code for r in results), [302, 400])
        self.assertEqual(self.rows('SELECT redeemed_order_id FROM reward_grants'), [(1,)])
        self.assertEqual(self.rows('SELECT balance FROM wallets'), [(443,)])
        self.assertNotIn(code.encode(), self.a.get('/orders/1').data)
        self.post(self.a)
        self.assertEqual(self.rows('SELECT code FROM reward_grants'), [(code,)])
        self.assertNotIn(code.encode(), self.a.get('/account').data)
        self.post(self.a, '/cart/add/1')
        self.assertEqual(self.post(self.a, '/cart/coupon', code=code).status_code, 400)
        self.assertEqual(self.post(self.a, '/checkout').status_code, 302)
        self.assertEqual(self.rows('SELECT balance FROM wallets'), [(368,)])

    def test_checkout_rechecks_ownership_and_rolls_back_ignored_redemption(self):
        self.post(self.a)
        code = self.rows('SELECT code FROM reward_grants')[0][0]
        self.post(self.b, '/cart/add/1')
        with self.app.app_context():
            db = get_db()
            db.execute('INSERT INTO cart_coupons VALUES (2,?)', (code,))
            db.commit()
        self.assertNotIn(code.encode(), self.b.get('/cart').data)
        self.assertEqual(self.post(self.b, '/checkout').status_code, 400)
        self.post(self.a, '/cart/add/1')
        self.post(self.a, '/cart/coupon', code=code)
        self.rows('CREATE TRIGGER stop BEFORE UPDATE ON reward_grants BEGIN SELECT RAISE(IGNORE); END')
        self.assertEqual(self.post(self.a, '/checkout').status_code, 400)
        self.assertEqual(self.rows('SELECT * FROM orders'), [])
        self.assertEqual(self.rows('SELECT * FROM wallets'), [])
        self.assertEqual(self.rows('SELECT redeemed_order_id FROM reward_grants'), [(None,)])
        self.assertEqual(self.rows('SELECT quantity FROM cart_items WHERE user_id=1'), [(1,)])
