# ShopShield Data Flow & State Transitions

## 1. End-to-End Data Flow Diagram

```mermaid
flowchart TD
    User(["Customer / Admin Browser"]) -->|"1. GET / POST + Session Cookie"| App["Flask App (before_request)"]
    App -->|"2. resolve_user(db)"| DB[("SQLite")]
    App -->|"3. protect_forms() CSRF check"| Route["Route Handler"]
    Route -->|"4. Parameterized SQL / BEGIN IMMEDIATE"| DB
    Route -->|"5. record(db, action, outcome)"| DB
    Route -->|"6. Escaped Jinja2 HTML + Security Headers"| User
    App -->|"Registration / Re-confirmation"| Mail["mail_demo.py"]
    Mail -->|"SMTP :1025 or 0600 .eml"| Mailbox["Mailpit / instance/mailbox"]
```

## 2. Authentication State Transitions

```mermaid
stateDiagram-v2
    [*] --> Anonymous
    Anonymous --> Unconfirmed: "POST /register (PBKDF2 hash + token hash)"
    Unconfirmed --> Confirmed: "POST /verify-email (1h expiry, single-use)"
    Confirmed --> PendingMFA: "POST /login (if 2FA enabled; challenge 5m)"
    Confirmed --> Authenticated: "POST /login (if 2FA disabled; 8h session)"
    PendingMFA --> Authenticated: "POST /two-factor/verify (TOTP + replay check)"
    PendingMFA --> Anonymous: "POST /logout or expired/locked"
    Authenticated --> Anonymous: "POST /logout / expired / disabled / revoked"
```

## 3. Checkout Transaction Boundary (`shop.py:purchase`)

1. `@login_required` acquires `BEGIN IMMEDIATE` and re-verifies `resolve_user(db)` (active, confirmed, valid unexpired session).
2. Check idempotency: `SELECT id FROM orders WHERE user_id=? AND checkout_id=?` — if found, redirect to the existing owned receipt without charging again.
3. Recompute authoritative quote via `cart_data(db, user_id)` from live `products`, `coupons`, `reward_grants`, and `cart_items`.
4. Verify `review` HMAC token against `(nonce, user_id, items, coupons, total)`. Any price, quantity, or coupon change returns HTTP 409 with the updated cart.
5. Ensure wallet row exists (`INSERT OR IGNORE ... 500`), then atomically debit `UPDATE wallets SET balance = balance - ? WHERE user_id = ? AND balance >= ?` (`rowcount == 1`).
6. Insert `orders`, `order_discounts` (masking private `NEWS-` codes as `'Newsletter reward'`), and `order_items` snapshots.
7. Atomically mark private grant redeemed (`WHERE user_id=? AND code=? AND redeemed_order_id IS NULL`, `rowcount == 1`).
8. Clear only the current user's `cart_items` and `cart_coupons`, record `'checkout'` event, and `db.commit()`. Any `sqlite3.DatabaseError` or validation failure rolls back the entire transaction.
