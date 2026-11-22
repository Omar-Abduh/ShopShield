# Local demo email confirmation

ShopShield's demo mailbox writes fictional messages to `instance/mailbox/` on the same machine as the app. It does not send real email. Each `.eml` file is readable only by its owner and contains a private, single-use confirmation link. `instance/` is ignored by Git; do not upload or share mailbox files.

## Demo a new account

1. Install dependencies and run `init-db` as described in the README. This creates the new table without deleting the existing database.
2. Start the app locally and register with a fictional email and a password of at least 10 characters.
3. Open the newest `.eml` file addressed to that account in `instance/mailbox/`. Copy its local link to a browser and select **Confirm email**. The page requires JavaScript to read the link.
4. Return to login and enter the account's credentials. An unconfirmed account cannot log in.

Links expire after one hour and cannot be reused. The token is stored as a hash in the database and carried in the link fragment, so it is not part of the HTTP request URL. If the link expires, enter the correct email and password on the login page to create a replacement message. A failed mailbox write rolls back new registration.

After an upgrade, existing account data is kept. Run `init-db` once; an existing account's next successful password check creates a local confirmation message. The old authenticated sessions cannot be used after confirmation. For a different local port, set `SHOPSHIELD_PUBLIC_URL` to the trusted local origin before starting the server. The default is `http://127.0.0.1:5000`; request Host headers are not used to build links.

`tests/test_email_confirmation.py` checks selected expiry, replay, concurrent use, CSRF, mailbox errors, host manipulation and legacy-account cases using temporary databases. Desktop and phone-sized local Chrome checks covered registration, blocked unconfirmed login, confirmation, login and checkout with fictional accounts.

This is a teaching demo, not real email verification for production. Anyone with access to the operating-system account that owns the mailbox files can read the links. Secure real email delivery, account recovery, broader attack testing and production deployment are not implemented.
