# ShopShield Independent Assessment Report (DRAFT)

> **DRAFT NOTICE:** This report is a structured template prepared for Deliverable D. Genuine independent timed assessment by Kamel and Larry has **not** yet occurred. Do not present this draft as a completed assessment or claim a zero-finding result.

## Cover
- **Project:** ShopShield (CET431 — Software Security)
- **Document:** Independent Timed Assessment Report (Deliverable D)
- **Owner:** Kamel
- **Status:** Draft — Pending Independent Human Assessment

## 1. Scope & Authorization
Testing is strictly authorized only against the team's local ShopShield instance (`127.0.0.1:5000`) and local Mailpit (`127.0.0.1:8025`) using fictional accounts and disposable SQLite databases.

## 2. Participants & Assessment Window
- **Assessors:** Kamel, Larry
- **Remediation Owners:** Omar, Yassin, Ziad
- **Recovery Owner:** Omar
- **Assessment Window:** *Pending scheduling*
- **Candidate Revision:** `9aca67eff57974c961793ad1bdfde9504e306b9b` (code fixes `d6720c9`, plus evidence/documentation commits)

## 3. Environment Details
- Python 3.12.16, Flask 3.1.3, PyOTP 2.9.0, SQLite 3.55.0, Docker 29.8.0, Mailpit v1.27.4.

## 4. Executive Summary
*Pending completion of the timed exercise.* Automated baseline verification (`105/105` unit tests passing locally, on clean `git archive 9aca67e`, and in offline Docker `--network none`; `pip-audit` clean; `bandit` triaged; Playwright B01 browser verification passed at 1440px and 375px including enrolled-MFA) provides pre-assessment confidence but does not substitute for independent human review.

## 5. Findings Register & Severity Rationale
See [Findings Register](findings-register.md). Severity will be rated using DREAD/impact on confidentiality (private orders, TOTP seeds, session tokens), integrity (credit balance, order snapshots, roles), and availability (lockouts, recovery).

## 6. Business Impact, Remediation & Retests
- **Business Impact:** *Pending*
- **Remediation Status & Fix Commits:** *Pending*
- **Independent Retest Results:** *Pending*
- **Outstanding Findings:** *Pending*

## 7. Limitations & Conclusion
- **Limitations:** Automated unit tests and developer self-checks cannot replace independent human assessment. Physical mobile devices and OWASP ZAP passive baseline remain unchecked in this environment.
- **Conclusion:** *Pending genuine human assessment and retest sign-off.*
