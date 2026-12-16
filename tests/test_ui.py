from test_access import AccessFixture


class UsabilityTests(AccessFixture):
    def test_skip_navigation_and_profile_instructions(self):
        page = self.a.get('/account').data
        self.assertIn(b'href="#main"', page)
        self.assertIn(b'id="main" tabindex="-1"', page)
        self.assertIn(b'aria-describedby="name-help"', page)
        self.assertIn(b'id="name-help"', page)

    def test_empty_state_recovery(self):
        self.assertIn(b'Clear search', self.a.get('/?q=missing-product').data)
        self.assertIn(b'Browse products', self.a.get('/orders').data)

    def test_admin_controls_identify_their_targets(self):
        self.assertIn(b'Disable account for 1@example.com', self.admin.get('/admin/users').data)
        self.assertIn(b'Edit product: Notebook', self.admin.get('/admin/products').data)
        self.assertIn(b'Retire coupon: WELCOME5', self.admin.get('/admin/coupons').data)

    def test_cart_controls_name_the_item(self):
        self.assertIn(b'Browse products', self.a.get('/cart').data)
        self.a.post('/cart/add/1', data={'csrf_token': 'csrf-fixture'})
        page = self.a.get('/cart').data
        self.assertIn(b'aria-label="Remove Notebook"', page)
        self.assertIn(b'aria-label="Update quantity for Notebook"', page)
