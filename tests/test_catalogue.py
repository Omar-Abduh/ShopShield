import os
import tempfile
import unittest

from app import create_app, init_db


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with app.app_context():
            init_db()
        self.client = app.test_client()

    def tearDown(self):
        self.directory.cleanup()

    def test_product_details_and_search(self):
        self.assertIn(b'Notebook', self.client.get('/product/1').data)
        self.assertIn(b'Notebook', self.client.get('/?q=notebook').data)
        self.assertEqual(self.client.get('/product/999').status_code, 404)

    def test_sql_like_search_does_not_return_all_products(self):
        response = self.client.get('/', query_string={'q': "' OR 1=1 --"})
        self.assertIn(b'No products found', response.data)
        self.assertNotIn(b'Desk organizer', response.data)
