# ShopShield Remediation TODO

> **Linked Main Tracker:** [TODO.md](TODO.md)
> **Review Anchor:** Round 1 base `f51934f` → Code `d6720c9` → Round 1 Docs `f68a4b2` (Round 2 active).
> **Push Hold:** NO PUSH AUTHORIZED. Keep all commits local for Codex independent re-review.

Status legend: `[ ]` Pending | `[~]` In progress | `[x]` Implemented & verified locally | `[!]` Blocked (external/human/push hold) | `[R]` Awaiting Codex independent re-review

---

## Original 46-Task Checklist (Restored)

### Baseline

- [x] BASE-01 Record full HEAD, branch, local upstream, staged and unrelated files.
- [x] BASE-02 Reproduce the 100-test baseline from a clean archive and record versions.
- [x] BASE-03 Link this tracker from TODO.md and reopen premature completion claims.

### SS-01 · Active sessions

- [x] S1-01 Reproduce the expired-only miscount with a failing test.
- [x] S1-02 Apply the same expiry boundary to listing and revocation.
- [x] S1-03 Verify zero, one, multiple, mixed and exact-expiry counts.
- [x] S1-04 Verify current and other-account preservation, repeat and concurrent requests.

### SS-02 · Denials

- [x] S2-01 Reproduce duplicate denial events and record the original count.
- [x] S2-02 Assign one denial owner and a consistent action name.
- [x] S2-03 Verify password, MFA, replay and lockout behavior.
- [x] S2-04 Verify confirmation, CSRF and unrelated denial logging.
- [x] S2-05 Verify failure counters, rollback, freshness and redaction.

### SS-03 · Audit field semantics

- [x] S3-01 Document the affected-count contract and legacy interpretation.
- [x] S3-02 Test and implement compatible storage and event changes.
- [x] S3-03 Verify fresh, legacy, version-1 and repeated initialization.
- [x] S3-04 Verify interrupted upgrade rollback, reopen and retry.
- [x] S3-05 Verify counts, target IDs, denials and unrelated events.

### SS-04 · Deliverables

- [x] S4-01 Embed architecture, data flows, trust boundaries and decision matrices.
- [x] S4-02 Complete design rationale, scoring, limitations and references.
- [x] S4-03 Expand evidence report using verified observations and sources.
- [x] S4-04 Reconcile assessment draft, presentation, notes and checklist.
- [x] S4-05 Regenerate editable reports, PDFs and presentation.
- [x] S4-06 Render and inspect every page and slide, recording counts and fixes.

### SS-05 · Evidence provenance

- [x] S5-01 Identify the tested code SHA and preserve original historical evidence.
- [x] S5-02 Reconcile all F01–F08 and B01 records with actual tests and results.
- [x] S5-03 Validate links, anchors, named tests and exported references.
- [x] S5-04 Compare tested code and handoff revisions, rerunning checks if needed.

### SS-06 · Tracking

- [x] S6-01 Expand grouped task IDs throughout the original TODO.
- [x] S6-02 Fill actual commit references and evidence paths.
- [x] S6-03 Reconcile status, decisions, verification and release checklist.
- [x] S6-04 Separate human, instructor, CI and rehearsal dependencies.

### SS-07 · B01 browser verification

- [x] S7-01 Prepare disposable A1, A2 and B1 contexts.
- [x] S7-02 Verify desktop listing, timestamps, ownership and current badge.
- [x] S7-03 Verify mobile layout, keyboard navigation and confirmation.
- [x] S7-04 Verify stale authentication, MFA, failure and recovery.
- [x] S7-05 Verify A2 revocation, A1 and B1 continuity, repeat and expiry counts.
- [x] S7-06 Inspect and link genuine redacted screenshots at both widths.

### SS-08 · CI

- [x] S8-01 Inspect workflow versions, permissions, triggers and syntax.
- [x] S8-02 Reproduce the CI job locally and record results.
- [!] S8-03 Remote run and warning check require Codex re-review and later push authorization from Omar.

### Handoff

- [x] END-01 Run clean local and offline Docker suites on the final implementation.
- [x] END-02 Verify recovery, dependencies and integration results.
- [x] END-03 Review diffs, attribution, sensitive data and unrelated files.
- [x] END-04 Prepare the SS-01 through SS-08 review packet and reproduction guide.
- [x] END-05 Record remaining blockers and stop locally without pushing.
- [!] END-06 Independent Codex review is reserved for the next review round.

---

## Companion Task Records (46 Original Tasks)

*Note on attribution:* All Round 1 and Round 2 local remediation tasks were prepared by Antigravity under Omar's authorized checkout; intended human reviewers (Kamel, Larry, Ziad) and Codex independent re-review (`END-06`) are distinct from agent execution.

| ID | Owner | Reviewer | Deps | Acceptance Condition | Status | Evidence Path | Test / Inspection | Observed Result | Tested SHA | Fix SHA | Limitation |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BASE-01 | Omar (AI) | Codex | - | HEAD, branch, upstream, staged & unrelated files recorded | `[x]` | `docs/execution/STATUS.md` | `git status`, `git rev-parse HEAD` | Recorded `f51934f` -> `f68a4b2` | `f51934f` | - | - |
| BASE-02 | Omar (AI) | Codex | BASE-01 | 100-test baseline reproduced & versions recorded | `[x]` | `docs/execution/VERIFICATION.md` | `unittest discover -s tests -v` | 100 passed in 13.018s at `f51934f` | `f51934f` | - | - |
| BASE-03 | Omar (AI) | Codex | BASE-01 | Bidirectional link with `TODO.md`; premature claims reopened | `[x]` | `docs/execution/TODO.md` | File inspection | Linked & reopened | `f68a4b2` | - | - |
| S1-01 | Omar (AI) | Codex | BASE-02 | Failing test reproduces expired-only miscount | `[x]` | `tests/test_sessions.py` | `test_ss01_expired_cutoff_...` | Failed at `f51934f` ("Signed out 2" vs 0) | `f51934f` | `d6720c9` | - |
| S1-02 | Omar (AI) | Codex | S1-01 | Same `expires_at > now` boundary in list & delete | `[x]` | `sessions.py` | Code inspection & unit test | `DELETE ... AND expires_at > ?` | `d6720c9` | `d6720c9` | - |
| S1-03 | Omar (AI) | Codex | S1-02 | Zero, 1, multiple, mixed, exact-expiry verified | `[x]` | `tests/test_sessions.py` | `test_ss01_expired_cutoff_...` | Passed (controlled clock) | `d6720c9` | `d6720c9` | - |
| S1-04 | Omar (AI) | Codex | S1-02 | A1/B1 preserved, repeat=0, concurrent safe | `[x]` | `tests/test_sessions.py` | `test_revoke_others_...`, `test_concurrent_...` | Passed | `d6720c9` | `d6720c9` | - |
| S2-01 | Omar (AI) | Codex | BASE-02 | Failing test reproduces duplicate denial | `[x]` | `tests/test_sessions.py` | `test_ss02_single_denial_...` | Reproduced duplicate `access` event | `f51934f` | `d6720c9` | - |
| S2-02 | Omar (AI) | Codex | S2-01 | One denial owner (`audit_denials`) & mapped action | `[x]` | `app.py`, `events.py` | `ENDPOINT_ACTIONS` inspection | `revoke_other_sessions` -> `sessions_revoke_others` | `d6720c9` | `d6720c9` | - |
| S2-03 | Omar (AI) | Codex | S2-02 | Password, MFA, replay & lockout verified | `[x]` | `tests/test_sessions.py` | `test_ss02_single_denial_...` | Passed (Round 2 adds deterministic code) | `d6720c9` | `d6720c9` | - |
| S2-04 | Omar (AI) | Codex | S2-02 | Confirm, CSRF & unrelated denials verified | `[x]` | `tests/test_sessions.py`, `tests/test_events.py` | `test_ss02_single_denial_...`, `test_checkout_outcomes_...` | 1 denial each | `d6720c9` | `d6720c9` | - |
| S2-05 | Omar (AI) | Codex | S2-02 | Counters, rollback, freshness & redaction verified | `[x]` | `tests/test_sessions.py` | `test_stale_authentication_...` | Passed | `d6720c9` | `d6720c9` | - |
| S3-01 | Omar (AI) | Codex | S2-02 | `affected_count` & legacy v1 interpretation documented | `[x]` | `docs/security.md` | Doc inspection | Documented nullable >=0 & v1 NULL | `f68a4b2` | `f68a4b2` | - |
| S3-02 | Omar (AI) | Codex | S3-01 | Compatible storage & `events.record` implemented | `[x]` | `migrations.py`, `events.py` | `test_affected_count_validation` | Passed | `d6720c9` | `d6720c9` | - |
| S3-03 | Omar (AI) | Codex | S3-02 | Fresh, legacy v0, v1 & repeat init verified | `[x]` | `tests/test_migrations.py` | `test_fresh_and_repeat`, `test_legacy_rows_survive` | Passed (Round 2 strengthens v1 fixture) | `d6720c9` | `d6720c9` | - |
| S3-04 | Omar (AI) | Codex | S3-02 | Interrupted v1->v2 rollback, reopen & retry | `[~]` | `tests/test_migrations.py` | Round 2 `SS-09` test (`R2-02`) | Round 1 test did not interrupt v1->v2; fixing in `R2-02` | `f68a4b2` | Pending | In progress (`R2-02`) |
| S3-05 | Omar (AI) | Codex | S3-02 | Counts, target_id, denials & unrelated events | `[x]` | `tests/test_events.py`, `tests/test_sessions.py` | `test_checkout_outcomes_...`, `test_revoke_others_...` | Passed | `d6720c9` | `d6720c9` | - |
| S4-01 | Omar (AI) | Codex | S1..S3 | Architecture, DFD, boundaries & matrices embedded | `[x]` | `docs/reports/security-design-report.md` | PDF inspection | Embedded PNGs & Lab 7 matrix | `f68a4b2` | `f68a4b2` | - |
| S4-02 | Omar (AI) | Codex | S4-01 | Rationale, DREAD, limitations & refs complete | `[x]` | `docs/reports/security-design-report.md` | Round 2 layout polish (`R2-07`) | DREAD table wrapping being polished in `R2-07` | `f68a4b2` | `f68a4b2` | - |
| S4-03 | Omar (AI) | Codex | S1..S3 | Evidence report expanded with verified results | `[x]` | `docs/reports/attack-evidence-report.md` | PDF inspection | 4 pages with B01 screenshots | `f68a4b2` | `f68a4b2` | - |
| S4-04 | Omar (AI) | Codex | S4-01..03 | Reconcile draft assessment, PPTX, notes, checklist | `[~]` | `docs/reports/`, `submission/` | Round 2 PPTX & notes refresh (`R2-08`) | PPTX branding & speaker notes upgrading in `R2-08` | `f68a4b2` | Pending | Assessment remains DRAFT |
| S4-05 | Omar (AI) | Codex | S4-04 | Regenerate DOCX, PDF & PPTX | `[~]` | `submission/` | Round 2 export (`R2-09`) | Pending `R2-07`..`R2-08` edits | `f68a4b2` | Pending | - |
| S4-06 | Omar (AI) | Codex | S4-05 | Render & inspect every page/slide | `[~]` | `docs/execution/VERIFICATION.md` | Round 2 render check (`R2-09`) | Pending `R2-09` | `f68a4b2` | Pending | - |
| S5-01 | Omar (AI) | Codex | S1..S3 | Identify tested code SHA & preserve history | `[~]` | `docs/evidence/` | Provenance audit (`R2-05`) | Reconciling `bf99a9d`, `f51934f`, `d6720c9` | `f68a4b2` | Pending | - |
| S5-02 | Omar (AI) | Codex | S5-01 | Reconcile F01–F08 & B01 with actual tests | `[~]` | `docs/evidence/feature-acceptance.md` | Provenance audit (`R2-05`) | Updating B01 count & F08 history | `f68a4b2` | Pending | - |
| S5-03 | Omar (AI) | Codex | S5-02 | Validate links, anchors, named tests & exports | `[~]` | `docs/execution/VERIFICATION.md` | Link & symbol check (`R2-06`) | Pending | `f68a4b2` | Pending | - |
| S5-04 | Omar (AI) | Codex | S5-03 | Compare code & handoff SHAs, rerun if needed | `[ ]` | `docs/execution/VERIFICATION.md` | `git diff --stat` (`R2-12`) | Pending final commits | - | Pending | - |
| S6-01 | Omar (AI) | Codex | BASE-03 | Expand grouped task IDs in `TODO.md` | `[~]` | `docs/execution/TODO.md` | Round 2 expansion (`R2-06`) | Expanding `P11-01..28` & checking all ranges | `f68a4b2` | Pending | - |
| S6-02 | Omar (AI) | Codex | S6-01 | Fill actual commit refs & evidence paths | `[~]` | `docs/execution/TODO.md` | Round 2 audit (`R2-06`) | Replacing remaining `Pending` refs | `f68a4b2` | Pending | - |
| S6-03 | Omar (AI) | Codex | S6-02 | Reconcile STATUS, DECISIONS, VERIFICATION, checklist | `[~]` | `docs/execution/` | Round 2 audit (`R2-06`) | Pending final counts | `f68a4b2` | Pending | - |
| S6-04 | Omar (AI) | Codex | S6-01 | Separate human, instructor, CI & rehearsal deps | `[x]` | `docs/execution/release-checklist.md` | Doc inspection | Separated clearly | `f68a4b2` | `f68a4b2` | - |
| S7-01 | Omar (AI) | Codex | S1..S3 | Prepare disposable A1, A2, B1 contexts | `[x]` | `docs/evidence/B01/evidence.md` | Playwright script | Passed (Chromium 141.0.7390.37) | `d6720c9` | `d6720c9` | - |
| S7-02 | Omar (AI) | Codex | S7-01 | Verify desktop list, timestamps, owner, badge | `[x]` | `docs/evidence/B01/sessions-list-1440.png` | Playwright 1440x900 | Passed | `d6720c9` | `d6720c9` | - |
| S7-03 | Omar (AI) | Codex | S7-01 | Verify mobile layout, keyboard & confirm | `[x]` | `docs/evidence/B01/sessions-list-375.png` | Playwright 375x844 | Passed (0 overflow) | `d6720c9` | `d6720c9` | Physical device unchecked |
| S7-04 | Omar (AI) | Codex | S7-01 | Verify stale auth, MFA, failure & recovery | `[~]` | `docs/evidence/B01/` | Round 2 MFA screenshots (`R2-04`) | Adding empty enrolled-MFA screenshots at 375/1440 | `d6720c9` | Pending | - |
| S7-05 | Omar (AI) | Codex | S7-01 | Verify A2 revoke, A1/B1 continuity, repeat & expiry | `[x]` | `docs/evidence/B01/evidence.md` | Playwright assertions | Passed | `d6720c9` | `d6720c9` | - |
| S7-06 | Omar (AI) | Codex | S7-04 | Inspect & link redacted screenshots at both widths | `[~]` | `docs/evidence/B01/evidence.md` | Visual inspection (`R2-04`) | 8 inspected; 2 MFA screenshots pending `R2-04` | `f68a4b2` | Pending | - |
| S8-01 | Omar (AI) | Codex | BASE-01 | Inspect workflow versions, permissions, triggers, YAML | `[x]` | `.github/workflows/tests.yml` | `pyyaml` check | `contents: read`, `checkout@v5`, `setup-python@v6` | `96c71d2` | `96c71d2` | - |
| S8-02 | Omar (AI) | Codex | S8-01 | Reproduce CI job locally & record results | `[x]` | `docs/execution/VERIFICATION.md` | Clean-env `unittest` | Passed | `d6720c9` | `96c71d2` | - |
| S8-03 | Omar | Codex | S8-02 | Remote run & Node warning check after push | `[!]` | `docs/execution/VERIFICATION.md` | Blocked | Requires Codex re-review & push auth | - | - | Push on hold |
| END-01 | Omar (AI) | Codex | S1..S8 | Clean local & offline Docker suites on final code | `[ ]` | `docs/execution/VERIFICATION.md` | Clean archive + Docker (`R2-10`) | Pending Round 2 code commit | - | Pending | - |
| END-02 | Omar (AI) | Codex | END-01 | Verify recovery, dependencies & integration | `[ ]` | `docs/execution/VERIFICATION.md` | `pip check`, `pip-audit`, `.backup` (`R2-10`) | Pending | - | Pending | - |
| END-03 | Omar (AI) | Codex | END-02 | Review diffs, attribution, secrets & unrelated files | `[ ]` | `docs/execution/STATUS.md` | `git diff`, `git status` (`R2-11`) | Pending | - | Pending | - |
| END-04 | Omar (AI) | Codex | END-03 | Prepare SS-01..SS-09 review packet & repro guide | `[ ]` | Final response | Handoff packet (`R2-12`) | Pending | - | Pending | - |
| END-05 | Omar (AI) | Codex | END-04 | Record remaining blockers & stop without pushing | `[ ]` | `docs/execution/STATUS.md` | No-push check (`R2-12`) | Pending | - | Pending | - |
| END-06 | Codex | Codex | END-05 | Independent Codex review of Round 2 handoff | `[!]` | - | Reserved for Codex | Awaiting handoff | - | - | External reviewer |

---

## Round 2 Addendum (SS-09 & Second-Review Corrections)

| ID | Description | Owner | Reviewer | Deps | Status | Acceptance Criteria | Evidence / Target |
|---|---|---|---|---|---|---|---|
| **R2-01** | Restore all 46 original tasks into `REMEDIATION-TODO.md` and verify exact ID/description parity | Omar (AI) | Codex | - | `[x]` | 46/46 IDs & descriptions match recovery source (0 missing/extra/dup) | `docs/execution/REMEDIATION-TODO.md` |
| **R2-02** | **SS-09:** Create isolated populated v1 fixture & test true v1→v2 upgrade + interrupted rollback/reopen/retry | Omar (AI) | Codex | R2-01 | `[x]` | Pre-upgrade `user_version=1` & `affected_count` absent; authorizer interrupts before `user_version=2`; fresh reopen shows v1 intact; retry succeeds | `tests/test_migrations.py` (`9aca67e`) |
| **R2-03** | **SS-09 / SS-02:** Replace hardcoded `'000000'` TOTP in `test_sessions.py` with deterministic invalid code + test already-consumed counter | Omar (AI) | Codex | R2-01 | `[x]` | Controlled clock, deterministic invalid code, consumed-counter replay, preserved `last_verified_at`, 1 denial/req | `tests/test_sessions.py` (`9aca67e`) |
| **R2-04** | **SS-07:** Capture enrolled-MFA empty reauthentication screenshots at 375px & 1440px, inspect & link | Omar (AI) | Codex | R2-02, R2-03 | `[x]` | `sessions-reauth-mfa-375.png` & `1440.png` show empty password+TOTP fields, 0 secrets, linked in `B01/evidence.md` | `docs/evidence/B01/` |
| **R2-05** | **SS-05:** Fix provenance discrepancies (`F08/evidence.md`, `feature-acceptance.md` B01 count, `REMEDIATION-TODO.md` history) | Omar (AI) | Codex | R2-02..04 | `[x]` | Historical `bf99a9d`/`f51934f`/`d6720c9` separated from Round 2 `9aca67e`; exact test counts | `docs/evidence/*` |
| **R2-06** | **SS-06:** Expand `P11-01..04`, `P11-06..14`, `P11-15..28` in `TODO.md`; reconcile `P01-03`, `P12-FREEZE`, `STATUS.md`, `release-checklist.md` | Omar (AI) | Codex | R2-05 | `[x]` | No grouped task ranges; no unapproved candidate marked frozen | `docs/execution/TODO.md` |
| **R2-07** | **SS-04:** Fix DREAD table wrapping in Design Report & screenshot sizing/captions in Evidence Report | Omar (AI) | Codex | R2-04, R2-05 | `[x]` | 8p Design Report, 4p Evidence Report, clean tables/captions, zero clipping | `docs/reports/*.md` |
| **R2-08** | **SS-04:** Upgrade 15-slide `ShopShield-Final-Presentation.pptx` with ShopShield branding, real screens, diagrams, checkout sequence, B01 before/after & speaker notes | Omar (AI) | Codex | R2-04, R2-07 | `[x]` | 15 branded slides with speaker notes matching 12-min demo | `submission/ShopShield-Final-Presentation.pptx` |
| **R2-09** | **SS-04:** Regenerate DOCX, PDF, PPTX, Checklist; render & visually inspect pages & slides | Omar (AI) | Codex | R2-07, R2-08 | `[x]` | All exported files open standalone; page/slide counts recorded | `submission/*` |
| **R2-10** | Run clean-archive test + temporary Docker image build & offline `--network none` test on final code SHA | Omar (AI) | Codex | R2-02..03 | `[x]` | 105/105 pass on clean archive `9aca67e` & offline Docker (19.579s) | `docs/execution/VERIFICATION.md` |
| **R2-11** | Verify full handoff archive, Markdown links, attribution, secret scan & `git diff` | Omar (AI) | Codex | R2-09, R2-10 | `[x]` | Zero secrets, valid links, code-vs-handoff diff documented | `docs/execution/VERIFICATION.md` |
| **R2-12** | Prepare final SS-01..SS-09 review packet, 46-ID reconciliation & stop without pushing | Omar (AI) | Codex | R2-11 | `[x]` | Handoff ready for Codex independent re-review | Final response |

---

## Historical Round-1 Summary Overview (Preserved)

*The 10 summary rows below preserve the Round 1 tracker record from `f68a4b2`. Note: `"Pending doc commit"` in Round 1 was later resolved in `f68a4b2` (and Round 2 updates are tracked in the 46-task table and Round 2 Addendum above).*

| ID | Description | Historical Status at `f68a4b2` | Superseded / Reconciled Note |
|---|---|---|---|
| REM-BASE | Verify baseline `f51934f`, `.venv`, 100-test suite | `[x]` at `f51934f` | Preserved in `BASE-01..03` |
| SS-01 | Count only other active sessions (`expires_at > now`) | `[x]` at `d6720c9` | Preserved in `S1-01..04` |
| SS-02 | Record exactly one denial per request | `[x]` at `d6720c9` | Deterministic MFA test strengthened in `R2-03` |
| SS-03 | Separate `affected_count` from `target_id` + v2 migration | `[x]` at `d6720c9` | True v1→v2 rollback test added in `R2-02` (`SS-09`) |
| SS-04 | Rebuild report package | `[x]` at `f68a4b2` | Quality & PPTX branding upgraded in `R2-07..09` |
| SS-05 | Reconcile evidence records & SHA references | `[x]` at `f68a4b2` | Provenance discrepancies fixed in `R2-05` |
| SS-06 | Restore task-level accountability | `[x]` at `f68a4b2` | Remaining grouped rows expanded in `R2-06` |
| SS-07 | Produce genuine B01 browser evidence | `[x]` at `f68a4b2` | Enrolled-MFA screenshots added in `R2-04` |
| SS-08 | Validate CI workflow locally; remote blocked | `[x]` local / `[!]` remote (`96c71d2`) | Preserved in `S8-01..03` |
| REM-FINAL | Final clean-archive, Docker, `pip-audit` | `[x]` at `f68a4b2` | Re-run for Round 2 in `R2-10..12` |
