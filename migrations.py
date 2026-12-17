def upgrade(db):
    """Run inside init_db's write transaction. Phase 1 used user_version 0."""
    version = db.execute('PRAGMA user_version').fetchone()[0]
    if version > 2:
        raise RuntimeError('Database requires a newer version of ShopShield.')
    if version == 2:
        return

    if version < 1:
        active = 'is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1))'
        revision = 'revision INTEGER NOT NULL DEFAULT 1 CHECK(revision > 0)'
        additions = {
            'users': ['display_name TEXT', active,
                      "role TEXT NOT NULL DEFAULT 'customer' CHECK(role IN ('customer','admin'))"],
            'products': [active, revision],
            'auth_sessions': ['created_at INTEGER', 'last_verified_at INTEGER'],
            'orders': ['checkout_id TEXT'],
        }
        for table, definitions in additions.items():
            columns = {row[1] for row in db.execute(f'PRAGMA table_info({table})')}
            for definition in definitions:
                if definition.split()[0] not in columns:
                    db.execute(f'ALTER TABLE {table} ADD COLUMN {definition}')

        db.execute('CREATE UNIQUE INDEX orders_checkout_id ON orders(checkout_id)')
        db.execute(f"""CREATE TABLE coupons (
            code TEXT PRIMARY KEY NOT NULL CHECK(code <> '' AND code = upper(trim(code))),
            percentage INTEGER NOT NULL CHECK(typeof(percentage)='integer' AND percentage BETWEEN 1 AND 100),
            kind TEXT NOT NULL CHECK(kind IN ('public','private')), {active}, {revision}
        )""")
        db.executemany("INSERT INTO coupons(code,percentage,kind) VALUES (?,?,'public')",
                       [('WELCOME5', 5), ('THANKS10', 10)])
        db.execute("""CREATE TABLE newsletter_subscriptions (
            user_id INTEGER PRIMARY KEY REFERENCES users(id), subscribed_at INTEGER NOT NULL
        )""")
        db.execute("""CREATE TABLE reward_grants (
            user_id INTEGER PRIMARY KEY REFERENCES newsletter_subscriptions(user_id),
            code TEXT NOT NULL UNIQUE REFERENCES coupons(code), issued_at INTEGER NOT NULL,
            redeemed_order_id INTEGER UNIQUE REFERENCES orders(id)
        )""")
        db.execute("""CREATE TABLE order_discounts (
            order_id INTEGER NOT NULL REFERENCES orders(id), code_label TEXT NOT NULL,
            percentage INTEGER NOT NULL CHECK(percentage BETWEEN 1 AND 100),
            amount INTEGER NOT NULL CHECK(amount >= 0), PRIMARY KEY(order_id, code_label)
        )""")
        db.execute("""CREATE TABLE security_events (
            id INTEGER PRIMARY KEY, occurred_at INTEGER NOT NULL, actor_id INTEGER,
            action TEXT NOT NULL, target_id INTEGER, outcome TEXT NOT NULL, correlation_id TEXT NOT NULL
        )""")
        db.execute('PRAGMA user_version = 1')

    if version < 2:
        columns = {row[1] for row in db.execute('PRAGMA table_info(security_events)')}
        if 'affected_count' not in columns:
            db.execute('ALTER TABLE security_events ADD COLUMN affected_count INTEGER '
                       'CHECK(affected_count IS NULL OR affected_count >= 0)')
        db.execute('PRAGMA user_version = 2')
