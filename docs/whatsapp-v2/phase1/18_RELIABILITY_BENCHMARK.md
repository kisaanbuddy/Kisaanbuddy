# 18 — Reliability & Performance Benchmark Results

> **Test File:** `backend/tests/test_whatsapp_phase1_failure_injection_and_benchmark.py::TestPhase1Benchmark100Farmers1000Messages::test_benchmark_100_farmers_1000_messages`  
> **Run Timing:** Executed on final commit `acc9510` (`pytest -vv -s ... -k test_benchmark_100_farmers_1000_messages`, `102.62s`).  
> **Scope & Isolation:** Executed in an isolated temporary SQLite database with HMAC-SHA256-signed `FastAPI` `TestClient` webhooks and mocked Meta HTTP outbound transport (`AsyncMock`).

---

## 1. Workload Profile

- **Unique Farmers:** `100`
- **Messages per Farmer:** `10` sequential signed webhook deliveries (`1,000` total inbound events)
- **Conversation IDs Created:** `100`
- **Processing Drain:** All `1,000` turns executed through `process_one_conversation_job` -> `_ReadOnlyTurnSessionProxy` (`v2_adapter`) -> `complete_turn_atomically` -> `process_one_outbound_job`

---

## 2. Observed Metrics

| Metric | Observed Result | Acceptance Target | Status |
|---|---|---|---|
| Webhook `p50` latency | `20.24 ms` | — | Recorded |
| Webhook `p95` latency | `34.20 ms` | `<= 500.0 ms` | **PASS** |
| Webhook `p99` latency | `50.18 ms` | — | Recorded |
| Webhook `max` latency | `460.54 ms` | — | Recorded |
| Conversations created | `100` | `100` | **PASS** |
| Inbound events persisted | `1,000` | `1,000` | **PASS** |
| Processing jobs completed | `1,000 / 1,000` | `1,000` | **PASS** |
| Outbound jobs delivered | `1,000 / 1,000` | Zero lost / zero duplicate | **PASS** |
