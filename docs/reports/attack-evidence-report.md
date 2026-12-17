# ShopShield Attack Evidence Report

- **Course:** CET431 — Software Security
- **Owner:** Larry | **Reviewer:** Kamel
- **Scope:** Local ShopShield application, isolated classroom comparisons, static/dependency checks, and automated defensive verification.

## 1. Environment & Tested Revision
- **Revision:** `bf99a9d` + Phase 11–12 integration
- **Environment:** Python 3.12.16 (`.venv`), Docker 29.8.0 (`--network none`), Flask 3.1.3, PyOTP 2.9.0, SQLite 3.55.0.
- **Tools:** `unittest` (100 tests), `pip-audit 2.10.1`, `bandit 1.9.4`.

## 2. Methodology & Course Coverage
Each applicable topic is linked from threat → expected property → isolated naive comparison (where applicable) → defended implementation → automated test → sanitized output. See [Course Coverage Matrix](../evidence/course-coverage.md) and [Feature Acceptance Matrix](../evidence/feature-acceptance.md).

## 3. Isolated Comparison & Defensive Evidence Summary

| Topic / ID | Naive Behavior (Isolated Fixture) | ShopShield Protected Behavior | Test & Evidence |
|---|---|---|---|
| **A01 · IDOR** (`F05`, `F06`, `B01`) | Toy lookup omits `user_id` check | `WHERE id=? AND user_id=?` returns 404 to other users; sessions isolated per `user_id` | `test_checkout.py`, `test_profile.py`, `test_sessions.py` |
| **A02 · SQLi** (`F01`–`F07`) | Concatenated query returns row on `' OR 1=1 --` | Parameterized `?` queries + `ESCAPE '!'` treat input as literal data | `test_sql_comparison.py`, `test_literal_search.py` |
| **A03 · XSS** (`F02`, `F06`, `F07`) | Unescaped HTML renders `<script>` | Jinja2 auto-escaping + strict CSP (`default-src 'self'`) | `test_unexpected_catalogue_inputs.py`, `test_profile.py` |
| **A04 · Broken Function Auth** (`F07`) | Hidden menu without server check | `@admin_required` returns 302 (guest) / 403 (customer) | `test_admin.py`, `test_access.py` |
| **A05 · CSRF** (`F01`–`F07`, `B01`) | State change without token | `protect_forms` rejects missing/invalid CSRF with 400 | `test_csrf_input.py`, `test_sessions.py` |
| **A06 · Duplicate Rewards** (`F04`) | Counter issues reward per submit | Unique `reward_grants.user_id` issues max 1 reward; atomic redemption | `test_newsletter.py` |
| **Lab 1 · Price Trust** (`F05`) | Toy cart accepts `price=1` | Server `pricing.py` charges EGP 75 | `test_checkout.py:test_lab_business_logic_comparison` |
| **Lab 2 · Alternating Coupons / Skip Checkout** | Toy accepts `WELCOME5` twice; `/confirmation` skips payment | Duplicate coupon rejected (400); unpaid order 404; stale quote 409 | `test_checkout.py`, `test_pricing.py` |
| **Lab 3 · 2FA Account Binding** (`F01`) | Toy selects `user_id` from form | Server challenge binds TOTP to password-checked user | `test_two_factor_comparison.py`, `test_two_factor.py` |
| **Lab 4, 5, 8** | Isolated timing, location/hours, mock SSO fixtures | Tested in `test_identity_labs.py`; cannot grant shop privileges | `docs/identity-coverage.md` |

## 4. Tool Results & Triage (Lab 9)
- **`pip-audit 2.10.1`:** `No known vulnerabilities found` for `Flask==3.1.3`, `PyOTP==2.9.0`.
- **`bandit 1.9.4`:** 1,089 LOC scanned; 0 High, 0 Low, 2 Medium (`B608` at `admin.py:93,104`). Triaged as false positives: `table`, `where`, and `fields` are hardcoded literal constants; all user values are parameterized.
- **Unverified / Pending:** OWASP ZAP passive baseline scan, physical mobile device testing, and genuine human timed assessment (Phase 13).

## 5. Conclusion
All 100 automated defensive and comparison tests pass in both local Python 3.12 and offline Docker. Pending human assessment and ZAP capture are transparently disclosed.
