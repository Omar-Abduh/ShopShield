import re

from app import get_db
from support_checkout import review_token
from test_access import AccessFixture


class AdminTests(AccessFixture):
    def post(self, path, client=None, **fields):
        return (client or self.admin).post(path, data={'csrf_token': 'csrf-fixture', **fields})

    def test_screens_and_guards(self):
        guest = self.app.test_client()
        for page in ('/admin', '/admin/products', '/admin/users', '/admin/coupons'):
            self.assertEqual(guest.get(page).status_code, 302)
            self.assertEqual(self.a.get(page).status_code, 403)
            self.assertEqual(self.admin.get(page).status_code, 200)
        for path in ('/admin/products/create', '/admin/coupons/create', '/admin/users/1/status',
                     '/admin/products/1/edit', '/admin/coupons/1/retire'):
            self.assertEqual(self.post(path, self.a).status_code, 403)
            self.assertEqual(self.admin.post(path).status_code, 400)

    def test_status_confirmation_and_revocation(self):
        self.assertEqual(self.post('/admin/users/3/status', active=0, confirm='yes').status_code, 403)
        self.assertEqual(self.post('/admin/users/1/status', active=0).status_code, 400)
        for active in (0, 1):
            self.assertEqual(self.post('/admin/users/1/status', active=active, confirm='yes').status_code, 302)
        self.assertEqual(self.a.get('/account').status_code, 302)
        self.assertEqual(self.b.get('/account').status_code, 200)

    def test_product_lifecycle(self):
        fields = dict(name='Travel mug', description='Steel', price='80')
        create = '/admin/products/create'
        for price in ('0', '-2', '1.5', '9'*50):
            self.assertEqual(self.post(create, **dict(fields, price=price)).status_code, 400)
        self.assertEqual(self.post(create, **fields).status_code, 302)
        self.assertIn(b'Travel mug', self.a.get('/?q=mug').data)
        self.post('/cart/add/4', self.a)
        receipt = self.post('/checkout', self.a, review=review_token(self.a)).location
        self.post('/cart/add/4', self.a)
        edit = '/admin/products/4/edit'
        fields.update(name='Cup', price=90)
        self.assertEqual(self.post(edit, revision=1, **fields).status_code, 302)
        self.assertEqual(self.post(edit, revision=1, **fields).status_code, 409)
        self.assertEqual(self.post('/admin/products/4/retire', revision=2).status_code, 302)
        self.assertEqual(self.a.get('/product/4').status_code, 404)
        self.assertNotIn(b'Cup', self.a.get('/?q=cup').data)
        self.assertEqual(self.post('/cart/add/4', self.a).status_code, 404)
        self.assertEqual(self.post('/cart/items/4', self.a, action='update', quantity=1).status_code, 404)
        self.assertIn(b'Unavailable', self.a.get('/cart').data)
        self.assertEqual(self.post('/checkout', self.a).status_code, 400)
        self.assertEqual(self.post('/cart/items/4', self.a, action='remove').status_code, 302)
        self.assertEqual(self.post('/admin/products/4/restore', revision=3).status_code, 302)
        self.assertIn(b'Cup', self.a.get('/product/4').data)
        self.assertIn(b'Travel mug', self.a.get(receipt).data)
        self.assertIn(b'EGP 80', self.a.get(receipt).data)

    def test_coupon_lifecycle(self):
        create = '/admin/coupons/create'
        for code, rate in [('WELCOME5', 4), ('BAD', 31), ('BAD', 0), ('bad code', 10)]:
            self.assertEqual(self.post(create, code=code, percentage=rate).status_code, 400)
        self.assertEqual(self.post(create, code=' april ', percentage=10).status_code, 302)
        self.post('/cart/add/1', self.a)
        self.assertEqual(self.post('/cart/coupon', self.a, code='APRIL').status_code, 302)
        self.assertEqual(self.post('/admin/coupons/3/edit', revision=1, percentage=20).status_code, 302)
        self.assertIn(b'Total: EGP 60', self.a.get('/cart').data)
        self.assertEqual(self.post('/admin/coupons/3/retire', revision=2).status_code, 302)
        self.assertEqual(self.post('/checkout', self.a).status_code, 400)
        self.assertEqual(self.post('/admin/coupons/3/restore', revision=3).status_code, 302)
        with self.app.app_context():
            db = get_db()
            db.execute("INSERT INTO coupons(code,percentage,kind) VALUES ('HIDDEN',10,'private')")
            db.commit()
            self.assertEqual(db.execute("SELECT COUNT(*) FROM security_events WHERE action='coupon'").fetchone()[0], 4)
        self.assertNotIn(b'HIDDEN', self.admin.get('/admin/coupons').data)
        self.assertEqual(self.post('/admin/coupons/4/edit', revision=1, percentage=1).status_code, 404)
        self.assertEqual(self.post('/admin/products/999/retire', revision=1).status_code, 404)

    def test_changed_discount_requires_cart_review(self):
        self.post('/cart/add/1', self.a)
        self.post('/cart/coupon', self.a, code='THANKS10')
        def review():
            page = self.a.get('/cart').data
            return re.search(rb'name="review" value="([^"]+)"', page)[1].decode()
        original = review()
        self.post('/admin/coupons/2/edit', revision=1, percentage=5)
        self.assertEqual(self.post('/checkout', self.a, review=original).status_code, 409)
        self.assertEqual(self.post('/checkout', self.a).status_code, 409)
        with self.app.app_context():
            self.assertFalse(get_db().execute('SELECT * FROM orders').fetchall())
        self.assertEqual(self.post('/checkout', self.a, review=review()).status_code, 302)

    def test_disabled_admin_cannot_read_or_write(self):
        with self.app.app_context():
            db = get_db()
            db.execute('UPDATE users SET is_active=0 WHERE id=3')
            db.commit()
        for page in ('/admin', '/admin/users', '/admin/products', '/admin/coupons'):
            self.assertEqual(self.admin.get(page).status_code, 302)
        self.assertEqual(self.post('/admin/products/1/retire', revision=1).status_code, 400)
        self.assertEqual(self.a.get('/product/1').status_code, 200)
