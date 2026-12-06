# 10 — Outbound Delivery, Uncertain-Delivery Safety & Status Reconciliation

1. **Outbound State Machine (`whatsapp_outbound_jobs`):**
   - Lifecycle states: `PENDING`, `LEASED`, `DISPATCHING`, `SENT`, `DELIVERED`, `READ`, `RETRY_SCHEDULED`, `FAILED_PERMANENT`, `DEAD_LETTER`, `CANCELLED`, `DELIVERY_UNKNOWN`.
   - Multipart messages (>3,500 chars) split into deterministic `multipart_index` parts under the same `logical_message_id`; `part N+1` cannot be claimed until `part N` is delivered/completed cleanly.
2. **Immediate Pre-Send Policy Gates:**
   - Before setting `DISPATCHING` and issuing any external Meta request, `process_one_outbound_job` checks `erasure_generation`, live `opted_in` state (when `requires_opt_in=True`), and 24-hour customer care window / template compliance.
3. **`DELIVERY_UNKNOWN` Protection:**
   - Non-connect network errors (`ReadTimeout`, `WriteTimeout`, missing `messages[0].id`, or worker lease expiration during `DISPATCHING`) mark `DELIVERY_UNKNOWN` (`delivery_uncertain=True`) and record `WhatsAppDeliveryAttempt`. Jobs in `DELIVERY_UNKNOWN` are excluded from automatic retry and require explicit operator confirmation via `POST /api/whatsapp/admin/v2/outbound/{job_id}/resolve?action=retry&confirmed_not_delivered=true`.
4. **Monotonic Status Reconciliation (`record_and_reconcile_status`):**
   - Enforces `sent (1) < delivered (2) < read (3)`. Older callbacks or `failed` arriving after `delivered`/`read` cannot regress state.
   - Early unmatched callbacks (arriving before `delivery_worker` commits `provider_message_id`) persist in `whatsapp_status_events` (`reconciled=False`) and reconcile automatically on outbound completion or recovery pass.
5. **Unified Transports:** `services/whatsapp/promotions.py`, `services/notification_service.py`, and `services/mandi_alert_worker.py` share unified `whatsapp_client`, `v21.0` configuration, consent checks, and outbox auditing.
