# 05 — Messaging Architecture (Phase 1 V2)

```mermaid
flowchart LR
    Meta["Meta Cloud API Webhook<br/>(POST /api/whatsapp/webhook)"] --> Sig["Raw-Body HMAC-SHA256<br/>+ 1MB Guard + Exempt SlowAPI"]
    Sig --> Ingest["Atomic DB Commit:<br/>whatsapp_conversations<br/>whatsapp_inbound_events<br/>whatsapp_processing_jobs<br/>whatsapp_status_events"]
    Ingest -->|DB OK| Http200["HTTP 200 accepted"]
    Ingest -->|DB Error| Http503["HTTP 503 Retryable"]

    ProcQ[("whatsapp_processing_jobs<br/>PENDING / RETRY_SCHEDULED")] --> ConvW["conversation_worker<br/>(SKIP LOCKED / CAS + Leases + Fencing)"]
    ConvW --> Adapter["v2_adapter.process_conversation_turn<br/>(Savepoint Isolated, No Meta HTTP)"]
    Adapter --> Commit["complete_turn_atomically()<br/>Version + Seq + Actions + Outbox"]
    Commit --> OutQ[("whatsapp_outbound_jobs<br/>PENDING -> LEASED -> DISPATCHING")]

    OutQ --> DelivW["delivery_worker<br/>(Pre-Send Consent + 24h Window Check)"]
    DelivW -->|ConnectError| Retry["RETRY_SCHEDULED -> DEAD_LETTER"]
    DelivW -->|ReadTimeout / Missing ID| Unknown["DELIVERY_UNKNOWN<br/>(Operator Resolve Only)"]
    DelivW -->|HTTP 200 + wamid| Sent["SENT -> DELIVERED -> READ<br/>(Monotonic Status Reconciliation)"]

    RecW["recovery_worker"] --> ProcQ
    RecW --> OutQ
    RecW --> StatusT[("whatsapp_status_events<br/>Unmatched Reconciliation")]
```

## Module Structure

- `backend/db/models.py` & `backend/alembic/versions/012_whatsapp_v2_phase1_durable_messaging.py`: Canonical V2 persistence tables + migration `012`.
- `backend/services/whatsapp/v2_repository.py`: Transactional claim/commit primitives (`FOR UPDATE SKIP LOCKED` on PostgreSQL, CAS on SQLite), monotonic status reconciler, outbox enqueue, queue metrics.
- `backend/services/whatsapp/v2_adapter.py`: `process_conversation_turn(event, conversation_context)` compatibility adapter.
- `backend/services/whatsapp/v2_workers.py`: `conversation_worker`, `delivery_worker`, `recovery_worker`, and `drain_pending_work`.
- `backend/worker.py`: Standalone worker CLI/service entrypoint.
- `backend/api/whatsapp.py`: Rate-limit-exempt webhook, authenticated DPDP erasure with `erasure_generation` fencing, V2 admin queue/DLQ/recovery APIs.
