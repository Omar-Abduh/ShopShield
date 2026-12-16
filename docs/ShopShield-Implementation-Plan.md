# ShopShield · Implementation plan from GitHub main to final submission

**CET431 · 16 December 2026 · [Pinned source](https://github.com/Omar-Abduh/ShopShield/tree/9ec188645206f0c323442f9854ff4c28ebe82e17) · [Official project brief](https://learnms.sut.edu.eg/mod/resource/view.php?id=2794)**

Start with **01 and 02 in parallel**. Omar owns database integration, Yassin owns accounts, Ziad owns catalogue and discounts, Kamel reviews identity and permissions, and Larry reviews shop behavior and evidence. These are proposed assignments based on the team’s existing split. Each owner commits their own work. The order follows technical dependencies. The brief sets Phase 2 in Week 14. Confirm the calendar date with the instructor.

**Verified starting point.** GitHub showed main at 9ec1886. A clean archive of that revision passed all 52 unittest cases under Python 3.14.6 with its declared requirements. Docker uses Python 3.12. The SMTP test mocks delivery. No live Docker, browser, scanner or timed exercise result is implied. See [verification](verification.md) for subsequent runs. Independent review remains open.

## Team workflow

See the [baseline and open decisions](verification.md) and [evidence index](evidence/index.md). Start 01 and 02 together. Omar publishes the schema and CLI contract before 03 and 05. After 03, Omar integrates route registrations in app.py, Yassin owns account.html and identity changes, and Ziad owns shop.py, pricing and the newsletter partial. Agree on function signatures before editing shared files. In 08 Ziad commits quote calculation and checkout tests first, then Omar integrates the transaction and retry handling. In 10 Ziad owns templates and CSS, Omar owns configuration and recovery.

Each person stages only their files or hunks, reviews `git diff --cached`, and runs their own command with a descriptive message. Check the author and committer with `git show -s --format=fuller HEAD`. Reviewers commit their own tests or evidence separately. Never attribute an unperformed review to another member.

```sh
# Kamel — access matrix and independent review
git -c user.name="kamelahmed01" -c user.email="kamel.a.mostafa@outlook.com" commit -m "message"
# Larry — evidence index and shop verification
git -c user.name="larrysawiris" -c user.email="larrysawiris@gmail.com" commit -m "message"
# Yassin — profiles and identity
git -c user.name="yassinshaher1" -c user.email="yassin.shaher2005@gmail.com" commit -m "message"
# Ziad — catalogue, prices and rewards
git -c user.name="zoz1290" -c user.email="ziadmohamedraafatattia@gmail.com" commit -m "message"
# Omar — integration and database
git commit -m "message"
```

## Delivery order

| Change | Lead → reviewer | Needs | Completion criterion |
|---|---|---|---|
| 01 Scope, evidence and baseline | Kamel + Larry → team | Start now | Source inventory, open decisions, reproducible baseline |
| 02 Database upgrade | Omar → Ziad | Start now | Empty, populated and repeated initialization work |
| 03 Shared access and events | Omar → Kamel | 02 | Disabled and unauthorized users cannot exercise privileges |
| 04 Account and profile | Yassin → Kamel | 03 | Changes persist and orders remain private |
| 05 Managed pricing and coupons | Ziad → Larry | 02 | One price calculation for cart and payment |
| 06 Newsletter and redemption | Ziad → Larry | 03, 05 | One reward issued and consumed exactly once |
| 07 Admin management | Omar → Kamel | 03, 05 | Users, products and public coupons managed end to end |
| 08 Checkout integration | Ziad + Omar → Larry | 06, 07 | Price changes require review and failed purchases leave no partial state |
| 09 Identity and course-specific decisions | Yassin → Kamel | 01, 03 | All applicable decisions have implementation and evidence |
| 10 UI, configuration and reliability | Ziad + Omar → Larry | Start with 03, finish after integration | Desktop, mobile, email and failure paths verified |
| 11 Bonus session management | Yassin → Kamel | 03, 04, 09 | Other sessions revoked without affecting anyone else |
| 12 Course evidence and candidate | Larry + Kamel → Blue owners | Collect throughout, finalize after 08–10 and implementation or deferral of 11 | All relevant topics linked to results |
| 13 Independent exercise and fixes | Kamel + Larry → Blue owners | 12 | Timed report, corrections, independent retests |
| 14 Submission and live rehearsal | Everyone → second reviewer | 13 | Clean setup, final reports, demo and access checked |

**Parallel work.** While Omar builds 02, Yassin writes profile acceptance tests, Ziad captures existing price examples, Kamel drafts the access table and Larry starts the evidence index. After 03, Yassin can work on accounts while Omar builds admin views and Ziad completes coupon logic. Omar coordinates edits to app.py. Yassin owns account.html and includes Ziad’s newsletter partial. Ziad coordinates shop.py and the shared stylesheet. Freeze the candidate only after the bonus is integrated or explicitly deferred.

**For every change** write the failing acceptance test, implement the smallest compatible change, run focused tests and the full suite, then have the reviewer reproduce the result. Link the commit, test names, evidence and any unresolved limitations. Keep fixtures fictional, keep live data out of Git and keep testing within the approved course environment.

## 01 · Establish the baseline and scope

- [x] Record the revision, Python version, dependency versions and original test count in docs/verification.md. Compare against the current branch before merging. Preserve existing tests unless a documented interface change requires a new expectation.
- [ ] From a fresh checkout, use the following local test sequence. Use a separate Compose project and disposable volumes for the Docker rehearsal. Follow the README for generating a local secret, Mailpit and database setup. Never delete a teammate’s working database.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
```

- [ ] Create docs/evidence/index.md and expand docs/security.md. Assign each topic a stable ID and list applicable feature IDs F01–F08 and B01. Record the expected rule, root cause, exact implementation location, comparison, protected result, reviewer and evidence link. A blank cell remains open. Support exclusions with reasoning and a source.
- [ ] Record Phase 1 feedback, especially the request for additional demonstrations. Verify outstanding Lab 1–3 evidence against docs/phase-1-tasks.md. Confirm the five-person arrangement, the ShopShield name, the assessment window and the actual deadline. Resolve course-specific questions in 09 now so the team can plan time.

## 02 · Upgrade the database without losing Phase 1 data

**Existing code** — app.py init_db uses CREATE TABLE IF NOT EXISTS and seeds three products only on an empty table. The Docker startup calls init-db and compose.yaml persists /app/instance. Editing the creation statements alone will leave old tables unchanged.

- [x] Add a small migrations.py called by init_db. Use a version record, inspect legacy columns, and apply ordered upgrades inside a transaction. Enable SQLite foreign keys on each connection before starting transactions. Back up a disposable copy and rehearse rollback. Avoid implicit commits halfway through an upgrade.
- [ ] Keep existing user IDs, email verification, password hashes, TOTP state, cart contents, balances, order IDs and order_items snapshots. Use the proposed contract below. Agree it before splitting work.

| Storage | Proposed change | Invariant |
|---|---|---|
| users | display_name, role default customer, is_active default true | Existing and newly registered users start as ordinary customers. Restrict roles to customer/admin. |
| products | is_active and revision | Retire records instead of deleting them. Preserve IDs and old receipts. |
| coupons | Unique normalized code, percentage, kind, is_active, revision | Seed WELCOME5 and THANKS10 once. Never reset edited values on restart. |
| newsletter_subscriptions | user_id primary key, subscribed_at | At most one enrollment per confirmed account. |
| reward_grants | Unique user_id and unique private coupon code, issued_at, redeemed_order_id nullable and unique when present | One grant per account. Link to the successful order only. |
| cart_coupons | Retain unique user_id/code pair | Validate existing public codes on upgrade. Flag unknown codes for review. |
| orders and order_discounts | Preserve orders.total and order_items. Add per-order code label, applied percent and actual discount snapshot | Historical orders retain their original totals. Never fabricate missing historical coupon details. Mask private codes. |
| auth_sessions | Add created_at and optionally last_verified_at | Unknown legacy creation times display as unknown. Existing token hashes stay private. |
| security_events | Time, actor ID, action, target ID, outcome, correlation ID | Restrict reads. No passwords, OTPs, session identifiers, email links or raw forms. |

- [x] Add a local Flask CLI action to promote a specified confirmed demo account. Refuse unknown or inactive users. Keep public registration unable to choose roles. Document creation of two customers and one admin through the real confirmation flow.
- [x] **tests/test_migrations.py** builds both an empty DB and a populated legacy fixture. Run initialization twice, compare balances and order lines, confirm seed uniqueness, preserve an edited coupon, simulate a failed upgrade and reopen the prior version on a fresh connection. Compare schema, version and all original rows, verify a legacy write and retry the upgrade. Confirm the app starts after a Compose restart.

## 03 · Use one access policy and event format

- [x] Move shop.py’s nested login_required helper into access.py. Preserve redirects and endpoint names. Extend app.py validate_login_session to load a current user from the database on each request using the existing token hash, expiry and confirmed email plus active status. Store the resolved identity in Flask g. Treat role changes as effective immediately.
- [x] Add admin_required and explicit resource ownership checks. Use the verified user ID in database predicates. Keep order_detail’s combined order/user lookup. Registration and profile forms must never set role, balance or ownership.
- [x] Check active status at password login, challenge completion and session creation. On disablement, atomically mark the account inactive and remove sessions and pending challenges. Re-enabling requires a new login. Recheck eligibility within sensitive write transactions.
- [x] Keep app.py protect_forms on all browser POSTs. Use POST for mutations, redirect after success and render helpful errors. Preserve the current 400 contract for invalid CSRF. Anonymous users go to login, signed-in non-admins receive 403 for admin routes, and inaccessible private orders return 404.
- [x] Add events.py with a short allowlist of event fields. Log changes with their transaction and record failed attempts separately after rollback. Define who reviews repeated failures and how long demo records remain. Test that no authentication secrets appear.

| Action | Guest / incomplete login | Active customer | Active admin | Disabled |
|---|---|---|---|---|
| Browse active catalogue | Allow | Allow | Allow | Public access only |
| Profile, cart, rewards, purchases and receipts | Deny | Own only | Own only | Deny |
| User status and catalogue management | Deny | Deny | Allow within safeguards | Deny |
| Revoke other sessions | Deny | Own only after recheck | Own only after recheck | Deny |

**Verify** in tests/test_access.py and tests/test_events.py with separate clients for A, B and admin. Include a pending second factor, stale permissions, disabled account, expired session, denied writes with unchanged database state and successful actions with one sanitized event.

## 04 · Finish the customer account

- [x] Keep GET /account and its email, TOTP setup and order-history link. Add a display-name form and recent personal orders or an explicit empty state. Replace the placeholder in templates/account.html. Reuse the existing /orders and /orders/{id} views.
- [x] Add POST /account/profile. Accept only display_name, trim outer whitespace, support Unicode, reject control characters and require 1–60 characters after trimming. Keep the verified email read-only. Render values through escaped templates. Redirect to the saved view.
- [x] Add tests/test_profile.py for a first save, edit, invalid input, persisted change after login, unchanged email/role/balance, escaped output, missing CSRF and separation between A and B. Check empty and populated history.
- [x] Reserve independent template sections for newsletter and sessions. Keep forms separate so one submit cannot change another setting.

## 05 · Replace coupon constants with one pricing service

- [x] Move the calculation behind shop.py cart_data into pricing.py. Reuse it for the cart, checkout and receipt calculation. Preserve whole EGP, the 500 EGP initial demo credit, quantities 1–99 and the existing sum-then-round discount. Never accept a client-supplied payable amount.
- [x] Replace COUPONS with active database records. Normalize codes consistently. Omar approved these rules on 16 December 2026. Use 5% and 10% public codes, a 10% newsletter reward, and a maximum combined 30%. Reject an addition above the cap with a clear explanation. Keep public codes usable once per cart and again on later orders.
- [x] Update templates/cart.html to show subtotal, each applicable discount, combined deduction, payable total, remaining credit and a remove-code action. Remove hardcoded valid-code text. Never list another customer’s grant.
- [x] Allocate the rounded total by taking each discount’s integer floor, then distributing leftover pounds by largest fractional remainder, breaking ties by normalized code. Verify the allocations sum to the deduction and read receipts only from snapshots.
- [x] **tests/test_pricing.py** checks actual examples. A 75 EGP notebook with both public codes deducts 11 and costs 64. Adding the 10% reward deducts 18 in total and costs 57. Starting from 500 leaves 443. Cover duplicate codes, cap boundaries, invalid percentages, empty cart, removal and reused public codes on a new order.

## 06 · Issue and consume newsletter rewards

- [x] Add newsletter.py, register it using the existing register_shop pattern, and render templates/_newsletter.html on the account page. POST /account/newsletter requires a confirmed, active identity and CSRF. Explain the fictional subscription and reward before the action.
- [x] Within one write transaction, create the subscription, generate an unpredictable unique code, create the private coupon and link the grant. On repeat signup, show the existing entitlement or redeemed status. Never issue a second grant. Keep ownership immutable and separate private grants from public admin editing.
- [x] Use POST /cart/coupon for both types. Check grant ownership, active status and redemption both when applying and at checkout. A removed code, abandoned cart or failed payment leaves the reward available. Show the code only to its owner and mask it in historical records.
- [x] **tests/test_newsletter.py** covers first signup, repeat signup, two concurrent clients for the same account, separate customer B, invalid CSRF, interrupted issuance, insufficient funds, successful payment and a subsequent order. Verify row counts and actual balances, not just page messages.

## 07 · Implement an admin panel

**Files** — admin.py, templates/admin/, templates/base.html, catalogue.py, shop.py, app.py and tests/test_admin.py. Register routes in create_app. Keep the permission check on every admin request even when the link is hidden.

| Screen and proposed endpoints | Work | Acceptance |
|---|---|---|
| GET /admin and /admin/users, POST /admin/users/{id}/status | Show minimal user details and current status. Confirm disable and restore. Prevent self-disablement and loss of the last active admin. | Existing sessions lose access immediately. Restore never revives the previous session. |
| GET /admin/products, POST create/edit/retire/restore under /admin/products | Validate bounded name and description, positive integer EGP price and valid ID. Increment revision on change. | Catalogue and search reflect updates. Retired products cannot be purchased. Old receipts retain old names and prices. |
| GET /admin/coupons, POST create/edit/retire/restore under /admin/coupons | Manage public codes, percentages and status. Keep established codes immutable and normalized. Restrict private grant administration. | Retired codes stop applying, edited percentages trigger review and restarting does not reset changes. |

- [x] Filter both catalogue.py queries by active status and retain literal-search escaping. Apply the same availability policy in add_to_cart, change_cart and checkout. Show unavailable cart items with a remove action. Block checkout until resolved.
- [ ] Exercise all screens with guest, customer, disabled and admin fixtures. Test duplicate names where prohibited, duplicate coupon codes, invalid IDs, bad prices, stale updates, CSRF, audit records, retirement and restoration. Include successful customer-facing verification after each admin operation.

## 08 · Make checkout correct across all changes

The shared access decorator acquires BEGIN IMMEDIATE before checkout. Keep a single purchase commit. See the [verification log](verification.md) for changes 08–10. Do not let helper functions commit inside the purchase. Add the following in order.

1. Issue a fresh server-generated checkout ID bound to the reviewed account and quote. Store it under a unique orders constraint on success. On retry return the original owned receipt, even after an identical cart is rebuilt. Test this separately from concurrent requests. On cart display, record a server-verifiable quote fingerprint covering the account, item IDs, revisions, quantities, prices, coupons and total. This is a proposed safeguard against charging an unexpected price. Update the existing test clients to use the reviewed cart when this changes the form contract.
2. Under the checkout write lock, confirm the current account is eligible. Reload cart, products, coupons and grants. Recompute the quote. If stale, roll back and return the updated cart for explicit confirmation. Keep empty-cart and insufficient-credit behavior consistent with existing tests.
3. Ensure the wallet exists once. Deduct only when sufficient funds remain. Insert the order, immutable line snapshots and discount breakdown. Mark a private grant redeemed only when still unused and owned by this customer. Require exactly one changed row for each conditional operation.
4. Clear only this customer’s cart and applied codes. Record the event, commit once and redirect to the existing owner-scoped receipt. On any failure roll back everything and show a safe message. A repeated request must never charge twice.
5. Extend tests/test_checkout.py for the existing two-client race, changed price, retired product, changed coupon, disabled user, interrupted write and simultaneous grant redemption. Check one debit, one receipt, one redemption and accurate historical totals. After a forced failure compare wallet, cart, grant and order rows with the starting snapshot.

## 09 · Finish identity coverage without overbuilding

Checked lab items refer to the [isolated exercises](identity-coverage.md). Instructor acceptance and live integrations remain open.

- [x] Review app.py, mail_demo.py and two_factor.py together. Preserve email confirmation expiry, one-time consumption, password hashes, existing login limits, challenge binding, TOTP counter tracking and server session revocation. Add missing cases for cancellation, account disablement during MFA and session renewal. Review TOTP enrollment storage and avoid exposing the seed after activation.
- [x] Check confidential pages use no-store and cookies use HttpOnly and SameSite. Enable Secure in HTTPS mode and document local HTTP separately. Set and document session lifetime. Verify expired and logged-out sessions cannot access protected pages.
- [x] For Lab 4, prepare controlled timing fixtures, score normal and unusual cases with a zero-variance guard and demonstrate a step-up decision. If live behavior is required, integrate the risk decision before granting a session with an accessible secondary check. Never store typed passwords or raw keystrokes in telemetry.
- [x] For Lab 5, separate geographic distance, allowed hours, TOTP and passkeys. Use fictional location and time fixtures for the first two. If passkeys are required, use a maintained WebAuthn library with per-user credential records, one-time challenges, verified origin, user verification and a tested recovery policy. Keep TOTP and passkey evidence distinct.
- [x] For Lab 7, map policy decisions to the six models in the course checklist. Do not grant admins unrestricted customer receipt access to demonstrate a model.
- [x] For Lab 8, document the mock identity-provider boundary and demonstrate validation with fictional assertions. If live SAML is assigned, use a maintained library, a local trusted provider, explicit issuer/audience, signature, freshness, request and replay checks, and server-side account mapping. Preserve protections on ordinary forms. Never trust a classroom mock to issue application privileges.
- [ ] Capture instructor decisions for simulations, unused protocols and missing materials. When an integration is required, add its migrations, dependency review, failure tests, UI and evidence **before** freezing the candidate. Keep unanswered questions visible in the report.

## 10 · Usability, configuration and failure recovery

- [x] Update templates/base.html, account, cart, orders, catalogue, confirmation, admin templates and static/style.css. Provide labels, keyboard focus, empty states, visible errors, confirmation messages and mobile-friendly tables. Keep passwords and tokens out of error messages.
- [x] Verify the full journey at 375 px and 1440 px plus keyboard-only navigation. Check long product names, long profile text, empty results, failed login, duplicate signup, missing product, unavailable items and insufficient funds. Record browser, viewport and screenshots for F08.
- [x] Use the existing compose.yaml bindings for the local shop and Mailpit. On a fresh instance, register a fictional customer, receive the real local message, open confirmation, complete login, restart the service and verify persistence. Check how a mail outage is reported and how the customer recovers without duplicate accounts.
- [x] Review .dockerignore, Dockerfile, requirements.txt and compose.yaml. Keep database files, mail, keys and local environments outside the image and Git. Use separate development tooling dependencies if needed. Review browser headers and dependency results using the checklist in Appendix A.
- [x] Add a repeatable CI test job if available, using the container’s Python 3.12 and temporary databases. Preserve the same commands for offline grading. Verify clean setup on another machine or environment.

## 11 · Bonus B01 — manage signed-in sessions

- [ ] Use auth_sessions and the creation timestamp from 02. Add GET /account/sessions and POST /account/sessions/revoke-others in a small sessions.py registered by create_app. Reuse the current token digest logic. Show active sessions belonging to the verified user, timestamps and a current-session badge. Never send database hashes to the browser.
- [ ] Require explicit confirmation, recent authentication and valid CSRF. Reconfirm password and enrolled MFA if authentication is stale. Only after verification, remove the current user’s other sessions in one transaction. Keep the current session active. Repeating the action returns zero revoked. Log the count only.
- [ ] In tests/test_sessions.py use A1, A2 and B. After A1 revokes, A2 must sign in again on its next protected request. A1 and B remain active. Include stale verification, missing CSRF, expired records, disabled account and repeated action. Add the feature to the matrix and demo. Bonus credit is discretionary.

## 12 · Build the evidence package

- [ ] Use Appendix A for every lecture and lab. Use Appendix B for all feature checks and example comparisons. A comparison is complete only with the actual observation, the correct protected result, the state after the operation and an independent reviewer. Keep intentionally weak examples isolated from the running shop.
- [ ] Store sanitized evidence under docs/evidence/{topic}/{feature}/ with a short index linking the tested revision, date, role, preconditions, expected rule, observed result, test name, tool and reviewer. Keep sensitive raw material out of the repository. For example, F04 should show exactly one grant, an unchanged grant after failed payment, and one linked order after successful payment.
- [ ] Complete the course-approved self-test in the local environment. Record static analysis, dependency review, the passive baseline and manual functional coverage separately. Triage limitations and rerun after changes. Collect results for authenticated screens even if an automated tool did not visit them.
- [ ] Freeze a candidate SHA after the integrated suite, F01–F08 walkthrough, B01 checks or documented deferral and evidence review. Prepare two customer accounts, one admin, known balances, empty and populated carts, and one historical order. Verify restore from a disposable snapshot.

## 13 · Independent timed exercise and fixes

- [ ] Agree scope, participants, fixed start/end times, recovery owner and allowed local environment. Keep prepared class examples separate from independent findings. Do not include external identity systems or other teams’ sites.
- [ ] Kamel and Larry record the candidate revision, actions reviewed, redacted request evidence, observed outcome, impact, severity rationale and limitations. Record an honest zero finding result where applicable.
- [ ] Blue owners reproduce valid findings on disposable data, add regression coverage, correct the implementation and link the fix commit. Prioritize private data, unauthorized state changes and credit integrity. Red reviewers retest on the corrected revision and retain the original observation.
- [ ] Reopen failed retests. Recheck affected features, repeat the full suite and update every report to distinguish the tested candidate from the submitted commit. Never silently mark an unresolved finding fixed.

## 14 · Final handover

| Artifact | Owner | Final check |
|---|---|---|
| Git source and README | Omar | Clean startup, normal and admin demo-account instructions, Mailpit, tests, one-page architecture, versions, citations and limitations |
| Security Design Report, about 8–12 pages | Yassin + Ziad with Kamel | Assets, attackers, entry points, diagram, prioritized threats, design rationale and complete matrix |
| Attack Evidence Report | Larry | Per-topic comparisons, all relevant features, actual evidence links, coverage limitations |
| Red Team Penetration Test Report | Kamel | Window, participants, revision, results, severity, corrections and independent retests |
| Live demonstration and Q&A | All five | 10–15 minutes plus questions, offline fallback, individual contributions and explanation of submitted code |

**12-minute rehearsal.** Omar takes 1 minute for architecture. Yassin takes 2 minutes for confirmation, login and profile. Ziad takes 3 minutes for catalogue, cart, reward, payment and history. Omar takes 1½ minutes for admin changes. Yassin takes 45 seconds for session revocation or, if deferred, logout verification. Larry takes 2 minutes for comparisons and tool results. Kamel takes 1¾ minutes for the timed exercise, fixes and retests. Prepare the browser sessions before starting.

**Release decision.** A second member checks out the exact candidate, follows only the README, runs the suite, exercises F01–F08 and B01 if included, checks every report link, confirms meaningful Git history from each member and verifies the instructor has access. Resolve or explicitly disclose remaining limitations. Confirm the actual submission channel and deadline and retain the receipt. A working build alone does not establish submission or acceptance.

## Appendix A · Course coverage and review tasks

**Sources** — [CET431 course and labs](https://learnms.sut.edu.eg/course/view.php?id=66) · [lectures 1–9](https://learnms.sut.edu.eg/mod/folder/view.php?id=371) · [official brief](https://learnms.sut.edu.eg/mod/resource/view.php?id=2794) pp. 1–3 · [repository baseline](https://github.com/Omar-Abduh/ShopShield/tree/9ec1886). Lectures came from the current folder. Labs 1–5 were reviewed from local course copies and 7–9 from the LMS. The published list skips Lab 6. **Lecture 6 exists** and is a recap quiz. The separate Mock_SAML script is a lab resource, not a numbered lab. Check for new uploads before freezing scope.

### How to decide what counts

The brief requires every taught vulnerability and attack to be covered wherever relevant. It does not prescribe every authentication protocol, authorization model or tool as a separate product feature. The tasks below are our proposed way to demonstrate coverage. For each named risk create a separate matrix row with linked feature results. For an absent mechanism, document the reviewed code path, why the risk does not apply and any equivalent risk that does. Ask the instructor about disputed exclusions and the accepted format for isolated comparisons. Keep unresolved cases open. Never introduce insecure endpoints for the demo.

### Lecture checklist

| Source | What to add or make explicit | Owner and completion evidence |
|---|---|---|
| L1 pp. 13–23 | Identify stakeholders and confidentiality, integrity and availability goals. Trace authentication, authorization, auditing and response through a purchase. | Kamel and Yassin link each goal to a control and observable result. |
| L2 pp. 4–28 | Draw the browser, Flask, SQLite and Mailpit data flows with trust boundaries. Apply STRIDE to flows and stores. Rank priority risks using DREAD with explained ratings. Cover spoofing, tampering, repudiation, disclosure, service disruption and privilege escalation. | Kamel and Ziad include diagram, ranked threats and matrix IDs in the design report. Map the ten risk families below. |
| L3 pp. 3–12 | Document least privilege, minimal shared state, separation of duties, layered checks, independent safeguards, fail-secure behavior, recovery, open design and usable errors. | Omar shows that unavailable dependencies leave credit and permissions intact. A second member exercises restore on disposable data. Explain limits of a single-instance demo. |
| L4 pp. 9–34 | Check salted adaptive password hashing, consistent input limits, generic login failures, bounded retries, safe confirmation and second-factor enrollment. Discuss password reuse, guessing, phishing, device theft and biometric spoofing where relevant. | Yassin and Kamel record the actual hash configuration, limits and recovery behavior. Classify PINs, smart cards and biometrics by applicability. |
| L5 pp. 8–44 | Separate behavioral risk, location, access hours, TOTP, independent factors and phishing-resistant passkeys. Explain why possession of an OTP alone cannot establish account ownership. | Yassin owns the Lab 4–5 decisions below. Kamel records accepted, rejected and unavailable-signal outcomes. |
| L6 recap | Cross-check session theft, overprivileged defaults, input and memory bounds, weak hashes, continuous verification, dependency review, repudiation and transaction approval. | Larry maps recap concepts to existing rows. Explain Python and dependency boundaries for native memory issues. |
| L7 pp. 5–32 | Move beyond a single admin flag. Document permissions by role, resource, ownership, account status and action. Recheck authorization on every request, including after role changes. | Omar and Kamel produce the Lab 7 decision table below. |
| L8 pp. 4–46 | Verify session renewal at login and privilege changes, expiry, logout, disablement, cookie theft exposure, HttpOnly, SameSite and Secure under HTTPS. Document the local HTTP limitation. Inventory service credentials and their replacement process. | Yassin demonstrates old sessions lose access and credentials stay out of logs. Compare stateful sessions with bearer/JWT expiry, revocation and refresh. Distinguish SAML login, OAuth delegation, OIDC identity and API keys. Record unused protocols explicitly. |
| L9 pp. 3–47 | Connect threat → expected result → test → finding → fix → rerun. Include static review, dependency checks, running-app checks and their blind spots. Explain white/gray/black-box coverage, false positives and false negatives. | Larry indexes the Lab 9 records. Explain IAST observation and RASP enforcement as concepts unless actually deployed. |

**L1–2 risk index.** Map broken access control to role and owner checks, misconfiguration to production settings and headers, supply chain to dependency review, cryptographic failures to passwords and tokens, injection to query and output handling, insecure design to workflow invariants, authentication failures to identity checks, integrity failures to trusted builds and order records, logging and alerting failures to the event review below, and exceptional conditions to rollback and safe errors.

- [ ] Omar adds security events for authentication failures, permission denials, account status changes, product and coupon changes, and checkout outcomes. Include time, opaque actor and resource IDs, action, outcome and correlation ID. Restrict access, define retention and demonstrate a repeated-failure alert with synthetic events. Omit secrets, raw cookies, sensitive profile data and authentication codes. Explain why ordinary logs alone cannot prove nonrepudiation.
- [ ] Ziad and Omar document transaction invariants. Validate quantities and money bounds, use consistent currency units, recalculate current prices and eligibility at payment, prevent negative balances, commit debit/order/reward together and preserve historical receipts. Show duplicate submissions and interrupted operations never create extra value.

### Lab checklist and missing evidence

- [ ] **[Lab 1](https://learnms.sut.edu.eg/mod/resource/view.php?id=438) · Larry.** Keep the price-trust comparison. Show server-owned prices across product, cart, coupon, checkout and receipt. Link the approved local Burp/HTTP observation to the corresponding automated result.
- [ ] **[Lab 2](https://learnms.sut.edu.eg/mod/resource/view.php?id=711) · Ziad and Larry.** Keep coupon enforcement, exceptional input and workflow ordering. Page 3 lists seven additional categories beyond these and Lab 1. Record a disposition for each below. The overview alone does not require seven new UI features.
- [ ] **[Lab 3](https://learnms.sut.edu.eg/mod/resource/view.php?id=1120) · Yassin and Kamel.** Verify pending MFA is bound to the correct account and grants no shop access. Record expiry, retry limits, single use, cancellation, session renewal, enrollment and disablement. Recheck all protected pages with incomplete authentication.
- [ ] **[Lab 4](https://learnms.sut.edu.eg/mod/resource/view.php?id=1569) · Yassin.** Add a synthetic timing exercise using a trusted baseline, mean, standard deviation and z-score. Cover zero variance, missing data, normal and unusual timing. Show how an unusual result triggers additional verification. Treat timing as a risk signal only. Avoid retaining keystrokes. If live integration is required, enforce the decision in the login flow and provide an accessible fallback.
- [ ] **[Lab 5](https://learnms.sut.edu.eg/mod/resource/view.php?id=1993) · Yassin and Kamel.** Use fictional coordinates and a controlled clock to show distance and access-window boundaries separately from TOTP. Test expired and reused codes. Demonstrate a fresh, origin-bound passkey challenge with verified signature and rejection of stale or mismatched assertions if in scope. Document the combined decision and missing-signal behavior. A classroom simulation cannot establish real WebAuthn support.
- [ ] **[Lab 7](https://learnms.sut.edu.eg/mod/resource/view.php?id=2793) · Omar.** Make a guest/customer A/customer B/disabled/admin table for all reads and writes. Show role permissions (RBAC), active status (ABAC), central policy decisions and route enforcement (PBAC), and customer–order relationships (ReBAC). Compare discretionary sharing (DAC) and mandatory labels (MAC) with the shop’s no-sharing rule. Record allow, deny and irrelevant decisions. Default to denial without an applicable grant and honor explicit denials.
- [ ] **[Lab 8](https://learnms.sut.edu.eg/mod/resource/view.php?id=3246) · Yassin and Kamel.** Record a local mock SSO comparison using fictional identities. Distinguish identity provider from service provider. Cover trusted signature, issuer, audience, expiry and request correlation, plus replay prevention and least-privilege role mapping. Verify invalid identity creates no session and ordinary users cannot access admin features. Keep the [course mock](https://learnms.sut.edu.eg/mod/resource/view.php?id=3495) separate from trusted login. If SSO is required in the shop, use a maintained library and approved local provider, then repeat the session and role checks.
- [ ] **[Lab 9](https://learnms.sut.edu.eg/mod/resource/view.php?id=3565) · Larry and Omar.** Complete the review below on ShopShield. The lab’s ShopLite results are teaching examples and cannot be reused as project findings.

| Lab 2 overview category | ShopShield decision or evidence |
|---|---|
| High-level logic | Quantity, total and discount stay within business limits. |
| Inconsistent controls | Identical account and validation rules across every entry point. |
| Low-level logic | Boundary arithmetic and rounding remain exact, including maximum quantities. |
| Weak isolation on dual-use endpoints | Customer profile edits cannot change role, credit or status. Separate privileged actions. |
| Flawed authentication state machine | Unconfirmed, pending MFA and disabled users receive no protected session. |
| Infinite money | Repeated reward and order operations cannot create credit or duplicate discounts. |
| Encryption oracle | Inventory cryptographic operations and error handling. Document absence of a user-controlled encryption service where verified. |

### Code, dependencies and running application

1. **Omar** reviews SQL parameterization, output encoding, command execution, unsafe deserialization, path handling, hardcoded secrets, weak hashes and random tokens, debug settings, exposed services, information leaks and authorization assertions. Record code references or verified absence for each.
2. **Larry** saves before/after Bandit and Semgrep reports and a small project-specific static rule for unsafe query construction with harmless positive and negative fixtures. Record tool versions, scope, severity, owner, false-positive rationale and retest. Keep teaching fixtures separate from application results.
3. **Omar** inventories direct and transitive dependencies, records pip-audit results, reviews version pins and hashes, and verifies a clean reproducible install. Document unresolved advisories and any deployment limitations.
4. **Larry** records an OWASP ZAP passive baseline for the agreed local build within the authorized window. Compare before/after reports and list pages the baseline did not cover. Use separate functional checks for authenticated workflows. No scan of external services.
5. **Ziad** checks HTML, errors and sensitive pages for appropriate Content-Security-Policy, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Cache-Control, Cross-Origin-Opener-Policy, Cross-Origin-Resource-Policy and Cross-Origin-Embedder-Policy. Record reasons for exceptions and verify forms, images, Mailpit confirmation and mobile layouts still work.
6. **Kamel** reconciles all results with the matrix and independent timed exercise. A clean scanner report alone cannot establish authorization or business-rule coverage.


## Appendix B · Feature checks and comparison records

### Final feature acceptance record

All boxes below refer to the integrated final build. Attach evidence to each row even when the feature already existed in Phase 1.

| Check | Points | Pass condition | Reviewer |
| --- | ---: | --- | --- |
| ☐ F01 Accounts | 5 | Register, confirm once, sign in, sign out and verify the old session no longer opens the account | Kamel |
| ☐ F02 Catalogue | 4 | List, search, empty result, product detail and missing product all behave predictably | Larry |
| ☐ F03 Cart | 4 | Add, update, navigate away, return and remove. A second account sees its own cart | Larry |
| ☐ F04 Newsletter and coupons | 3 | Signup issues a usable reward, the discount appears before payment and repeat signup follows the agreed rule | Larry |
| ☐ F05 Checkout | 5 | Credit and receipt agree, history survives login, insufficient funds change nothing and concurrent checkout charges once | Kamel |
| ☐ F06 Profile | 3 | Saved details persist, confirmed identity stays intact and only the customer's own orders appear | Kamel |
| ☐ F07 Admin | 4 | Admin manages users, products and coupons. Customer views reflect changes and existing receipts stay accurate | Kamel |
| ☐ F08 Usability | 2 | Navigation, forms, errors and confirmation work on desktop and mobile without clipped controls | Larry |

### Paired demonstrations

Use [the existing checkout comparisons](https://github.com/Omar-Abduh/ShopShield/blob/9ec1886/docs/business-logic-evidence.md) as the format. Kamel owns identity and permission cases. Larry owns input and shopping cases. Use only isolated toy data for the naive side. Check the protected side with the normal test client. These are planned examples, not findings.

| ID | Teaching example | Protected result and evidence |
| --- | --- | --- |
| A01 · IDOR | A toy receipt lookup omits the owner check. Two fictional customers have different receipts. | Extend tests/test_checkout.py to pair the existing order ownership check with the example. The owner sees the receipt, the other customer gets no order data. Repeat the ownership rule for profile, cart and rewards. |
| A02 · SQL injection | Reuse docs/sql-comparison.md and tests/test_sql_comparison.py. Explain the difference between query structure and data. | Verify literal search and bound values across login, catalogue, profile and admin filters. Record expected and returned rows. |
| A03 · reflected and stored XSS | Compare plain text with markup interpretation using harmless formatting text in an offline example. | Check search results, saved display names and admin-authored product names in customer and admin views. Assert the text survives and creates no extra HTML elements. |
| A04 · broken function authorization | A toy menu hides admin controls without a permission decision. | tests/test_admin.py records the guest, customer and admin outcomes for each action, including unchanged records after denial. |
| A05 · CSRF | A toy state change lacks a request authenticity check. | Extend tests/test_csrf_input.py across profile, newsletter and admin forms. Missing and invalid tokens leave state unchanged. Valid submissions work. |
| A06 · duplicate rewards | A toy signup counter issues a reward for every submission. | tests/test_newsletter.py shows one entitlement after repeated signup and one redemption across purchases. |

- [ ] Carry forward price integrity, alternating coupons, workflow order, input bounds, TOTP, confirmation, session revocation and password storage. Link each to current evidence. Add rows for remaining lecture topics before declaring coverage complete.
- [ ] Self-test each applicable matrix entry with the required course tools in the authorized local environment. Save the revision, fixture, tool, expected result, actual result, sanitized evidence and remaining gap under docs/evidence/. A passing unit test alone does not establish lab completion.

### Evidence record to copy for each comparison

| Field | Entry |
| --- | --- |
| Identifier | Topic ID, feature ID, lecture or lab reference, reviewer |
| Context | Revision, date, fictional account role, starting state and tool |
| Expected behavior | Rule the application must enforce and why the naive example fails |
| Observed comparison | Actual toy result, actual protected result and resulting stored state |
| Traceability | Defense file and function, test name, sanitized capture path |
| Outcome | Pending, passed, failed or blocked, with follow-up owner |

Count a topic as complete only when every applicable feature has evidence. Keep one row per topic in the matrix and link multiple feature records from it. For example, A01 can link separate F05 receipt and F06 profile records.
