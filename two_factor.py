import hashlib
import hmac
import re
import secrets
import time

import pyotp
from access import login_required, resolve_user
from events import record as log_event
from flask import g, flash, redirect, render_template, request, session, url_for


def register_two_factor(app, get_db, start_authenticated_session):
    @app.after_request
    def prevent_code_page_caching(response):
        if request.path.startswith('/two-factor/'):
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.route('/two-factor/setup', methods=['GET', 'POST'])
    @login_required
    def two_factor_setup():
        user_id = g.user['id']
        db = get_db()
        record = db.execute('SELECT * FROM two_factor WHERE user_id = ?', (user_id,)).fetchone()
        if not record:
            if request.method == 'GET':
                db.execute('BEGIN IMMEDIATE')
                if not resolve_user(db):
                    db.rollback()
                    return redirect(url_for('login'))
            db.execute('INSERT OR IGNORE INTO two_factor (user_id, secret) VALUES (?, ?)', (user_id, pyotp.random_base32()))
            if request.method == 'GET':
                db.commit()
            record = db.execute('SELECT * FROM two_factor WHERE user_id = ?', (user_id,)).fetchone()
        if record['enabled']:
            flash('Two-factor authentication is already enabled.')
            return redirect(url_for('account'))
        if request.method == 'POST':
            code = request.form.get('code', '')
            if re.fullmatch(r'[0-9]{6}', code) and pyotp.TOTP(record['secret']).verify(code):
                db.execute('UPDATE two_factor SET enabled = 1, last_counter = ? WHERE user_id = ?', (int(time.time()) // 30, user_id))
                log_event(db, 'two_factor_setup', 'success', user_id)
                db.commit()
                flash('Two-factor authentication is enabled.')
                return redirect(url_for('account'))
            log_event(db, 'two_factor_setup', 'denied')
            flash('Incorrect code. Try again.')
        return render_template('two_factor_setup.html', secret=record['secret'])

    @app.route('/two-factor/verify', methods=['GET', 'POST'])
    def two_factor_verify():
        challenge = session.get('two_factor_challenge', '')
        if not challenge:
            return redirect(url_for('login'))
        digest = hashlib.sha256(challenge.encode()).hexdigest()
        db = get_db()
        if request.method == 'GET':
            return render_template('two_factor_verify.html')
        now = int(time.time())
        db.execute('BEGIN IMMEDIATE')
        record = db.execute('SELECT challenges.user_id, challenges.failures, challenges.expires, two_factor.secret, two_factor.last_counter, two_factor.failures AS user_failures, two_factor.locked_until '
                            'FROM challenges JOIN two_factor ON two_factor.user_id = challenges.user_id '
                            'JOIN users ON users.id=challenges.user_id AND users.is_active=1 '
                            'WHERE challenges.token_hash = ? AND two_factor.enabled = 1', (digest,)).fetchone()
        if not record or record['expires'] <= now or record['failures'] >= 5:
            db.execute('DELETE FROM challenges WHERE token_hash = ?', (digest,))
            log_event(db, 'two_factor_verify', 'denied')
            db.commit()
            session.clear()
            flash('Verification expired. Please log in again.')
            return redirect(url_for('login'))
        if record['locked_until'] > now:
            db.commit()
            flash('Too many attempts. Please try again later.')
            return render_template('two_factor_verify.html'), 429
        if record['locked_until']:
            db.execute('UPDATE two_factor SET failures = 0, locked_until = 0 WHERE user_id = ?', (record['user_id'],))
        code = request.form.get('code', '')
        counter = now // 30
        if (re.fullmatch(r'[0-9]{6}', code) and counter > record['last_counter']
                and hmac.compare_digest(pyotp.TOTP(record['secret']).at(now), code)):
            db.execute('UPDATE two_factor SET last_counter = ?, failures = 0, locked_until = 0 WHERE user_id = ?', (counter, record['user_id']))
            db.execute('DELETE FROM challenges WHERE token_hash = ?', (digest,))
            start_authenticated_session(db, record['user_id'])
            return redirect(url_for('account'))
        failures = 1 if record['locked_until'] else record['user_failures'] + 1
        db.execute('UPDATE two_factor SET failures = ?, locked_until = ? WHERE user_id = ?',
                   (failures, now + 300 if failures >= 5 else 0, record['user_id']))
        db.execute('UPDATE challenges SET failures = failures + 1 WHERE token_hash = ?', (digest,))
        db.commit()
        flash('Incorrect or already used code.')
        return render_template('two_factor_verify.html'), 400


def start_challenge(db, user_id):
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(token.encode()).hexdigest()
    db.execute('DELETE FROM challenges WHERE expires <= ?', (int(time.time()),))
    db.execute('INSERT INTO challenges (token_hash, user_id, expires) VALUES (?, ?, ?)',
               (digest, user_id, int(time.time()) + 300))
    return token
