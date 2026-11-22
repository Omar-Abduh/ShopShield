# Phase 1 remaining tasks

The project brief asks for requirements and design, a threat model, and a first working version with defenses for topics taught so far. The complete shop and final reports build on Phase 1. This checklist records what was actually verified; assigned names identify reviewers, not proof of completed contributions.

## Omar — setup and demo

- [x] Provide Flask/SQLite setup and a local README. The app starts with a separate temporary database.
- [x] Check registration, login, search, logout, and post-logout account redirect over HTTP using a fictional account on a temporary local instance.
- [ ] Finish a browser demo on a team member's machine. Headless Chrome checked the confirmation and checkout flows at desktop and mobile sizes; a physical device remains unchecked. See `docs/omar-demo-notes.md`.
- [ ] Rehearse the discussion and make sure everyone can explain their part and cite sources. Simple speaking notes are in `docs/omar-demo-notes.md`.

## Yassin — account security

- [x] Verify the existing account flow with automated tests and the temporary HTTP walkthrough.
- [ ] Complete Lab 3 evidence. Optional authenticator-based second-factor login, selected tests and a simplified comparison exist; full lab replication and red-team testing remain pending. See `docs/two-factor.md`.
- [ ] Confirm with the instructor whether the chosen Phase 1 scope is acceptable. TOTP exists; behavioral, location, access-time and passkey checks were excluded at the project owner's direction.
- [x] Add local demo email confirmation and verify registration, confirmation and login in desktop and phone-sized Chrome. A phone-sized browser check also completed authenticator setup and sign-in.

## Ziad — catalogue

- [x] Check product pages, search, special characters, and invalid IDs with automated tests.
- [x] Check catalogue pages and search visually in desktop and phone-sized browsers. A physical phone has not been checked.
- [x] Verify the demo cart and checkout use server-side prices in tests, including a tampered price (Lab 1). See `docs/business-logic-evidence.md`.

## Kamel — threat model and account testing

- [x] Create the initial account threat model in `docs/account-threat-model.md` and run account-focused automated checks.
- [ ] Perform the agreed red-team account checks and document the requests, results and severity. The existing tests are not a substitute for the timed red-team exercise.
- [ ] Review the authorization models from Lab 7 and document which are applicable to shop features. Admin roles are not implemented.

## Larry — search and evidence

- [x] Record the selected search and page test results in `docs/catalogue-test-evidence.md`.
- [x] Demonstrate a SQL-like input against an isolated naive query and the defended login with `tests/test_sql_comparison.py`. This is one comparison, not full course coverage.
- [ ] Add an attack scenario, root cause, implemented defense, code location and real evidence for every relevant course topic and feature to `docs/security.md`. Keep missing features and unrun checks marked pending.
- [ ] Complete Lab 1 and Lab 2 evidence. Simplified naive-versus-defended tests exist in `docs/business-logic-evidence.md`; browser/Burp captures and timed red-team testing remain open.

## Shared open work

- [x] Record the Phase 1 requirements and current design in `docs/phase-1-requirements-design.md`.

- [ ] Obtain and review Lab 6 if one exists; supplied files cover labs 1, 2, 3, 4, 5 and 7.
- [ ] Build the remaining full-project features: newsletter, account updates, and admin; continue testing the demo cart, coupons, checkout and order history. Verify the instructor's expected subset for Phase 1.
- [ ] Capture real, sanitized evidence and prepare the required design and attack reports. Do not present tests or team contributions as completed when they are not.
