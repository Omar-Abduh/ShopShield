# ShopShield

ShopShield is a small Python online shop for the CET431 Software Security project. This is a **Phase 1 starter**, intended for a local course environment. Products and prices are fictional.

## What works

- Register, log in, log out, and view your account email.
- Browse products, open product details, and search by name.
- Basic protections: password hashing, parameterized database queries, CSRF tokens on forms, escaped templates, and a login check for the account page.
- Optional authenticator-app two-factor login; see [two-factor setup](docs/two-factor.md).

Email confirmation, profile editing, shopping cart, checkout, orders, coupons, newsletter, and admin features are not implemented yet. This is not ready for real users or public deployment.

## Run locally

Requires Python 3.9 or later. In a terminal inside this folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SHOPSHIELD_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
flask --app 'app:create_app' init-db
flask --app 'app:create_app' run
```

Open <http://127.0.0.1:5000>. The key lasts for the current terminal session. If you start a new terminal, activate the environment and set a new key again; changing it signs users out. Never commit or share a real secret key.

The `init-db` command creates `instance/shopshield.sqlite` and adds demo products when the product table is empty. It does not delete existing data. After updating an existing installation, run `init-db` again to add any new tables; existing logins must sign in again. The database and virtual environment are ignored by Git. Register your own normal test account with a fictional email and a password of at least 10 characters. There is **no admin account yet**.

Run the tests with:

```sh
python -m unittest discover -s tests -v
```

Tests use temporary databases and do not modify the demo database.

## Architecture

A browser sends requests to account routes in `app.py` and catalogue routes in `catalogue.py`. Routes validate submitted data and read or write a local SQLite database using parameters. HTML templates in `templates/` show the results; Flask's template engine escapes user-facing values. A signed session cookie and a server-side session record identify a logged-in user; logout removes that record. State-changing forms include a session-based CSRF token. Passwords are stored as hashes, never as plain text. `static/style.css` provides the layout, and `tests/` checks selected behavior using a temporary database. The database is only created after running `init-db`.

Each member must review and understand the work they submit, cite sources, and make meaningful commits for their own contributions.

## References

- Flask documentation: https://flask.palletsprojects.com/
- Python SQLite documentation: https://docs.python.org/3/library/sqlite3.html
- Werkzeug password hashing: https://werkzeug.palletsprojects.com/en/stable/utils/#module-werkzeug.security
