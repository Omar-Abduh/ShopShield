# Evidence Record — F04: Newsletter & Coupons

- **Evidence ID:** EV-F04-01
- **Feature ID:** F04
- **Course reference:** L02, Lab 2, A01, A05, A06
- **Requirement:** Support DB-backed public coupons (`WELCOME5` 5%, `THANKS10` 10%) and one 10% private newsletter reward (`NEWS-...`) per confirmed account, capped at 30% combined, rounded down once in whole EGP, and consumed only on successful checkout.
- **Expected behavior:** 75 EGP notebook with `WELCOME5`+`THANKS10` deducts 11 (total 64); adding 10% reward deducts 18 (total 57, remaining credit 443). Concurrent signups yield at most 1 grant; failed payment or removal preserves the reward; private code is masked in receipts.
- **Actual observed behavior:** All pricing, cap, allocation, tie-breaking, concurrency, masking, and rollback tests pass.
- **Implementation file:** `pricing.py`, `newsletter.py`, `shop.py`, `templates/_newsletter.html`
- **Implementation function:** `allocate_discounts`, `cart_data`, `newsletter`, `apply_coupon`
- **Test name:** `test_pricing.py` (5 tests), `test_newsletter.py` (4 tests)
- **Git revision:** `d6720c93957ae7c1a005654785380c8c03d11d77` (verified on clean archive; historical baseline bf99a9d)
- **Environment:** Python 3.12.16 `.venv` and Python 3.12 Docker (`--network none`)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `test_private_reward_lifecycle ... ok`, `test_discount_allocation_and_snapshot ... ok`
- **Reviewer:** Larry (Pending independent human review)
- **Status:** Automated checks passed; awaiting independent human review
- **Limitations:** None beyond general local-demo scope.
- **Follow-up owner:** Ziad (code) / Larry (review)
