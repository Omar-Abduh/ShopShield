# ShopShield Threat Model (STRIDE & DREAD)

## 1. Assets & Stakeholders
- **Assets:** User credentials (`password_hash`), TOTP secrets (`two_factor.secret`), session tokens & digests (`auth_sessions`), store credit (`wallets.balance`), order & discount snapshots (`orders`, `order_items`, `order_discounts`), private newsletter reward codes (`reward_grants`), product/coupon catalog integrity, and security event logs (`security_events`).
- **Stakeholders:** Customers (Alice, Bob), Administrators, Course Evaluators / Red Team (Kamel, Larry), Development Team (Omar, Yassin, Ziad).

## 2. Entry Points & Trust Boundaries
- **Browser → Flask:** `POST /register`, `GET/POST /verify-email`, `POST /login`, `GET/POST /two-factor/*`, `GET/POST /account*`, `GET /`, `GET /product/<id>`, `GET/POST /cart*`, `POST /checkout`, `GET /orders*`, `GET/POST /admin*`, `POST /logout`.
- **Flask → SQLite:** Parameterized SQL queries, `PRAGMA foreign_keys = ON`, `BEGIN IMMEDIATE` write locks.
- **Flask → Mailpit / Local `.eml`:** Confirmation links with token in URL fragment (`#token`).

## 3. STRIDE Analysis

| Category | Threat Example | Affected Asset | Implemented Control | Reference |
|---|---|---|---|---|
| **S**poofing | Stolen session cookie reuse; MFA user-ID swap | `auth_sessions`, `two_factor` | SHA-256 session digests, 8h expiry, logout/disable revocation, server-bound MFA challenge | `access.py`, `two_factor.py`, `sessions.py` |
| **T**ampering | Client-modified product price or stale quote; SQL injection | `orders`, `wallets`, `products` | Server-side `pricing.py`, HMAC cart review token, `BEGIN IMMEDIATE`, parameterized SQL | `shop.py`, `pricing.py`, `catalogue.py` |
| **R**epudiation | Unlogged admin or checkout actions | `security_events` | Allowlisted `events.py` logging with `correlation_id` and opaque `actor_id`/`target_id` | `events.py`, `app.py:audit_denials` |
| **I**nformation Disclosure | Cross-customer receipt/reward access; XSS; token leakage in URLs/logs | `orders`, `reward_grants`, `security_events` | Owner-scoped queries (`AND user_id=?`), Jinja2 escaping + CSP, `#token` fragment, event redaction | `shop.py`, `response_headers.py`, `mail_demo.py` |
| **D**enial of Service | Login/MFA brute force; concurrent checkout race | `login_attempts`, `wallets` | 5-attempt/300s IP & MFA lockouts, `BEGIN IMMEDIATE` serialization, bounded input lengths | `app.py`, `two_factor.py`, `admin.py` |
| **E**levation of Privilege | Customer accessing `/admin`; self-disablement; form mass-assignment | `users.role`, `admin.py` | `@admin_required` with live DB role check, explicit column allowlists, self-disable guard | `access.py`, `account.py`, `admin.py` |

## 4. DREAD Prioritization (1–10 scale, explained)

| Risk | D | R | E | A | D | Avg | Rationale & Mitigation |
|---|---|---|---|---|---|---|---|
| Client-side price/total tampering | 9 | 9 | 9 | 9 | 8 | **8.8** | Mitigated by server-side `pricing.py`, HMAC `review_token`, and `BEGIN IMMEDIATE` recalculation. |
| Broken object-level authorization (IDOR on orders/rewards) | 8 | 8 | 8 | 7 | 8 | **7.8** | Mitigated by `WHERE id=? AND user_id=?` and owner-bound `reward_grants`. |
| Session hijacking / stale privilege retention | 8 | 6 | 6 | 7 | 7 | **6.8** | Mitigated by `HttpOnly`/`SameSite=Lax`, 8h expiry, live DB role/active check, and B01 session revocation. |
| CSRF on state-changing routes | 7 | 7 | 7 | 8 | 7 | **7.2** | Mitigated by `hmac.compare_digest` CSRF token check on every POST (`protect_forms`). |
| Unencrypted TOTP secret in local SQLite | 6 | 3 | 3 | 5 | 4 | **4.2** | Residual risk accepted for local demo; mitigated operationally by private DB/backup permissions. |

## 5. Residual Risks & Recovery Procedures
- **Residual Risks:** (1) `two_factor.secret` is stored without application-level encryption in SQLite; (2) IP-based `login_attempts` can affect users behind a shared NAT; (3) Local HTTP demo omits `Secure` cookie flag unless `SHOPSHIELD_PUBLIC_URL` starts with `https://`; (4) No self-service password/MFA recovery flow.
- **Recovery Procedures:** Stop writers, back up `instance/shopshield.sqlite` using SQLite's `.backup` API before upgrades, run `flask --app 'app:create_app' init-db`, and verify `PRAGMA user_version` and row counts. On Mailpit outage, registration rolls back cleanly without creating duplicate accounts.
