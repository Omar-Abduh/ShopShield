import hashlib
import time
from functools import wraps

from flask import abort, g, redirect, request, session, url_for

from events import record


def resolve_user(db):
    token = session.get('auth_token')
    if not isinstance(token, str) or not token:
        return None
    digest = hashlib.sha256(token.encode()).hexdigest()
    return db.execute('SELECT u.id, u.email, u.role FROM users u '
                      'JOIN email_verifications v ON v.user_id=u.id '
                      'JOIN auth_sessions s ON s.user_id=u.id '
                      'WHERE u.id=? AND u.is_active=1 AND v.confirmed=1 '
                      'AND s.token_hash=? AND s.expires_at>?',
                      (session.get('user_id'), digest, int(time.time()))).fetchone()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.user:
            g.access_denied = True
            return redirect(url_for('login'))
        if request.method != 'POST':
            return view(*args, **kwargs)
        with g.db as db:
            db.execute('BEGIN IMMEDIATE')
            g.user = resolve_user(db)
            if not g.user:
                session.clear()
                abort(403)
            return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @login_required
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user['role'] != 'admin':
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def set_active(db, user_id, active):
    """Called inside an admin POST transaction."""
    if g.user['role'] != 'admin' or user_id == g.user['id']:
        abort(403)
    if not db.execute('UPDATE users SET is_active=? WHERE id=?', (active, user_id)).rowcount:
        abort(404)
    if not active:
        db.execute('DELETE FROM auth_sessions WHERE user_id=?', (user_id,))
        db.execute('DELETE FROM challenges WHERE user_id=?', (user_id,))
    record(db, 'account_status', 'success', user_id)
