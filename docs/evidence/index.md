# ShopShield Evidence Index

## Master Matrices
- [Feature Acceptance Matrix (F01–F08, B01)](feature-acceptance.md)
- [Course Coverage Matrix (L01–L09, Labs 1–9, A01–A06)](course-coverage.md)
- [Requirements Traceability Matrix](traceability-matrix.md)
- [Verification & Tool Log](../execution/VERIFICATION.md)

## Feature Evidence Folders
- [F01 — Accounts, Confirmation & 2FA](F01/evidence.md)
- [F02 — Catalogue & Search](F02/evidence.md)
- [F03 — Shopping Cart](F03/evidence.md)
- [F04 — Newsletter & Coupons](F04/evidence.md)
- [F05 — Checkout & Receipts](F05/evidence.md)
- [F06 — Profile & Order History](F06/evidence.md)
- [F07 — Admin Management](F07/evidence.md)
- [F08 — Usability, Headers & Recovery](F08/evidence.md) (screenshots in `F08/*.png`)
- [B01 — Session Management](B01/evidence.md)

## Topic Comparisons
| ID | Features | Rule and starting evidence | Reviewer |
|---|---|---|---|
| A01 | F03–F07 | Owner-scoped private records ([test_checkout.py](../../tests/test_checkout.py), [test_profile.py](../../tests/test_profile.py), [test_sessions.py](../../tests/test_sessions.py)) | Kamel |
| A02 | F01–F07 | Parameterized SQL ([sql-comparison.md](../sql-comparison.md), [test_sql_comparison.py](../../tests/test_sql_comparison.py)) | Larry |
| A03 | F02, F06–F08 | Escaped output ([catalogue-test-evidence.md](../catalogue-test-evidence.md), [test_profile.py](../../tests/test_profile.py)) | Larry |
| A04 | F07 | Server-side admin authorization ([test_admin.py](../../tests/test_admin.py), [test_access.py](../../tests/test_access.py)) | Kamel |
| A05 | F01, F03–F07, B01 | CSRF token enforcement ([test_csrf_input.py](../../tests/test_csrf_input.py), [test_sessions.py](../../tests/test_sessions.py)) | Kamel |
| A06 | F04, F05 | Single newsletter reward & single redemption ([test_newsletter.py](../../tests/test_newsletter.py)) | Larry |
