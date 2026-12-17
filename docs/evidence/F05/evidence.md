# Evidence Record — F05: Checkout & Receipts

- **Evidence ID:** EV-F05-01
- **Feature ID:** F05
- **Course reference:** L01, L02, L03, L06, Lab 1, Lab 2, A01
- **Requirement:** Atomic `BEGIN IMMEDIATE` checkout with signed cart review token, authoritative price/eligibility recalculation, single wallet debit, immutable order/item/discount snapshots, idempotent retries returning original receipt, and owner-scoped receipts.
- **Expected behavior:** Stale prices/coupons return 409 without debit; disabled accounts cannot pay; concurrent checkouts charge once; interrupted writes roll back all tables; Customer B receives 404 on Customer A's order.
- **Actual observed behavior:** All checkout, concurrency, retry, rollback, and event redaction tests pass.
- **Implementation file:** `shop.py`, `pricing.py`, `events.py`
- **Implementation function:** `checkout`, `purchase`, `review_token`, `order_detail`, `orders`
- **Test name:** `test_checkout.py` (12 tests), `test_events.py:test_checkout_outcomes_and_redaction`
- **Git revision:** `d6720c93957ae7c1a005654785380c8c03d11d77` (verified on clean archive; historical baseline bf99a9d)
- **Environment:** Python 3.12.16 `.venv` and Python 3.12 Docker (`--network none`)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `test_interrupted_order_rolls_back_every_table ... ok`, `test_retry_returns_same_receipt_after_identical_cart_rebuilt ... ok`
- **Reviewer:** Kamel (Pending independent human review)
- **Status:** Automated checks passed; awaiting independent human review
- **Limitations:** Fictional 500 EGP demo credit only; no real payment gateway.
- **Follow-up owner:** Omar & Ziad (code) / Kamel (review)
