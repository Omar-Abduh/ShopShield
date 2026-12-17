# Evidence Record — F06: Customer Profile & Order History

- **Evidence ID:** EV-F06-01
- **Feature ID:** F06
- **Course reference:** L02, L07, A01, A02, A03, A05
- **Requirement:** Display read-only confirmed email, recent personal orders (or empty state), and allow editing `display_name` (1–60 trimmed Unicode chars, no control chars) without affecting email, role, or wallet.
- **Expected behavior:** HTML/script in display names is escaped; invalid inputs or missing CSRF preserve the saved value; Customer A cannot see Customer B's orders.
- **Actual observed behavior:** All profile persistence, Unicode/boundary, escaping, CSRF, and order-isolation tests pass.
- **Implementation file:** `account.py`, `templates/account.html`
- **Implementation function:** `register_profile`, `account`, `profile`
- **Test name:** `test_profile.py` (3 tests), `test_account_security.py` (2 tests)
- **Git revision:** `d6720c93957ae7c1a005654785380c8c03d11d77` (verified on clean archive; historical baseline bf99a9d)
- **Environment:** Python 3.12.16 `.venv` and Python 3.12 Docker (`--network none`)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `test_save_edit_and_sign_in_again ... ok`, `test_recent_orders_are_private ... ok`
- **Reviewer:** Kamel (Pending independent human review)
- **Status:** Automated checks passed; awaiting independent human review
- **Limitations:** None beyond general local-demo scope.
- **Follow-up owner:** Yassin (code) / Kamel (review)
