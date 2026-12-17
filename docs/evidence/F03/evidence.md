# Evidence Record — F03: Shopping Cart

- **Evidence ID:** EV-F03-01
- **Feature ID:** F03
- **Course reference:** L02, L03, Lab 1, Lab 2, A01, A05
- **Requirement:** Add, update (1–99), and remove cart items per authenticated account; isolate carts between accounts; flag retired/unavailable items with a remove action.
- **Expected behavior:** Client-supplied prices are ignored; quantities outside 1–99 return 400; Customer B cannot see or alter Customer A's cart.
- **Actual observed behavior:** All cart lifecycle, isolation, unavailable-item, and accessible-label tests pass.
- **Implementation file:** `shop.py`, `pricing.py`, `templates/cart.html`
- **Implementation function:** `cart`, `render_cart`, `add_to_cart`, `change_cart`, `cart_data`
- **Test name:** `test_checkout.py`, `test_admin.py:test_product_lifecycle`, `test_ui.py:test_cart_controls_name_the_item`
- **Git revision:** `d6720c93957ae7c1a005654785380c8c03d11d77` (verified on clean archive; historical baseline bf99a9d)
- **Environment:** Python 3.12.16 `.venv` and Python 3.12 Docker (`--network none`)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `test_update_and_remove_only_use_valid_quantities ... ok`
- **Reviewer:** Larry (Pending independent human review)
- **Status:** Automated checks passed; awaiting independent human review
- **Limitations:** None beyond general local-demo scope.
- **Follow-up owner:** Ziad (code) / Larry (review)
