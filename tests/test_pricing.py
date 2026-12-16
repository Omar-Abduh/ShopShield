import tempfile
import unittest
from pathlib import Path

from support_checkout import review_token
from app import create_app, get_db, init_db
from support_email import confirm_demo_email


class PricingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({'TESTING': True, 'DATABASE': str(Path(directory.name) / 'shop.sqlite'),
                               'SECRET_KEY': 'test-key'})
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()
        self.client.get('/register')
        credentials = dict(email='buyer@example.com', password='a-long-password')
        self.post('/register', **credentials)
        confirm_demo_email(self.app, self.client, credentials['email'])
        self.post('/login', **credentials)
        self.client.get('/cart')

    def post(self, path, **data):
        if path == '/checkout' and 'review' not in data:
            data['review'] = review_token(self.client)
        with self.client.session_transaction() as session:
            data['csrf_token'] = session['csrf_token']
        return self.client.post(path, data=data)

    def execute(self, query):
        with self.app.app_context():
            db = get_db()
            result = db.execute(query).fetchall()
            db.commit()
            return [tuple(row) for row in result]

    def test_cap_removal_and_reuse(self):
        self.assertEqual(self.post('/cart/coupon', code='THANKS10').status_code, 400)
        self.execute("INSERT INTO coupons(code,percentage,kind) VALUES ('NEW',20,'public')")
        self.post('/cart/add/1')
        self.post('/cart/coupon', code=' thanks10 ')
        self.assertEqual(self.post('/cart/coupon', code='NEW').status_code, 302)
        self.assertEqual(self.post('/cart/coupon', code='WELCOME5').status_code, 400)
        self.assertIn(b'Total: EGP 53', self.client.get('/cart').data)
        coupon_id = self.execute("SELECT rowid FROM cart_coupons WHERE code='NEW'")[0][0]
        self.post('/cart/coupon', action='remove', coupon_id=coupon_id)
        self.assertIn(b'Total: EGP 68', self.client.get('/cart').data)
        self.assertEqual(self.post('/checkout').status_code, 302)
        self.post('/cart/add/1')
        self.assertEqual(self.post('/cart/coupon', code='THANKS10').status_code, 302)

    def test_discount_allocation_and_snapshot(self):
        self.execute("INSERT INTO coupons(code,percentage,kind) VALUES ('EXTRA',10,'public')")
        self.post('/cart/add/1')
        for code in ('WELCOME5', 'THANKS10', 'EXTRA'):
            self.assertEqual(self.post('/cart/coupon', code=code).status_code, 302)
            if code == 'THANKS10':
                self.assertIn(b'Total: EGP 64', self.client.get('/cart').data)
        cart = self.client.get('/cart').data
        self.assertIn(b'Total: EGP 57', cart)
        self.assertIn(b'Remaining credit: EGP 443', cart)
        receipt = self.post('/checkout').location
        self.assertEqual(self.execute('SELECT balance FROM wallets'), [(443,)])
        self.assertEqual(self.execute('SELECT code_label, amount FROM order_discounts ORDER BY code_label'),
                         [('EXTRA', 7), ('THANKS10', 7), ('WELCOME5', 4)])
        self.execute('UPDATE coupons SET percentage=1')
        self.assertIn(b'WELCOME5 (5%)', self.client.get(receipt).data)

    def test_unavailable_and_over_limit_codes_block_payment(self):
        self.execute("INSERT INTO coupons(code,percentage,kind) VALUES ('PRIVATE',10,'private')")
        self.post('/cart/add/1')
        self.assertEqual(self.post('/cart/coupon', code='PRIVATE').status_code, 400)
        self.post('/cart/coupon', code='THANKS10')
        for change in ('percentage=31', 'is_active=0, percentage=10'):
            self.execute("UPDATE coupons SET " + change + " WHERE code='THANKS10'")
            self.assertEqual(self.post('/checkout').status_code, 400)
        self.assertEqual(self.execute('SELECT * FROM orders'), [])
        self.assertEqual(self.execute('SELECT * FROM wallets'), [])

    def test_rounding_tie_uses_code_order(self):
        from pricing import allocate_discounts
        self.assertEqual(allocate_discounts(75, {'Z': 10, 'A': 10}), {'Z': 7, 'A': 8})

    def test_invalid_percentage(self):
        from pricing import allocate_discounts
        for rate in (0, -1, 101, 2.5):
            with self.assertRaises(ValueError):
                allocate_discounts(75, {'BAD': rate})
