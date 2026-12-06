# 07 — Webhook Ingestion & Durable Inbox

1. **Ingress Path (`backend/api/whatsapp.py`):**
   - `GET /api/whatsapp/webhook` and `POST /api/whatsapp/webhook` are decorated with `@exempt_rate_limit` (`backend/core/rate_limit.py`) so Meta bursts are never rejected with `429` by `SlowAPIMiddleware`.
   - Enforces `1 MB` maximum streaming request size (`413`), raw-body HMAC-SHA256 signature verification (`403`), and JSON object parsing (`400`).
2. **Atomic DB-First Commit (`persist_inbound_webhook_batch` / `_record_inbound_message`):**
   - Upserts canonical `WhatsAppConversation` (`(provider, phone_number_id, normalized_phone)`).
   - Enforces durable uniqueness via `uq_wa_inbound_dedup` + `WhatsAppMessage.message_id` check without pre-DB cache poisoning (`deduplicator.is_duplicate(..., write_cache=False)`).
   - Assigns monotonic `sequence_number` from `conversation.next_inbound_seq`, inserts `WhatsAppInboundEvent` + `WhatsAppProcessingJob(status='PENDING')` + legacy compat rows, and reconciles any bundled Meta `statuses` in one transaction BEFORE returning HTTP `200`.
   - Returns HTTP `503` on database session loss or operational errors so Meta retries safely.
   - Zero `BackgroundTasks` turn callbacks are enqueued onto request process memory.
