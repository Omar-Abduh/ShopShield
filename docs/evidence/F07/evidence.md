# Evidence Record — F07: Admin Management

- **Evidence ID:** EV-F07-01
- **Feature ID:** F07
- **Course reference:** L03, L07, Lab 7, A04, A05
- **Requirement:** Enforce server-side `@admin_required` across `/admin*`; allow user disable/restore (with explicit confirmation, self-disablement prevention, and immediate session/challenge revocation); manage products and public coupons with `revision` concurrency checks while excluding private `NEWS-` grants.
- **Expected behavior:** Guests redirect (302), customers receive 403, disabled admins lose access immediately, stale revisions return 409, and historical receipts keep original product/price snapshots.
- **Actual observed behavior:** All admin guard, user status, product lifecycle, coupon lifecycle, stale revision, and customer-effect tests pass.
- **Implementation file:** `admin.py`, `access.py`, `templates/admin/*`, `templates/base.html`
- **Implementation function:** `register_admin`, `admin_users`, `admin_status`, `create_product`, `create_coupon`, `manage_item`, `set_active`
- **Test name:** `test_admin.py` (6 tests), `test_access.py` (3 tests), `test_ui.py:test_admin_controls_identify_their_targets`
- **Git revision:** `d6720c93957ae7c1a005654785380c8c03d11d77` (verified on clean archive; historical baseline bf99a9d)
- **Environment:** Python 3.12.16 `.venv` and Python 3.12 Docker (`--network none`)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `test_product_lifecycle ... ok`, `test_coupon_lifecycle ... ok`, `test_status_confirmation_and_revocation ... ok`
- **Reviewer:** Kamel (Pending independent human review)
- **Status:** Automated checks passed; awaiting independent human review
- **Limitations:** `bandit` flagged 2 Medium `B608` false positives in `admin.py:93,104` where table/column identifiers are hardcoded constants; all values are parameterized.
- **Follow-up owner:** Omar (code) / Kamel (review)
