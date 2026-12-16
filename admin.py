import re

from flask import abort, flash, redirect, render_template, request, url_for

from access import admin_required, set_active
from events import record
from pricing import MAX_DISCOUNT


def positive(field, maximum):
    value = request.form.get(field, '')
    if not re.fullmatch(r'[0-9]{1,19}', value) or not 1 <= int(value) <= maximum:
        abort(400, f'Enter a {field} between 1 and {maximum}.')
    return int(value)


def product_fields():
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    if not 1 <= len(name) <= 100 or not 1 <= len(description) <= 500:
        abort(400, 'Enter a name up to 100 characters and a description up to 500.')
    return name, description, positive('price', 1000000)


def register_admin(app, get_db):
    @app.get('/admin')
    @admin_required
    def admin():
        return render_template('admin/index.html')

    @app.get('/admin/users')
    @admin_required
    def admin_users():
        users = get_db().execute('SELECT id,email,role,is_active FROM users ORDER BY id')
        return render_template('admin/users.html', users=users)

    @app.post('/admin/users/<int:uid>/status')
    @admin_required
    def admin_status(uid):
        if uid > 2**63 - 1:
            abort(404)
        active = request.form.get('active')
        if active not in ('0', '1') or request.form.get('confirm') != 'yes':
            abort(400, 'Confirm the account status change.')
        set_active(get_db(), uid, active == '1')
        flash('Account status saved.')
        return redirect(url_for('admin_users'))

    @app.get('/admin/products')
    @admin_required
    def admin_products():
        return render_template('admin/manage.html', products=True,
                               rows=get_db().execute('SELECT * FROM products ORDER BY id DESC'))

    @app.get('/admin/coupons')
    @admin_required
    def admin_coupons():
        rows = get_db().execute("SELECT rowid AS id,* FROM coupons WHERE kind='public' ORDER BY code")
        return render_template('admin/manage.html', products=False, rows=rows, cap=MAX_DISCOUNT)

    def saved(kind, item_id):
        record(get_db(), kind, 'success', item_id)
        flash('Product saved.' if kind == 'product' else 'Public coupon saved.')
        return redirect(url_for('admin_' + kind + 's'))

    @app.post('/admin/products/create')
    @admin_required
    def create_product():
        cursor = get_db().execute('INSERT INTO products(name,description,price) VALUES (?,?,?)', product_fields())
        return saved('product', cursor.lastrowid)

    @app.post('/admin/coupons/create')
    @admin_required
    def create_coupon():
        code = request.form.get('code', '').strip().upper()
        if not re.fullmatch('[A-Z0-9_-]{1,30}', code) or code.startswith('NEWS-'):
            abort(400, 'Use letters, digits, underscores or hyphens. NEWS- is reserved.')
        cursor = get_db().execute("INSERT INTO coupons(code,percentage,kind) VALUES (?,?,'public') "
                                  "ON CONFLICT(code) DO NOTHING", (code, positive('percentage', MAX_DISCOUNT)))
        if not cursor.rowcount:
            abort(400, 'That coupon code is already in use.')
        return saved('coupon', cursor.lastrowid)

    @app.post('/admin/<any(products,coupons):section>/<int:item_id>/<any(edit,retire,restore):action>')
    @admin_required
    def manage_item(section, item_id, action):
        if item_id > 2**63 - 1:
            abort(404)
        db = get_db()
        products = section == 'products'
        table = 'products' if products else 'coupons'
        where = 'id=?' if products else "rowid=? AND kind='public'"
        row = db.execute(f'SELECT revision FROM {table} WHERE {where}', (item_id,)).fetchone()
        if not row:
            abort(404)
        if row['revision'] != positive('revision', 2**63 - 1):
            abort(409, 'Another change was saved. Reload before editing.')
        if action != 'edit':
            fields, values = 'is_active=?', (action == 'restore',)
        elif products:
            fields, values = 'name=?, description=?, price=?', product_fields()
        else:
            fields, values = 'percentage=?', (positive('percentage', MAX_DISCOUNT),)
        db.execute(f'UPDATE {table} SET {fields}, revision=revision+1 WHERE {where}', (*values, item_id))
        return saved('product' if products else 'coupon', item_id)
