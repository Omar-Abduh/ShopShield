# ShopShield Verification Log

## Environment (2026-12-17)
- **Tested Code/Test Revision:** `7439b66e6755fa7a3aaa422541dd6cf409465f08` (app fixes `d6720c9`, v1→v2 tests `9aca67e`, SS-10 tests `7439b66`)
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
4. **After SS-10 at `7439b66` (`.venv`):** `Ran 105 tests in 14.810s — OK` (plus `test_sessions.py` repeated 3x: 8/8 OK each)
5. **Clean `git archive 7439b66` (`.venv` Python):** `Ran 105 tests — OK`
6. **Offline Docker (`shopshield-r3-verify --network none` from `git archive 7439b66`):** `Ran 105 tests in 19.371s — OK`
7. **Historical:** `94` tests (`bf99a9d`), `100` tests (`f51934f`, `b2df226` Docker `17.366s`), `104` tests (`d6720c9` clean archive `13.780s`), `105` tests (`9aca67e` Docker `19.579s`).

## Live Browser & Tool Checks (2026-12-17)
- **Playwright B01 (`1440x900` & `375x844`, Chromium `141.0.7390.37`) — 10 Real PNGs (5 states × 2 widths):**
  - *8 Original Captures (revision `d6720c9`, doc commit `f68a4b2`):* `sessions-list-{1440,375}.png`, `sessions-reauth-{1440,375}.png`, `sessions-revoked-{1440,375}.png`, `sessions-repeat-{1440,375}.png`.
  - *2 Enrolled-MFA Captures (revision `9aca67e`, doc commit `8ec9b19`):* `sessions-reauth-mfa-{1440,375}.png` (empty password + TOTP fields before input).
  - Verified A1/A2/B1 contexts, legacy/expired fixtures, rejected & valid MFA, A2 invalidation, repeat-zero, zero horizontal overflow, and keyboard focus.
- **Slide 10 Preview (`SS-11`, `docs/execution/slide10-preview.png`):** Cropped lower form of `sessions-reauth-mfa-375.png` (`375x605`) placed at `left=8.10", top=1.35", w=3.44", h=5.55"` (previously `22.35"` height overflowing `7.50"` slide); 0 overflows across all 15 slides (`python-pptx` bounds check + Playwright render).
- **`pip-audit 2.10.1` (`-r requirements.txt`):** `No known vulnerabilities found`
- **`bandit 1.9.4` (1,089 LOC):** 0 High, 0 Low, 2 Medium (`B608` at `admin.py:93,104`, triaged false positives).
- **CI Local Validation (SS-08):** `.github/workflows/tests.yml` parsed with `pyyaml`; verified `permissions: {contents: read}`, `actions/checkout@v5` (`persist-credentials: false`), `actions/setup-python@v6` (`3.12`), `pip install -r requirements.txt`, and `python -m unittest discover -s tests -v`. **Remote GitHub Actions run blocked by push hold** (Omar to verify run SHA and absence of Node 20 deprecation warnings after authorized push).
