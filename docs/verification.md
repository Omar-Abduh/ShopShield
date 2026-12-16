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
| Ziad and Omar | Before 05, approve or revise the proposed 10% newsletter reward and 30% combined cap. The two existing public rates stay at 5% and 10%. |
| Team | Record B01 inclusion or deferral before candidate freeze. A deferred bonus requires no release test or demonstration. |

The [plan](ShopShield-Implementation-Plan.md) supplies the lecture, lab and brief references. This run did not independently check the LMS, instructor feedback, live email or browser behavior.

## 02 · Database upgrade

Run `python -m unittest discover -s tests -p test_migrations.py -v` in the configured environment, then repeat full discovery. The fixture in `tests/phase1.sql` copies the schema from the pinned revision. The rollback test backs up a fictional database, interrupts creation of the last table, compares the reopened database with the backup, writes a legacy row and retries.

On 16 December 2026 the four migration tests and 52 existing tests passed locally. An isolated Compose project served the catalogue before and after restarting the shop container. An edited WELCOME5 value of 8 survived startup. The rehearsal used disposable volumes and did not exercise mail delivery. Ziad’s independent review is pending.
