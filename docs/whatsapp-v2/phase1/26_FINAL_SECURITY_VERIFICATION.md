# 26 — Final Security & Configuration Verification

> **Branch:** `whatsapp-v2/phase1-integration`  
> **Scope:** Endpoint access control, DPDP erasure authorization, secret/config hygiene, PII log masking, and webhook DoS hardening.

---

## 1. Verification of All 6 Originally Exposed Endpoints + V2 Admin Endpoints

Executed automated endpoint matrix test `TestPhase1InvariantsClosure::test_security_all_six_vulnerable_endpoints_and_erasure_auth` against the FastAPI ASGI app (`TestClient`) with unauthenticated, `Farmer`-role JWT, and `Admin`-role JWT sessions:

| Endpoint | Dependency Guard | Unauthenticated (`anon`) | Non-Admin (`Farmer`) | Admin (`Admin`) |
|---|---|---|---|---|
| `GET /api/whatsapp/admin/assistant-status` | `Depends(require_admin)` | `401` | `403` | Allowed (`!= 401/403`) |
| `GET /api/whatsapp/admin/inbox` | `Depends(require_admin)` | `401` | `403` | Allowed |
| `POST /api/whatsapp/admin/inbox/{id}/resolve` | `Depends(require_admin)` | `401` | `403` | Allowed |
| `GET /api/whatsapp/admin/dashboard` | `Depends(require_admin)` | `401` | `403` | Allowed |
| `GET /api/whatsapp/admin/unanswered` | `Depends(require_admin)` | `401` | `403` | Allowed |
| `POST /api/mandi/alerts/run-check` | `Depends(require_admin)` | `401` | `403` | Allowed |
| `GET /api/whatsapp/admin/v2/status` | `Depends(require_admin)` | `401` | `403` | Allowed |
| `GET /api/whatsapp/admin/v2/dlq` | `Depends(require_admin)` | `401` | `403` | Allowed |
| `POST /api/whatsapp/admin/v2/recover` | `Depends(require_admin)` | `401` | `403` | Allowed |

Additionally verified by inspection in `backend/api/whatsapp.py`: `/admin/stats`, `/admin/tickets`, `/admin/tickets/{ticket_id}`, `/admin/send-test`, `/admin/unanswered/{question_id}`, `/admin/errors`, `/admin/knowledge`, and `/admin/v2/outbound/{job_id}/resolve` all require `Depends(require_admin)`.

---

## 2. Privacy & Erasure Endpoint Verification

- **`POST /api/whatsapp/privacy/request-erasure` (`backend/api/whatsapp.py:351`):**
  - Requires `current_user = Depends(get_current_user)`.
  - Enforces strict ownership: compares normalized `current_user.phone_number` vs `phone_number` query param (only owners or `Admin` permitted). Cross-farmer requests return `403`.
  - Bumps `WhatsAppConversation.erasure_generation`, cancels `PENDING`/`LEASED`/`RETRY_SCHEDULED` processing & outbound jobs (`status="CANCELLED"`, `last_error_code="dpdp_erasure"`), scrubs `WhatsAppInboundEvent` JSON payloads, deletes legacy PII messages/tickets/inbox jobs/tokens, and clears Redis/DB session state.
  - Verified in `test_security_all_six_vulnerable_endpoints_and_erasure_auth` (`403` cross-user, `200` self) and `test_fi_11_erasure_generation_fence_cancels_racing_turn`.

---

## 3. Secrets, Production Flags, PII Masking & Webhook Safety

1. **No Hardcoded 2Factor Credential in Repo:**
   - `Settings.TWOFACTOR_API_KEY: Optional[str] = None` (`backend/core/config.py:95`).
   - `render.yaml:66-67` specifies `sync: false`.
   - Zero occurrences of previously exposed token string remain in `backend/` or `render.yaml` (`test_no_hardcoded_twofactor_secret_and_mock_flag`).
   - **MANDATORY OPERATIONAL ACTION:** Because the prior credential appeared in pre-remediation Git history / prior commits on `main`, the operator **must rotate `TWOFACTOR_API_KEY` in the 2Factor dashboard and update Render Environment Variables** before production release.
2. **Production Mock Guard:**
   - `WHATSAPP_MOCK_MODE` defaults to `False` (`backend/core/config.py:122`, `render.yaml:68-69`).
   - `validate_whatsapp_settings()` and `validate_production_settings()` fail startup (`RuntimeError`) if `WHATSAPP_MOCK_MODE=True` while `DEBUG=False` (`test_validate_whatsapp_settings_rejects_mock_in_production`, `test_fi_18`).
3. **PII Phone Masking in Logs:**
   - `mask_phone_number()` (`services/whatsapp/observability.py:19`) is applied consistently across `api/whatsapp.py`, `v2_repository.py`, `v2_workers.py`, `promotions.py`, `crop_doctor_handler.py`, `security.py`, `service.py`, `state_machine.py`, `support_handler.py`, `notification_service.py`, and shared APIs (`test_promotions_block_outside_24h_without_template_and_mask_phone_logs`).
4. **Webhook Burst & Signature Hardening:**
   - `@exempt_rate_limit` exempts `/api/whatsapp/webhook` from per-IP `SlowAPIMiddleware` `429` rejections during legitimate Meta webhook bursts (`test_webhook_exempt_from_global_slowapi_rate_limit`: 70/70 `200`).
   - Still enforces `1 MB` payload cap (`413`), raw-body HMAC-SHA256 signature verification (`403`, zero DB writes in `test_fi_19`), and malformed JSON rejection (`400`).
