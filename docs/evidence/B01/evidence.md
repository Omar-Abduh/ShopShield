# Evidence Record — B01: Bonus Session Management

- **Evidence ID:** EV-B01-01
- **Feature ID:** B01 (Discretionary Bonus)
- **Course reference:** L07, L08, A01, A05
- **Requirement:** List active unexpired sessions for the authenticated user (`GET /account/sessions`), display current-session badge and honest legacy timestamps, and allow revoking all other sessions (`POST /account/sessions/revoke-others`) with CSRF, explicit confirmation, and recent-authentication reconfirmation (password + enrolled TOTP when stale > 15 min) in one transaction.
- **Expected behavior:** A1 revokes A2 without affecting A1 or B1; repeating revocation returns 0 affected; no raw session tokens or `token_hash` values appear in HTML or `security_events`.
- **Actual observed behavior:** All 6 tests in `tests/test_sessions.py` pass locally and in offline Docker (`--network none`), including concurrent revocation, stale auth reconfirmation, and event redaction.
- **Implementation file:** `sessions.py`, `templates/sessions.html`, `templates/_sessions.html`, `events.py`, `app.py`
- **Implementation function:** `register_sessions`, `sessions`, `revoke_other_sessions`, `_verify_reauth`
- **Test name:** `test_sessions.py` (6 tests)
- **Git revision:** Phase 11 working tree (pending commit)
- **Environment:** Python 3.12.16 `.venv` and Python 3.12 Docker (`--network none`)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `Ran 6 tests in 2.867s — OK`
- **Reviewer:** Kamel (Pending independent human review)
- **Status:** Implemented and automated tests passed; awaiting independent human review
- **Limitations:** Bonus credit is discretionary and subject to instructor grading.
- **Follow-up owner:** Yassin (code) / Kamel (review)
