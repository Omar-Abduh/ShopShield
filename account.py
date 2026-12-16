from unicodedata import category

from flask import abort, flash, g, redirect, render_template, request, url_for

from access import login_required
from events import record


def register_profile(app, get_db):
    @app.get('/account')
    @login_required
    def account():
        db = get_db()
        uid = g.user['id']
        user = db.execute('SELECT email, display_name FROM users WHERE id=?', (uid,)).fetchone()
        orders = db.execute('SELECT id, total FROM orders WHERE user_id=? ORDER BY id DESC LIMIT 3', (uid,)).fetchall()
        return render_template('account.html', user=user, orders=orders)

    @app.post('/account/profile')
    @login_required
    def profile():
        raw = request.form.get('display_name', '')
        name = raw.strip()
        if not 1 <= len(name) <= 60 or any(category(char) == 'Cc' for char in raw):
            abort(400, 'Use 1 to 60 characters without control characters.')
        db = get_db()
        db.execute('UPDATE users SET display_name=? WHERE id=?', (name, g.user['id']))
        record(db, 'profile', 'success', g.user['id'])
        flash('Display name saved.')
        return redirect(url_for('account'))
