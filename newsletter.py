import secrets
import sqlite3
import time

from flask import abort, g, redirect, request, url_for

from access import login_required
from events import record
from pricing import NEWSLETTER_PERCENT


def register_newsletter(app, get_db):
    @app.context_processor
    def newsletter_context():
        if request.endpoint != 'account' or not g.user:
            return {}
        reward = get_db().execute('SELECT code, redeemed_order_id FROM reward_grants WHERE user_id=?',
                                  (g.user['id'],)).fetchone()
        return dict(reward=reward, newsletter_percent=NEWSLETTER_PERCENT)

    @app.post('/account/newsletter')
    @login_required
    def newsletter():
        db = get_db()
        user_id = g.user['id']
        if db.execute('SELECT 1 FROM reward_grants WHERE user_id=?', (user_id,)).fetchone():
            return redirect(url_for('account'))
        now = int(time.time())
        code = 'NEWS-' + secrets.token_hex(12).upper()
        try:
            db.execute('INSERT INTO newsletter_subscriptions(user_id, subscribed_at) VALUES (?,?)', (user_id, now))
            db.execute("INSERT INTO coupons(code, percentage, kind) VALUES (?,?,'private')", (code, NEWSLETTER_PERCENT))
            db.execute('INSERT INTO reward_grants(user_id, code, issued_at) VALUES (?,?,?)', (user_id, code, now))
            record(db, 'newsletter', 'success')
        except sqlite3.DatabaseError:
            abort(503, 'Could not issue your reward. Please try again.')
        return redirect(url_for('account'))
