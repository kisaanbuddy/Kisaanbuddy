# 26 — Final Security & Configuration Verification

> **Branch:** `whatsapp-v2/phase1-integration` (`acc9510`)  
> **Coverage (`services/whatsapp/security.py`):** **`97%`** | **`api/whatsapp.py`:** **`98%`**

---

## 1. Automated Verification of Every Admin & Privacy Endpoint (Requirement #6)

Verified in [test_whatsapp_phase1_invariants_closure.py](file:///C:/Users/hellb/Kisaanbuddy/backend/tests/test_whatsapp_phase1_invariants_closure.py) (`test_security_all_six_vulnerable_endpoints_and_erasure_auth`) and [test_whatsapp_phase1_coverage_hardening.py](file:///C:/Users/hellb/Kisaanbuddy/backend/tests/test_whatsapp_phase1_coverage_hardening.py) (`test_all_remaining_admin_and_privacy_endpoints_rbac_and_actions`):

| Endpoint (Including Renamed / V2 Replacements) | Auth Dependency | Anon | Farmer JWT | Admin JWT / Owner Actions |
|---|---|---|---|---|
| `GET /api/whatsapp/admin/assistant-status` | `Depends(require_admin)` | `401` | `403` | `200` |
| `GET /api/whatsapp/admin/inbox` | `Depends(require_admin)` | `401` | `403` | `200` |
| `POST /api/whatsapp/admin/inbox/{id}/resolve` | `Depends(require_admin)` | `401` | `403` | `400` unconfirmed retry / `409` invalid / `200` resolve |
| `GET /api/whatsapp/admin/dashboard` | `Depends(require_admin)` | `401` | `403` | `200` |
| `GET /api/whatsapp/admin/unanswered` | `Depends(require_admin)` | `401` | `403` | `200` |
| `PATCH /api/whatsapp/admin/unanswered/{id}` | `Depends(require_admin)` | `401` | `403` | `404` / `200` |
| `POST /api/mandi/alerts/run-check` | `Depends(require_admin)` | `401` | `403` | Allowed |
| `GET /api/whatsapp/admin/stats` | `Depends(require_admin)` | `401` | `403` | `200` |
| `GET /api/whatsapp/admin/tickets` & `PATCH .../tickets/{ticket_id}` | `Depends(require_admin)` | `401`/`422` | `403` | `200` / `404` |
| `POST /api/whatsapp/admin/send-test` | `Depends(require_admin)` | `401`/`422` | `403` | `400` bad phone / `200` mocked / `500` transport err |
| `GET /api/whatsapp/admin/errors` | `Depends(require_admin)` | `401` | `403` | `200` (phone masked) |
| `GET /api/whatsapp/admin/knowledge` | `Depends(require_admin)` | `401` | `403` | `200` |
| `GET /api/whatsapp/admin/v2/status` (V2 replacement telemetry) | `Depends(require_admin)` | `401` | `403` | `200` |
| `GET /api/whatsapp/admin/v2/dlq` (V2 replacement DLQ) | `Depends(require_admin)` | `401` | `403` | `200` |
| `POST /api/whatsapp/admin/v2/outbound/{id}/resolve` | `Depends(require_admin)` | `401` | `403` | `400` / `409` / `200` |
| `POST /api/whatsapp/admin/v2/recover` (V2 recovery trigger) | `Depends(require_admin)` | `401` | `403` | `200` |
| `POST /api/whatsapp/privacy/request-erasure` | `Depends(get_current_user)` | `401` | `403` cross-user / `200` own | `409` active job / `200` erased / `not_found` |

---

## 2. Cryptographic, SSRF, Secret & Webhook Hardening

- **HMAC & Link Token Validation (`services/whatsapp/security.py`, `97%` covered):** Verified valid/invalid/missing-prefix signatures, missing secrets, expired/tampered/malformed link tokens, and SSRF URL blocks (HTTP scheme, `user:pass@`, custom ports, arbitrary hosts, malformed URLs).
- **Secrets & Production Flags:** `TWOFACTOR_API_KEY: Optional[str] = None` (`sync: false` in `render.yaml`); `WHATSAPP_MOCK_MODE=false` enforced in production startup (`RuntimeError` in `test_fi_18`). **Required External Action:** Rotate previously exposed `TWOFACTOR_API_KEY` in the 2Factor dashboard / Render env vars before production deployment.
- **PII Masking & Webhook DoS Safety:** Phone masking enforced in logs/errors (`mask_phone_number`); `@exempt_rate_limit` prevents SlowAPI `429` drops during bursts while keeping `1 MB` payload cap (`413`) and HMAC verification (`403`, zero DB writes).
