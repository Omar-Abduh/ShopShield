# ShopShield Course Coverage Matrix (Lectures L01–L09 & Labs 1–9)

## Lecture Coverage (L01–L09)

| ID | Topic | ShopShield Control / Artifact | Verification / Evidence | Status |
|---|---|---|---|---|
| **L01** | Security objectives & stakeholders | CIA goals & stakeholders in `docs/architecture/threat-model.md` | Purchase & auth traces in `test_checkout.py`, `test_access.py` | Covered |
| **L02** | Architecture, trust boundaries & threat modeling | Mermaid architecture & DFD, STRIDE & DREAD in `docs/architecture/` | `architecture.md`, `data-flow.md`, `threat-model.md` | Covered |
| **L03** | Secure design principles | Least privilege, fail-secure rollback, separation of duties, recovery | `access.py`, `shop.py`, `migrations.py`, `test_migrations.py` | Covered |
| **L04** | Authentication & credential management | PBKDF2-SHA256, 10–128 char passwords, generic login failure, 5-attempt lockout, 1h email token | `app.py`, `mail_demo.py`, `test_app.py`, `test_email_confirmation.py` | Covered |
| **L05** | Contextual authentication & MFA | Optional TOTP (`two_factor.py`), isolated Lab 4/5 fixtures | `test_two_factor.py`, `test_identity_labs.py`, `docs/identity-coverage.md` | Live TOTP covered; Lab 4/5 simulated |
| **L06** | Recap & cross-topic coverage | Cross-check of session theft, bounds, weak hashes, continuous verification, dependency review | `pip-audit`, `bandit`, `test_sessions.py`, `test_response_headers.py` | Covered |
| **L07** | Authorization & access-control models | RBAC, ABAC, PBAC, ReBAC mapped; DAC/MAC documented absent | `docs/architecture/authorization-matrix.md`, `access.py`, `test_access.py` | Covered |
| **L08** | Sessions & identity protocols | 8h server sessions, SHA-256 digests, `HttpOnly`/`SameSite=Lax`/`Secure` (HTTPS), B01 revocation, isolated Lab 8 mock SSO | `app.py`, `sessions.py`, `test_logout_revocation.py`, `test_sessions.py`, `test_identity_labs.py` | Stateful sessions covered; SAML simulated |
| **L09** | Security verification & evidence | Threat → test → tool → triage → rerun pipeline | `bandit` (triage of 2 `B608` FPs), `pip-audit` (0 vulns), 100 unit tests, Docker offline run | ZAP passive scan pending |

## Laboratory & Paired Demonstration Coverage

| ID | Topic | Status & Evidence | Notes |
|---|---|---|---|
| **Lab 1** | Client-side price trust | `tests/test_checkout.py:test_lab_business_logic_comparison`, `docs/business-logic-evidence.md` | Automated paired demo passes |
| **Lab 2** | Workflow & business-logic controls | `tests/test_checkout.py`, `tests/test_pricing.py`, `tests/test_newsletter.py` | Covers alternating coupons, skipped checkout, bounds, dual-use isolation |
| **Lab 3** | Two-factor authentication | `tests/test_two_factor_comparison.py`, `tests/test_two_factor.py`, `docs/lab3-comparison.md` | Server-bound challenge, replay, expiry, lockout |
| **Lab 4** | Synthetic behavioral authentication | `tests/test_identity_labs.py:test_timing_step_up`, `docs/identity-coverage.md` | Isolated teaching fixture (no live keystroke telemetry) |
| **Lab 5** | Contextual authentication | `tests/test_identity_labs.py:test_location_and_hours`, `docs/identity-coverage.md` | Isolated teaching fixture (10 km radius, 09:00–17:00 window) |
| **Lab 6** | Record availability | **Not published in LMS** (Lecture 6 exists as a recap quiz) | Documented in `DECISIONS.md` |
| **Lab 7** | Authorization model mapping | `docs/architecture/authorization-matrix.md`, `tests/test_access.py`, `tests/test_admin.py` | Guest / Customer A / B / Disabled / Pending MFA / Admin |
| **Lab 8** | Mock identity-provider exercise | `tests/test_identity_labs.py:test_mock_assertions`, `docs/identity-coverage.md` | Isolated mock; cannot create real shop privileges |
| **Lab 9** | Verification methodology & evidence | `docs/execution/VERIFICATION.md`, `bandit`, `pip-audit`, Docker offline tests | OWASP ZAP passive scan not run in this environment |
| **A01–A06** | Paired demonstrations (IDOR, SQLi, XSS, Broken Function Auth, CSRF, Duplicate Rewards) | `test_checkout.py`, `test_sql_comparison.py`, `test_unexpected_catalogue_inputs.py`, `test_admin.py`, `test_csrf_input.py`, `test_newsletter.py` | All automated checks pass |
