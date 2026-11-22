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

## AI-assisted starting work for review

The following work was prepared with AI assistance and committed by Omar. The named person is the **review owner**, not the recorded author or a claim that they completed it:

| Review owner | Work to review | Still needed from the team member |
| --- | --- | --- |
| Yassin | Basic registration email validation and `tests/test_registration.py`. | Check validation and login behavior, make an improvement, and explain it. Email verification and rate limiting are still missing. |
| Ziad | `tests/test_catalogue.py` checks product details and search. | Review catalogue input and tests, then make and explain a contribution. |
| Kamel | `tests/test_account_security.py` checks account isolation and one SQL-like input. | Review the threat model, run red-team tests and record real findings and evidence. |
| Larry | `docs/security.md` maps the available labs to current coverage and gaps. | Review the matrix, test the catalogue, and record real findings and evidence. |
| Omar | Project setup, integration, and this task list. | Review setup, coordinate integration, and verify the final submission requirements. |

Passing starter tests does not mean a lab topic is completely covered. The team must review and understand any AI-assisted work, cite sources, and follow the instructor's rules on AI use.
