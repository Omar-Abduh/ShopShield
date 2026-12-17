# ShopShield Architecture

## Overview
ShopShield is a local Python/Flask e-commerce web application built for CET431 (Software Security). It is intentionally designed with a minimal dependency footprint (`Flask==3.1.3`, `PyOTP==2.9.0`, Python 3.12 standard library `sqlite3`, `hmac`, `hashlib`, `secrets`, `smtplib`) so that every security control is inspectable and verifiable.

## Architecture Diagram

```mermaid
flowchart LR
    B["Browser (Untrusted Client)"] -->|"HTTPS / Local HTTP\nCookies (HttpOnly, SameSite=Lax) + CSRF"| F["Flask Application (app.py)"]
    subgraph Trusted["Server Trust Boundary (Docker / Local Host)"]
        F --> A["Access Policy (access.py)\nlogin_required / admin_required"]
        F --> E["Security Events (events.py)"]
        F --> M["Modules\ncatalogue.py · shop.py · pricing.py\naccount.py · newsletter.py · admin.py\ntwo_factor.py · sessions.py"]
        A --> DB[("SQLite Database\ninstance/shopshield.sqlite\nPRAGMA foreign_keys=ON")]
        M --> DB
        E --> DB
        F --> MD["Mail Delivery (mail_demo.py)"]
    end
    MD -->|"SMTP :1025 (Compose)"| MP["Mailpit Demo Mailbox (:8025)"]
    MD -->|"Local fallback"| EML["instance/mailbox/*.eml (0600)"]
```

## Module Responsibilities

| Module | Owner | Responsibility |
|---|---|---|
| `app.py` | Omar | App factory (`create_app`), CLI (`init-db`, `promote-admin`), CSRF (`protect_forms`), session validation (`validate_login_session`), denial auditing (`audit_denials`), registration, email confirmation, login, logout |
| `migrations.py` | Omar | Transactional schema upgrades from Phase 1 (`user_version = 0`) to Phase 2 (`user_version = 1`) |
| `access.py` | Omar | Centralized identity resolution (`resolve_user`), `@login_required`, `@admin_required`, `set_active` |
| `events.py` | Omar | Allowlisted security event logging (`security_events` table) with correlation IDs and zero secret fields |
| `response_headers.py` | Omar / Ziad | CSP, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP/CORP/COEP, error pages |
| `catalogue.py` | Ziad | Active product listing, literal-escaped `LIKE` search, product detail |
| `pricing.py` | Ziad | Authoritative whole-EGP cart calculation, 30% combined cap, deterministic largest-remainder allocation |
| `shop.py` | Ziad / Omar | Cart CRUD, coupon application/removal, signed cart review token, atomic `BEGIN IMMEDIATE` checkout, idempotent retries, owner-scoped receipts |
| `newsletter.py` | Ziad | Single-subscription, single-private-reward issuance (`NEWS-...`) |
| `account.py` | Yassin | Profile display-name management (1–60 chars, Unicode, no control chars) and recent orders |
| `two_factor.py` | Yassin | Optional TOTP setup, replay-protected verification, challenge binding, 5-attempt lockout |
| `sessions.py` | Yassin | Bonus B01: Active session listing, legacy timestamp handling, recent-auth reconfirmation, revoke-other-sessions |
| `admin.py` | Omar | User disable/restore, product & public coupon CRUD/retire/restore with optimistic `revision` checks |
| `mail_demo.py` | Yassin / Omar | Local `.eml` or Mailpit SMTP confirmation link delivery |

## Trust Boundaries & Deployment Notes
1. **Browser ↔ Flask:** All browser inputs (query strings, form fields, cookies, headers) are untrusted. `protect_forms` enforces CSRF on all POSTs; `response_headers.py` sets strict security headers; `Cache-Control: no-store` protects dynamic responses.
2. **Flask ↔ SQLite:** Parameterized queries (`?`) prevent SQL injection; `PRAGMA foreign_keys = ON` is set per connection; `BEGIN IMMEDIATE` serializes sensitive writes.
3. **Flask ↔ Mailpit / Local Mailbox:** Confirmation tokens are sent as URL fragments (`/verify-email#<token>`) so tokens are not logged in server access logs; only SHA-256 token digests are stored in SQLite.
4. **Known Limitation:** TOTP seeds in `two_factor.secret` are stored unencrypted in SQLite for local demo simplicity; database files and backups must be kept private.
