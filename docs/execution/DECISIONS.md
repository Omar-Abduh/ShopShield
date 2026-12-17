# ShopShield Execution Decisions and Open Questions

## Approved Technical & Business Rules
- **Initial credit:** 500 EGP, whole-EGP arithmetic, quantities 1–99.
- **Coupons:** `WELCOME5` (5%), `THANKS10` (10%), newsletter private reward (`NEWS-...`, 10%). Combined cap 30%, rounded down once, leftover pounds allocated by largest fractional remainder then normalized code.
- **Session lifetime:** 8 hours (`PERMANENT_SESSION_LIFETIME = timedelta(hours=8)`).
- **Phase 11 (B01) Recent-Authentication Policy:** To be confirmed in `sessions.py` — require `last_verified_at` within a recent window (e.g., 15 minutes / 900 seconds) before revoking other sessions; if stale, require password (and enrolled TOTP) reconfirmation in the same POST/re-auth flow, updating `last_verified_at` on success.

## Instructor-Dependent Open Decisions (Blocked / External)
| ID | Topic | Current State | Owner |
|---|---|---|---|
| DEC-01 | Official submission deadline (Week 14 calendar date) | Unconfirmed | Omar |
| DEC-02 | Official submission channel | Unconfirmed | Omar |
| DEC-03 | Five-person team arrangement | Stated permitted by team; formal instructor confirmation pending | Omar |
| DEC-04 | Lab 6 availability | Not published in LMS; Lecture 6 exists as a recap quiz | Kamel / Larry |
| DEC-05 | Live vs. isolated simulation scope for Labs 4, 5, 8 (behavioral, location/time, passkeys, SAML) | Currently isolated teaching fixtures in `tests/test_identity_labs.py`; instructor acceptance pending | Yassin |
| DEC-06 | Independent timed assessment window | Pending team/instructor scheduling | Kamel / Larry |
| DEC-07 | Bonus B01 grading | Discretionary; implemented for completeness without claiming marks | Yassin / Team |
