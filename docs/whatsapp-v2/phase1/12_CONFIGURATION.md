# 12 — Configuration Reference

| Variable | Default / Production Setting | Notes |
|---|---|---|
| `DEBUG` | `false` (prod) / `true` (dev) | Controls fail-closed production checks & `create_all()` gating |
| `ENVIRONMENT` | `development` / `production` | Non-local environments rely solely on Alembic migrations |
| `JWT_SECRET` | Secret (min 48 chars in prod) | Mandatory when `DEBUG=false` |
| `TWOFACTOR_API_KEY` | `None` (`sync: false`) | Hardcoded literal removed |
| `WHATSAPP_ACCESS_TOKEN` | `None` (`sync: false`) | System user Cloud API bearer token |
| `WHATSAPP_PHONE_NUMBER_ID` | `None` (`sync: false`) | Production Cloud API sender ID |
| `WHATSAPP_TEST_PHONE_NUMBER_ID` | `None` (`sync: false`) | Sandbox sender ID (strictly isolated via `uq_wa_conv_identity`) |
| `WHATSAPP_TEST_ACCESS_TOKEN` | `None` (`sync: false`) | Optional separate sandbox token |
| `WHATSAPP_APP_SECRET` | `None` (`sync: false`) | Mandatory in prod when WhatsApp configured |
| `WHATSAPP_VERIFY_TOKEN` | `None` (`sync: false`) | Mandatory when WhatsApp configured |
| `WHATSAPP_API_VERSION` | `v21.0` | Shared across webhook client & `notification_service.py` |
| `WHATSAPP_SIGNATURE_VERIFICATION` | `true` | Must remain `true` in production |
| `WHATSAPP_MOCK_MODE` | `false` | Rejected by `validate_production_settings()` if `true` in prod |
| `WHATSAPP_EMBEDDED_WORKERS` | `false` | Keeps web API stateless; dedicated `python worker.py` owns background loops |
| `FRONTEND_BASE_URL` | `https://www.kisaanbuddy.com` | Non-localhost production web link base |
