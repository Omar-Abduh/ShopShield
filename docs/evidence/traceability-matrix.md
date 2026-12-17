# ShopShield Requirements Traceability Matrix

| Req / Feature | Threat / Risk | Implementation | Automated Test(s) | Evidence Record |
|---|---|---|---|---|
| **F01** Account registration, confirmation, login, 2FA | Credential stuffing, unconfirmed access, MFA bypass | `app.py`, `mail_demo.py`, `two_factor.py` | `test_app.py`, `test_registration.py`, `test_email_confirmation.py`, `test_two_factor.py`, `test_login_limit.py` | [F01](F01/evidence.md) |
| **F02** Product catalogue & literal search | SQL injection, reflected XSS, invalid ID probing | `catalogue.py`, `templates/index.html`, `templates/product.html` | `test_catalogue.py`, `test_literal_search.py`, `test_sql_comparison.py`, `test_unexpected_catalogue_inputs.py` | [F02](F02/evidence.md) |
| **F03** Per-account shopping cart | Cross-user cart tampering, invalid quantities, retired items | `shop.py`, `templates/cart.html` | `test_checkout.py`, `test_ui.py` | [F03](F03/evidence.md) |
| **F04** Public coupons & newsletter reward | Duplicate reward issuance, cap bypass, private code leak | `newsletter.py`, `pricing.py`, `shop.py` | `test_pricing.py`, `test_newsletter.py` | [F04](F04/evidence.md) |
| **F05** Atomic checkout & idempotency | Price tampering, race conditions, double charge, IDOR | `shop.py:purchase`, `pricing.py:cart_data` | `test_checkout.py`, `test_events.py` | [F05](F05/evidence.md) |
| **F06** Profile & order history | Stored XSS, mass assignment, cross-customer order leak | `account.py`, `templates/account.html` | `test_profile.py`, `test_account_security.py` | [F06](F06/evidence.md) |
| **F07** Admin management | Broken function-level authorization, stale edits, self-disablement | `admin.py`, `access.py:set_active`, `templates/admin/*` | `test_admin.py`, `test_access.py`, `test_ui.py` | [F07](F07/evidence.md) |
| **F08** Usability, headers & recovery | Missing security headers, inaccessible controls, mail outage | `response_headers.py`, `templates/base.html`, `static/style.css` | `test_ui.py`, `test_response_headers.py`, `test_mailpit.py` | [F08](F08/evidence.md) |
| **B01** Session management | Stolen/lingering sessions, CSRF, stale-auth revocation | `sessions.py`, `events.py`, `templates/sessions.html` | `test_sessions.py` | [B01](B01/evidence.md) |
