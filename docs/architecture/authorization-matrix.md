# ShopShield Authorization Decision Matrix (Lab 7)

## Access-Control Models Mapped to ShopShield

| Model | ShopShield Implementation | Location |
|---|---|---|
| **RBAC** (Role-Based) | `users.role` (`customer` / `admin`) enforced by `@admin_required` | `access.py:admin_required`, `admin.py` |
| **ABAC** (Attribute-Based) | Account attributes (`is_active=1`, `email_verifications.confirmed=1`, `auth_sessions.expires_at > now`, `last_verified_at` recency) | `access.py:resolve_user`, `sessions.py` |
| **PBAC** (Policy-Based) | Centralized `@login_required` and `@admin_required` decorators re-evaluating policy on every request and under `BEGIN IMMEDIATE` on POST | `access.py`, `app.py:validate_login_session` |
| **ReBAC** (Relationship-Based) | Resource ownership predicates (`WHERE id = ? AND user_id = ?`) on orders, cart, profile, rewards, and sessions; admins have no override to read customer receipts | `shop.py:order_detail`, `account.py`, `sessions.py` |
| **DAC** (Discretionary) | Not used — customers cannot delegate or share private orders or rewards with other accounts | N/A (documented absence) |
| **MAC** (Mandatory) | Not used — no classification labels or clearance hierarchy | N/A (documented absence) |

## Decision Table Across Fictional Identities

| Resource / Action | Guest | Pending MFA | Customer A (Active) | Customer B (Active) | Disabled User | Active Admin |
|---|---|---|---|---|---|---|
| `GET /`, `GET /product/<id>` (active) | Allow (200) | Allow (200) | Allow (200) | Allow (200) | Public only (200) | Allow (200) |
| `GET /product/<id>` (retired) | Deny (404) | Deny (404) | Deny (404) | Deny (404) | Deny (404) | Deny (404) |
| `GET /account`, `/cart`, `/orders`, `/account/sessions` | Deny (302 login) | Deny (302 login) | Allow (Own) | Allow (Own) | Deny (302 login) | Allow (Own) |
| `GET /orders/<A_order_id>` | Deny (302 login) | Deny (302 login) | Allow (200) | Deny (404) | Deny (302 login) | Deny (404) |
| `POST /account/profile`, `/account/newsletter`, `/account/sessions/revoke-others` | Deny (302/400 CSRF) | Deny (302/400 CSRF) | Allow (Own + CSRF) | Allow (Own + CSRF) | Deny (400/302) | Allow (Own + CSRF) |
| `POST /cart/*`, `POST /checkout` | Deny (302/400 CSRF) | Deny (302/400 CSRF) | Allow (Own + CSRF) | Allow (Own + CSRF) | Deny (400/302) | Allow (Own + CSRF) |
| `GET /admin*` | Deny (302 login) | Deny (302 login) | Deny (403) | Deny (403) | Deny (302 login) | Allow (200) |
| `POST /admin/*` | Deny (302/400 CSRF) | Deny (302/400 CSRF) | Deny (403) | Deny (403) | Deny (400/302) | Allow (CSRF + safeguards) |
| `POST /admin/users/<self>/status` | Deny | Deny | Deny (403) | Deny (403) | Deny | Deny (403 self-disable) |
