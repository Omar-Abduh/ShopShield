# ShopShield Execution TODO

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
| P01-03 | Verify latest integrated test count | Kamel/Larry | Omar | START-12 | [x] | 94 tests verified locally on Python 3.12.16 | All 94 tests | `docs/execution/VERIFICATION.md` | `bf99a9d` | - |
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
| P11-01..04 | Review `auth_sessions` schema, `created_at`/`last_verified_at`, define recent-authentication policy | Yassin | Kamel | P03, P04, P09 | [x] | Policy documented and compatible with `auth_sessions` | - | `docs/execution/DECISIONS.md` | Pending | - |
| P11-05 | Write failing session-management tests (`tests/test_sessions.py`) | Yassin | Kamel | P11-01..04 | [x] | TDD failing tests for A1/A2/B1, CSRF, confirmation, recent auth | `tests/test_sessions.py` | - | Pending | - |
| P11-06..14 | Implement `GET /account/sessions` in `sessions.py`, `templates/sessions.html`, `templates/_sessions.html`, account link | Yassin | Kamel | P11-05 | [x] | Shows active unexpired sessions for user, current badge, timestamps, no hashes | `tests/test_sessions.py` | - | Pending | - |
| P11-15..28 | Implement `POST /account/sessions/revoke-others` with CSRF, confirmation, recent-auth (password + enrolled MFA reconfirmation), single transaction, event logging, mobile/keyboard UI | Yassin | Kamel | P11-06..14 | [x] | Revokes other sessions only, preserves A1 & B1, logs count only | `tests/test_sessions.py` | - | Pending | - |
| P11-29..50 | Run full acceptance tests (`P11-29`..`P11-48`), update docs and add B01 evidence | Yassin/Larry | Kamel | P11-15..28 | [R] | All 6 session tests & full 100-test suite pass; B01 evidence recorded | `tests/test_sessions.py` | `docs/evidence/B01/evidence.md` | Pending | Bonus credit discretionary; awaiting Kamel review |

---

## Phase 12 — Evidence and Candidate Preparation
*Primary owners: Larry and Kamel | Reviewers: Omar, Yassin, Ziad*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P12-01..15 | Reconcile docs, create `feature-acceptance.md`, `course-coverage.md`, `traceability-matrix.md`, link revisions/tests, verify links & screenshots | Larry/Kamel | Omar/Yassin/Ziad | P01..11 | [x] | All matrices complete and links valid | - | `docs/evidence/` | Pending | - |
| P12-F01..B01 | Collect sanitized evidence records for F01–F08 and B01 | Larry | Kamel | P12-01..15 | [x] | Evidence folders `docs/evidence/F01..B01` populated | - | `docs/evidence/` | Pending | - |
| P12-L01..Lab9 | Document lecture L01–L09 & Lab 1–9 coverage | Larry/Kamel | Omar | P12-01..15 | [x] | All topics mapped with honest status | - | `docs/evidence/course-coverage.md` | Pending | Lab 6 absent |
| P12-TM | Complete architecture, data-flow, authorization-matrix, and threat-model docs | Kamel | Omar/Ziad | P03, P09 | [x] | `docs/architecture/` populated with Mermaid diagrams, STRIDE, DREAD, boundaries | - | `docs/architecture/` | Pending | - |
| P12-TOOLS | Record tool/env versions, `pip-audit`, static review, ZAP/browser status | Omar/Larry | Kamel | P10 | [x] | Actual tool outputs recorded; missing tools noted honestly | - | `docs/execution/VERIFICATION.md` | Pending | OWASP ZAP not run |
| P12-FREEZE | Candidate freeze verification & fictional demo data prep | Omar | Team | P11, P12 | [R] | Candidate SHA, full suite, Docker, restore verified | All 100 tests | `docs/execution/release-checklist.md` | Pending | Awaiting team sign-off |

---

## Phase 13 — Independent Timed Assessment
*Primary owners: Kamel and Larry | Remediation owners: Omar, Yassin, Ziad*

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Tests | Evidence | Commit | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| P13-01..12 | Prepare assessment scope, local env, candidate SHA, participants, window, recovery owner, fictional dataset, backup, findings register, report template, retest register, boundaries | Kamel/Larry | Omar | P12-FREEZE | [x] | All coordination & template docs ready | - | `docs/reports/findings-register.md`, `docs/reports/independent-assessment-report.md` | Pending | - |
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
