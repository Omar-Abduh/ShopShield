# ShopShield Attack Evidence Report

- **Course:** CET431 — Software Security
- **Owner:** Larry | **Reviewer:** Kamel (Independent human review pending)
- **Tested Code Revision:** `9aca67eff57974c961793ad1bdfde9504e306b9b` (code fixes `d6720c9`)
- **Environment:** Python 3.12.16 (`.venv`), Docker 29.8.0 (`--network none`), Chromium `141.0.7390.37`, Flask 3.1.3, PyOTP 2.9.0, SQLite 3.55.0

## 1. Executive Summary & Methodology
This report compiles ShopShield's defensive verification evidence, isolated naive-versus-defended classroom comparisons, static/dependency tool outputs, and live browser observations. Every requirement is traced from threat → expected property → fixture context → observed result → code & test reference.

**Important Distinction:** Isolated teaching fixtures (`tests/test_sql_comparison.py`, `tests/test_two_factor_comparison.py`, `tests/test_identity_labs.py`, and the toy Flask app inside `tests/test_checkout.py:test_lab_business_logic_comparison`) are **not** registered routes in ShopShield. They exist solely in `tests/` to contrast naive patterns against ShopShield's defended routes without introducing insecure endpoints.

## 2. Paired Demonstrations & Lab Comparisons (A01–A06, Labs 1–8)

| ID | Feature(s) | Isolated Naive Model | ShopShield Protected Behavior | Test & Evidence |
|---|---|---|---|---|
| **A01 · IDOR** | F05, F06, B01 | Toy lookup omits `user_id` check and returns another user's receipt | `shop.py:order_detail` (`WHERE id=? AND user_id=?`) returns 404 to Customer B & Admin; `sessions.py` scopes `auth_sessions` to `g.user['id']` | `test_checkout.py:test_orders_are_private_and_unpaid_orders_cannot_be_requested`, `test_profile.py:test_recent_orders_are_private`, `test_sessions.py` |
| **A02 · SQLi** | F01–F07 | Concatenated SQL returns user row on `' OR 1=1 --` (`test_sql_comparison.py`) | Parameterized `?` queries + `LIKE ? ESCAPE '!'` treat `' OR 1=1 --`, `%`, and `_` as literal data | `test_sql_comparison.py`, `test_literal_search.py`, `test_account_security.py` |
| **A03 · XSS** | F02, F06, F07 | Unescaped HTML renders `<script>alert(1)</script>` | Jinja2 auto-escaping + strict CSP (`default-src 'self'; object-src 'none'; frame-ancestors 'none'`) | `test_unexpected_catalogue_inputs.py`, `test_profile.py`, `test_response_headers.py` |
| **A04 · Broken Function Auth** | F07 | Hidden UI link without server check | `@admin_required` returns 302 (guest) / 403 (customer) across `/admin*` GET & POST | `test_admin.py:test_screens_and_guards`, `test_access.py` |
| **A05 · CSRF** | F01–F07, B01 | State-changing POST without token | `app.py:protect_forms` rejects missing/invalid/non-ASCII CSRF tokens with 400 | `test_csrf_input.py`, `test_app.py`, `test_sessions.py:test_csrf_and_confirmation_required` |
| **A06 · Duplicate Rewards** | F04 | Counter issues reward on every submit | `reward_grants.user_id` PK + `redeemed_order_id IS NULL` guard enforce max 1 grant & 1 redemption | `test_newsletter.py` (4 tests incl. concurrency & rollback) |
| **Lab 1 · Price Trust** | F05 | Toy `/cart` echoes client `price=1` | `pricing.cart_data` reads DB `products.price` (75 EGP); balance drops 500 → 425 | `test_checkout.py:test_lab_business_logic_comparison` |
| **Lab 2 · Workflow & Coupons** | F04, F05 | Toy accepts `WELCOME5` twice; `/confirmation` skips payment | Duplicate coupon returns 400; unpaid order 404; stale quote 409; retry returns original receipt | `test_checkout.py` (12 tests), `test_pricing.py` (5 tests) |
| **Lab 3 · 2FA Binding** | F01 | Toy selects `user_id` from form | `two_factor.py` binds challenge to password-checked user; altered `user_id` returns 400 | `test_two_factor_comparison.py`, `test_two_factor.py` (9 tests) |
| **Labs 4, 5, 8** | F01 | Isolated timing z-score (4.5 > 3), 10 km / 09:00–17:00 context, mock SSO | Tested in `test_identity_labs.py`; zero application imports, cannot mint shop privileges | `docs/identity-coverage.md`, `test_identity_labs.py` (3 tests) |

## 3. Bonus B01 & Audit Remediation Evidence (SS-01, SS-02, SS-03, SS-07)
- **SS-01 Active-Only Session Revocation:** Using a controlled clock (`patch('sessions.time.time')`), revoking when only expired or boundary (`expires_at == now`) sessions exist reports `"No other active sessions were found."` and `affected_count = 0`; mixed active+expired revokes only active others and reports the exact active count (`test_sessions.py:test_ss01_expired_cutoff_and_mixed_sessions_with_controlled_clock`).
- **SS-02 Single-Denial Audit Guarantee:** Invalid CSRF, missing confirmation, wrong password, wrong/reused MFA, and 429 rate-limit responses on `/account/sessions/revoke-others` each produce **exactly one** `security_events` row (`action='sessions_revoke_others'`, `outcome='denied'`, `affected_count=NULL`) with zero duplicate `'access'` events (`test_sessions.py:test_ss02_single_denial_event_per_failure_path`).
- **SS-03 Typed Event Counts (`v2` Migration):** `migrations.py` upgrades v0/v1 databases to `user_version=2` adding `security_events.affected_count INTEGER CHECK(affected_count IS NULL OR affected_count >= 0)`, preserving v1 rows, and verifying authorizer-interrupted `v1 -> v2` rollback/reopen/retry (`test_migrations.py:test_v1_to_v2_upgrade_preserves_history_and_supports_new_events`, `test_v1_to_v2_interrupted_rollback_reopen_and_retry`).
- **SS-07 Live Browser Verification (Chromium `141.0.7390.37`):** Verified A1, A2, and B1 independent contexts at `1440x900` and `375x844` with zero horizontal overflow, keyboard focus, stale password-only & enrolled-MFA reconfirmation, A2 session invalidation, and repeat-zero behavior. Sanitized captures:
  - [Desktop listing (1440px)](../evidence/B01/sessions-list-1440.png) · [Mobile listing (375px)](../evidence/B01/sessions-list-375.png)
  - [Desktop stale reauth (1440px)](../evidence/B01/sessions-reauth-1440.png) · [Mobile stale reauth (375px)](../evidence/B01/sessions-reauth-375.png)
  - [Desktop enrolled-MFA reauth (1440px)](../evidence/B01/sessions-reauth-mfa-1440.png) · [Mobile enrolled-MFA reauth (375px)](../evidence/B01/sessions-reauth-mfa-375.png)
  - [Desktop revoked (1440px)](../evidence/B01/sessions-revoked-1440.png) · [Mobile revoked (375px)](../evidence/B01/sessions-revoked-375.png)
  - [Desktop repeat zero (1440px)](../evidence/B01/sessions-repeat-1440.png) · [Mobile repeat zero (375px)](../evidence/B01/sessions-repeat-375.png)

![Figure 1: B01 Active Sessions Desktop 1440x900 — Current session badge, UTC timestamps, legacy label (Revision d6720c9)](../evidence/B01/sessions-list-1440.png)

![Figure 2: B01 Enrolled-MFA Stale Reauthentication Mobile 375x844 — Empty password and authenticator inputs (Revision 9aca67e)](../evidence/B01/sessions-reauth-mfa-375.png)

## 4. Automated Suite, Static Analysis & Dependency Results (Lab 9)
- **Local `.venv` (`python -m unittest discover -s tests -v`):** **105 passed, 0 failed** in 13.894s.
- **Clean `git archive 9aca67e`:** **105 passed, 0 failed** (see `VERIFICATION.md`).
- **`pip-audit 2.10.1` (`-r requirements.txt`):** `No known vulnerabilities found` (`Flask==3.1.3`, `PyOTP==2.9.0`).
- **`bandit 1.9.4` (1,089 LOC):** 0 High, 0 Low, 2 Medium (`B608` at `admin.py:93,104`). Triaged as false positives: `table`, `where`, and `fields` are hardcoded literal constants; all values are parameterized.

## 5. Limitations & Unverified Requirements
1. **Independent Human Timed Assessment (Phase 13):** Not yet executed by Kamel and Larry.
2. **OWASP ZAP Passive Baseline & Physical Mobile Device:** Not executed in this environment.
3. **Lab 6:** Not published in LMS (Lecture 6 exists as a recap quiz).
4. **Remote GitHub Actions CI:** Local workflow YAML and job commands verified; remote execution blocked by push hold.
