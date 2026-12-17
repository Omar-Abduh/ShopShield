# ShopShield Security Design Report

- **Course:** CET431 — Software Security
- **Owners:** Yassin & Ziad | **Reviewer:** Kamel
- **Team:** Omar Abduh (Lead/Integration), Yassin (Identity/Accounts), Ziad (Shopping/Business Logic), Kamel (Security Design/Review), Larry (Verification/Evidence)

## 1. Executive Summary
ShopShield is a local Python 3.12 / Flask 3.1.3 / SQLite e-commerce application built to demonstrate defensive software security engineering across authentication, authorization, business-rule integrity, atomic transactions, and auditability. All monetary values use whole EGP with fictional 500 EGP store credit.

## 2. Project Scope & Functional Requirements
- **F01 Accounts:** Registration, 1h single-use local email confirmation, PBKDF2-SHA256 login, 5-attempt lockout, optional TOTP MFA.
- **F02 Catalogue:** Active product listing, literal-escaped `LIKE` search, bounded product IDs.
- **F03 Cart:** Per-account SQLite cart, quantities 1–99, retired-item detection.
- **F04 Newsletter & Coupons:** DB-backed public coupons (`WELCOME5` 5%, `THANKS10` 10%), single 10% private newsletter reward (`NEWS-...`), 30% combined cap.
- **F05 Checkout:** Signed cart review, `BEGIN IMMEDIATE` atomic debit/order/grant redemption, idempotent retries, immutable receipts.
- **F06 Profile:** Display name (1–60 Unicode chars, trimmed, no control chars), read-only email, private order history.
- **F07 Admin:** User disable/restore (self-disablement blocked), product and public coupon CRUD/retire/restore with optimistic `revision` checks.
- **F08 Usability:** Accessible templates, 375 px / 1440 px responsive layout, strict security headers, Mailpit/Docker recovery.
- **B01 Session Management (Bonus):** Active session listing, honest legacy timestamps, recent-auth reconfirmation, revoke-other-sessions.

## 3. Security Requirements & Architecture
See [Architecture](../architecture/architecture.md) and [Data Flow](../architecture/data-flow.md) for the full component diagram, data-flow diagram, and state transitions. Key trust boundaries separate the untrusted browser from Flask, Flask from SQLite (`PRAGMA foreign_keys = ON`, parameterized queries), and Flask from Mailpit/local `.eml` files.

## 4. Threat Model (STRIDE & DREAD)
See [Threat Model](../architecture/threat-model.md) for the full STRIDE table and DREAD ratings (highest risks: client-side price tampering 8.8, IDOR 7.8, CSRF 7.2, session hijacking 6.8; accepted local-demo risk: unencrypted TOTP seed in SQLite 4.2).

## 5. Authentication, Authorization & Session Design
- **Authentication (`app.py`, `two_factor.py`):** PBKDF2-SHA256 hashing, 10–128 char passwords, generic login failures, 5-failure/300s IP lockout, server-bound 5-minute MFA challenges with replay-protected `last_counter`.
- **Authorization (`access.py`, `docs/architecture/authorization-matrix.md`):** Centralized `@login_required` and `@admin_required` re-evaluating `users.is_active`, `email_verifications.confirmed`, `users.role`, and `auth_sessions.expires_at` on every request and under `BEGIN IMMEDIATE` on POST. Maps to RBAC, ABAC, PBAC, and ReBAC.
- **Sessions (`app.py`, `sessions.py`):** 8-hour server-side sessions stored as SHA-256 digests; `HttpOnly`, `SameSite=Lax`, `Secure` under HTTPS, `Cache-Control: no-store`; B01 supports revoking other sessions with 15-minute recent-auth reconfirmation.

## 6. Database, Business-Rule & Transaction Integrity
- **Migrations (`migrations.py`):** Transactional upgrade from `user_version=0` to `1` preserving all Phase 1 rows.
- **Pricing (`pricing.py`):** Server-authoritative whole-EGP calculation, 30% cap, single floor rounding, deterministic largest-remainder allocation.
- **Checkout (`shop.py`):** `BEGIN IMMEDIATE`, HMAC `review_token`, conditional `UPDATE wallets ... WHERE balance >= ?`, conditional `UPDATE reward_grants ... WHERE redeemed_order_id IS NULL`, idempotent `checkout_id` unique index.

## 7. Logging, Recovery & Verification Summary
- **Logging (`events.py`):** Allowlisted `security_events` with `correlation_id`, opaque IDs, and zero secrets/tokens.
- **Recovery:** Failed Mailpit sends roll back registration; interrupted migrations/checkouts roll back atomically; SQLite `.backup` API verified.
- **Verification:** 100/100 unit tests pass locally (Python 3.12.16) and in offline Docker (`--network none`); `pip-audit` reports 0 vulnerabilities; `bandit` static scan triaged (2 `B608` false positives in `admin.py`).

## 8. Limitations & Conclusion
- **Limitations:** Local demo only; TOTP seeds unencrypted in SQLite; Labs 4/5/8 are isolated simulations; independent human timed assessment and physical mobile testing remain pending.
- **Conclusion:** ShopShield satisfies its Phase 2 functional and defensive design goals with verifiable automated and architectural evidence.
