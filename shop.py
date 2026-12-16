import hmac
import json
import secrets
import sqlite3
from access import login_required
from events import record
from pricing import cart_data

from flask import abort, flash, redirect, render_template, request, g, url_for


def register_shop(app, get_db):
    def review_token(quote, nonce):
        data = [nonce, g.user['id'], [dict(item) for item in quote['items']],
                [dict(coupon) for coupon in quote['coupons']], quote['total']]
        key = app.secret_key
        return nonce + hmac.digest(key.encode() if isinstance(key, str) else key,
                           json.dumps(data).encode(), 'sha256').hex()

    def valid_quantity(value):
        if not value.isascii() or not value.isdigit() or len(value) > 2:
            abort(400, 'Enter a quantity from 1 to 99.')
        quantity = int(value)
        if not 1 <= quantity <= 99:
            abort(400, 'Enter a quantity from 1 to 99.')
        return quantity

    @app.get('/cart')
    @login_required
    def cart():
        return render_cart()

    def render_cart():
        user_id = g.user['id']
        db = get_db()
        wallet = db.execute('SELECT balance FROM wallets WHERE user_id = ?', (user_id,)).fetchone()
        quote = cart_data(db, user_id)
        return render_template('cart.html', **quote, review=None if quote['error'] else review_token(quote, secrets.token_hex(16)),
                               balance=wallet['balance'] if wallet else 500)

    @app.post('/cart/add/<int:product_id>')
    @login_required
    def add_to_cart(product_id):
        if product_id > 2**63 - 1:
            abort(404)
        quantity = valid_quantity(request.form.get('quantity', '1'))
        db = get_db()
        if not db.execute('SELECT 1 FROM products WHERE is_active=1 AND id = ?', (product_id,)).fetchone():
            db.rollback()
            abort(404)
        current = db.execute('SELECT quantity FROM cart_items WHERE user_id = ? AND product_id = ?',
                             (g.user['id'], product_id)).fetchone()
        if current and current['quantity'] + quantity > 99:
            db.rollback()
            abort(400, 'A product cannot exceed 99 items.')
        db.execute('INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?) '
                   'ON CONFLICT(user_id, product_id) DO UPDATE SET quantity = quantity + excluded.quantity',
                   (g.user['id'], product_id, quantity))
        db.commit()
        return redirect(url_for('cart'))

    @app.post('/cart/items/<int:product_id>')
    @login_required
    def change_cart(product_id):
        if product_id > 2**63 - 1:
            abort(404)
        db = get_db()
        if request.form.get('action') == 'remove':
            db.execute('DELETE FROM cart_items WHERE user_id = ? AND product_id = ?', (g.user['id'], product_id))
        elif request.form.get('action') == 'update':
            quantity = valid_quantity(request.form.get('quantity', ''))
            changed = db.execute('UPDATE cart_items SET quantity = ? WHERE user_id = ? AND product_id = ? '
                                 'AND product_id IN (SELECT id FROM products WHERE is_active=1)',
                                 (quantity, g.user['id'], product_id))
            if not changed.rowcount:
                abort(404)
        else:
            abort(400)
        db.commit()
        return redirect(url_for('cart'))

    @app.post('/cart/coupon')
    @login_required
    def apply_coupon():
        db = get_db()
        user_id = g.user['id']
        if request.form.get('action') == 'remove':
            removed = db.execute('DELETE FROM cart_coupons WHERE user_id=? AND rowid=?',
                                 (user_id, request.form.get('coupon_id')))
            if not removed.rowcount:
                db.rollback()
                abort(400, 'Coupon not found in this cart.')
            db.commit()
            return redirect(url_for('cart'))
        code = request.form.get('code', '').strip().upper()
        if not code or len(code) > 30:
            db.rollback()
            abort(400, 'Coupon is not valid.')
        if not db.execute('SELECT 1 FROM cart_items WHERE user_id = ?', (g.user['id'],)).fetchone():
            db.rollback()
            abort(400, 'Add an item before applying a coupon.')
        try:
            db.execute('INSERT INTO cart_coupons (user_id, code) VALUES (?, ?)', (user_id, code))
            error = cart_data(db, user_id)['error']
            if error:
                db.rollback()
                abort(400, error)
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            abort(400, 'Coupon has already been applied.')
        return redirect(url_for('cart'))

    @app.post('/checkout')
    @login_required
    def checkout():
        db = get_db()
        try:
            return purchase(db, g.user['id'])
        except sqlite3.DatabaseError:
            db.rollback()
            abort(503, 'Checkout failed. Please review your cart and try again.')

    def purchase(db, user_id):
        supplied = request.form.get('review', '')
        previous = db.execute('SELECT id FROM orders WHERE user_id=? AND checkout_id=?',
                              (user_id, supplied)).fetchone()
        if previous:
            return redirect(url_for('order_detail', order_id=previous['id']))
        quote = cart_data(db, user_id)
        if quote['error']:
            db.rollback()
            abort(400, quote['error'])
        items, total = quote['items'], quote['total']
        if not items:
            db.rollback()
            abort(400, 'Your cart is empty.')
        if not supplied.isascii() or not hmac.compare_digest(supplied, review_token(quote, supplied[:32])):
            db.rollback()
            flash('Your cart needs review. Check the current total before paying. No payment was taken.')
            return render_cart(), 409
        db.execute('INSERT OR IGNORE INTO wallets (user_id, balance) VALUES (?, 500)', (user_id,))
        debit = db.execute('UPDATE wallets SET balance = balance - ? WHERE user_id = ? AND balance >= ?',
                           (total, user_id, total))
        if debit.rowcount != 1:
            abort(400, 'Not enough demo store credit.')
        cursor = db.execute('INSERT INTO orders (user_id, total, checkout_id) VALUES (?, ?, ?)',
                            (user_id, total, supplied))
        order_id = cursor.lastrowid
        for coupon in quote['coupons']:
            code = coupon['code']
            label = code
            if coupon['kind'] == 'private':
                redeemed = db.execute('UPDATE reward_grants SET redeemed_order_id=? '
                                      'WHERE user_id=? AND code=? AND redeemed_order_id IS NULL',
                                      (order_id, user_id, code))
                if redeemed.rowcount != 1:
                    abort(400, 'Reward unavailable. Please review your cart.')
                label = 'Newsletter reward'
                record(db, 'reward_redeemed', 'success', order_id)
            db.execute('INSERT INTO order_discounts (order_id, code_label, percentage, amount) VALUES (?, ?, ?, ?)',
                       (order_id, label, coupon['percentage'], quote['amounts'][code]))
        db.executemany('INSERT INTO order_items (order_id, name, price, quantity) VALUES (?, ?, ?, ?)',
                       [(order_id, item['name'], item['price'], item['quantity']) for item in items])
        db.execute('DELETE FROM cart_items WHERE user_id = ?', (user_id,))
        db.execute('DELETE FROM cart_coupons WHERE user_id = ?', (user_id,))
        record(db, 'checkout', 'success', order_id)
        db.commit()
        return redirect(url_for('order_detail', order_id=order_id))

    @app.get('/orders')
    @login_required
    def orders():
        rows = get_db().execute('SELECT id, total FROM orders WHERE user_id = ? ORDER BY id DESC',
                                (g.user['id'],)).fetchall()
        return render_template('orders.html', orders=rows)

    @app.get('/orders/<int:order_id>')
    @login_required
    def order_detail(order_id):
        if order_id > 2**63 - 1:
            abort(404)
        db = get_db()
        order = db.execute('SELECT * FROM orders WHERE id = ? AND user_id = ?', (order_id, g.user['id'])).fetchone()
        if not order:
            abort(404)
        items = db.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,)).fetchall()
        discounts = db.execute('SELECT * FROM order_discounts WHERE order_id = ? ORDER BY code_label',
                               (order_id,)).fetchall()
        return render_template('order.html', order=order, items=items, discounts=discounts)
