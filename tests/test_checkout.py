import os
import tempfile
import unittest

from support_email import confirm_demo_email
from support_checkout import review_token
from app import create_app, get_db, init_db


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()
        self.client.get('/register')
        self.client.post('/register', data={'csrf_token': self.token(), 'email': 'buyer@example.com', 'password': 'a-long-password'})
        confirm_demo_email(self.app, self.client, 'buyer@example.com')
        self.client.post('/login', data={'csrf_token': self.token(), 'email': 'buyer@example.com', 'password': 'a-long-password'})
        self.client.get('/')

    def tearDown(self):
        self.directory.cleanup()

    def token(self):
        with self.client.session_transaction() as session:
            return session['csrf_token']

    def post(self, path, **data):
        if path == '/checkout' and 'review' not in data:
            data['review'] = review_token(self.client)
        return self.client.post(path, data={'csrf_token': self.token(), **data})

    def test_price_is_from_database_and_checkout_cannot_be_replayed(self):
        self.assertEqual(self.post('/cart/add/1', quantity='1', price='1').status_code, 302)
        self.assertIn(b'EGP 75', self.client.get('/cart').data)
        order = self.post('/checkout', price='1', total='1')
        self.assertEqual(order.status_code, 302)
        self.assertIn(b'EGP 75', self.client.get(order.location).data)
        self.assertEqual(self.post('/checkout').status_code, 400)
        with self.app.app_context():
            self.assertEqual(get_db().execute('SELECT COUNT(*) FROM orders').fetchone()[0], 1)
            self.assertEqual(get_db().execute('SELECT balance FROM wallets WHERE user_id=1').fetchone()[0], 425)

    def test_coupon_reuse_and_invalid_quantity_are_rejected(self):
        self.assertEqual(self.post('/cart/add/1', quantity='-1').status_code, 400)
        self.assertEqual(self.post('/cart/add/1', quantity='1').status_code, 302)
        self.assertEqual(self.post('/cart/coupon', code='WELCOME5').status_code, 302)
        self.assertEqual(self.post('/cart/coupon', code='THANKS10').status_code, 302)
        self.assertEqual(self.post('/cart/coupon', code='WELCOME5').status_code, 400)
        self.assertEqual(self.post('/cart/coupon', code='FAKE').status_code, 400)

    def test_orders_are_private_and_unpaid_orders_cannot_be_requested(self):
        self.assertEqual(self.client.get('/orders/1').status_code, 404)
        self.post('/cart/add/1', quantity='1')
        order = self.post('/checkout')
        self.assertIn(b'Order #1', self.client.get('/orders').data)
        self.client.get('/account')
        self.post('/logout')
        self.client.get('/register')
        self.post('/register', email='other@example.com', password='a-long-password')
        confirm_demo_email(self.app, self.client, 'other@example.com')
        self.post('/login', email='other@example.com', password='a-long-password')
        self.assertEqual(self.client.get(order.location).status_code, 404)
        self.assertNotIn(b'Order #1', self.client.get('/orders').data)

    def test_low_balance_cannot_create_order(self):
        self.post('/cart/add/1', quantity='7')
        self.assertEqual(self.post('/checkout').status_code, 400)
        with self.app.app_context():
            self.assertEqual(get_db().execute('SELECT COUNT(*) FROM orders').fetchone()[0], 0)
            self.assertEqual(get_db().execute('SELECT quantity FROM cart_items').fetchone()[0], 7)

    def test_update_and_remove_only_use_valid_quantities(self):
        self.post('/cart/add/1', quantity='1')
        self.assertEqual(self.post('/cart/items/1', action='update', quantity='2').status_code, 302)
        self.assertEqual(self.post('/cart/items/1', action='update', quantity='0').status_code, 400)
        self.assertIn(b'EGP 150', self.client.get('/cart').data)
        self.assertEqual(self.post('/cart/items/1', action='remove').status_code, 302)
        self.assertIn(b'Your cart is empty', self.client.get('/cart').data)

    def test_simultaneous_checkout_only_pays_once(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        self.post('/cart/add/1', quantity='1')
        cookie = self.client.get_cookie('session').value
        token = self.token()
        barrier = Barrier(2)

        def submit():
            client = self.app.test_client()
            client.set_cookie('session', cookie)
            review = review_token(client)
            barrier.wait(timeout=5)
            return client.post('/checkout', data={'csrf_token': token, 'review': review}).status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(lambda _: submit(), range(2)))
        self.assertEqual(sorted(results), [302, 400])
        with self.app.app_context():
            db = get_db()
            self.assertEqual(db.execute('SELECT COUNT(*) FROM orders').fetchone()[0], 1)
            self.assertEqual(db.execute('SELECT balance FROM wallets WHERE user_id=1').fetchone()[0], 425)

    def test_lab_business_logic_comparison(self):
        from flask import Flask, request, session
        naive = Flask('naive_lab_example')
        naive.secret_key = 'isolated-test-only'

        @naive.post('/cart')
        def naive_cart():
            return request.form['price']

        @naive.post('/coupon')
        def naive_coupon():
            code = request.form['code']
            if session.get('last_coupon') == code:
                return 'duplicate', 400
            session['last_coupon'] = code
            return 'accepted'

        @naive.get('/confirmation')
        def naive_confirmation():
            return 'order confirmed'

        vulnerable = naive.test_client()
        self.assertEqual(vulnerable.post('/cart', data={'price': '1'}).data, b'1')
        for code in ('WELCOME5', 'THANKS10', 'WELCOME5'):
            self.assertEqual(vulnerable.post('/coupon', data={'code': code}).status_code, 200)
        self.assertEqual(vulnerable.get('/confirmation').status_code, 200)

        self.assertEqual(self.client.get('/orders/999').status_code, 404)
        self.assertEqual(self.post('/checkout').status_code, 400)
        self.post('/cart/add/1', quantity='1', price='1')
        self.assertIn(b'EGP 75', self.client.get('/cart').data)
        for code in ('WELCOME5', 'THANKS10'):
            self.assertEqual(self.post('/cart/coupon', code=code).status_code, 302)
        self.assertEqual(self.post('/cart/coupon', code='WELCOME5').status_code, 400)

    def test_coupon_total_is_calculated_once_and_paid(self):
        self.post('/cart/add/1', quantity='1')
        self.post('/cart/coupon', code='WELCOME5')
        self.post('/cart/coupon', code='THANKS10')
        self.assertIn(b'Total: EGP 64', self.client.get('/cart').data)
        order = self.post('/checkout')
        self.assertIn(b'Paid: EGP 64', self.client.get(order.location).data)
        with self.app.app_context():
            db = get_db()
            self.assertEqual(db.execute('SELECT balance FROM wallets WHERE user_id=1').fetchone()[0], 436)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM cart_coupons').fetchone()[0], 0)

    def test_init_adds_shop_tables_without_deleting_data(self):
        with self.app.app_context():
            db = get_db()
            init_db()
            self.assertIsNotNone(db.execute('SELECT id FROM users WHERE email = ?', ('buyer@example.com',)).fetchone())
            self.assertIsNotNone(db.execute('SELECT id FROM products WHERE id = 1').fetchone())

    def test_retry_returns_same_receipt_after_identical_cart_rebuilt(self):
        self.post('/cart/add/1')
        token = review_token(self.client)
        first = self.post('/checkout', review=token)
        self.assertEqual(first.status_code, 302)
        self.post('/cart/add/1')
        self.assertEqual(self.post('/checkout', review=token).location, first.location)
        self.assertIn(b'Total: EGP 75', self.client.get('/cart').data)
        with self.app.app_context():
            db = get_db()
            self.assertEqual(db.execute('SELECT COUNT(checkout_id) FROM orders').fetchone()[0], 1)
            self.assertEqual(db.execute('SELECT balance FROM wallets').fetchone()[0], 425)

    def test_review_required_and_stale_price_shows_new_cart(self):
        self.post('/cart/add/1')
        token = review_token(self.client)
        self.assertEqual(self.post('/checkout', review='').status_code, 409)
        self.assertEqual(self.post('/checkout', review=token + 'x').status_code, 409)
        with self.app.app_context():
            db = get_db()
            db.execute('UPDATE products SET price=88 WHERE id=1')
            db.commit()
        stale = self.post('/checkout', review=token)
        self.assertEqual(stale.status_code, 409)
        self.assertIn(b'Total: EGP 88', stale.data)
        self.assertEqual(self.post('/checkout').status_code, 302)

    def test_interrupted_order_rolls_back_every_table(self):
        self.post('/account/newsletter')
        self.post('/cart/add/1')
        with self.app.app_context():
            code = get_db().execute('SELECT code FROM reward_grants').fetchone()[0]
        self.post('/cart/coupon', code=code)
        def snapshot():
            with self.app.app_context():
                return [list(map(tuple, get_db().execute('SELECT * FROM ' + table))) for table in
                        ('orders', 'order_items', 'order_discounts', 'wallets', 'cart_items', 'cart_coupons', 'reward_grants')]
        with self.app.app_context():
            db = get_db()
            db.execute("CREATE TRIGGER stop BEFORE DELETE ON cart_items BEGIN SELECT RAISE(ABORT,'stop'); END")
            db.commit()
        before = snapshot()
        self.assertEqual(self.post('/checkout').status_code, 503)
        self.assertEqual(snapshot(), before)

    def test_disable_after_review_leaves_cart_and_credit_untouched(self):
        self.post('/cart/add/1')
        review = review_token(self.client)
        with self.app.app_context():
            db = get_db()
            db.execute('UPDATE users SET is_active=0 WHERE id=1')
            db.commit()
        self.assertEqual(self.post('/checkout', review=review).status_code, 400)
        with self.app.app_context():
            db = get_db()
            self.assertEqual(db.execute('SELECT quantity FROM cart_items').fetchone()[0], 1)
            self.assertFalse(db.execute('SELECT * FROM orders').fetchall())
            self.assertFalse(db.execute('SELECT * FROM wallets').fetchall())
