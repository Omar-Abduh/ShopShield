import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
from datetime import timedelta
from pathlib import Path

import click
from flask import Flask, abort, current_app, flash, g, redirect, render_template, request, session, url_for
from access import resolve_user
from events import ACTIONS, ENDPOINT_ACTIONS, record as log_event
from migrations import upgrade
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get('SHOPSHIELD_SECRET_KEY'),
        DATABASE=str(BASE_DIR / 'instance' / 'shopshield.sqlite'),
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        PUBLIC_BASE_URL=os.environ.get('SHOPSHIELD_PUBLIC_URL', 'http://127.0.0.1:5000'),
    )
    if config:
        app.config.update(config)
    if app.config['PUBLIC_BASE_URL'].lower().startswith('https://'):
        app.config['SESSION_COOKIE_SECURE'] = True
    if not app.config['SECRET_KEY']:
        raise RuntimeError('Set SHOPSHIELD_SECRET_KEY before starting the app.')

    @app.teardown_appcontext
    def close_db(error):
        db = g.pop('db', None)
        if db is not None:
            db.close()

    @app.cli.command('init-db')
    def initialize_database():
        init_db()
        click.echo('Database initialized. Existing records were kept.')

    @app.cli.command('promote-admin')
    @click.argument('email')
    def promote_admin(email):
        db = get_db()
        with db:
            result = db.execute("UPDATE users SET role='admin' WHERE email=? AND is_active=1 "
                                "AND id IN (SELECT user_id FROM email_verifications WHERE confirmed=1)",
                                (email.strip().lower(),))
            if result.rowcount != 1:
                raise click.ClickException('Expected an active, confirmed account.')
            uid = db.execute('SELECT id FROM users WHERE email=?', (email.strip().lower(),)).fetchone()[0]
            db.execute('DELETE FROM auth_sessions WHERE user_id=?', (uid,))
            db.execute('DELETE FROM challenges WHERE user_id=?', (uid,))
        click.echo('Admin role assigned. Sign in again.')

    @app.before_request
    def validate_login_session():
        g.user = resolve_user(get_db()) if session.get('user_id') else None
        if session.get('user_id') and not g.user:
            session.clear()

    @app.after_request
    def audit_denials(response):
        if g.get('access_denied') or response.status_code in (400, 403, 409, 429, 503) or (
                response.status_code == 404 and request.endpoint == 'order_detail'):
            db = get_db()
            db.rollback()
            with db:
                mapped = ENDPOINT_ACTIONS.get(request.endpoint, request.endpoint)
                action = mapped if mapped in ACTIONS else 'access'
                log_event(db, action, 'denied')
        return response

    @app.before_request
    def protect_forms():
        if request.method == 'POST':
            expected = session.get('csrf_token', '')
            supplied = request.form.get('csrf_token', '')
            if not expected or not supplied.isascii() or not hmac.compare_digest(expected, supplied):
                abort(400)

    @app.after_request
    def protect_dynamic_pages(response):
        if request.endpoint != 'static':
            response.headers['Cache-Control'] = 'no-store'
        if request.path == '/verify-email':
            response.headers['Referrer-Policy'] = 'no-referrer'
        return response

    @app.context_processor
    def csrf_context():
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_urlsafe(32)
        return {'csrf_token': session['csrf_token']}

    from catalogue import register_catalogue
    register_catalogue(app, get_db)
    from shop import register_shop
    register_shop(app, get_db)
    from two_factor import register_two_factor
    register_two_factor(app, get_db, start_authenticated_session)

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            if len(email) > 254 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email) or len(password) < 10 or len(password) > 128:
                flash('Enter a valid email and a password between 10 and 128 characters.')
            else:
                db = get_db()
                message_path = None
                try:
                    cursor = db.execute('INSERT INTO users (email, password_hash) VALUES (?, ?)',
                                        (email, generate_password_hash(password, method='pbkdf2:sha256')))
                    from mail_demo import issue_confirmation
                    message_path = issue_confirmation(db, app.config['DATABASE'], app.config['PUBLIC_BASE_URL'],
                                                      cursor.lastrowid, email, int(time.time()))
                    db.commit()
                    flash('Account created. Open the local demo mailbox to confirm your email.')
                    return redirect(url_for('login'))
                except sqlite3.IntegrityError:
                    db.rollback()
                    if message_path:
                        message_path.unlink(missing_ok=True)
                    flash('That email is already registered.')
                except OSError:
                    db.rollback()
                    if message_path:
                        message_path.unlink(missing_ok=True)
                    flash('Could not write the local demo mailbox. Please try again.')
                    return render_template('register.html'), 503
        return render_template('register.html')

    @app.route('/verify-email', methods=['GET', 'POST'])
    def verify_email():
        if request.method == 'GET':
            return render_template('verify_email.html')
        token = request.form.get('token', '')
        if not re.fullmatch(r'[A-Za-z0-9_-]{43}', token):
            abort(404)
        digest = hashlib.sha256(token.encode()).hexdigest()
        db = get_db()
        db.execute('BEGIN IMMEDIATE')
        record = db.execute('SELECT user_id FROM email_verifications WHERE token_hash = ? '
                            'AND confirmed = 0 AND expires_at > ?', (digest, int(time.time()))).fetchone()
        if not record:
            db.rollback()
            abort(404)
        db.execute('UPDATE email_verifications SET confirmed = 1, token_hash = NULL WHERE user_id = ?', (record['user_id'],))
        db.execute('DELETE FROM auth_sessions WHERE user_id = ?', (record['user_id'],))
        db.commit()
        flash('Email confirmed. You can now log in.')
        return redirect(url_for('login'))

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            db = get_db()
            address = request.remote_addr or 'unknown'
            now = int(time.time())
            db.execute('BEGIN IMMEDIATE')
            db.execute('DELETE FROM login_attempts WHERE window_start <= ?', (now - 300,))
            attempts = db.execute('SELECT failures FROM login_attempts WHERE address = ?', (address,)).fetchone()
            if attempts and attempts['failures'] >= 5:
                db.commit()
                flash('Too many attempts. Please try again later.')
                return render_template('login.html'), 429
            user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
            if user and user['is_active'] and len(password) <= 128 and check_password_hash(user['password_hash'], password):
                verification = db.execute('SELECT confirmed, expires_at FROM email_verifications WHERE user_id = ?', (user['id'],)).fetchone()
                if not verification or not verification['confirmed']:
                    if not verification or verification['expires_at'] <= now:
                        try:
                            from mail_demo import issue_confirmation
                            issue_confirmation(db, app.config['DATABASE'], app.config['PUBLIC_BASE_URL'], user['id'], email, now)
                        except OSError:
                            db.rollback()
                            flash('Could not write the local demo mailbox. Please try again.')
                            return render_template('login.html'), 503
                        flash('A confirmation link was sent to the local demo mailbox.')
                    else:
                        flash('Confirm your email using the local demo mailbox before logging in.')
                    db.commit()
                    return render_template('login.html'), 403
                db.execute('DELETE FROM login_attempts WHERE address = ?', (address,))
                revoke_browser_credentials(db)
                factor = db.execute('SELECT enabled FROM two_factor WHERE user_id = ?', (user['id'],)).fetchone()
                if factor and factor['enabled']:
                    from two_factor import start_challenge
                    challenge = start_challenge(db, user['id'])
                    db.commit()
                    session.clear()
                    session['two_factor_challenge'] = challenge
                    return redirect(url_for('two_factor_verify'))
                start_authenticated_session(db, user['id'])
                return redirect(url_for('account'))
            db.execute('INSERT INTO login_attempts (address, failures, window_start) VALUES (?, 1, ?) '
                       'ON CONFLICT(address) DO UPDATE SET failures = failures + 1', (address, now))
            log_event(db, 'login', 'denied')
            db.commit()
            flash('Incorrect email or password.')
        return render_template('login.html')

    @app.post('/logout')
    def logout():
        if session.get('auth_token') or session.get('two_factor_challenge'):
            db = get_db()
            revoke_browser_credentials(db)
            log_event(db, 'logout', 'success')
            db.commit()
        session.clear()
        return redirect(url_for('index'))

    from account import register_profile
    register_profile(app, get_db)

    from sessions import register_sessions
    register_sessions(app, get_db)

    from newsletter import register_newsletter
    register_newsletter(app, get_db)

    from admin import register_admin
    register_admin(app, get_db)

    from response_headers import register_headers
    register_headers(app)

    return app


def revoke_browser_credentials(db):
    token = session.get('auth_token')
    if token:
        db.execute('DELETE FROM auth_sessions WHERE token_hash=?', (hashlib.sha256(token.encode()).hexdigest(),))
    pending = session.get('two_factor_challenge')
    if pending:
        db.execute('DELETE FROM challenges WHERE token_hash=?', (hashlib.sha256(pending.encode()).hexdigest(),))


def start_authenticated_session(db, user_id):
    if not db.in_transaction:
        db.execute('BEGIN IMMEDIATE')
    if not db.execute('SELECT 1 FROM users JOIN email_verifications ON users.id=email_verifications.user_id '
                      'WHERE users.id=? AND is_active=1 AND confirmed=1', (user_id,)).fetchone():
        db.rollback()
        abort(403)
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(token.encode()).hexdigest()
    now = int(time.time())
    db.execute('DELETE FROM auth_sessions WHERE expires_at <= ?', (now,))
    expires_at = now + int(current_app.permanent_session_lifetime.total_seconds())
    db.execute('INSERT INTO auth_sessions (token_hash, user_id, expires_at, created_at, last_verified_at) '
               'VALUES (?, ?, ?, ?, ?)', (digest, user_id, expires_at, now, now))
    log_event(db, 'login', 'success', user_id)
    db.commit()
    session.clear()
    session['user_id'] = user_id
    session['auth_token'] = token


def get_db():
    if 'db' not in g:
        from flask import current_app
        g.db = sqlite3.connect(current_app.config['DATABASE'])
        g.db.execute('PRAGMA foreign_keys = ON')
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db():
    from flask import current_app
    Path(current_app.config['DATABASE']).parent.mkdir(parents=True, exist_ok=True)
    db = get_db()
    with db:
        initialize_schema(db)


def initialize_schema(db):
    db.executescript('''
        BEGIN IMMEDIATE;
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS email_verifications (
            user_id INTEGER PRIMARY KEY, token_hash TEXT UNIQUE, expires_at INTEGER NOT NULL,
            confirmed INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS auth_sessions (
            token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS login_attempts (
            address TEXT PRIMARY KEY, failures INTEGER NOT NULL, window_start INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS two_factor (
            user_id INTEGER PRIMARY KEY, secret TEXT NOT NULL, enabled INTEGER NOT NULL DEFAULT 0,
            last_counter INTEGER NOT NULL DEFAULT -1, failures INTEGER NOT NULL DEFAULT 0,
            locked_until INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS challenges (
            token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires INTEGER NOT NULL,
            failures INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS cart_items (
            user_id INTEGER NOT NULL, product_id INTEGER NOT NULL, quantity INTEGER NOT NULL,
            PRIMARY KEY (user_id, product_id)
        );
        CREATE TABLE IF NOT EXISTS cart_coupons (
            user_id INTEGER NOT NULL, code TEXT NOT NULL, PRIMARY KEY (user_id, code)
        );
        CREATE TABLE IF NOT EXISTS wallets (user_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, total INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, name TEXT NOT NULL,
            price INTEGER NOT NULL, quantity INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL, price INTEGER NOT NULL
        );
    ''')
    if db.execute('SELECT COUNT(*) FROM products').fetchone()[0] == 0:
        db.executemany('INSERT INTO products (name, description, price) VALUES (?, ?, ?)', [
            ('Notebook', 'A simple lined notebook for everyday notes.', 75),
            ('Pen set', 'A set of three blue ink pens.', 40),
            ('Desk organizer', 'Keep small desk items together.', 120),
        ])
    upgrade(db)
    unknown = db.execute("SELECT count(*) FROM cart_coupons LEFT JOIN coupons USING(code) "
                         "WHERE coupons.code IS NULL").fetchone()[0]
    if unknown:
        current_app.logger.warning('%d unknown cart coupon entries need review.', unknown)
