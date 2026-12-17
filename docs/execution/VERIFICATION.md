# ShopShield Verification Log

## Environment (2026-12-17)
- **Tested Code/Test Revision:** `9aca67eff57974c961793ad1bdfde9504e306b9b` (app fixes `d6720c9`, test fixes `9aca67e`)
- **OS:** macOS (Darwin arm64)
- **Python:** 3.12.16 (`.venv`)
- **Runtime Packages:** `Flask==3.1.3`, `PyOTP==2.9.0` (`pip check`: clean)
- **SQLite:** 3.55.0 (`PRAGMA foreign_keys = ON`, `user_version=2`, `.backup` restore verified)
- **Docker:** `Docker version 29.8.0, build 88096ef`
- **Browser:** Chromium `141.0.7390.37` (Playwright `1.56.0`)

## Automated Test Runs (2026-12-17)
1. **Baseline at `f51934f` (`.venv`):** `Ran 100 tests in 13.018s — OK`
2. **After SS-01..SS-03 at `d6720c9` (`.venv`):** `Ran 104 tests in 14.008s — OK`
3. **After SS-09 at `9aca67e` (`.venv`):** `Ran 105 tests in 13.894s — OK`
4. **Clean `git archive 9aca67e` (`.venv` Python):** `Ran 105 tests — OK`
5. **Offline Docker (`shopshield-archive-verify --network none` from `git archive 9aca67e`):** `Ran 105 tests in 19.579s — OK`

## Live Browser & Tool Checks (2026-12-17)
- **Playwright B01 (`1440x900` & `375x844`):** Passed A1/A2/B1 contexts, legacy/expired fixtures, stale password + TOTP reauth, A2 invalidation, repeat-zero, zero horizontal overflow, keyboard focus; 8 screenshots saved in `docs/evidence/B01/`.
- **`pip-audit 2.10.1` (`-r requirements.txt`):** `No known vulnerabilities found`
- **`bandit 1.9.4` (1,089 LOC):** 0 High, 0 Low, 2 Medium (`B608` at `admin.py:93,104`, triaged false positives).
- **CI Local Validation (SS-08):** `.github/workflows/tests.yml` parsed with `pyyaml`; verified `permissions: {contents: read}`, `actions/checkout@v5` (`persist-credentials: false`), `actions/setup-python@v6` (`3.12`), `pip install -r requirements.txt`, and `python -m unittest discover -s tests -v`. **Remote GitHub Actions run blocked by push hold** (Omar to verify run SHA and absence of Node 20 deprecation warnings after authorized push).
