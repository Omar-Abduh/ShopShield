import hashlib
import os
import secrets
import smtplib
from email.message import EmailMessage
from pathlib import Path


def write_confirmation(database_path, base_url, email, token):
    link = base_url.rstrip('/') + '/verify-email#' + token
    smtp_host = os.environ.get('SHOPSHIELD_SMTP_HOST')
    if smtp_host:
        message = EmailMessage()
        message['From'] = 'shopshield@example.test'
        message['To'] = email
        message['Subject'] = 'Confirm your ShopShield demo account'
        message.set_content('Open this local demo link and confirm your account:\n' + link)
        with smtplib.SMTP(smtp_host, 1025, timeout=5) as smtp:
            smtp.send_message(message)
        return None
    mailbox = Path(database_path).resolve().parent / 'mailbox'
    mailbox.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = mailbox / (secrets.token_hex(16) + '.eml')
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, 'w', encoding='utf-8') as message:
            message.write('To: ' + email + '\nSubject: Confirm your ShopShield demo account\n\n')
            message.write('Open this local demo link and confirm your account:\n' + link + '\n')
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return path


def issue_confirmation(db, database_path, base_url, user_id, email, now):
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(token.encode()).hexdigest()
    db.execute('INSERT INTO email_verifications (user_id, token_hash, expires_at) VALUES (?, ?, ?) '
               'ON CONFLICT(user_id) DO UPDATE SET token_hash = excluded.token_hash, '
               'expires_at = excluded.expires_at, confirmed = 0', (user_id, digest, now + 3600))
    return write_confirmation(database_path, base_url, email, token)
