# ShopShield Independent Timed Assessment — Scope & Findings Register

**Status:** Preparation complete; **Timed human assessment PENDING** (requires genuine participation by Kamel and Larry).

## 1. Assessment Scope & Coordination
- **Authorized Local Environment:** Local Docker Compose (`compose.yaml` with `127.0.0.1:5000` and Mailpit `127.0.0.1:8025`) or local Python 3.12 `.venv` with disposable SQLite database.
- **Candidate Git Revision:** `bf99a9d8b7647b91897093c6d060503828bbd6ec` + Phase 11/12 integration commit (to be recorded at candidate freeze).
- **Approved Participants:**
  - **Independent Assessors (Red Team):** Kamel, Larry
  - **Remediation Owners (Blue Team):** Omar, Yassin, Ziad
  - **Recovery Owner:** Omar
- **Agreed Assessment Window:** *Pending scheduling by Kamel, Larry, and instructor.*
- **Fictional Dataset:** `alice@example.com` (customer, 500 EGP), `bob@example.com` (customer, 500 EGP), `admin@example.com` (confirmed & promoted admin).
- **Disposable Backup:** Created before window start via `sqlite3` `.backup` API; restore verified on disposable copy.
- **Boundaries & Exclusions:** Local isolated ShopShield instance only. No external systems, no public internet exposure, no automated offensive scanning against external hosts, no live third-party IdP/WebAuthn endpoints.

## 2. Findings Register (To Be Populated by Kamel & Larry)

| Finding ID | Observation | Affected Revision | Feature | Severity | Impact | Remediation Owner | Status | Fix Commit |
|---|---|---|---|---|---|---|---|---|
| *Pending* | *No human timed assessment has been executed yet.* | - | - | - | - | - | `[!]` Pending human exercise | - |

## 3. Independent Retest Register

| Finding ID | Retest Revision | Retest Reviewer | Retest Outcome | Notes |
|---|---|---|---|---|
| *Pending* | - | - | - | - |
