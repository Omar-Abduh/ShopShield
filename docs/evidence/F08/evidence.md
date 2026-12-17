# Evidence Record — F08: Usability, Security Headers & Reliability

- **Evidence ID:** EV-F08-01
- **Feature ID:** F08
- **Course reference:** L03, L09, Lab 9, A03
- **Requirement:** Accessible navigation (`#main` skip link, labels, focus styles, empty states), responsive layout at 375 px and 1440 px without horizontal overflow, strict security response headers, and clean Docker/Mailpit recovery.
- **Expected behavior:** Security headers (CSP, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP/CORP/COEP, `Cache-Control: no-store`) are set; keyboard-only purchase succeeds; Mailpit outage rolls back cleanly.
- **Actual observed behavior:** All UI and response header tests pass (`105/105` in `.venv` and clean archive at `9aca67e`; historically `104/104` at `d6720c9`, `100/100` at `f51934f`, and `94/94` at `bf99a9d`); `pip-audit` reports 0 known vulnerabilities; historical Playwright screenshots exist at `profile-375.png`, `profile-1440.png`, `receipt-375.png`, `receipt-1440.png`.
- **Implementation file:** `response_headers.py`, `templates/base.html`, `static/style.css`, `Dockerfile`, `compose.yaml`
- **Implementation function:** `register_headers`, `browser_headers`, `request_error`
- **Test name:** `test_ui.py` (4 tests), `test_response_headers.py`, `test_mailpit.py`
- **Git revision:** `9aca67eff57974c961793ad1bdfde9504e306b9b` (code/tests), `96c71d2` (CI workflow); historical baseline `bf99a9d`
- **Environment:** Python 3.12.16, Docker 29.8.0 (`--network none`), Chromium 141.0.7390.37 (prior run)
- **Date:** 2026-12-17
- **Sanitized screenshot or output:** `docs/evidence/F08/profile-375.png`, `profile-1440.png`, `receipt-375.png`, `receipt-1440.png`
- **Reviewer:** Larry (Pending independent human review)
- **Status:** Automated & Docker checks passed; physical mobile device unchecked
- **Limitations:** Physical mobile device not tested; OWASP ZAP passive scan not run in this environment; remote GitHub Actions CI run pending push.
- **Follow-up owner:** Ziad & Omar (code) / Larry (review)
