CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL,
    display_name TEXT,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
    role TEXT NOT NULL DEFAULT 'customer' CHECK(role IN ('customer','admin'))
);
CREATE TABLE IF NOT EXISTS email_verifications (
    user_id INTEGER PRIMARY KEY, token_hash TEXT UNIQUE, expires_at INTEGER NOT NULL,
    confirmed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS auth_sessions (
    token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires_at INTEGER NOT NULL,
    created_at INTEGER, last_verified_at INTEGER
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
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, total INTEGER NOT NULL, checkout_id TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS orders_checkout_id ON orders(checkout_id);
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, name TEXT NOT NULL,
    price INTEGER NOT NULL, quantity INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL, price INTEGER NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
    revision INTEGER NOT NULL DEFAULT 1 CHECK(revision > 0)
);
CREATE TABLE IF NOT EXISTS coupons (
    code TEXT PRIMARY KEY NOT NULL CHECK(code <> '' AND code = upper(trim(code))),
    percentage INTEGER NOT NULL CHECK(typeof(percentage)='integer' AND percentage BETWEEN 1 AND 100),
    kind TEXT NOT NULL CHECK(kind IN ('public','private')),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
    revision INTEGER NOT NULL DEFAULT 1 CHECK(revision > 0)
);
CREATE TABLE IF NOT EXISTS newsletter_subscriptions (
    user_id INTEGER PRIMARY KEY REFERENCES users(id), subscribed_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS reward_grants (
    user_id INTEGER PRIMARY KEY REFERENCES newsletter_subscriptions(user_id),
    code TEXT NOT NULL UNIQUE REFERENCES coupons(code), issued_at INTEGER NOT NULL,
    redeemed_order_id INTEGER UNIQUE REFERENCES orders(id)
);
CREATE TABLE IF NOT EXISTS order_discounts (
    order_id INTEGER NOT NULL REFERENCES orders(id), code_label TEXT NOT NULL,
    percentage INTEGER NOT NULL CHECK(percentage BETWEEN 1 AND 100),
    amount INTEGER NOT NULL CHECK(amount >= 0), PRIMARY KEY(order_id, code_label)
);
CREATE TABLE IF NOT EXISTS security_events (
    id INTEGER PRIMARY KEY, occurred_at INTEGER NOT NULL, actor_id INTEGER,
    action TEXT NOT NULL, target_id INTEGER, outcome TEXT NOT NULL, correlation_id TEXT NOT NULL
);
PRAGMA user_version = 1;
