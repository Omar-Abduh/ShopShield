# ShopShield Phase 1: requirements and design

## Goal and scope

ShopShield is a small, local e-commerce application for the CET431 Software Security project. The first version lets the team demonstrate a working shop and test security topics covered in the labs. All products, prices, coupons, balances and orders are fictional; no real payment or customer data is involved.

## Team

Omar, Yassin and Ziad are the blue team. Kamel and Larry are the red team. The user stated that the instructor permitted a five-person team. Each person must understand and explain their own work and follow the course's rules for sources and AI use.

## Current functional requirements

| Feature | Current behavior | Status |
| --- | --- | --- |
| Accounts | Register, confirm through a local demo mailbox, log in, log out, view account, and optionally enable an authenticator code. | Working local demo. Profile editing is missing. |
| Catalogue | List products, search by name, and view a product. | Working starter. |
| Cart | Add, update and remove items; cart is stored per signed-in account in SQLite. | Working demo. |
| Coupons | Apply `WELCOME5` and `THANKS10`, once each per order. | Working fictional codes. Newsletter signup is missing. |
| Checkout and orders | Pay from fictional EGP 500 starting credit, see confirmation and view owned order history. | Working demo; not real payment. |
| Admin | Manage users, products and coupons. | Not implemented. |

## Architecture

The browser sends requests to Flask. `app.py` handles accounts and shared security checks, `two_factor.py` handles optional authenticator verification, `catalogue.py` serves product pages, and `shop.py` handles cart, coupons and checkout. SQLite stores account, product, cart, balance, order and session records. Jinja templates present the pages. Tests use separate temporary databases.

Checkout is a server-side transaction: read stored prices and cart items, apply the permitted coupon rules, check and deduct store credit, create the order, and clear the cart. A confirmation page only reads an order belonging to the signed-in user. The client does not choose the price or final total.

## Security design and evidence

The application hashes passwords, uses parameterized SQL, escapes HTML output, checks form CSRF tokens, checks server-side sessions and revokes them on logout. Password and second-factor attempts have basic limits. A second-factor challenge is bound to the account whose password was verified. The server computes prices and enforces coupon and checkout rules.

See `security.md` for the current coverage matrix, `account-threat-model.md` for assets, actors and entry points, `business-logic-evidence.md` for Lab 1/2 examples, and `lab3-comparison.md` for one second-factor account-binding example. These are selected checks, not proof of complete course coverage.

## Verification and open decisions

The cart, coupons, checkout and order history were exercised in local desktop and phone-sized Chrome with fictional accounts. Automated tests cover selected tampering, invalid inputs, replay, order ownership and simultaneous checkout. The full authenticator flow and local email-confirmation flow were also exercised in local browsers using fictional accounts.

The team still needs real red-team testing and recorded evidence, to review Labs 4 and 5 and the applicability of their checks with the instructor, and to confirm whether a Lab 6 exists. Behavioral detection, location/access-time checks, passkeys, newsletter and admin are not implemented. Email confirmation uses a local demo mailbox rather than sending real email. The complete security reports and full-project features must not be represented as finished.
