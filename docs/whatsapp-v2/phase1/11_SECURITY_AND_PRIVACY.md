# 11 — Security, Authentication & Privacy

1. **Secrets Hygiene:** Hardcoded `TWOFACTOR_API_KEY` purged from `backend/core/config.py` (`Optional[str] = None`) and `render.yaml` (`sync: false`). Zero occurrences remain in repository configuration or source.
2. **Authorization Fail-Closed Controls:**
   - All admin endpoints (`/api/whatsapp/admin/*`, `/api/whatsapp/admin/v2/*`, `/api/mandi/alerts/run-check`) enforce `Depends(require_admin)` (401 unauthenticated, 403 non-admin).
   - `POST /api/whatsapp/privacy/request-erasure` enforces `Depends(get_current_user)` ownership (matching phone or admin) and `erasure_generation` fencing.
3. **DPDP Erasure & Generation Fencing:**
   - Erasure increments `WhatsAppConversation.erasure_generation`, cancels `PENDING`/`LEASED`/`RETRY_SCHEDULED` processing and outbound jobs, redacts `WhatsAppInboundEvent` payloads, clears Redis/local caches, and deletes `WhatsAppMessage`, `WhatsAppSupportTicket`, `WhatsAppLinkToken`, `WhatsAppInboxJob`, and `WhatsAppUser` rows.
   - Any concurrent worker mid-turn or pre-delivery aborts cleanly upon detecting `erasure_generation` mismatch.
4. **PII Log Masking & Link Security:**
   - Replaced raw farmer phone logging across `api/whatsapp.py`, `service.py`, `state_machine.py`, `promotions.py`, `crop_doctor_handler.py`, `security.py`, `support_handler.py`, `v2_workers.py`, and `notification_service.py` with `mask_phone_number(...)`.
   - SSRF host allowlist (`META_MEDIA_ALLOWED_DOMAINS`) and HMAC-signed contextual web tokens (`verify_secure_link_token`) enforced.
5. **Production Fail-Closed Validation:**
   - When `DEBUG=False`: `ENABLE_DEV_FOUNDER_SEEDING=True`, `WHATSAPP_MOCK_MODE=True`, disabled `WHATSAPP_SIGNATURE_VERIFICATION` when WhatsApp is configured, or missing `WHATSAPP_APP_SECRET`/`WHATSAPP_VERIFY_TOKEN` raise `RuntimeError` in `validate_production_settings()` while leaving unrelated non-WhatsApp routes operational when WhatsApp is unconfigured.
