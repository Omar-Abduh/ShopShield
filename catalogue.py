from flask import abort, render_template, request


def register_catalogue(app, get_db):
    @app.get('/')
    def index():
        query = request.args.get('q', '').strip()[:100]
        search = query.replace('!', '!!').replace('%', '!%').replace('_', '!_')
        products = get_db().execute(
            "SELECT * FROM products WHERE is_active=1 AND name LIKE ? ESCAPE '!' ORDER BY name", ('%' + search + '%',)
        ).fetchall()
        return render_template('index.html', products=products, query=query)

    @app.get('/product/<int:product_id>')
    def product(product_id):
        if product_id > 2**63 - 1:
            abort(404)
        item = get_db().execute('SELECT * FROM products WHERE is_active=1 AND id = ?', (product_id,)).fetchone()
        if item is None:
            abort(404)
        return render_template('product.html', product=item)

