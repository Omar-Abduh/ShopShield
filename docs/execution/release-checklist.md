# ShopShield Release & Submission Checklist

## Release-Candidate Readiness (Local Verification at `d6720c9`)
- [x] Mandatory features F01–F08 implemented and verified by automated tests.
- [x] Bonus B01 (Session Management) implemented and verified (`tests/test_sessions.py`, 8 tests + Playwright 1440px/375px).
- [x] Fresh initialization, Phase 1 (v0) & v1→v2 migrations verified (`tests/test_migrations.py`, 5 tests).
- [x] Clean `git archive d6720c9` passes 104/104 unit tests.
- [x] Offline Docker build & test execution verified (`104/104` tests in 18.447s on `shopshield-verify --network none`).
- [x] Dependency audit (`pip-audit 2.10.1`: 0 vulnerabilities) & static scan (`bandit 1.9.4`: 2 triaged `B608` FPs) recorded.
- [x] CI workflow YAML & local job commands verified (`SS-08`).
- [x] No application secrets tracked in Git.
- [!] Remote GitHub Actions CI run blocked by push hold.

## Final Submission Readiness (External / Human Dependencies)
- [ ] Codex independent re-review of local remediation commits (`d6720c9` + evidence/docs).
- [ ] Omar authorizes push to `origin/main` and verifies remote CI run on pushed SHA.
- [ ] Confirm official submission deadline & channel with instructor (`DEC-01`, `DEC-02`).
- [ ] Confirm five-person arrangement & Lab 4/5/8 simulation scope (`DEC-03`, `DEC-05`).
- [ ] Complete independent team review sign-offs (`[R]`) and genuine timed assessment by Kamel & Larry (`P13-13`..`P13-28`).
- [ ] Complete live 12-minute team rehearsal and instructor access verification.
