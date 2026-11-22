import sqlite3
from functools import wraps

from flask import abort, redirect, render_template, request, session, url_for


COUPONS = {'WELCOME5': 5, 'THANKS10': 10}


def register_shop(app, get_db):
    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get('user_id'):
                return redirect(url_for('login'))
            return view(*args, **kwargs)
        return wrapped

    def cart_data(db, user_id):
        items = db.execute('SELECT products.id, products.name, products.price, cart_items.quantity '
                           'FROM cart_items JOIN products ON products.id = cart_items.product_id '
                           'WHERE cart_items.user_id = ? ORDER BY products.name', (user_id,)).fetchall()
        coupons = db.execute('SELECT code FROM cart_coupons WHERE user_id = ? ORDER BY code', (user_id,)).fetchall()
        subtotal = sum(item['price'] * item['quantity'] for item in items)
        discount = sum(COUPONS.get(row['code'], 0) for row in coupons)
        return items, coupons, subtotal, subtotal - (subtotal * discount // 100)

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
        user_id = session['user_id']
        db = get_db()
        items, coupons, subtotal, total = cart_data(db, user_id)
        wallet = db.execute('SELECT balance FROM wallets WHERE user_id = ?', (user_id,)).fetchone()
        return render_template('cart.html', items=items, coupons=coupons, subtotal=subtotal, total=total,
                               balance=wallet['balance'] if wallet else 500)

    @app.post('/cart/add/<int:product_id>')
    @login_required
    def add_to_cart(product_id):
        if product_id > 2**63 - 1:
            abort(404)
        quantity = valid_quantity(request.form.get('quantity', '1'))
        db = get_db()
        db.execute('BEGIN IMMEDIATE')
        if not db.execute('SELECT 1 FROM products WHERE id = ?', (product_id,)).fetchone():
            db.rollback()
            abort(404)
        current = db.execute('SELECT quantity FROM cart_items WHERE user_id = ? AND product_id = ?',
                             (session['user_id'], product_id)).fetchone()
        if current and current['quantity'] + quantity > 99:
            db.rollback()
            abort(400, 'A product cannot exceed 99 items.')
        db.execute('INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?) '
                   'ON CONFLICT(user_id, product_id) DO UPDATE SET quantity = quantity + excluded.quantity',
                   (session['user_id'], product_id, quantity))
        db.commit()
        return redirect(url_for('cart'))

    @app.post('/cart/items/<int:product_id>')
    @login_required
    def change_cart(product_id):
        if product_id > 2**63 - 1:
            abort(404)
        db = get_db()
        if request.form.get('action') == 'remove':
            db.execute('DELETE FROM cart_items WHERE user_id = ? AND product_id = ?', (session['user_id'], product_id))
        elif request.form.get('action') == 'update':
            quantity = valid_quantity(request.form.get('quantity', ''))
            db.execute('UPDATE cart_items SET quantity = ? WHERE user_id = ? AND product_id = ?',
                       (quantity, session['user_id'], product_id))
        else:
            abort(400)
        db.commit()
        return redirect(url_for('cart'))

    @app.post('/cart/coupon')
    @login_required
    def apply_coupon():
        code = request.form.get('code', '').strip().upper()
        if code not in COUPONS:
            abort(400, 'Coupon is not valid.')
        db = get_db()
        db.execute('BEGIN IMMEDIATE')
        if not db.execute('SELECT 1 FROM cart_items WHERE user_id = ?', (session['user_id'],)).fetchone():
            db.rollback()
            abort(400, 'Add an item before applying a coupon.')
        try:
            db.execute('INSERT INTO cart_coupons (user_id, code) VALUES (?, ?)', (session['user_id'], code))
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            abort(400, 'Coupon has already been applied.')
        return redirect(url_for('cart'))

    @app.post('/checkout')
    @login_required
    def checkout():
        user_id = session['user_id']
        db = get_db()
        db.execute('BEGIN IMMEDIATE')
        items, coupons, subtotal, total = cart_data(db, user_id)
        if not items:
            db.rollback()
            abort(400, 'Your cart is empty.')
        db.execute('INSERT OR IGNORE INTO wallets (user_id, balance) VALUES (?, 500)', (user_id,))
        balance = db.execute('SELECT balance FROM wallets WHERE user_id = ?', (user_id,)).fetchone()['balance']
        if total > balance:
            db.rollback()
            abort(400, 'Not enough demo store credit.')
        db.execute('UPDATE wallets SET balance = balance - ? WHERE user_id = ?', (total, user_id))
        cursor = db.execute('INSERT INTO orders (user_id, total) VALUES (?, ?)', (user_id, total))
        order_id = cursor.lastrowid
        db.executemany('INSERT INTO order_items (order_id, name, price, quantity) VALUES (?, ?, ?, ?)',
                       [(order_id, item['name'], item['price'], item['quantity']) for item in items])
        db.execute('DELETE FROM cart_items WHERE user_id = ?', (user_id,))
        db.execute('DELETE FROM cart_coupons WHERE user_id = ?', (user_id,))
        db.commit()
        return redirect(url_for('order_detail', order_id=order_id))

    @app.get('/orders')
    @login_required
    def orders():
        rows = get_db().execute('SELECT id, total FROM orders WHERE user_id = ? ORDER BY id DESC',
                                (session['user_id'],)).fetchall()
        return render_template('orders.html', orders=rows)

    @app.get('/orders/<int:order_id>')
    @login_required
    def order_detail(order_id):
        if order_id > 2**63 - 1:
            abort(404)
        db = get_db()
        order = db.execute('SELECT * FROM orders WHERE id = ? AND user_id = ?', (order_id, session['user_id'])).fetchone()
        if not order:
            abort(404)
        items = db.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,)).fetchall()
        return render_template('order.html', order=order, items=items)
