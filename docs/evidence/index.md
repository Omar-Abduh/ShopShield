# Phase 2 evidence index

Use the [plan](../ShopShield-Implementation-Plan.md) for feature criteria and source links, the [security matrix](../security.md) for controls and the [baseline](../verification.md) for the starting revision. These assignments await independent review.

| ID | Features | Rule and starting evidence | Reviewer |
|---|---|---|---|
| A01 | F03–F07 | Keep private records owner-scoped. [Checkout](../../tests/test_checkout.py) covers receipts. Profile and rewards pending. | Kamel |
| A02 | F01–F07 | Keep query values separate from SQL. [Comparison](../sql-comparison.md) covers selected inputs. | Larry |
| A03 | F02, F06–F08 | Escape displayed input. [Catalogue](../catalogue-test-evidence.md) covers search. Stored values pending. | Larry |
| A04 | F07 | Require admin permission on each action. Routes pending. | Kamel |
| A05 | F01, F03–F07, B01 | Require valid CSRF tokens. [Existing forms](../../tests/test_csrf_input.py) have partial coverage. | Kamel |
| A06 | F04, F05 | One reward per account and one redemption. Workflow pending. | Larry |
| L01 | F02–F05 | Server prices determine totals. [Comparison](../business-logic-evidence.md) exists. Local observation pending. | Larry |
| L02 | F01, F03–F06 | Enforce bounds, coupon uniqueness and payment ordering. [Comparison](../business-logic-evidence.md) exists. Lab captures pending. | Larry |
| L03 | F01, F03–F07, B01 | A pending challenge grants no access. [Comparison](../lab3-comparison.md) exists. Full exercise pending. | Kamel |
| L04–L05 | F01 | Timing and contextual checks await instructor scope. | Kamel |
| L07 | F01–F07, B01 | Review decisions against the access table in 03. | Kamel |
| L08 | F01 | Mock identity and live integration scope pending. | Kamel |
| L09 | F01–F08, B01 if included | Tool reports and authenticated coverage pending. | Larry |

Store each observation under `<topic>/<feature>/` using Appendix B. Record the tested revision, fixture, expected and actual outcomes, source function, test name, sanitized capture, reviewer and open gaps. Keep separate results for each applicable feature. No row here establishes final acceptance.
