# Identity coverage for change 09

## Application behavior

A confirmed, active account must finish any enrolled second factor before the shop issues a server session. The database stores the session token digest. Each login sets a fixed eight-hour server expiry. The browser cookie is HttpOnly and SameSite=Lax. It uses Secure when the configured public URL begins with HTTPS. The loopback HTTP demo omits Secure. Dynamic responses use no-store.

Logging in again replaces the current browser's prior credentials. Cancelling a pending challenge uses a CSRF-protected POST to logout. Admin promotion ends existing sessions and pending challenges. Enabling TOTP issues a fresh session and retires earlier sessions. The setup form stops showing the seed after activation. SQLite still contains the readable TOTP seed, so use fictional accounts and restrict database and backup access. Local mail files and Mailpit messages also need private storage.

Check [session and MFA tests](../tests/test_two_factor.py), [access tests](../tests/test_access.py), [expiry and logout](../tests/test_logout_revocation.py) and [confirmation](../tests/test_email_confirmation.py).

## Lab 7 policy map

| Model | ShopShield example |
|---|---|
| RBAC | Only an active administrator can manage products, accounts or public coupons. |
| ABAC | Confirmation, active status and expiry determine whether a session qualifies. |
| PBAC | Shared decorators enforce the access policy at protected routes. Writes recheck eligibility under the database lock. |
| ReBAC | Receipt queries require an order belonging to the current user. Admins have no exception. |
| DAC | Customers cannot delegate access to their orders. Discretionary sharing is outside the app. |
| MAC | The shop has no classification labels or clearance hierarchy. Its ownership checks do not implement mandatory labels. |

## Isolated teaching examples

Run `python -m unittest discover -s tests -p test_identity_labs.py -v`. These fixtures have no application imports. They cannot create a session or assign a real role.

- **Lab 4.** The fictional baseline contains 90, 100 and 110 milliseconds. A 105 ms sample is within range. At 145 ms the absolute sample z-score is 4.5, above the demonstration threshold of 3. Missing data or zero variance also requests another check. The fixture does not collect keystrokes.
- **Lab 5.** The exercise evaluates a 10 km radius around fictional coordinates and a 09:00 inclusive to 17:00 exclusive local window separately. Missing signals fail their checks. A context check alone cannot grant access. The app supports TOTP. Live location checks, behavior scoring and passkeys remain unconfirmed course requirements.
- **Lab 8.** A fictional verifier supplies a simulated signature verdict. The exercise checks the expected issuer, audience, time window, subject and outstanding request. A successful match consumes the request and maps the fictional student to customer regardless of the supplied role. The exercise performs no signature verification or XML parsing. Live SAML and actual WebAuthn remain outside the build pending instructor confirmation. The shop does not use OAuth, OIDC or JWT for login.
