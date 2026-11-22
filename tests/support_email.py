import re
from pathlib import Path
from urllib.parse import urlparse


def confirm_demo_email(app, client, email):
    mailbox = Path(app.config['DATABASE']).resolve().parent / 'mailbox'
    for path in mailbox.glob('*.eml'):
        text = path.read_text(encoding='utf-8')
        if text.startswith('To: ' + email + '\n'):
            base = app.config['PUBLIC_BASE_URL'].rstrip('/')
            link = re.search(re.escape(base) + r'/verify-email#[A-Za-z0-9_-]+', text)
            if link:
                client.get('/verify-email')
                with client.session_transaction() as session:
                    csrf = session['csrf_token']
                result = client.post('/verify-email', data={'csrf_token': csrf, 'token': urlparse(link.group()).fragment})
                if result.status_code == 302:
                    return
    raise AssertionError('No valid local confirmation message for test account')
