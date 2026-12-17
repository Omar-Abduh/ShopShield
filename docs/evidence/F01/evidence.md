# Evidence Record — F01: Accounts, Email Confirmation & Two-Factor Authentication

- **Evidence ID:** EV-F01-01
- **Feature ID:** F01
- **Course reference:** L04, L05, L08, Lab 3, Lab 4, Lab 5, Lab 8, A02, A05
- **Requirement:** Register with valid email & 10–128 char password, confirm email once within 1h, enforce 5-attempt login/MFA lockouts, bind TOTP challenge to password-checked account, and revoke sessions on logout/disablement.
- **Expected behavior:** Unconfirmed or disabled accounts cannot log in; old session cookies cannot reopen `/account` after logout; TOTP codes cannot be replayed or swapped across accounts.
- **Actual observed behavior:** All automated identity, confirmation, lockout, TOTP, and logout tests pass. Isolated Lab 4/5/8 fixtures pass without granting real shop privileges.
- **Implementation file:** `app.py`, `mail_demo.py`, `two_factor.py`, `access.py`
- **Implementation function:** `register`, `verify_email`, `login`, `logout`, `start_authenticated_session`, `two_factor_setup`, `two_factor_verify`
- **Test name:** `test_app.py`, `test_registration.py`, `test_email_confirmation.py`, `test_logout_revocation.py`, `test_two_factor.py`, `test_two_factor_comparison.py`, `test_login_limit.py`, `test_identity_labs.py`
- **Git revision:** `d6720c93957ae7c1a005654785380c8c03d11d77` (verified on clean archive; historical baseline bf99a9d) (plus Phase 11 integration)
- **Environment:** Python 3.12.16 `.venv` and Python 3.12 Docker (`--network none`)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `Ran 104 tests in 14.008s — OK` (local); `Ran 104 tests in 13.780s (clean archive) — OK` (Docker offline)
- **Reviewer:** Kamel (Pending independent human review)
- **Status:** Automated checks passed; awaiting independent human review
- **Limitations:** TOTP seeds stored unencrypted in SQLite; IP-based login limit affects shared NAT; Labs 4/5/8 remain isolated simulations pending instructor decision.
- **Follow-up owner:** Yassin (code) / Kamel (review)
