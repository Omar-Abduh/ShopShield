# ShopShield account threat model and test notes

Scope: the local Flask application based on commit `e52e584`, plus the new uncommitted account boundary tests; registration, login, optional two-factor authentication, logout and the account page. This is a starting document for the team to review, not a completed penetration test or proof of full course coverage. The tests use fictional users and temporary SQLite databases.

## How the application works

A browser sends requests to Flask. Account routes in `app.py` read and write SQLite through parameterized queries. Password hashes are stored in the database. Flask uses a signed session cookie to track the logged-in user, and forms include a CSRF token. The `SHOPSHIELD_SECRET_KEY` environment variable signs sessions and must remain secret. The README describes local-only use; an internet-facing deployment has not been assessed.

## What needs protection

| Asset | What must be protected |
| --- | --- |
| User accounts and password hashes | Only the correct user should be able to sign in; passwords should not be stored as plain text. |
| Session cookie and signing key | An attacker should not be able to forge a login or reuse another person's session. |
| User account details | A user should only see their own account information. |
| Application availability | One visitor's requests should not unnecessarily prevent others from using the app. |
| Future orders and store credit | Future checkout must protect order ownership, prices and credit; those features do not exist yet. |

## People and entry points

An anonymous visitor can submit registration or login forms, change request fields and request product pages. A signed-in user can request their account page and submit logout. A malicious external site may try to cause a browser to send a request. No admin features have been implemented.

| Entry point | Inputs an attacker can control | Expected boundary |
| --- | --- | --- |
| `POST /register` | Email, password, CSRF token | Validate input; hash passwords; do not trust form content. |
| `GET/POST /verify-email` | Confirmation token and CSRF token | Verify an unexpired, unused token; revoke old sessions when confirmation succeeds. |
| `POST /login` | Email, password, CSRF token, request timing | Authenticate using the stored hash; limit repeated failures. |
| `GET /account` | Request and session cookie | Require a valid session and load the signed-in user's own record. |
| `GET/POST /two-factor/setup` | Session cookie, CSRF token, authenticator code | Require a signed-in user and a valid code before enabling the factor. |
| `GET/POST /two-factor/verify` | Session cookie, CSRF token, authenticator code, extra request fields | Bind the challenge to the password-checked account, expire it and limit guesses. |
| `POST /logout` | Request, session cookie and CSRF token | Require the form token and clear the session. |
| `GET /` and `GET /product/<id>` | Search string or product identifier | Treat input as data in SQL and escape output. |

The browser is outside the application's trust boundary. The server controls database queries, session verification and rate-limit records. The model assumes the signing key and server environment are not already compromised.

## Account checks run

Command: `python3 -m unittest discover -s tests -v` on the local source. Result: **27 tests passed**, using disposable test databases. The following are selected test results, not a complete attack report:

| Test | Observed result | Evidence |
| --- | --- | --- |
| Registration and login | A fictional user can register and sign in; an unauthenticated account request redirects. | `tests/test_app.py` |
| Account isolation | One signed-in user's account page does not display the other test user's email. | `tests/test_account_security.py` |
| SQL-like login input | The tested input fails to sign in when test users exist. | `tests/test_account_security.py` |
| CSRF checks | Registration and logout reject missing tokens; a non-ASCII login token returns 400. | `tests/test_app.py`, `tests/test_csrf_input.py` |
| Password storage | The stored password value differs from the entered password. | `tests/test_app.py`; hashing implementation in `app.py` |
| Repeated failed logins | Five failures from one client address block the next attempt; the test simulates expiry by changing the stored window. | `tests/test_login_limit.py` |
| Registration input | Selected malformed and overlong email addresses are rejected. | `tests/test_registration.py` |
| Second-factor boundaries | Setup requires login, verification requires a pending challenge, and setup rejects a missing CSRF token. Selected replay, expiry, account-binding and guess-limit cases also pass. | `tests/test_account_boundary.py`, `tests/test_two_factor.py` |

## Findings and open risks

1. **Basic login limit has constraints.** `app.py` limits failures by client address. People behind the same address can affect each other, and distributed attempts are not covered. Proxy behavior and concurrent requests have not been tested. Treat stronger abuse protection as future work.
2. **Second-factor limitations remain.** Optional authenticator-based two-factor login now exists; it is not required for every account. Its secret is stored without application-level encryption in the local SQLite database, and recovery is not implemented. Email confirmation now uses a local demo mailbox; real email delivery is not implemented.
3. **Account recovery and administrative permissions are missing.** Review these boundaries when the features exist; the current account test is not proof of complete authorization coverage.
4. **Browser and transport coverage is incomplete.** Previous local headless browser checks covered the desktop account flow and second-factor setup through the verification page. A complete browser-based second-factor sign-in, accessibility and deployed HTTPS remain unverified. This starter is not ready for public deployment.
5. **Evidence is incomplete.** No controlled naive-versus-defended demonstration, Burp capture, or timed red-team exercise was performed for this document. The course requires those separately.

## Suggested red-team checks

On the team's own isolated application and during the agreed window, test missing and altered CSRF tokens, incorrect passwords, account isolation, input-length boundaries and repeated login failures. Record the request, expected result, actual status and sanitized evidence. Do not claim a test passed until it was run. Add scenarios for orders, coupons and admin only after those features exist.

## Later local email-confirmation update

The newer, uncommitted Phase 1 work adds local email confirmation for new accounts. Existing accounts must confirm after their next successful password check. Messages are written to a local owner-readable demo mailbox, not emailed. `tests/test_email_confirmation.py` checks selected invalid, expired, replay, legacy-session and mailbox failure cases. The earlier 27-test count above documents the prior review; it is not the latest suite total.
