# Lab 1 and Lab 2 business-logic evidence

This is a local, fictional-data comparison. The intentionally unsafe examples exist only inside `tests/test_checkout.py` as isolated Flask test apps; they are not registered in ShopShield or exposed as routes. The examples are simplified teaching models, not the original PortSwigger labs or a timed red-team exercise.

Run:

```sh
python -m unittest discover -s tests -p 'test_checkout.py' -v
```

| Scenario | Isolated naive example | ShopShield test and observed result |
| --- | --- | --- |
| Lab 1: client changes price | The toy cart returns the client-supplied price `1`. | A product request includes `price=1`; the cart and paid order use the server's EGP 75. The balance falls from EGP 500 to EGP 425. |
| Lab 2: alternating coupons | The toy checks only the last coupon, so `WELCOME5`, `THANKS10`, `WELCOME5` are all accepted. | The first two codes are accepted; applying `WELCOME5` again returns 400. One of each gives a total of EGP 64 on EGP 75. |
| Lab 2: skipping checkout | The toy confirmation page reports success with no prior payment. | A nonexistent order returns 404; checkout on an empty cart returns 400; a confirmation is available only for an order belonging to the signed-in account. |

The suite also checks invalid quantities, insufficient credit, order ownership, cart update/removal and two simultaneous checkout requests. The concurrent test expects one successful checkout, one rejected empty-cart request, one order and a single deduction.

Demo rules: registered users have fictional EGP 500 credit on first checkout. Coupons are fictional, valid once per order and cannot be added to an empty cart. Prices, products and credit are not real payments. Cart data is stored per account in SQLite; it persists until checkout or removal.

These tests exercise selected cases, not every attacker-controlled input or sequence. Real browser/Burp request capture, a timed red-team test, and broader edge-case checks remain pending. Other course topics are tracked separately in `security.md`.
