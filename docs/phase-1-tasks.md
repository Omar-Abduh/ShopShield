# Phase 1 remaining tasks

The project brief asks for requirements and design, a threat model, and a first working version with defenses for topics taught so far. The complete shop and final reports build on Phase 1. This checklist records what was actually verified; assigned names identify reviewers, not proof of completed contributions.

## Omar — setup and demo

- [x] Provide Flask/SQLite setup and a local README. The app starts with a separate temporary database.
- [x] Check registration, login, search, logout, and post-logout account redirect over HTTP using a fictional account on a temporary local instance.
- [ ] Finish a browser demo and mobile review on a team member's machine. Headless Chrome checked the desktop account flow and the catalogue at desktop and mobile sizes; other mobile screens remain unchecked. See `docs/omar-demo-notes.md`.
- [ ] Rehearse the discussion and make sure everyone can explain their part and cite sources. Simple speaking notes are in `docs/omar-demo-notes.md`.

## Yassin — account security

- [x] Verify the existing account flow with automated tests and the temporary HTTP walkthrough.
- [ ] Complete Lab 3 evidence. Optional authenticator-based second-factor login and selected tests now exist; the naive-versus-defended demonstration and red-team testing remain pending. See `docs/two-factor.md`.
- [ ] Review Labs 4 and 5 with the instructor to establish which behavioral, location, time, TOTP, or passkey checks the Phase 1 shop must implement. None is implemented yet.
- [ ] Verify browser flow and decide how to handle email confirmation, which is required for the full project and not yet implemented.

## Ziad — catalogue

- [x] Check product pages, search, special characters, and invalid IDs with automated tests.
- [ ] Check catalogue pages and search visually in a browser, including a phone-sized screen.
- [ ] When cart and checkout are implemented, verify prices come from the server, not browser-supplied values (Lab 1).

## Kamel — threat model and account testing

- [x] Create the initial account threat model in `docs/account-threat-model.md` and run account-focused automated checks.
- [ ] Perform the agreed red-team account checks and document the requests, results and severity. The existing tests are not a substitute for the timed red-team exercise.
- [ ] Review the authorization models from Lab 7 and document which are applicable to shop features. Admin roles are not implemented.

## Larry — search and evidence

- [x] Record the selected search and page test results in `docs/catalogue-test-evidence.md`.
- [x] Demonstrate a SQL-like input against an isolated naive query and the defended login with `tests/test_sql_comparison.py`. This is one comparison, not full course coverage.
- [ ] Add an attack scenario, root cause, implemented defense, code location and real evidence for every relevant course topic and feature to `docs/security.md`. Keep missing features and unrun checks marked pending.
- [ ] Record the Lab 1 and Lab 2 attacks and defended results once cart, coupon and checkout features exist.

## Shared open work

- [ ] Obtain and review Lab 6 if one exists; supplied files cover labs 1, 2, 3, 4, 5 and 7.
- [ ] Build the remaining full-project features: cart, coupons/newsletter, checkout and order history, account updates, and admin. Verify the instructor's expected subset for Phase 1.
- [ ] Capture real, sanitized evidence and prepare the required design and attack reports. Do not present tests or team contributions as completed when they are not.
