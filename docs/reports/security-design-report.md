# ShopShield Security Design Report

- **Course:** CET431 — Software Security
- **Owners:** Yassin & Ziad | **Reviewer:** Kamel (Independent human review pending)
- **Team:** Omar Abduh (Lead/Integration), Yassin (Identity/Accounts), Ziad (Shopping/Business Logic), Kamel (Security Design/Review), Larry (Verification/Evidence)
- **Tested Code Revision:** `9aca67eff57974c961793ad1bdfde9504e306b9b` (code fixes `d6720c9`, Python 3.12.16, Flask 3.1.3, PyOTP 2.9.0, SQLite 3.55.0)

## 1. Executive Summary
ShopShield is a local Python 3.12 / Flask 3.1.3 / SQLite e-commerce web application engineered for CET431 Software Security. Its primary objective is to demonstrate verifiable, defense-in-depth software security controls across authentication, centralized authorization, business-rule integrity, atomic financial transactions, session lifecycle management, and structured security auditing. All products, coupons, 500 EGP initial store-credit balances, and orders are fictional demo data; the application is strictly scoped to a local course environment.

At code/test revision `9aca67e`, ShopShield passes **105/105** automated unit tests locally and in an isolated offline Docker container (`--network none`), passes `pip-audit 2.10.1` with zero known vulnerabilities, and passes live Playwright browser verification across desktop (`1440x900`) and mobile (`375x844`) viewports.

## 2. Project Scope & Functional Requirements
ShopShield implements eight mandatory feature groups (`F01`–`F08`) and one discretionary bonus feature (`B01`):

| ID | Feature | Key Implemented Behavior | Primary Modules |
|---|---|---|---|
| **F01** | Accounts & MFA | Registration, 1h single-use local email confirmation (`#token` fragment), PBKDF2-SHA256 login, 5-attempt/300s IP lockout, optional TOTP MFA with replay counter | `app.py`, `mail_demo.py`, `two_factor.py` |
| **F02** | Catalogue | Active product listing, literal-escaped `LIKE` search (`!` escape), 100-char query bound, 404 on missing/retired/out-of-range IDs | `catalogue.py`, `templates/index.html`, `templates/product.html` |
| **F03** | Cart | Per-account SQLite cart, quantities 1–99, retired-item flagging with remove action | `shop.py`, `templates/cart.html` |
| **F04** | Newsletter & Coupons | DB-backed public coupons (`WELCOME5` 5%, `THANKS10` 10%), single 10% private reward (`NEWS-...`) per confirmed account, 30% combined cap | `newsletter.py`, `pricing.py`, `templates/_newsletter.html` |
| **F05** | Checkout & Receipts | Signed HMAC `review_token`, `BEGIN IMMEDIATE` atomic debit/order/grant redemption, idempotent `checkout_id` retries, immutable owner-scoped receipts | `shop.py`, `pricing.py`, `migrations.py` |
| **F06** | Profile & History | Display name (1–60 trimmed Unicode chars, no control chars), read-only email, recent personal orders | `account.py`, `templates/account.html` |
| **F07** | Admin Management | User disable/restore (self-disablement blocked), product & public coupon CRUD/retire/restore with optimistic `revision` checks | `admin.py`, `access.py`, `templates/admin/*` |
| **F08** | Usability & Reliability | Accessible templates, 375px/1440px responsive layout, strict security headers, Mailpit/Docker recovery | `response_headers.py`, `templates/base.html`, `static/style.css`, `Dockerfile`, `compose.yaml` |
| **B01** | Session Management | Active session listing, honest legacy timestamps, 15-min recent-auth reconfirmation, single-transaction revoke-other-sessions | `sessions.py`, `templates/sessions.html`, `templates/_sessions.html` |

## 3. Security Objectives (CIA) & Protected Assets
- **Confidentiality:** Protect user password hashes (`users.password_hash`), TOTP secrets (`two_factor.secret`), session token digests (`auth_sessions.token_hash`), private newsletter reward codes (`reward_grants.code`), and personal orders/receipts (`orders`, `order_items`, `order_discounts`) from unauthorized disclosure or cross-account access.
- **Integrity:** Protect server-authoritative pricing (`products.price`, `coupons.percentage`), store credit (`wallets.balance`), immutable order snapshots, user roles (`users.role`), active status (`users.is_active`), and audit trail accuracy (`security_events`).
- **Availability:** Protect the application against brute-force login/MFA exhaustion (`login_attempts`, `two_factor.locked_until`), concurrent checkout/issuance races (`BEGIN IMMEDIATE`), and partial database/mail failures via atomic rollbacks and SQLite `.backup` recovery.

## 4. Application Architecture & Trust Boundaries
ShopShield intentionally uses a minimal dependency footprint (`Flask==3.1.3`, `PyOTP==2.9.0`, Python 3.12 `sqlite3`) so every security boundary is directly inspectable.

![ShopShield System Architecture and Trust Boundaries](../architecture/architecture-diagram.png)

### Trust Boundaries
1. **Browser ↔ Flask (`Trust Boundary 1`):** Every HTTP parameter, cookie, header, and form field from the browser is untrusted. `app.py:protect_forms` enforces `hmac.compare_digest` CSRF validation on every `POST`, `response_headers.py` sets strict browser security headers, and `protect_dynamic_pages` enforces `Cache-Control: no-store`.
2. **Flask ↔ SQLite:** All queries use `?` parameter binding; `app.py:get_db` enables `PRAGMA foreign_keys = ON` on every connection; sensitive writes run under `BEGIN IMMEDIATE`.
3. **Flask ↔ Mailpit / Local `.eml` Mailbox:** Confirmation links place the 32-byte URL-safe token in the URL fragment (`/verify-email#<token>`) so tokens never appear in HTTP server access logs, while SQLite stores only the SHA-256 digest.

## 5. Data Flow & State Transitions
![ShopShield Authentication and Checkout Data Flow](../architecture/data-flow-diagram.png)

### Authentication & Session Lifecycle
1. **Registration (`POST /register`):** Validates email length (`<= 254`) and format, enforces 10–128 char passwords, hashes with `pbkdf2:sha256`, and writes a 1-hour confirmation token inside a transaction that rolls back if mailbox delivery raises `OSError`.
2. **Confirmation (`POST /verify-email`):** Atomically marks `confirmed = 1`, clears `token_hash`, and deletes prior `auth_sessions` for that user.
3. **Login & MFA (`POST /login`, `/two-factor/verify`):** Enforces 5-failure/300s IP lockout. If `two_factor.enabled = 1`, issues a 5-minute server-side challenge in `challenges` without granting any shop session until a non-replayed TOTP code (`counter > last_counter`) is verified.
4. **Session Validation (`validate_login_session`):** Runs on every request via `access.py:resolve_user`, checking `users.is_active = 1`, `email_verifications.confirmed = 1`, and `auth_sessions.expires_at > now` (8-hour lifetime).

## 6. Threat Model: STRIDE & DREAD Prioritization

### STRIDE Analysis
| Category | Threat Scenario | Affected Asset | Implemented Defense | Code Reference |
|---|---|---|---|---|
| **Spoofing** | Reusing stolen/logged-out cookie; swapping `user_id` during MFA | `auth_sessions`, `challenges` | SHA-256 session digests, 8h expiry, server-bound MFA challenge, logout & B01 revocation | `access.py`, `two_factor.py`, `sessions.py` |
| **Tampering** | Client-modified price or stale quote; SQL injection; race condition | `orders`, `wallets`, `products` | Server-side `pricing.py`, HMAC `review_token`, `BEGIN IMMEDIATE`, `?` SQL parameters | `shop.py`, `pricing.py`, `catalogue.py` |
| **Repudiation** | Unlogged admin/checkout/session actions or ambiguous counts | `security_events` | Allowlisted `events.py` with `correlation_id`, single-denial `audit_denials`, typed `affected_count` | `events.py`, `app.py`, `migrations.py` |
| **Info Disclosure** | Cross-user receipt/reward IDOR; stored/reflected XSS; hash/token leak | `orders`, `reward_grants`, HTML | Owner predicates (`AND user_id=?`), Jinja2 escaping + CSP, masked `'Newsletter reward'`, no hashes in HTML/logs | `shop.py`, `response_headers.py`, `sessions.py` |
| **Denial of Service** | Password/MFA brute force; concurrent checkout double-spend | `login_attempts`, `wallets` | 5-attempt/300s IP & MFA lockouts, `BEGIN IMMEDIATE` serialization, bounded inputs | `app.py`, `two_factor.py`, `admin.py` |
| **Elevation of Privilege** | Customer accessing `/admin`; self-disablement; form mass-assignment | `users.role`, `admin.py` | `@admin_required` live DB check, explicit column allowlists, self-disablement 403 | `access.py`, `account.py`, `admin.py` |

### DREAD Prioritization (1–10 Scale)
| Risk | Damage | Reproducibility | Exploitability | Affected Users | Discoverability | Average |
|---|---|---|---|---|---|---|
| 1. Client-side price/total tampering | 9 | 9 | 9 | 9 | 8 | **8.8** |
| 2. Cross-account IDOR (orders/rewards) | 8 | 8 | 8 | 7 | 8 | **7.8** |
| 3. CSRF on state-changing routes | 7 | 7 | 7 | 8 | 7 | **7.2** |
| 4. Session hijacking / lingering sessions | 8 | 6 | 6 | 7 | 7 | **6.8** |
| 5. Unencrypted TOTP seed in local SQLite | 6 | 3 | 3 | 5 | 4 | **4.2** |

**DREAD Score Rationale & Control Verification:**
1. **Client-side price/total tampering (Avg 8.8):** Direct financial integrity impact and trivial to attempt via form modification; mitigated by `pricing.py` server-side calculation and HMAC `review_token` (`test_checkout.py`).
2. **Cross-account IDOR on orders & rewards (Avg 7.8):** Exposes private order/reward data by changing URL or coupon code; mitigated by `WHERE id=? AND user_id=?` and owner-bound `reward_grants` (`test_checkout.py`, `test_newsletter.py`).
3. **CSRF on state-changing routes (Avg 7.2):** Any authenticated user could be tricked into unintended mutations; mitigated by `protect_forms` `hmac.compare_digest` check (`test_csrf_input.py`, `test_sessions.py`).
4. **Session hijacking / lingering sessions (Avg 6.8):** Mitigated by `HttpOnly`, `SameSite=Lax`, 8-hour expiry, live `is_active`/`role` checks, and B01 `revoke_other_sessions` (`test_sessions.py`).
5. **Unencrypted TOTP seed in local SQLite (Avg 4.2):** Requires host or database file compromise; accepted residual risk for local demo, mitigated operationally by private DB/backup permissions.

## 7. Authorization Design (Lab 7 Decision Matrix)
ShopShield maps policy decisions across four active models and documents two absent models:
- **RBAC:** `users.role` (`customer` / `admin`) enforced by `@admin_required`.
- **ABAC:** `is_active=1`, `confirmed=1`, `expires_at > now`, and `last_verified_at` recency (`RECENT_AUTH_WINDOW = 900`s in `sessions.py`).
- **PBAC:** Centralized `@login_required` and `@admin_required` decorators in `access.py` re-evaluating policy on every request and under `BEGIN IMMEDIATE` on POST.
- **ReBAC:** Ownership predicates (`WHERE id = ? AND user_id = ?`) on orders, cart, profile, rewards, and sessions. Admins have **no** override to read customer receipts.
- **DAC / MAC:** Explicitly absent (no user-to-user delegation or classification clearance labels).

| Action / Route | Guest | Pending MFA | Customer A | Customer B | Disabled | Active Admin |
|---|---|---|---|---|---|---|
| `GET /`, `/product/<id>` (active) | 200 | 200 | 200 | 200 | 200 (public) | 200 |
| `GET /account`, `/cart`, `/orders`, `/account/sessions` | 302 | 302 | 200 (Own) | 200 (Own) | 302 | 200 (Own) |
| `GET /orders/<A_order_id>` | 302 | 302 | 200 | 404 | 302 | 404 |
| `POST /account/sessions/revoke-others` | 302 | 302 | 302/400 (Own) | 302/400 (Own) | 400/302 | 302/400 (Own) |
| `GET/POST /admin*` | 302 | 302 | 403 | 403 | 302/400 | 200/302 |
| `POST /admin/users/<self>/status` | 302 | 302 | 403 | 403 | 302/400 | 403 (blocked) |

## 8. Database Design, Business-Rule & Transaction Integrity
- **Ordered Migrations (`migrations.py`):** Upgrades Phase 1 (`user_version=0`) → Phase 2 (`user_version=1`) → `user_version=2` inside `init_db()`'s transaction. Version 2 adds `security_events.affected_count INTEGER CHECK(affected_count IS NULL OR affected_count >= 0)` while preserving historical v1 rows (`affected_count = NULL`).
- **Whole-EGP Pricing (`pricing.py`):** Server-authoritative `cart_data` enforces quantities 1–99, active product/coupon status, 30% combined cap, single floor rounding (`subtotal * sum(rates) // 100`), and deterministic largest-remainder pound allocation.
- **Atomic Checkout (`shop.py:purchase`):** Runs under `BEGIN IMMEDIATE`, checks `orders(user_id, checkout_id)` idempotency, verifies HMAC `review_token`, debits `wallets` only when `balance >= total`, inserts immutable `orders`/`order_items`/`order_discounts`, marks `reward_grants` redeemed once, clears only the current user's cart, and commits once.

## 9. Session Management (B01), Auditing & Failure Recovery
- **B01 Session Management (`sessions.py`):** `GET /account/sessions` lists only active unexpired sessions (`expires_at > now`) for `g.user['id']`, marks the current session server-side via `hmac.compare_digest`, displays UTC timestamps or `'Unknown (legacy session)'`, and never exposes `token_hash`. `POST /account/sessions/revoke-others` requires CSRF, explicit `confirm=yes`, and recent authentication (`now - last_verified_at <= 900`); when stale, it requires password (and enrolled TOTP) reconfirmation before deleting `WHERE user_id = ? AND token_hash <> ? AND expires_at > ?` in one transaction.
- **Audit Semantics (`events.py`, `app.py:audit_denials`):** `ENDPOINT_ACTIONS` maps `revoke_other_sessions` → `sessions_revoke_others` so every denial path (invalid CSRF, missing confirm, wrong password, wrong/reused MFA, 429 lockout) records **exactly one** `denied` event without duplicate generic `access` events. Success records `target_id=uid` and `affected_count=deleted` separately.
- **Failure Recovery:** Mailpit `OSError` rolls back new registrations; interrupted migrations/checkouts roll back atomically; SQLite `.backup` API restoration is verified.

## 10. Course & Evidence Coverage Summary
Every lecture (`L01`–`L09`), laboratory (`Lab 1`–`Lab 9`, noting `Lab 6` was not published in the LMS), and paired demonstration (`A01`–`A06`) is mapped in `docs/evidence/course-coverage.md` and `docs/evidence/traceability-matrix.md`.

| Course Topic | ShopShield Control / Artifact | Verification / Evidence |
|---|---|---|
| **L01–L03** Objectives, Threat Model, Design Principles | CIA goals, STRIDE/DREAD, least privilege, atomic rollback | `docs/architecture/threat-model.md`, `test_migrations.py`, `test_checkout.py` |
| **L04–L05** Auth, Credentials & MFA | PBKDF2-SHA256, 1h `#token`, 5-attempt lockout, TOTP, isolated Labs 4/5 | `test_app.py`, `test_email_confirmation.py`, `test_two_factor.py`, `test_identity_labs.py` |
| **L06–L07** Cross-Topic & Authorization Models | RBAC, ABAC, PBAC, ReBAC mapped; DAC/MAC documented absent | `docs/architecture/authorization-matrix.md`, `test_access.py`, `test_admin.py` |
| **L08** Sessions & Identity Protocols | 8h server sessions, `HttpOnly`/`SameSite=Lax`/`Secure`, B01 revocation, Lab 8 mock SSO | `test_logout_revocation.py`, `test_sessions.py`, `test_identity_labs.py` |
| **L09** Verification & Evidence | `unittest` (105 tests), offline Docker, `pip-audit`, `bandit` triage, Playwright B01 | `docs/execution/VERIFICATION.md`, `docs/evidence/B01/` |

## 11. Verification Summary, Limitations & Conclusion
- **Verification:** **105/105** unit tests pass locally (`Python 3.12.16`), on a clean `git archive` of `9aca67e`, and in offline Docker (`--network none`). `pip-audit 2.10.1` reports 0 vulnerabilities; `bandit 1.9.4` reports 2 Medium `B608` false positives in `admin.py` (triaged). Live Playwright Chromium `141.0.7390.37` verified B01 (password-only and enrolled-MFA stale reauth) at `1440x900` and `375x844`.
- **Limitations:** Local demo only; unencrypted TOTP seeds in SQLite; Labs 4/5/8 are isolated simulations (`test_identity_labs.py`); OWASP ZAP passive scan, physical mobile devices, remote CI run (blocked by push hold), and genuine human timed assessment (Phase 13) remain pending.
- **References:** Flask 3.1.3 docs, Python `sqlite3` docs, Werkzeug security docs, PyOTP docs, RFC 6238, NIST SP 800-63B, CET431 Lectures 1–9 & Labs 1–9.

## 12. Appendix: Database Schema Summary (Version 2)
| Table | Key Columns & Constraints | Security Purpose |
|---|---|---|
| `users` | `id`, `email` (UNIQUE), `password_hash`, `display_name`, `is_active` (0/1), `role` (`customer`/`admin`) | Identity, PBKDF2-SHA256 credentials, active & role enforcement |
| `email_verifications` | `user_id` (PK), `token_hash` (UNIQUE), `expires_at`, `confirmed` | Single-use 1h email confirmation |
| `auth_sessions` | `token_hash` (PK), `user_id`, `expires_at`, `created_at`, `last_verified_at` | 8h server sessions, B01 listing & 15m reauthentication |
| `two_factor` & `challenges` | `user_id`, `secret`, `enabled`, `last_counter`, `failures`, `locked_until` | Replay-protected TOTP & 5-min server-bound MFA challenges |
| `products`, `coupons`, `cart_*` | `is_active`, `revision` (>0), `percentage` (1–100), `kind` (`public`/`private`) | Optimistic concurrency & server-authoritative pricing |
| `wallets`, `orders`, `order_*`, `reward_grants` | `balance`, `checkout_id` (UNIQUE), `redeemed_order_id` (UNIQUE) | Atomic debit, idempotent checkout, immutable receipts, 1 grant/account |
| `security_events` | `occurred_at`, `actor_id`, `action`, `target_id`, `affected_count` (>=0 or NULL), `outcome`, `correlation_id` | Redacted allowlisted audit trail (v2 schema) |
