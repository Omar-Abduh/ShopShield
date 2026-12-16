# ShopShield verification

## 01 · Baseline on 16 December 2026

A clean archive of main at `9ec188645206f0c323442f9854ff4c28ebe82e17` passed 52 tests in 7.448 seconds on Python 3.12.16. The system Python 3.9.6 lacked PyOTP. Use an isolated environment.

```sh
checkout=$(mktemp -d)
git archive 9ec188645206f0c323442f9854ff4c28ebe82e17 | tar -x -C "$checkout"
cd "$checkout"
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip freeze
.venv/bin/python -m unittest discover -s tests -v
```

The observed environment contained Flask 3.1.2, PyOTP 2.9.0, blinker 1.9.0, click 8.5.1, itsdangerous 2.2.0, Jinja2 3.1.6, MarkupSafe 3.0.4 and Werkzeug 3.1.9. Only Flask and PyOTP are pinned. The SMTP test uses a mock.

## Decisions still open

| Owner | Decision and checkpoint |
|---|---|
| Omar | Confirm team size, project name, Week 14 date, submission channel and assessment window with the instructor before scheduling the exercise. |
| Kamel and Larry | Confirm the requested additional demonstrations and comparison format. Verify outstanding [Phase 1 tasks](phase-1-tasks.md) against the [evidence index](evidence/index.md). |
| Yassin | Before 09, confirm synthetic timing, location, hours, passkey and SAML requirements. Check for Lab 6 and updated materials. |
| Team | Record B01 inclusion or deferral before candidate freeze. A deferred bonus requires no release test or demonstration. |

The [plan](ShopShield-Implementation-Plan.md) supplies the lecture, lab and brief references. This run did not independently check the LMS, instructor feedback, live email or browser behavior.

## 02 · Database upgrade

Run `python -m unittest discover -s tests -p test_migrations.py -v` in the configured environment, then repeat full discovery. The fixture in `tests/phase1.sql` copies the schema from the pinned revision. The rollback test backs up a fictional database, interrupts creation of the last table, compares the reopened database with the backup, writes a legacy row and retries.

On 16 December 2026 the four migration tests and 52 existing tests passed locally. An isolated Compose project served the catalogue before and after restarting the shop container. An edited WELCOME5 value of 8 survived startup. The rehearsal used disposable volumes and did not exercise mail delivery. Ziad’s independent review is pending.

## 03 · Access and security events

Run full discovery including `test_access.py` and `test_events.py`. The admin status endpoint in the tests exists only in the fixture. The actual admin screens belong to 07. Kamel’s independent review is pending.

## 05 · Pricing decision

Omar approved the 10% newsletter reward and 30% combined cap on 16 December 2026. WELCOME5 and THANKS10 start at 5% and 10%. Round the combined deduction down once, then allocate leftover pounds by fractional remainder and normalized code. A third public fixture models the extra 10% for arithmetic tests. Private reward issuance and redemption belong to 06. Larry’s independent review is pending.

## Local test results on 16 December 2026

Python 3.12.16 passed all 60 tests with change 03 alone (`3e1b77b`) and all 65 with 05 integrated (`b24f40b`). Run `python -m unittest discover -s tests -v` in the configured environment. The migration fixture deliberately logs unknown coupon entries. The test client rendered the cart and receipt. Browser and Compose checks for these changes remain open.

## 04, 06 and 07 · 16 December 2026

| Revision | Python 3.12.16 full suite | New coverage |
|---|---|---|
| 3178cdd | 68 passed | Display names, account isolation and order history |
| bdc61bd | 72 passed | Concurrent signup, one redemption, private code masking and rollback |
| bb6d5fa | 78 passed | Admin permissions, user status, product and coupon lifecycle, stale edits and changed discounts |

A clean archive of bb6d5fa passed full discovery and a Chromium smoke check using preconfirmed fictional accounts. At 375 and 1440 pixels the checked pages had no horizontal document overflow. A customer saved a display name, joined the newsletter and paid EGP 68 for the EGP 75 notebook. An admin opened all three management screens and created a product. The run did not exercise email delivery, Docker or physical devices.

Product names and descriptions are limited to 100 and 500 characters. Prices range from 1 to 1,000,000 whole EGP. Public coupon rates range from 1 to 30%, and NEWS- is reserved. Admin edits increment revisions. The browser submits a signed cart review with checkout. Older clients can omit it only for unedited records. Change 08 still needs mandatory review for every client and a unique checkout identifier. Independent reviews by Kamel and Larry remain open.

## Changes 08–10 · 16 December 2026

| Build | Result |
|---|---|
| 08 · 8664987 | 82 tests passed with mandatory signed reviews, same-receipt retries, a disabled buyer and interrupted checkout rollback. |
| 09 · a0802ef | 89 tests passed including session renewal, cancellation and the [isolated identity exercises](identity-coverage.md). |
| 10 · integrated | 94 tests passed on Python 3.12.16 and 94 passed in the Python 3.12 Docker image with networking disabled and tests mounted read-only. |

The staged builds used a clean environment with the final Flask patch. pip-audit 2.10.1 reported PYSEC-2026-2151 against Flask 3.1.2. After updating to 3.1.3, pip check passed and pip-audit reported no known vulnerabilities for the eight installed runtime packages. Other versions were PyOTP 2.9.0, blinker 1.9.0, click 8.5.1, itsdangerous 2.2.0, Jinja2 3.1.6, MarkupSafe 3.0.4 and Werkzeug 3.1.9. Transitive dependencies remain unpinned.

### F08 · Browser and recovery checks

Playwright drove Chromium 141.0.7390.37 against a disposable Compose project. At both widths the browser registered a fictional user, opened a real local Mailpit message, confirmed the account, handled duplicate signup and failed login, saved a 60-character name, joined the newsletter, handled empty search and missing product, recovered from insufficient credit and paid EGP 68 for a notebook. The keyboard check used Tab and Enter to skip navigation, reach the name field and submit it. No horizontal document overflow was observed at the checked states.

| Width | After profile save | Receipt without private code |
|---|---|---|
| 375 px | [Mobile account](evidence/F08/profile-375.png) | [Mobile receipt](evidence/F08/receipt-375.png) |
| 1440 px | [Desktop account](evidence/F08/profile-1440.png) | [Desktop receipt](evidence/F08/receipt-1440.png) |

At 375 px, stopping Mailpit caused a registration failure. Restarting Mailpit allowed the same address to register and confirm. Restarting the shop preserved the session and order history. Separate browser checks used a 100-character product name, 500-character description and retirement while in a cart. The customer could remove the unavailable product. The header tests cover CSP, MIME sniffing, frame restrictions, referrer policy, restricted permissions and cross-origin isolation. Confirmation uses an external same-origin script.

These runs used synthetic records and browser viewports. A separate keyboard-only test completed login, product selection, cart review and payment at both widths. Physical devices, live identity integrations and independent team review remain unverified.
