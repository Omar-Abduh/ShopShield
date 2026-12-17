from datetime import datetime, timezone
import hashlib
import hmac
import re
import time

import pyotp
from flask import abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from access import login_required
from events import record

RECENT_AUTH_WINDOW = 900


def _format_timestamp(timestamp):
    if timestamp is None:
        return 'Unknown (legacy session)'
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime('%Y-%m-%d %H:%M UTC')


def _current_digest():
    token = session.get('auth_token', '')
    return hashlib.sha256(token.encode()).hexdigest() if token else ''


def _session_context(db, user_id, digest, now):
    rows = db.execute(
        'SELECT token_hash, created_at, expires_at, last_verified_at '
        'FROM auth_sessions WHERE user_id = ? AND expires_at > ? '
        'ORDER BY COALESCE(created_at, 0) DESC, expires_at DESC',
        (user_id, now),
    ).fetchall()
    current_row = next((row for row in rows if hmac.compare_digest(row['token_hash'], digest)), None)
    last_verified = current_row['last_verified_at'] if current_row else None
    requires_reauth = last_verified is None or (now - last_verified) > RECENT_AUTH_WINDOW
    factor = db.execute('SELECT enabled FROM two_factor WHERE user_id = ?', (user_id,)).fetchone()
    has_two_factor = bool(factor and factor['enabled'])
    items = [
        {
            'is_current': hmac.compare_digest(row['token_hash'], digest),
            'created_label': _format_timestamp(row['created_at']),
            'expires_label': _format_timestamp(row['expires_at']),
        }
        for row in rows
    ]
    return items, requires_reauth, has_two_factor


def _verify_reauth(db, user_id, now):
    address = request.remote_addr or 'unknown'
    db.execute('DELETE FROM login_attempts WHERE window_start <= ?', (now - 300,))
    attempts = db.execute('SELECT failures FROM login_attempts WHERE address = ?', (address,)).fetchone()
    if attempts and attempts['failures'] >= 5:
        db.commit()
        abort(429, 'Too many attempts. Please try again later.')

    password = request.form.get('password', '')
    user = db.execute('SELECT password_hash FROM users WHERE id = ?', (user_id,)).fetchone()
    if not user or len(password) > 128 or not check_password_hash(user['password_hash'], password):
        db.execute(
            'INSERT INTO login_attempts (address, failures, window_start) VALUES (?, 1, ?) '
            'ON CONFLICT(address) DO UPDATE SET failures = failures + 1',
            (address, now),
        )
        record(db, 'sessions_revoke_others', 'denied', user_id)
        db.commit()
        return 'Incorrect password.', 400

    factor = db.execute(
        'SELECT secret, enabled, last_counter, failures, locked_until FROM two_factor WHERE user_id = ?',
        (user_id,),
    ).fetchone()
    if factor and factor['enabled']:
        if factor['locked_until'] > now:
            db.commit()
            abort(429, 'Too many attempts. Please try again later.')
        if factor['locked_until']:
            db.execute('UPDATE two_factor SET failures = 0, locked_until = 0 WHERE user_id = ?', (user_id,))
        code = request.form.get('code', '')
        counter = now // 30
        if not (
            re.fullmatch(r'[0-9]{6}', code)
            and counter > factor['last_counter']
            and hmac.compare_digest(pyotp.TOTP(factor['secret']).at(now), code)
        ):
            failures = 1 if factor['locked_until'] else factor['failures'] + 1
            db.execute(
                'UPDATE two_factor SET failures = ?, locked_until = ? WHERE user_id = ?',
                (failures, now + 300 if failures >= 5 else 0, user_id),
            )
            record(db, 'sessions_revoke_others', 'denied', user_id)
            db.commit()
            return 'Incorrect or already used authenticator code.', 400
        db.execute(
            'UPDATE two_factor SET last_counter = ?, failures = 0, locked_until = 0 WHERE user_id = ?',
            (counter, user_id),
        )

    db.execute('DELETE FROM login_attempts WHERE address = ?', (address,))
    return None, 200


def register_sessions(app, get_db):
    @app.get('/account/sessions')
    @login_required
    def sessions():
        now = int(time.time())
        db = get_db()
        items, requires_reauth, has_two_factor = _session_context(db, g.user['id'], _current_digest(), now)
        return render_template(
            'sessions.html',
            sessions=items,
            requires_reauth=requires_reauth,
            has_two_factor=has_two_factor,
        )

    @app.post('/account/sessions/revoke-others')
    @login_required
    def revoke_other_sessions():
        if request.form.get('confirm') != 'yes':
            abort(400, 'Confirm signing out all other sessions.')
        now = int(time.time())
        db = get_db()
        uid = g.user['id']
        digest = _current_digest()
        items, requires_reauth, has_two_factor = _session_context(db, uid, digest, now)
        if requires_reauth:
            error, status = _verify_reauth(db, uid, now)
            if error:
                flash(error)
                return (
                    render_template(
                        'sessions.html',
                        sessions=items,
                        requires_reauth=True,
                        has_two_factor=has_two_factor,
                    ),
                    status,
                )
            db.execute(
                'UPDATE auth_sessions SET last_verified_at = ? WHERE token_hash = ? AND user_id = ?',
                (now, digest, uid),
            )

        deleted = db.execute(
            'DELETE FROM auth_sessions WHERE user_id = ? AND token_hash <> ?',
            (uid, digest),
        ).rowcount
        record(db, 'sessions_revoke_others', 'success', deleted)
        db.commit()
        if deleted == 0:
            flash('No other active sessions were found.')
        elif deleted == 1:
            flash('Signed out 1 other session.')
        else:
            flash(f'Signed out {deleted} other sessions.')
        return redirect(url_for('sessions'))
