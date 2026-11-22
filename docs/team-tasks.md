# Team tasks

The team has permission to work with five members. These are proposed assignments; each person should contribute and be able to explain their own work. Do not create commits under someone else's name for work they did not do.

| Person | Team | Tasks |
| --- | --- | --- |
| Omar | Blue | Review project setup, database, shared layout, integration, and README. |
| Yassin | Blue | Review and improve registration, login, logout, account page, and account-related defenses. |
| Ziad | Blue | Review and improve product list, product details, search, and input handling. |
| Kamel | Red | Develop the threat model, test account flows, and record reproducible findings. |
| Larry | Red | Test catalogue and search, help maintain the security matrix, and record evidence. |

## First steps for everyone

1. Read the assignment and run the project locally.
2. Read the files for your task and ask the team about anything unclear.
3. Make and test your own contribution. Document sources you use.
4. Commit your own work with your own GitHub identity. Never share account passwords or tokens.
5. Prepare to explain what you did and how you tested it.

The course brief requires a meaningful contribution history for each member. Planned assignments are not evidence that a person has already contributed.

## Phase 1 review and task groups

The following groups identify who should review and explain each area. They do not claim that a teammate has already written or reviewed these changes. Several groups share files, so integrate and test the complete app before splitting changes into commits.

| Member | Review and remaining work | Main files |
| --- | --- | --- |
| Omar | Check project setup, SQLite initialization, shared layout, requirements, and the demo. Lead integration and rehearse the presentation. | `README.md`, `app.py`, `templates/base.html`, `docs/phase-1-requirements-design.md`, `docs/omar-demo-notes.md` |
| Yassin | Review registration, local email confirmation, login, logout, account protection and optional authenticator flow. Run the account tests and explain the defenses. | `app.py`, `mail_demo.py`, `two_factor.py`, `templates/verify_email.html`, account and email confirmation tests |
| Ziad | Review the catalogue, input handling, cart, coupons, checkout and order pages. Run the catalogue and checkout tests. | `catalogue.py`, `shop.py`, product and order templates, `tests/test_catalogue.py`, `tests/test_checkout.py` |
| Kamel | Review the threat model, test account and authorization boundaries, and record real requests, results and severity. | `docs/account-threat-model.md`, `docs/two-factor.md`, account security tests |
| Larry | Test search and shop workflows with unexpected input. Review the security matrix and record actual evidence and remaining gaps. | `docs/security.md`, `docs/catalogue-test-evidence.md`, `docs/business-logic-evidence.md`, catalogue and checkout tests |

`app.py`, shared templates, tests and documentation connect several areas. Do not duplicate or rewrite changes just to create separate commits. Each member should review the work assigned to them, make and test their own changes, and commit their own contributions. Keep the real author and committer identities; a name or email alone does not authenticate a GitHub account. Follow the instructor's rules for AI use and cite course material and other sources.

See `phase-1-tasks.md` for checked work and remaining tasks, and `security.md` for course coverage and evidence.
