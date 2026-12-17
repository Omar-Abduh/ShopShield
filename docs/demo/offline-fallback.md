# Offline Demonstration Fallback

If Docker, Mailpit, or live browser networking is unavailable during the demonstration:
1. **Local Python `.venv` Fallback:**
   ```sh
   source .venv/bin/activate
   export SHOPSHIELD_SECRET_KEY="demo-only-key"
   unset SHOPSHIELD_SMTP_HOST
   flask --app 'app:create_app' init-db
   flask --app 'app:create_app' run
   ```
   Confirmation messages will be written as `0600` `.eml` files in `instance/mailbox/`.
2. **Offline Test Suite Fallback:**
   - Local: `python -m unittest discover -s tests -v` (100 tests).
   - Docker offline: `docker run --rm --network none -e SHOPSHIELD_SECRET_KEY=verify-only -v "$PWD/tests:/app/tests:ro" shopshield-verify python -m unittest discover -s tests -v`.
3. **Static Screenshots Fallback:**
   Use sanitized captures in `docs/evidence/F08/` (`profile-375.png`, `profile-1440.png`, `receipt-375.png`, `receipt-1440.png`).
