import os
import tempfile
import unittest
from unittest.mock import patch

from mail_demo import write_confirmation


class MailpitTests(unittest.TestCase):
    def test_confirmation_is_sent_to_configured_smtp(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch.dict(os.environ, {'SHOPSHIELD_SMTP_HOST': 'mailpit'}), \
             patch('smtplib.SMTP') as smtp:
            result = write_confirmation(directory + '/db.sqlite', 'http://example.test',
                                        'student@example.test', 'demo-token')
            self.assertIsNone(result)
            smtp.assert_called_once_with('mailpit', 1025, timeout=5)
            message = smtp.return_value.__enter__.return_value.send_message.call_args.args[0]
            self.assertEqual(message['To'], 'student@example.test')
            self.assertIn('http://example.test/verify-email#demo-token', message.get_content())


if __name__ == '__main__':
    unittest.main()
