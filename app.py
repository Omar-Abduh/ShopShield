import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path

import click
from flask import Flask, abort, current_app, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get('SHOPSHIELD_SECRET_KEY'),
        DATABASE=str(BASE_DIR / 'instance' / 'shopshield.sqlite'),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
    )
    if config:
        app.config.update(config)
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

    @app.before_request
    def validate_login_session():
        user_id = session.get('user_id')
        if user_id:
            token = session.get('auth_token', '')
            if not isinstance(token, str) or not token:
                session.clear()
                return
            digest = hashlib.sha256(token.encode()).hexdigest()
            active = get_db().execute('SELECT 1 FROM auth_sessions WHERE token_hash = ? AND user_id = ? AND expires_at > ?',
                                      (digest, user_id, int(time.time()))).fetchone()
            if not active:
                session.clear()

    @app.before_request
    def protect_forms():
        if request.method == 'POST':
            expected = session.get('csrf_token', '')
            supplied = request.form.get('csrf_token', '')
            if not expected or not supplied.isascii() or not hmac.compare_digest(expected, supplied):
                abort(400)

    @app.context_processor
    def csrf_context():
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_urlsafe(32)
        return {'csrf_token': session['csrf_token']}

    from catalogue import register_catalogue
    register_catalogue(app, get_db)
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
                try:
                    get_db().execute('INSERT INTO users (email, password_hash) VALUES (?, ?)',
                                     (email, generate_password_hash(password, method='pbkdf2:sha256')))
                    get_db().commit()
                    flash('Account created. You can now log in.')
                    return redirect(url_for('login'))
                except sqlite3.IntegrityError:
                    flash('That email is already registered.')
        return render_template('register.html')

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
            if user and len(password) <= 128 and check_password_hash(user['password_hash'], password):
                db.execute('DELETE FROM login_attempts WHERE address = ?', (address,))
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
            db.commit()
            flash('Incorrect email or password.')
        return render_template('login.html')

    @app.post('/logout')
    def logout():
        token = session.get('auth_token')
        if token:
            db = get_db()
            db.execute('DELETE FROM auth_sessions WHERE token_hash = ?', (hashlib.sha256(token.encode()).hexdigest(),))
            db.commit()
        session.clear()
        return redirect(url_for('index'))

    @app.get('/account')
    def account():
        user_id = session.get('user_id')
        user = get_db().execute('SELECT id, email FROM users WHERE id = ?', (user_id,)).fetchone() if user_id else None
        if user is None:
            if not session.get('two_factor_challenge'):
                session.clear()
            return redirect(url_for('login'))
        return render_template('account.html', user=user)

    return app


def start_authenticated_session(db, user_id):
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(token.encode()).hexdigest()
    now = int(time.time())
    db.execute('DELETE FROM auth_sessions WHERE expires_at <= ?', (now,))
    expires_at = now + int(current_app.permanent_session_lifetime.total_seconds())
    db.execute('INSERT INTO auth_sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)', (digest, user_id, expires_at))
    db.commit()
    session.clear()
    session['user_id'] = user_id
    session['auth_token'] = token


def get_db():
    if 'db' not in g:
        from flask import current_app
        g.db = sqlite3.connect(current_app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db():
    from flask import current_app
    Path(current_app.config['DATABASE']).parent.mkdir(parents=True, exist_ok=True)
    db = get_db()
    db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL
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
    db.commit()
