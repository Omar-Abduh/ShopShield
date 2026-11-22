# Two-factor authentication (local demo)

This optional feature uses an authenticator app and a time-based one-time code. It helps demonstrate the Lab 3 idea: after a password is accepted, the verification challenge is tied to that same account on the server. It is not the lab's email-based implementation.

## Set up and try it

1. Install the updated dependencies: `python -m pip install -r requirements.txt`.
2. Run `flask --app 'app:create_app' init-db` with `SHOPSHIELD_SECRET_KEY` set, as shown in the README. This creates the new tables and keeps existing records.
3. Start the app locally and log in using a fictional account.
4. Open **My account → Set up two-factor authentication**. Add the displayed secret to an authenticator app as a time-based key, then enter the six-digit code. Keep the secret private.
5. Log out and log in again. After the password, enter the next code from the authenticator app. A code already used during setup must not be reused; wait for the app to refresh it.

An account without two-factor authentication enabled still uses password-only login. A challenge expires after five minutes. Repeated wrong codes lock verification for five minutes; starting a new password login does not remove that account lock. Challenges are stored on the server, and a submitted user ID is not used to select the account.

## Tests and limitations

Run `python -m unittest discover -s tests -v`. `tests/test_two_factor.py` covers setup, expired challenges, reused codes, account binding and repeated guesses. The browser check covered setup and reaching the verification page on a phone-sized viewport; it did not complete the second-factor code step in the browser. A simplified account-binding comparison is documented in `lab3-comparison.md`; full Lab 3 replication and the timed red-team test remain pending.

This is a local teaching demo. The authenticator secret is stored in the local SQLite database without application-level encryption; protect the database and do not use real secrets. There is no recovery flow, second-factor removal, email verification, QR code, production deployment or full security audit. The simple address-based password limit can affect users sharing an address. The team must review the code, tests and instructor's requirements before presenting it.

References: [PyOTP documentation](https://pyauth.github.io/pyotp/), [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238.html), and [NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html).
