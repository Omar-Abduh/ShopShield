# Likely Instructor Questions & Technical Answers

1. **Why store TOTP secrets without application-level encryption?**
   It is a documented local-demo limitation (`docs/two-factor.md`, `docs/architecture/threat-model.md`). Mitigated operationally by keeping SQLite and backups private; production would use envelope encryption/KMS.
2. **How do you prevent double-charging on checkout retries or concurrent clicks?**
   `access.py` acquires `BEGIN IMMEDIATE` on POST, `shop.py:purchase` checks `orders(user_id, checkout_id)` for idempotency, verifies the HMAC `review_token`, and uses conditional `UPDATE wallets ... WHERE balance >= ?` (`rowcount == 1`).
3. **Why did Bandit flag `admin.py` lines 93 and 104 (`B608`)?**
   `table`, `where`, and `fields` are hardcoded literal constants chosen from boolean branches (`products = section == 'products'`), never user input; all values (`item_id`, `values`) use `?` parameters.
4. **Why are Labs 4, 5, and 8 isolated in `tests/test_identity_labs.py`?**
   They are teaching simulations without application imports so they cannot mint real shop sessions or roles, keeping the running shop simple while awaiting instructor confirmation on live integration scope.
5. **How does B01 Session Management protect against stolen-cookie revocation abuse?**
   Revoking other sessions requires CSRF, explicit confirmation, and recent authentication (`last_verified_at` within 15 minutes); if stale, the user must reconfirm their password and enrolled TOTP code.
6. **What happens if Mailpit is down during registration?**
   `app.py:register` catches `OSError`, rolls back the SQLite insert, unlinks any partial `.eml`, and returns 503 so no unconfirmed duplicate account is left behind.
