# Omar's Phase 1 demo notes

## What to say

“ShopShield is our small Python and Flask online-shop project for Software Security. For the first version, we have accounts and a product catalogue. We use SQLite to store demo data. Our focus is to understand where users can send input and how the application protects those entry points.”

“Our current version is a starter. The demo now includes a cart, fictional coupons and checkout. The admin panel, real email delivery and several course security topics are still unfinished. We should not claim they have been tested or completed.”

## Explain the setup simply

1. The browser sends requests to Flask.
2. The account routes in `app.py` handle registration and login; `catalogue.py` handles product pages and search.
3. SQLite stores users and products. Passwords are stored as hashes.
4. The secret key signs session cookies. Forms use a security token to help reject unwanted requests.
5. The test suite creates temporary databases so the demo data is not changed.

## Demo steps

1. Start the application using the commands in `README.md` and open `http://127.0.0.1:5000`.
2. Show the product list, search for `Notebook`, and open a product's details. Explain that products and prices are fictional.
3. Register a fictional demo account with a new email and a password of at least 10 characters. Open its local message in `instance/mailbox/` and confirm the account using its link. Never use a real password.
4. Log in, show the account page, then log out. Open `/account` and show that it redirects to login.
5. Run `python -m unittest discover -s tests -v`. Explain that tests cover selected behavior, not complete security.
6. Show `docs/security.md` and `docs/account-threat-model.md`: point out assets, entry points, and examples that remain pending.

## Practice questions

- **Why Flask?** It is a small Python framework that lets us build routes and pages simply.
- **Why SQLite?** It is a local database suitable for this small demonstration; it is not a deployment plan for a real store.
- **What is a threat model?** A way to identify what we need to protect, who could attack it, and where attacks could enter.
- **What protects passwords?** We store password hashes using Werkzeug, not the original passwords.
- **What is missing?** Real email delivery, newsletter, admin and several security topics; check the security matrix for the current list.

## Verification performed

On November 22, 2026, headless Chrome checked the catalogue at 1440×900 and 390×844 in a temporary local instance. Both pages displayed without horizontal overflow. At desktop width, a fictional account was registered and used to log in; search and logout worked. This check did not cover every screen at mobile width, accessibility, all security scenarios, or the live discussion. The team must rehearse and review its own parts.
