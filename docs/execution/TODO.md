# ShopShield Execution TODO

> **Active Remediation Tracker:** [REMEDIATION-TODO.md](REMEDIATION-TODO.md) (SS-01 through SS-08).

Status legend:
- `[ ]` Pending
- `[~]` In progress
- `[x]` Implemented and verified
- `[!]` Blocked (genuine external/human dependency)
- `[R]` Awaiting independent review
- `[D]` Deferred by explicit decision

---

## Startup & Baseline Verification

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| START-01 | Read all project instructions | Omar | Team | - | [x] | Master prompt and AGENTS/rules read | - | `docs/Antigravity-Master-Prompt.md` | `bf99a9d` | Master prompt untracked by design |
| START-02 | Read full implementation plan | Omar | Team | - | [x] | Plan and Appendices A & B read | - | `docs/ShopShield-Implementation-Plan.md` | `bf99a9d` | - |
| START-03 | Inspect repository structure | Omar | Team | - | [x] | All source, template, static, test, config files listed | - | `docs/execution/STATUS.md` | `bf99a9d` | - |
| START-04 | Inspect current Git branch and remotes | Omar | Team | - | [x] | Branch `main...origin/main` verified | - | `docs/execution/STATUS.md` | `bf99a9d` | - |
| START-05 | Record current HEAD | Omar | Team | - | [x] | `bf99a9d8b7647b91897093c6d060503828bbd6ec` recorded | - | `docs/execution/VERIFICATION.md` | `bf99a9d` | - |
| START-06 | Inspect working-tree changes | Omar | Team | - | [x] | `M .DS_Store` noted | - | `docs/execution/STATUS.md` | `bf99a9d` | - |
| START-07 | Identify unrelated local files | Omar | Team | - | [x] | `ShopShield-Phase-1-Presentation.pptx`, `docs/Antigravity-Master-Prompt.md`, `docs/superpowers/`, `repo.txt` preserved | - | `docs/execution/STATUS.md` | `bf99a9d` | - |
| START-08 | Inspect existing commit history | Omar | Team | - | [x] | Commit history and contributor identities verified | - | `docs/execution/STATUS.md` | `bf99a9d` | - |
| START-09 | Inspect current CI status | Omar | Team | - | [x] | `.github/workflows/tests.yml` inspected | - | `.github/workflows/tests.yml` | `bf99a9d` | Remote Actions UI not queried without auth |
| START-10 | Verify Python and dependency versions | Omar | Team | - | [x] | Python 3.12.16, Flask 3.1.3, PyOTP 2.9.0, `pip check` clean | - | `docs/execution/VERIFICATION.md` | `bf99a9d` | - |
| START-11 | Create isolated verification environment | Omar | Team | - | [x] | `.venv` created with Python 3.12.16 | - | `.venv/` | `bf99a9d` | - |
| START-12 | Run complete existing test suite | Omar | Team | START-11 | [x] | `python -m unittest discover -s tests -v` passes | All 94 tests | `docs/execution/VERIFICATION.md` | `bf99a9d` | - |
| START-13 | Compare results with 94-test baseline | Omar | Team | START-12 | [x] | 94 passed in 10.149s matches baseline | All 94 tests | `docs/execution/VERIFICATION.md` | `bf99a9d` | - |
| START-14 | Create persistent execution documents | Omar | Team | START-01..13 | [x] | `TODO.md`, `STATUS.md`, `DECISIONS.md`, `VERIFICATION.md` created | - | `docs/execution/` | Pending | - |
| START-15 | Produce gap analysis before implementation | Omar | Team | START-14 | [x] | Gaps across Phases 01–14 recorded in `STATUS.md` | - | `docs/execution/STATUS.md` | Pending | - |

---

## Phase 01 — Baseline, Scope and Course Requirements
*Primary owners: Kamel and Larry | Reviewer: Omar*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P01-01 | Verify current repository revision | Kamel/Larry | Omar | START-05 | [x] | Revision `bf99a9d` verified | - | `docs/execution/VERIFICATION.md` | `bf99a9d` | - |
| P01-02 | Verify original Phase 1 baseline records | Kamel/Larry | Omar | P01-01 | [x] | `9ec1886` 52-test baseline documented in `verification.md` | - | `docs/verification.md` | `7b885ce` | - |
| P01-03 | Verify latest integrated test count | Kamel/Larry | Omar | START-12 | [x] | 94 baseline (`bf99a9d`), 100 initial B01 (`f51934f`), 104 (`d6720c9`), 105 (`9aca67e`) verified | All 105 tests | `docs/execution/VERIFICATION.md` | `9aca67e` | - |
| P01-04 | Reconcile `docs/verification.md` with actual results | Larry | Omar | P01-03 | [x] | `VERIFICATION.md` reflects current verification | - | `docs/execution/VERIFICATION.md` | - | - |
| P01-05 | Review all lecture references in Appendix A | Kamel/Larry | Omar | - | [x] | L01–L09 mapped to controls and evidence | - | `docs/evidence/course-coverage.md` | - | - |
| P01-06 | Review all laboratory references in Appendix A | Kamel/Larry | Omar | - | [x] | Labs 1–9 mapped to controls/simulations | - | `docs/evidence/course-coverage.md` | - | Lab 6 not provided |
| P01-07 | Verify outstanding Phase 1 feedback | Kamel/Larry | Omar | - | [!] | `phase-1-tasks.md` items reconciled | - | `docs/execution/DECISIONS.md` | - | Instructor feedback external |
| P01-08 | Verify requirement for additional demonstrations | Kamel/Larry | Omar | - | [x] | A01–A06 paired demos tracked | - | `docs/evidence/index.md` | - | Instructor format confirmation open |
| P01-09 | Record missing or unavailable course materials | Kamel/Larry | Omar | - | [x] | Lab 6 absence recorded in `DECISIONS.md` | - | `docs/execution/DECISIONS.md` | Pending | LMS access external |
| P01-10 | Confirm distinction between Lecture 6 and Lab 6 | Kamel/Larry | Omar | - | [x] | Lecture 6 = recap quiz; Lab 6 = not published | - | `docs/ShopShield-Implementation-Plan.md` | `bf99a9d` | - |
| P01-11 | Maintain list of instructor-dependent decisions | Omar/Kamel | Team | - | [x] | Tracked in `docs/execution/DECISIONS.md` | - | `docs/execution/DECISIONS.md` | Pending | Awaiting instructor reply |
| P01-12 | Confirm official submission deadline when available | Omar | Team | - | [!] | Confirmed calendar date from instructor | - | `docs/execution/DECISIONS.md` | - | Blocked on instructor |
| P01-13 | Confirm submission channel when available | Omar | Team | - | [!] | Confirmed LMS/channel from instructor | - | `docs/execution/DECISIONS.md` | - | Blocked on instructor |
| P01-14 | Reconcile five-person arrangement with course rules | Omar | Team | - | [!] | Instructor confirmation recorded | - | `docs/execution/DECISIONS.md` | - | Blocked on instructor |
| P01-15 | Reconcile all feature IDs F01–F08 and B01 | Larry | Omar | - | [x] | Feature acceptance matrix covers F01–F08 + B01 | - | `docs/evidence/feature-acceptance.md` | - | - |
| P01-16 | Assign stable evidence identifiers | Larry | Omar | - | [x] | Stable IDs assigned in `evidence/` | - | `docs/evidence/index.md` | - | - |
| P01-17 | Record unresolved scope questions | Kamel/Larry | Omar | - | [x] | Unresolved questions listed in `DECISIONS.md` | - | `docs/execution/DECISIONS.md` | Pending | - |

---

## Phase 02 — Database Migrations
*Primary owner: Omar | Reviewer: Ziad*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P02-01..21 | Verify fresh/legacy migration, data preservation, FKs, rollback, `.backup` restore, `promote-admin` | Omar | Ziad | - | [R] | `test_migrations.py` & `.backup` restore pass; awaiting Ziad review | `test_migrations.py` | `docs/execution/VERIFICATION.md` | `f78e933` | Awaiting independent human review |

---

## Phase 03 — Authorization and Security Events
*Primary owner: Omar | Reviewer: Kamel*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P03-01..21 | Verify centralized access policy, ownership, CSRF, disablement revocation, security events, and authorization decision table | Omar | Kamel | P02 | [R] | All protected routes use `access.py`; `events.py` logs sanitized events; `authorization-matrix.md` verified | `test_access.py`, `test_events.py` | `docs/architecture/authorization-matrix.md` | `3e1b77b` | Awaiting Kamel review |

---

## Phase 04 — Customer Accounts
*Primary owner: Yassin | Reviewer: Kamel*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P04-01..17 | Verify account page, read-only email, display name validation (Unicode/1-60/trim/no control chars), escaping, order history, separate forms, responsive layout | Yassin | Kamel | P03 | [R] | Profile edits affect only `display_name`; orders remain private | `test_profile.py` | `docs/evidence/F06/evidence.md` | `3178cdd` | Awaiting Kamel review |

---

## Phase 05 — Pricing and Coupons
*Primary owner: Ziad | Reviewer: Larry*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P05-01..20 | Verify `pricing.py`, DB-backed coupons, normalization, 30% cap, whole-EGP allocation/tie-breaking, 75->64 & 75->57 examples, snapshots, isolation | Ziad | Larry | P02 | [R] | Cart, checkout, receipt reconcile exactly in whole EGP | `test_pricing.py` | `docs/evidence/F04/evidence.md` | `b24f40b` | Awaiting Larry review |

---

## Phase 06 — Newsletter Rewards
*Primary owner: Ziad | Reviewer: Larry*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P06-01..20 | Verify single reward per confirmed account, concurrency, ownership, private code exclusion/masking, atomic issuance & redemption, rollback | Ziad | Larry | P03, P05 | [R] | Max 1 reward per account; consumed once on successful payment | `test_newsletter.py` | `docs/evidence/F04/evidence.md` | `bdc61bd` | Awaiting Larry review |

---

## Phase 07 — Admin Management
*Primary owner: Omar | Reviewer: Kamel*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P07-01..35 | Verify admin user status, product CRUD/retire/restore, public coupon CRUD/retire/restore, revision checks, CSRF, audit events, customer effects, mobile & keyboard | Omar | Kamel | P03, P05 | [R] | Only active admins can manage resources; customer views & historical receipts accurate | `test_admin.py`, `test_ui.py` | `docs/evidence/F07/evidence.md` | `bb6d5fa` | Awaiting Kamel review |

---

## Phase 08 — Checkout Integrity and Idempotency
*Primary owners: Omar and Ziad | Reviewer: Larry*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P08-01..27 | Verify `BEGIN IMMEDIATE` transaction boundary, signed cart review, quote binding, revision/price/coupon/retired/disabled checks, single debit, idempotent retry, rollback | Omar/Ziad | Larry | P06, P07 | [R] | Atomic purchase or unchanged state; retries return original receipt | `test_checkout.py` | `docs/evidence/F05/evidence.md` | `8664987` | Awaiting Larry review |

---

## Phase 09 — Identity and Course Coverage
*Primary owner: Yassin | Reviewer: Kamel*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P09-01..36 | Verify registration, PBKDF2, email confirmation, login limits, TOTP, challenge binding/expiry/cancellation, session renewal/cookies/headers, and isolated Labs 4/5/7/8 fixtures | Yassin | Kamel | P01, P03 | [R] | Identity controls verified; isolated exercises clearly labeled as simulated | `test_two_factor.py`, `test_identity_labs.py`, `test_email_confirmation.py`, `test_logout_revocation.py` | `docs/identity-coverage.md` | `a0802ef` | Live WebAuthn/SAML/behavioral/location pending instructor |

---

## Phase 10 — UI, Configuration and Reliability
*Primary owners: Ziad and Omar | Reviewer: Larry*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P10-01..20 | Verify templates, navigation, labels, focus, keyboard-only purchase, error/empty states, long/Arabic text, 375px/1440px responsive, F08 screenshots | Ziad | Larry | P03..09 | [R] | Accessible, responsive UI without overflow | `test_ui.py` | `docs/evidence/F08/` | `ff560f4` | Physical mobile device unchecked |
| P10-21..35 | Verify Dockerfile, compose.yaml, .dockerignore, .gitignore, Docker init/Mailpit/outage/persistence, offline Docker tests, pip-audit, headers, CI | Omar | Larry | P02..09 | [x] | Clean Docker & offline tests; headers & pip-audit verified | `test_response_headers.py`, `test_mailpit.py` | `docs/execution/VERIFICATION.md` | `bf99a9d` | - |
| P10-36..42 | Review GitHub Actions Node.js deprecation warning, update checkout/setup-python versions, keep minimal permissions | Omar | Larry | P10-35 | [x] | `.github/workflows/tests.yml` updated to `checkout@v5` & `setup-python@v6` | - | `.github/workflows/tests.yml` | Pending | Remote CI run verified only after push |

---

## Phase 11 — Bonus Session Management (B01)
*Primary owner: Yassin | Reviewer: Kamel*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P11-01 | Review existing `auth_sessions` schema | Yassin | Kamel | P03, P04, P09 | [x] | `token_hash`, `user_id`, `expires_at`, `created_at`, `last_verified_at` reviewed | - | `migrations.py` | `b2df226` | - |
| P11-02 | Verify `created_at` compatibility | Yassin | Kamel | P11-01 | [x] | Legacy NULL `created_at` handled safely | `test_session_listing_excludes_expired_and_other_users_and_hides_hashes` | `docs/evidence/B01/evidence.md` | `b2df226` | - |
| P11-03 | Verify `last_verified_at` behavior | Yassin | Kamel | P11-01 | [x] | Set on login, refreshed on reauth, unchanged on denial | `test_stale_authentication_requires_password_and_mfa_reconfirmation` | `docs/evidence/B01/evidence.md` | `b2df226` | - |
| P11-04 | Define recent-authentication policy | Yassin | Kamel | P11-01 | [x] | `RECENT_AUTH_WINDOW = 900` (15 min) documented | - | `docs/execution/DECISIONS.md` | `5a12e91` | - |
| P11-05 | Write failing session-management tests (`tests/test_sessions.py`) | Yassin | Kamel | P11-01..04 | [x] | TDD failing tests for A1/A2/B1, CSRF, confirmation, recent auth | `tests/test_sessions.py` | `docs/evidence/B01/evidence.md` | `b2df226` | - |
| P11-06 | Implement session-management GET route | Yassin | Kamel | P11-05 | [x] | `GET /account/sessions` decorated with `@login_required` | `tests/test_sessions.py` | `sessions.py` | `b2df226` | - |
| P11-07 | Load active sessions belonging to verified user | Yassin | Kamel | P11-06 | [x] | Filtered by `user_id = g.user['id']` | `test_session_listing_excludes_expired_and_other_users_and_hides_hashes` | `sessions.py` | `b2df226` | - |
| P11-08 | Exclude expired sessions | Yassin | Kamel | P11-06 | [x] | `expires_at > now` applied to listing & delete | `test_ss01_expired_cutoff_and_mixed_sessions_with_controlled_clock` | `sessions.py` | `d6720c9` | - |
| P11-09 | Identify current session server-side | Yassin | Kamel | P11-06 | [x] | `hmac.compare_digest` against current token digest | `test_session_listing_excludes_expired_and_other_users_and_hides_hashes` | `sessions.py` | `b2df226` | - |
| P11-10 | Display creation timestamps | Yassin | Kamel | P11-06 | [x] | Formatted UTC timestamp in `sessions.html` | `sessions-list-1440.png` | `templates/sessions.html` | `b2df226` | - |
| P11-11 | Display expiration timestamps | Yassin | Kamel | P11-06 | [x] | Formatted UTC expiry in `sessions.html` | `sessions-list-1440.png` | `templates/sessions.html` | `b2df226` | - |
| P11-12 | Display current-session badge | Yassin | Kamel | P11-06 | [x] | `Current session` badge shown on A1 | `sessions-list-1440.png` | `templates/sessions.html` | `b2df226` | - |
| P11-13 | Display unknown legacy timestamps honestly | Yassin | Kamel | P11-06 | [x] | `Unknown (legacy session)` when `created_at` is NULL | `test_session_listing_excludes_expired_and_other_users_and_hides_hashes` | `sessions.py` | `b2df226` | - |
| P11-14 | Add account-page navigation link | Yassin | Kamel | P11-06 | [x] | `_sessions.html` links to `/account/sessions` | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `templates/_sessions.html` | `b2df226` | - |
| P11-15 | Implement revoke-other-sessions POST | Yassin | Kamel | P11-06 | [x] | `POST /account/sessions/revoke-others` implemented | `tests/test_sessions.py` | `sessions.py` | `b2df226` | - |
| P11-16 | Require valid CSRF | Yassin | Kamel | P11-15 | [x] | `protect_forms` rejects missing/invalid CSRF (400) | `test_csrf_and_confirmation_required` | `app.py` | `b2df226` | - |
| P11-17 | Require explicit confirmation | Yassin | Kamel | P11-15 | [x] | `confirm == 'yes'` required (400 otherwise) | `test_csrf_and_confirmation_required` | `sessions.py` | `b2df226` | - |
| P11-18 | Require recent authentication | Yassin | Kamel | P11-15 | [x] | Checks `now - last_verified_at <= 900` | `test_stale_authentication_requires_password_and_mfa_reconfirmation` | `sessions.py` | `b2df226` | - |
| P11-19 | Support password reconfirmation when stale | Yassin | Kamel | P11-18 | [x] | `check_password_hash` + `login_attempts` throttling | `test_stale_authentication_requires_password_and_mfa_reconfirmation` | `sessions.py` | `b2df226` | - |
| P11-20 | Support enrolled MFA reconfirmation when stale | Yassin | Kamel | P11-18 | [x] | TOTP code checked when `two_factor.enabled=1` | `test_stale_authentication_requires_password_and_mfa_reconfirmation` | `sessions.py` | `b2df226` | - |
| P11-21 | Preserve retry limits and OTP replay controls | Yassin | Kamel | P11-19 | [x] | `login_attempts`, `two_factor.locked_until`, `last_counter` preserved | `test_ss02_single_denial_event_per_failure_path` | `sessions.py` | `d6720c9` | - |
| P11-22 | Perform revocation in one transaction | Yassin | Kamel | P11-15 | [x] | `@login_required` `BEGIN IMMEDIATE` + single `commit()` | `test_concurrent_revocation_is_safe` | `sessions.py` | `b2df226` | - |
| P11-23 | Preserve current session | Yassin | Kamel | P11-15 | [x] | `AND token_hash <> ?` keeps current session | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `sessions.py` | `b2df226` | - |
| P11-24 | Preserve other users' sessions | Yassin | Kamel | P11-15 | [x] | `WHERE user_id = ?` isolates B1 | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `sessions.py` | `b2df226` | - |
| P11-25 | Record revocation event and affected count | Yassin | Kamel | P11-15 | [x] | `affected_count=deleted` & `target_id=uid` stored | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `events.py` | `d6720c9` | - |
| P11-26 | Exclude raw session IDs and token hashes | Yassin | Kamel | P11-15 | [x] | Verified absent from HTML and `security_events` | `test_session_listing_excludes_expired_and_other_users_and_hides_hashes` | `sessions.py` | `b2df226` | - |
| P11-27 | Provide success and failure messages | Yassin | Kamel | P11-15 | [x] | Flash messages for 0, 1, N sessions & auth errors | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `sessions.py` | `b2df226` | - |
| P11-28 | Verify keyboard and mobile usability | Yassin | Kamel | P11-15 | [x] | Playwright 375px/1440px & focus verified | Playwright B01 scripts | `docs/evidence/B01/` | `f68a4b2` | Physical mobile unchecked |
| P11-29 | Acceptance test: anonymous access | Yassin | Kamel | P11-15..28 | [R] | Anonymous GET->302, POST->302 | `test_access_guards_anonymous_pending_mfa_and_disabled` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-30 | Acceptance test: pending MFA access | Yassin | Kamel | P11-15..28 | [R] | Pending MFA GET->302, POST->302 | `test_access_guards_anonymous_pending_mfa_and_disabled` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-31 | Acceptance test: disabled account access | Yassin | Kamel | P11-15..28 | [R] | Disabled GET->302, POST->400 | `test_access_guards_anonymous_pending_mfa_and_disabled` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-32 | Acceptance test: expired session handling | Yassin | Kamel | P11-15..28 | [R] | Expired excluded from list & revoke count (SS-01) | `test_ss01_expired_cutoff_and_mixed_sessions_with_controlled_clock` | `docs/evidence/B01/evidence.md` | `d6720c9` | Awaiting Kamel review |
| P11-33 | Acceptance test: current-session identification | Yassin | Kamel | P11-15..28 | [R] | Current session marked server-side | `test_session_listing_excludes_expired_and_other_users_and_hides_hashes` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-34 | Acceptance test: session ownership | Yassin | Kamel | P11-15..28 | [R] | A1 sees only A's sessions | `test_session_listing_excludes_expired_and_other_users_and_hides_hashes` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-35 | Acceptance test: successful revocation | Yassin | Kamel | P11-15..28 | [R] | A2 invalidated on next request | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-36 | Acceptance test: current-session preservation | Yassin | Kamel | P11-15..28 | [R] | A1 remains authenticated | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-37 | Acceptance test: other-account preservation | Yassin | Kamel | P11-15..28 | [R] | B1 remains authenticated | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-38 | Acceptance test: repeated revocation | Yassin | Kamel | P11-15..28 | [R] | Repeat returns 0 affected | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-39 | Acceptance test: missing CSRF | Yassin | Kamel | P11-15..28 | [R] | Missing CSRF -> 400 + 1 denial | `test_csrf_and_confirmation_required` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-40 | Acceptance test: invalid CSRF | Yassin | Kamel | P11-15..28 | [R] | Invalid CSRF -> 400 + 1 denial | `test_ss02_single_denial_event_per_failure_path` | `docs/evidence/B01/evidence.md` | `d6720c9` | Awaiting Kamel review |
| P11-41 | Acceptance test: missing confirmation | Yassin | Kamel | P11-15..28 | [R] | Missing `confirm=yes` -> 400 + 1 denial | `test_ss02_single_denial_event_per_failure_path` | `docs/evidence/B01/evidence.md` | `d6720c9` | Awaiting Kamel review |
| P11-42 | Acceptance test: stale authentication | Yassin | Kamel | P11-15..28 | [R] | Stale without password -> 400 | `test_stale_authentication_requires_password_and_mfa_reconfirmation` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-43 | Acceptance test: incorrect password reconfirmation | Yassin | Kamel | P11-15..28 | [R] | Wrong password -> 400 + 1 denial | `test_ss02_single_denial_event_per_failure_path` | `docs/evidence/B01/evidence.md` | `d6720c9` | Awaiting Kamel review |
| P11-44 | Acceptance test: incorrect MFA reconfirmation | Yassin | Kamel | P11-15..28 | [R] | Wrong/reused MFA -> 400 + 1 denial | `test_ss02_single_denial_event_per_failure_path` | `docs/evidence/B01/evidence.md` | `d6720c9` | Awaiting Kamel review |
| P11-45 | Acceptance test: successful recent-auth refresh | Yassin | Kamel | P11-15..28 | [R] | `last_verified_at` updated on success | `test_stale_authentication_requires_password_and_mfa_reconfirmation` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-46 | Acceptance test: concurrent session changes | Yassin | Kamel | P11-15..28 | [R] | Concurrent revoke safe under `BEGIN IMMEDIATE` | `test_concurrent_revocation_is_safe` | `docs/evidence/B01/evidence.md` | `b2df226` | Awaiting Kamel review |
| P11-47 | Acceptance test: event redaction | Yassin | Kamel | P11-15..28 | [R] | `affected_count` stored; no hashes in events | `test_revoke_others_scenario_and_repeat_and_event_redaction` | `docs/evidence/B01/evidence.md` | `d6720c9` | Awaiting Kamel review |
| P11-48 | Browser verification of B01 (375px & 1440px) | Larry | Kamel | P11-15..28 | [R] | Playwright A1/A2/B1 + 8 screenshots | Playwright B01 script | `docs/evidence/B01/` | `d6720c9` | Physical mobile unchecked |
| P11-49 | Update relevant documentation for B01 | Yassin | Kamel | P11-48 | [x] | `README.md`, `security.md`, `design-report.md` updated | - | `README.md` | `f51934f` | - |
| P11-50 | Add B01 evidence records | Larry | Kamel | P11-48 | [x] | `docs/evidence/B01/evidence.md` & screenshots linked | - | `docs/evidence/B01/evidence.md` | `5a12e91` | Awaiting Kamel review |

---

## Phase 12 — Evidence and Candidate Preparation
*Primary owners: Larry and Kamel | Reviewers: Omar, Yassin, Ziad*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P12-01 | Review `docs/security.md` | Larry | Omar | P01..11 | [x] | `security.md` reconciled with v2 schema & denials | - | `docs/security.md` | `5a12e91` | - |
| P12-02 | Review `docs/evidence/index.md` | Larry | Omar | P01..11 | [x] | `index.md` links all matrices & feature folders | - | `docs/evidence/index.md` | `5a12e91` | - |
| P12-03 | Review `docs/verification.md` | Larry | Omar | P01..11 | [x] | Historical runs preserved; current runs in `VERIFICATION.md` | - | `docs/execution/VERIFICATION.md` | `5a12e91` | - |
| P12-04 | Reconcile implementation-plan checkboxes | Larry | Team | P12-01..03 | [x] | Historical plan preserved; current state tracked in `TODO.md` | - | `docs/execution/TODO.md` | `5a12e91` | - |
| P12-05 | Remove contradictory current-state descriptions | Larry | Team | P12-01..04 | [x] | Draft/pending labels consistent across reports | - | `docs/reports/*` | `f51934f` | - |
| P12-06 | Preserve historical Phase 1 records | Larry | Team | - | [x] | Phase 1 docs & deck untouched | - | `ShopShield-Phase-1-Presentation.pptx` | `7b885ce` | - |
| P12-07 | Create feature-acceptance matrix | Larry | Kamel | P11 | [x] | F01–F08 & B01 mapped | - | `docs/evidence/feature-acceptance.md` | `5a12e91` | Awaiting human review |
| P12-08 | Create course-coverage matrix | Larry/Kamel | Omar | P09 | [x] | L01–L09, Labs 1–9, A01–A06 mapped | - | `docs/evidence/course-coverage.md` | `5a12e91` | Lab 6 absent |
| P12-09 | Create requirements traceability matrix | Larry | Omar | P12-07 | [x] | Req → Threat → Code → Test → Evidence mapped | - | `docs/evidence/traceability-matrix.md` | `5a12e91` | - |
| P12-10 | Link each evidence record to implementation | Larry | Kamel | P12-07 | [x] | Exact files & functions listed in `F01..B01/evidence.md` | - | `docs/evidence/` | `5a12e91` | - |
| P12-11 | Link each record to actual test | Larry | Kamel | P12-10 | [x] | Exact test modules/methods listed | - | `docs/evidence/` | `5a12e91` | - |
| P12-12 | Link each record to tested Git revision | Larry | Kamel | P12-11 | [x] | Reconciled to code SHA `d6720c9` | - | `docs/evidence/` | Pending | - |
| P12-13 | Assign independent review ownership | Kamel/Larry | Team | P12-07 | [R] | Kamel/Larry assigned per feature; human sign-off pending | - | `docs/evidence/feature-acceptance.md` | `5a12e91` | Awaiting human sign-off |
| P12-14 | Verify all Markdown links | Larry | Omar | P12-12 | [x] | Relative links & file paths checked | - | `docs/execution/VERIFICATION.md` | Pending | - |
| P12-15 | Review all screenshots for sensitive information | Larry | Kamel | SS-07 | [x] | F08 & B01 PNGs inspected; zero tokens/passwords/hashes | - | `docs/evidence/B01/`, `docs/evidence/F08/` | Pending | - |
| P12-F01..B01 | Collect sanitized evidence records for F01–F08 and B01 | Larry | Kamel | P12-01..15 | [x] | Evidence folders `docs/evidence/F01..B01` populated | - | `docs/evidence/` | Pending | - |
| P12-L01..Lab9 | Document lecture L01–L09 & Lab 1–9 coverage | Larry/Kamel | Omar | P12-01..15 | [x] | All topics mapped with honest status | - | `docs/evidence/course-coverage.md` | Pending | Lab 6 absent |
| P12-TM | Complete architecture, data-flow, authorization-matrix, and threat-model docs | Kamel | Omar/Ziad | P03, P09 | [x] | `docs/architecture/` populated with Mermaid diagrams, STRIDE, DREAD, boundaries | - | `docs/architecture/` | Pending | - |
| P12-TOOLS | Record tool/env versions, `pip-audit`, static review, ZAP/browser status | Omar/Larry | Kamel | P10 | [x] | Actual tool outputs recorded; missing tools noted honestly | - | `docs/execution/VERIFICATION.md` | Pending | OWASP ZAP not run |
| P12-FREEZE | Candidate freeze verification & fictional demo data prep | Omar | Team | P11, P12 | [!] | Candidate SHA frozen only after team/Codex sign-off | All 105 tests | `docs/execution/release-checklist.md` | `9aca67e` | Blocked: awaiting Codex re-review & team sign-off (not frozen) |

---

## Phase 13 — Independent Timed Assessment
*Primary owners: Kamel and Larry | Remediation owners: Omar, Yassin, Ziad*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P13-01 | Create assessment scope document | Kamel | Omar | P12-FREEZE | [x] | Scope & exclusions documented | - | `docs/reports/findings-register.md` | `f51934f` | - |
| P13-02 | Record authorized local environment | Kamel | Omar | P13-01 | [x] | `127.0.0.1:5000` & `:8025` recorded | - | `docs/reports/findings-register.md` | `f51934f` | - |
| P13-03 | Record candidate Git revision | Kamel | Omar | P13-01 | [x] | `d6720c93957ae7c1a005654785380c8c03d11d77` recorded | - | `docs/reports/independent-assessment-report.md` | Pending | - |
| P13-04 | Record approved participants | Kamel | Omar | P13-01 | [x] | Kamel & Larry (Red), Omar/Yassin/Ziad (Blue) | - | `docs/reports/findings-register.md` | `f51934f` | - |
| P13-05 | Record agreed assessment window | Kamel | Omar | P13-01 | [!] | Window scheduled by team/instructor | - | `docs/reports/findings-register.md` | `f51934f` | Blocked: awaiting scheduling |
| P13-06 | Record recovery owner | Kamel | Omar | P13-01 | [x] | Omar assigned recovery owner | - | `docs/reports/findings-register.md` | `f51934f` | - |
| P13-07 | Prepare fictional dataset | Kamel | Omar | P13-01 | [x] | `alice@`, `bob@`, `admin@example.com` defined | - | `docs/reports/findings-register.md` | `f51934f` | - |
| P13-08 | Verify disposable backup is available | Omar | Kamel | P13-01 | [x] | SQLite `.backup` restore verified | - | `docs/execution/VERIFICATION.md` | `5a12e91` | - |
| P13-09 | Prepare findings register | Kamel | Larry | P13-01 | [x] | Empty findings table ready | - | `docs/reports/findings-register.md` | `f51934f` | - |
| P13-10 | Prepare assessment report template | Kamel | Larry | P13-01 | [x] | Deliverable D marked DRAFT | - | `docs/reports/independent-assessment-report.md` | `f51934f` | - |
| P13-11 | Prepare independent retest register | Kamel | Larry | P13-01 | [x] | Retest table ready | - | `docs/reports/findings-register.md` | `f51934f` | - |
| P13-12 | Record boundaries and exclusions | Kamel | Omar | P13-01 | [x] | Local-only scope & exclusions recorded | - | `docs/reports/findings-register.md` | `f51934f` | - |
| P13-13..28 | Execute genuine human timed assessment, record findings, remediate, retest | Kamel/Larry | Team | P13-01..12 | [!] | Genuine human findings & retests recorded | - | `docs/reports/independent-assessment-report.md` | - | Blocked: requires genuine independent human participation |

---

## Phase 14 — Final Documentation and Handover
*All five members*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P14-A | Deliverable A: Source Code & README (`P14-01`..`P14-15`) | Omar | Team | P11, P12 | [x] | README updated and verified | - | `README.md` | Pending | - |
| P14-B | Deliverable B: Security Design Report (`docs/reports/security-design-report.md` + `.docx`/`.pdf`) | Yassin/Ziad | Kamel | P12-TM | [x] | Design report with diagrams, STRIDE, DREAD, matrices generated | - | `submission/ShopShield-Security-Design-Report.*` | Pending | - |
| P14-C | Deliverable C: Attack Evidence Report (`docs/reports/attack-evidence-report.md` + `.docx`/`.pdf`) | Larry | Kamel | P12 | [x] | Comparisons, defensive evidence, limitations generated | - | `submission/ShopShield-Attack-Evidence-Report.*` | Pending | - |
| P14-D | Deliverable D: Independent Assessment Report (`docs/reports/independent-assessment-report.md` + `.docx`/`.pdf`) | Kamel | Team | P13 | [!] | Draft prepared; pending human assessment marked clearly | - | `submission/ShopShield-Independent-Assessment-Report.*` | Pending | Draft until human assessment completes |
| P14-E | Deliverable E: Phase 2 Presentation (`submission/ShopShield-Final-Presentation.pptx`) | Team | Team | P12, P14-B..D | [x] | Phase 2 presentation created; Phase 1 presentation preserved | - | `submission/ShopShield-Final-Presentation.pptx` | Pending | - |
| P14-F | Deliverable F: Live Demonstration & Q&A (`docs/demo/*`, `submission/ShopShield-Submission-Checklist.pdf`) | All five | Team | P14-A..E | [R] | 12-min script, speaker notes, Q&A, offline fallback, rehearsal checklist | - | `docs/demo/`, `submission/` | Pending | Live rehearsal requires team |
