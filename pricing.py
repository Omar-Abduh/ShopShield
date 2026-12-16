NEWSLETTER_PERCENT = 10
MAX_DISCOUNT = 30


def allocate_discounts(subtotal, rates):
    if any(type(rate) is not int or not 1 <= rate <= 100 for rate in rates.values()):
        raise ValueError('Invalid discount percentage.')
    if sum(rates.values()) > MAX_DISCOUNT:
        raise ValueError(f'Combined discounts cannot exceed {MAX_DISCOUNT}%.')
    # Round once, then give leftover pounds to the largest fractional shares.
    amounts = {code: subtotal * rate // 100 for code, rate in rates.items()}
    remaining = subtotal * sum(rates.values()) // 100 - sum(amounts.values())
    ranked = sorted(rates, key=lambda code: (-(subtotal * rates[code] % 100), code))
    for code in ranked[:remaining]:
        amounts[code] += 1
    return amounts


def cart_data(db, user_id):
    items = db.execute('SELECT products.id, products.name, products.price, products.is_active, products.revision, cart_items.quantity '
                       'FROM cart_items JOIN products ON products.id = cart_items.product_id '
                       'WHERE cart_items.user_id = ? ORDER BY products.name', (user_id,)).fetchall()
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    coupons = db.execute("SELECT cc.rowid AS id, c.code, c.percentage, c.kind, c.revision FROM cart_coupons cc "
                         "LEFT JOIN coupons c ON cc.code=c.code AND c.is_active=1 AND (c.kind='public' "
                         "OR EXISTS (SELECT 1 FROM reward_grants r WHERE r.user_id=cc.user_id "
                         "AND r.code=c.code AND r.redeemed_order_id IS NULL)) "
                         "WHERE cc.user_id=? ORDER BY cc.code", (user_id,)).fetchall()
    rates = {row['code']: row['percentage'] for row in coupons}
    try:
        if any(not item['is_active'] for item in items):
            raise ValueError('Remove unavailable items before checkout.')
        if None in rates:
            raise ValueError('Coupon unavailable. Remove any unavailable coupons before checkout.')
        amounts = allocate_discounts(subtotal, rates)
    except ValueError as error:
        return dict(items=items, subtotal=subtotal, coupons=coupons, error=str(error))
    return dict(items=items, subtotal=subtotal, coupons=coupons, amounts=amounts,
                total=subtotal - sum(amounts.values()), error=None)
