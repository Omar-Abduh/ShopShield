from test_access import AccessFixture


class ResponseTests(AccessFixture):
    def test_pages_and_errors(self):
        for path in ('/', '/account', '/verify-email', '/product/999'):
            response = self.a.get(path)
            self.assertIn("default-src 'self'", response.headers['Content-Security-Policy'])
            self.assertEqual(response.headers['X-Frame-Options'], 'DENY')
            self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')
            self.assertEqual(response.headers['Referrer-Policy'], 'no-referrer')
            self.assertIn('camera=()', response.headers['Permissions-Policy'])
            self.assertEqual(response.headers['Cross-Origin-Opener-Policy'], 'same-origin')
            self.assertEqual(response.headers['Cross-Origin-Resource-Policy'], 'same-origin')
            self.assertEqual(response.headers['Cross-Origin-Embedder-Policy'], 'require-corp')
        self.assertEqual(response.status_code, 404)
        self.assertIn(b'Browse products', response.data)
        self.assertIn(b'confirm.js', self.a.get('/verify-email').data)
