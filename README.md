# ShopShield

ShopShield is a small Python online shop for the CET431 Software Security project. This Phase 2 build is intended for a local course environment. Products and prices are fictional.

## What works

- Register, confirm an account using a local demo mailbox, log in, log out, and view your account email.
- Browse products, open product details, search by name, and manage a demo cart.
- Apply fictional coupons, pay with fictional store credit, and view your own demo orders.
- Basic protections: password hashing, parameterized database queries, CSRF tokens on forms, escaped templates, and a login check for the account page.
- Optional authenticator-app two-factor login; see [two-factor setup](docs/two-factor.md).
- Save a display name, see recent orders, manage active sessions (`/account/sessions`), and join the fictional newsletter for a one-time 10% reward. Apply the code from My account in the cart. The combined discount limit is 30%.
- As an admin, disable or restore users, manage products and set public coupon rates.

This is not ready for real users or public deployment.

## Run with Docker

Start Docker Desktop, then run these commands in the project folder:

```sh
export SHOPSHIELD_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
docker compose up --build -d
```

Open <http://127.0.0.1:5000>. Docker keeps the demo database and Mailpit messages in separate named volumes. The app is available only on this computer. `init-db` runs on startup and keeps existing records. The generated secret lasts for the current terminal session; a new key on restart signs existing users out.

After registering, open the demo mailbox at <http://127.0.0.1:8025>. Select the message and open its confirmation link. Mailpit captures messages locally; it does not deliver real email. Anyone who can access the mailbox can read the confirmation links, so keep it private.

For a future server deployment, set `SHOPSHIELD_PUBLIC_URL` to the HTTPS address of the app before starting Compose. The mailbox interface needs its own protected access; do not publish it openly.

To stop the demo, run `docker compose down` in the same terminal. The named volume remains, so the demo data is kept. Do not add `-v` unless you intend to delete that data.

## Run locally

Requires Python 3.12 (tested on 3.12.16 with Flask 3.1.3 and PyOTP 2.9.0). In a terminal inside this folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SHOPSHIELD_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
flask --app 'app:create_app' init-db
flask --app 'app:create_app' run
```

Open <http://127.0.0.1:5000>. The key lasts for the current terminal session. If you start a new terminal, activate the environment and set a new key again; changing it signs users out. Never commit or share a real secret key.

The `init-db` command creates `instance/shopshield.sqlite` and adds demo products when the product table is empty. Store credit (EGP 500 per account), products, coupon codes, and transactions are fictional demo data. It does not delete existing data. After updating an existing installation, run `init-db` again to add any new tables; existing logins must sign in again. The database and virtual environment are ignored by Git. Register your own normal test account with a fictional email and a password of at least 10 characters. No administrator is seeded. Follow the demo role instructions below.

### Confirm a demo account

New accounts must confirm their email before login. After registering, open the new `.eml` file for that fictional account inside `instance/mailbox/`, copy its local link into your browser, and select **Confirm email**. This local demo mailbox does not send real email. Messages contain private one-time links and are ignored by Git; do not share them. Links expire after one hour. If a link expires, log in with the correct password to create a new local message. The confirmation page needs JavaScript.

For an existing account, run `init-db` after updating. Its next login with the correct password creates a local confirmation message; old sessions are invalidated until confirmation. The account and other database records are kept. If you use a different local address or port, set `SHOPSHIELD_PUBLIC_URL` to that trusted address before starting the app; its default is `http://127.0.0.1:5000`.

Run the tests with:

```sh
python -m unittest discover -s tests -v
```

Tests use temporary databases and do not modify the demo database. GitHub Actions runs the same discovery command on Python 3.12. For an offline run, install the dependencies in advance and leave SHOPSHIELD_SMTP_HOST unset.

## Phase 2 checkout and account recovery

Review the cart before each payment. A stale review returns the updated cart without charging. Retrying a completed submission opens its original receipt, even if you have since rebuilt the same cart.

If Mailpit is unavailable during registration, wait for the service to restart and register again. A failed send rolls back the new account. For a previously created account, use the original confirmation message or log in after the link expires to request a replacement.

Sign in again after an admin promotion. The shop limits server sessions to eight hours. Set SHOPSHIELD_PUBLIC_URL to the HTTPS origin when using TLS so the browser receives a Secure cookie. Protect the SQLite database and backups because they contain readable authenticator seeds. See [identity coverage](docs/identity-coverage.md) for the simulated course exercises.

See [Phase 1 requirements and design](docs/phase-1-requirements-design.md), the [security coverage matrix](docs/security.md), [architecture & threat model](docs/architecture/threat-model.md), [evidence index](docs/evidence/index.md), and [demo & reports](docs/reports/security-design-report.md) for the current scope and open work.

## Architecture

A browser sends requests to account routes in `app.py`, catalogue routes in `catalogue.py`, and cart and checkout routes in `shop.py`. `mail_demo.py` writes local confirmation messages. Routes validate submitted data and read or write a local SQLite database using parameters. HTML templates in `templates/` show the results; Flask's template engine escapes user-facing values. A signed session cookie and a server-side session record identify a logged-in user; logout removes that record. State-changing forms include a session-based CSRF token. Passwords are stored as hashes, never as plain text. `static/style.css` provides the layout, and `tests/` checks selected behavior using a temporary database. The database is only created after running `init-db`.

Each member must review and understand the work they submit, cite sources, and make meaningful commits for their own contributions.

## References

- Flask documentation: https://flask.palletsprojects.com/
- Python SQLite documentation: https://docs.python.org/3/library/sqlite3.html
- Werkzeug password hashing: https://werkzeug.palletsprojects.com/en/stable/utils/#module-werkzeug.security

## Phase 2 database and demo roles

Back up the database before upgrading an existing installation. Stop writers and use SQLite’s backup command or API. Run `flask --app app:create_app init-db` in the configured local environment. Compose runs this on startup. If an upgrade fails, stop the app and verify the previous schema and records before retrying. Restore a verified backup to a separate location if needed.

Register three fictional accounts through the shop, for example `alice@example.com`, `bob@example.com` and `admin@example.com`. Open each confirmation link in Mailpit and sign out between accounts. Leave Alice and Bob as customers. Promote only the confirmed demo administrator.

```sh
docker compose exec shopshield flask --app app:create_app promote-admin admin@example.com
```

For a local installation omit `docker compose exec shopshield`. The command sets a database role. Open Admin from the navigation bar after promotion. Disabling another account revokes its sessions. Retired products and coupons remain in storage for historical orders. See the [implementation plan](docs/ShopShield-Implementation-Plan.md).
