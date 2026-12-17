# ShopShield 12-Minute Live Demonstration Script

## Prerequisites & Fictional Dataset
- Start Docker Compose (`docker compose up --build -d`) with `SHOPSHIELD_SECRET_KEY` set, OR local `.venv` (`flask --app 'app:create_app' init-db` and `run`).
- Pre-prepared fictional accounts:
  - `alice@example.com` (confirmed customer, 500 EGP, optional TOTP enrolled, two active sessions A1 & A2)
  - `bob@example.com` (confirmed customer, 500 EGP, one active session B1)
  - `admin@example.com` (confirmed & promoted via `flask promote-admin admin@example.com`)
- Backup screenshots ready in `docs/evidence/F08/` and offline test command ready.

## Timed Flow (12 Minutes Total)

| Time | Speaker | Topic | Screen Transitions & Actions |
|---|---|---|---|
| 0:00–1:00 | **Omar** | Architecture & overview | Show `README.md` / architecture diagram (`app.py`, `access.py`, `migrations.py`, SQLite, Mailpit). Explain trust boundaries & local-only scope. |
| 1:00–3:00 | **Yassin** | Registration, confirmation, login, profile | Register fictional user → open Mailpit (`127.0.0.1:8025`) → click `#token` confirmation link → log in → save Unicode display name on `/account` → show read-only email & empty/recent orders. |
| 3:00–6:00 | **Ziad** | Catalogue, cart, discounts, newsletter, checkout, receipts | Search `Notebook` (75 EGP) → add to cart → join newsletter (`_newsletter.html`) → apply `WELCOME5`, `THANKS10`, and `NEWS-...` (25% = 18 EGP off → 57 EGP, remaining 443 EGP) → checkout → show masked `'Newsletter reward'` on receipt (`/orders/<id>`). |
| 6:00–7:30 | **Omar** | Administrator functionality | Log in as `admin@example.com` → open `/admin` → edit/retire a product → show customer cart flags unavailable item → show historical receipt remains unchanged → disable a test user & confirm immediate revocation. |
| 7:30–8:15 | **Yassin** | Session management (B01) | Open `/account/sessions` in Alice's browser A1 → show `Current session` badge & timestamps → revoke other sessions → verify A2 redirects to `/login` while A1 & B1 remain active. |
| 8:15–10:15 | **Larry** | Verification & evidence | Run `python -m unittest discover -s tests -v` (100 tests) → show `docs/evidence/feature-acceptance.md`, `course-coverage.md`, `pip-audit` (0 vulns), and `bandit` triage. |
| 10:15–12:00 | **Kamel** | Security design, assessment & status | Walk through `docs/architecture/threat-model.md` (STRIDE/DREAD), `authorization-matrix.md`, and `docs/reports/independent-assessment-report.md` (honestly noting pending human timed assessment status). |
