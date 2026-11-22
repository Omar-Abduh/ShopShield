import os
import tempfile
import unittest

from app import create_app, get_db, init_db


class LiteralSearchTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        app = create_app({'TESTING': True, 'DATABASE': os.path.join(self.directory.name, 'test.sqlite'), 'SECRET_KEY': 'test-key'})
        with app.app_context():
            init_db()
            get_db().execute('INSERT INTO products (name, description, price) VALUES (?, ?, ?)', ('100% recycled paper', 'Demo', 20))
            get_db().commit()
        self.client = app.test_client()

    def tearDown(self):
        self.directory.cleanup()

    def test_search_treats_wildcards_as_literal_characters(self):
        result = self.client.get('/', query_string={'q': '%'})
        self.assertIn(b'100% recycled paper', result.data)
        self.assertNotIn(b'Notebook', result.data)
        result = self.client.get('/', query_string={'q': '_'})
        self.assertIn(b'No products found', result.data)
