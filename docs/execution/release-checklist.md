# ShopShield Release & Submission Checklist

## Release-Candidate Readiness
- [x] Mandatory features F01–F08 verified by automated tests (94 baseline tests).
- [x] Bonus B01 (Session Management) implemented and verified (`tests/test_sessions.py`, 6 tests).
- [x] Fresh initialization & legacy Phase 1 migration verified (`tests/test_migrations.py`).
- [x] Docker build & offline test execution verified (`100/100` tests in `shopshield-verify --network none`).
- [x] Authentication, authorization, checkout integrity, and historical snapshots verified.
- [x] Responsive & keyboard checks verified (`test_ui.py` + `docs/evidence/F08/*.png`).
- [x] CI workflow updated to Node 24-compatible actions (`checkout@v5`, `setup-python@v6`, minimal permissions).
- [x] Dependency audit (`pip-audit 2.10.1`: 0 vulnerabilities) & static scan (`bandit 1.9.4`: 2 triaged `B608` FPs) recorded.
- [x] No application secrets tracked in Git.
- [x] Outstanding human reviews clearly identified.

## Final Submission Readiness (External / Human Dependencies)
- [ ] Confirm official submission deadline & channel with instructor (`DEC-01`, `DEC-02`).
- [ ] Confirm five-person arrangement & Lab 4/5/8 simulation scope (`DEC-03`, `DEC-05`).
- [ ] Complete genuine independent timed assessment by Kamel & Larry (`P13-13`..`P13-28`).
- [ ] Complete team review, live 12-minute rehearsal, and instructor access verification.
