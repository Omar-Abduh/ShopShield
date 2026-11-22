# Isolated SQL injection comparison

This example uses synthetic data and runs only on the team's machine. It compares a deliberately unsafe SQL statement in an in-memory database with ShopShield's real login route using the same SQL-like email input. It is a learning example, not a vulnerable route or a complete penetration test.

Run from the project folder:

```sh
python -m unittest discover -s tests -p 'test_sql_comparison.py' -v
```

The test checks that the deliberately concatenated query returns a record, then checks that ShopShield returns its invalid-credentials response and does not grant access to `/account`. On the isolated copy used to prepare this evidence, the test passed. Re-run it for the submitted revision and retain the output.

This demonstrates one SQL injection input only. It does not demonstrate the business-logic, two-factor, behavioral, location, passkey, authorization, or other attacks from the course. Those scenarios remain listed in `docs/security.md` and `docs/phase-1-tasks.md`.
