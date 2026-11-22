import os
import tempfile
import unittest

from app import create_app, init_db


class UnexpectedCatalogueInputTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with app.app_context():
            init_db()
        self.client = app.test_client()

    def tearDown(self):
        self.directory.cleanup()

    def test_search_escapes_html_and_does_not_run_sql(self):
        for query in ("' OR 1=1 --", '<script>alert(1)</script>'):
            with self.subTest(query=query):
                result = self.client.get('/', query_string={'q': query})
                self.assertEqual(result.status_code, 200)
                self.assertIn(b'No products found', result.data)
                self.assertNotIn(b'Notebook', result.data)
                self.assertNotIn(b'<script>alert(1)</script>', result.data)

    def test_long_search_and_invalid_product_paths(self):
        result = self.client.get('/', query_string={'q': 'x' * 1000})
        self.assertEqual(result.status_code, 200)
        self.assertIn(b'No products found', result.data)
        for path in ('/product/99999', '/product/not-a-number', '/product/-1'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)

    def test_account_requires_login(self):
        self.assertEqual(self.client.get('/account').status_code, 302)
