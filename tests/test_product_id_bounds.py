import os
import tempfile
import unittest

from app import create_app, init_db


class ProductIdBoundsTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        app = create_app({'TESTING': False, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        app.logger.disabled = True
        with app.app_context():
            init_db()
        self.client = app.test_client()

    def tearDown(self):
        self.directory.cleanup()

    def test_out_of_range_product_id_is_not_found(self):
        self.assertEqual(self.client.get('/product/9223372036854775807').status_code, 404)
        self.assertEqual(self.client.get('/product/9223372036854775808').status_code, 404)
        self.assertEqual(self.client.get('/product/1').status_code, 200)
