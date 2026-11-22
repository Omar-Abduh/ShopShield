# Lab 3: second-factor account binding comparison

This is an isolated teaching comparison using two fictional accounts and a temporary SQLite database. It is not the course's actual PortSwigger lab, an email delivery system, or a timed red-team exercise.

## Scenario

Alice's correct password has been checked. The attacker tries to make the second-factor step select Bob by submitting Bob's account identifier and a Bob code. The test uses Bob's code as a controlled fixture to focus on the account-binding problem; it does not obtain or brute-force the code.

## What was tested

- **Naive example:** a small function in the test selects an account using a client-supplied identifier. Given Bob's code, it selects Bob. This is a simplified model, not a running vulnerable web application.
- **ShopShield:** after Alice's password, the test submits `user_id=2` and Bob's code to `/two-factor/verify`. The request returns 400 and no account login is granted. It then submits Alice's valid code with the same altered ID; the signed-in account is Alice. ShopShield chooses the user from the server-side challenge, not from that form field.

Run:

```sh
python -m unittest discover -s tests -p 'test_two_factor_comparison.py' -v
```

The test uses temporary data and the real ShopShield route. The existing `tests/test_two_factor.py` also checks selected expired-challenge, used-code and guess-limit cases. Test outcomes must be re-run for the submitted revision.

## Remaining evidence

This comparison doesn't demonstrate the full Lab 3 email-based exploit, automated brute force, timing behavior or a real browser-based attack. Record the agreed red-team exercise, requests and results separately. Two-factor login is optional and the project remains a local demo; see `two-factor.md` for limitations.
