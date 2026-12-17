# Security coverage and threat model

This is a working document, not the completed security design or attack evidence report. Sources reviewed: CET431 project brief and labs 1, 2, 3, 4, 5 and 7. Lab 6 has not been provided. The tests listed below cover selected cases, not every relevant attack or feature. Selected naive-versus-defended demonstrations exist; broader coverage and red-team evidence are still pending.

## Threat model

- **Assets:** accounts, password hashes, session cookies, product records, demo credit and order data.
- **Entry points:** registration and login forms, email confirmation, search, product URLs, account and logout forms, cart, coupons, checkout and order URLs. Admin inputs are not implemented.
- **Attackers:** an unauthenticated visitor or signed-in user trying to access another account, alter requests or bypass shop rules.
- **Trust boundaries:** the browser provides untrusted inputs to Flask; Flask validates requests and accesses SQLite. A signed session identifies the current user.
- **Scope:** test only the team's own local course application, with fictional data and an agreed test window.

## Lab coverage matrix

| Lab / topic | Scenario and root cause | Defense and location | Evidence / gap |
| --- | --- | --- | --- |
| 1: client-side price trust | A customer edits the price sent by the browser. | `shop.py` reads product prices from SQLite and computes the total on the server. | `test_checkout.py` compares a simplified naive example and a tampered request; see `business-logic-evidence.md`. |
| 2: coupon reuse | Alternating coupons bypasses a check that remembers only the last code. | `shop.py` stores each applied code once per account cart. | `test_checkout.py` compares the naive last-code check with the defended cart. Broader checks remain open. |
| 2: exceptional input | A long email is validated differently from the value stored. | `app.py` rejects addresses longer than 254 characters and applies basic format checks. | `test_registration.py` covers malformed and overlong examples. Local email confirmation exists; broader exceptional-input cases remain open. |
| 2: skipped workflow | Replaying a confirmation completes an unpaid order. | `shop.py` creates orders only inside the credit-deduction transaction; confirmation reads an existing owned order. | `test_checkout.py` checks nonexistent orders, replay, owner isolation and simultaneous checkout; see `business-logic-evidence.md`. |
| 3: broken two-factor logic | A client-controlled identity is trusted during second-factor verification. | Optional authenticator code; a server-side challenge binds verification to the password-checked account. See `two_factor.py`. | `tests/test_two_factor.py` covers selected cases; `lab3-comparison.md` documents one simplified naive comparison. Full lab replication and red-team testing remain pending. |
| 4: behavioral anomaly | A login looks unlike a user's normal behavior. | No behavioral detector exists. | Not implemented at the project owner's direction. Instructor acceptance of this scope is unconfirmed. |
| 5: location, time, TOTP and passkeys | Authentication can consider location, time and additional credentials. | Optional TOTP exists; location, access-time and passkey checks are not implemented. | Selected TOTP tests exist. Location, access-time and passkeys were excluded at the project owner's direction; instructor acceptance remains unconfirmed. |
| 7: authorization models | Authentication alone does not grant permission for every action. | `/account` reads the signed-in user's own account. No admin role or other models are implemented. | `test_account_security.py` checks one user's view; role and model coverage remain open. |
| Additional: SQL injection | Attacker input changes the meaning of a database query. | Parameterized queries in `app.py` and `catalogue.py`. | Account and catalogue tests use SQL-like inputs with existing records; `sql-comparison.md` records one isolated naive-versus-defended comparison. Broader evidence remains open. |
| Additional: CSRF | Another site causes an unwanted state-changing request. | POST forms use session tokens in `app.py`. | Tests reject missing tokens for registration and logout; more cases remain open. |
| Additional: XSS | Untrusted text is rendered as executable HTML. | Jinja escapes template values. | Search reflection tests check selected inputs; see `catalogue-test-evidence.md`. Broader cases remain open. |
| Additional: demo email confirmation | An attacker changes or reuses a confirmation token. | `app.py` stores a token hash, expiry and confirmation state; the local mailbox link uses a URL fragment. | `tests/test_email_confirmation.py` covers expiry, replay, missing CSRF, mailbox errors, host manipulation and legacy accounts. Actual email delivery is not implemented. |
| Additional: session revocation | A copied login cookie is reused after logout. | `app.py` checks a server-side session record on each request and deletes it at logout. | `tests/test_logout_revocation.py` checks password-only and two-factor sessions, expiry, old cookies, and a second browser. |
| Additional: password storage | A database leak reveals plaintext passwords. | Werkzeug hashes passwords in `app.py`. | A test checks that the stored value differs from the password; broader review remains open. |

## Evidence to collect

For each applicable topic, document the scenario, root cause, route and inputs, expected and observed results, defense location, and screenshots or sanitized output. Demonstrate both an isolated naive implementation and the defended version as required by the brief. Never put a vulnerable version on a public server. Record tests that cannot run yet as pending, not passed.

This starter is for local learning, not real users or public deployment. Real email delivery, account recovery, admin authorization, HTTPS configuration and complete security testing are not implemented. Login rate limiting exists but has limitations described in account-threat-model.md.

## Phase 2 review

Track comparison IDs A01–A06 and lab records in the [evidence index](evidence/index.md). The table above describes Phase 1. A stored role alone grants no admin functionality.

| ID | Failure to prevent | Expected result and evidence |
|---|---|---|
| DB01 | A partial upgrade leaves existing accounts or receipts unusable | Roll back the schema and data together. See `app.init_db`, `migrations.upgrade` and `test_rollback_reopen_and_retry` in [migration tests](../tests/test_migrations.py). Ziad review pending. |
| DB02 | Demo promotion accepts an ineligible account | The CLI updates only an active, confirmed account. See `promote_admin` and `test_promotion_requires_active_confirmed_account`. Kamel review pending. |
| DB03 | Restart resets edited rates or changes old receipts | Seed once and preserve historical rows. See `test_fresh_and_repeat` and `test_legacy_rows_survive`. Larry review pending. |

## Access and event review

The shared policy resolves the current role on each request and again under the write lock for protected POSTs. The admin screens in admin.py require the current admin role. The earlier threat model and lab table describe Phase 1. Only the local database operator can read events. No browser endpoint exposes them.

For this course demo, Omar reviews repeated denials after each exercise and shares only redacted counts with Kamel. Group failures by action and five-minute interval. Investigate five or more denials per interval. Anonymous events cannot identify a person. Keep raw events in the private demo database for up to seven days, then remove them during manual cleanup. Automated alerts and deletion are outside this change.

In schema version 2 (`migrations.py`), `security_events` includes a nullable nonnegative integer column `affected_count` (`CHECK(affected_count IS NULL OR affected_count >= 0)`), keeping `target_id` strictly for resource/user identifiers or `NULL`. Historical version-1 rows are preserved with `affected_count = NULL` (any pre-v2 `sessions_revoke_others` success rows stored the count in `target_id`). Denial auditing in `app.py:audit_denials` maps `revoke_other_sessions` to `sessions_revoke_others` via `events.ENDPOINT_ACTIONS` so each failed request records exactly one denial event.
