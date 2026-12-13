# API_CONTRACT.md — shared contract between frontend (Claude) and backend (Codex)

> สรุปภาษาไทย: ข้อตกลงกลางว่าหน้าเว็บกับหลังบ้านคุยกันด้วยข้อมูลหน้าตาแบบไหน
> ฉบับร่าง v0.1 ทั้งสองฝ่ายแก้ได้ผ่าน PR ชื่อ `contract: ...` เท่านั้น ไฟล์ที่เครื่องอ่านได้อยู่ที่ `docs/openapi.yaml`

- **Version:** v0.1 (draft) — base path `/api/v1`
- **Machine-readable source of truth:** `docs/openapi.yaml`. If this file and the YAML disagree, the YAML wins; fix both in one PR.
- **Format:** JSON, UTF-8. Dates `YYYY-MM-DD`, times ISO 8601 with offset (clinic time zone `Asia/Bangkok`, +07:00).
- **Languages:** requests may send `Accept-Language: th | en | lo`; text fields return in that language, falling back to `th`.

## 1. Data model

### Service
| field | type | notes |
|---|---|---|
| `id` | string | stable slug, e.g. `general-checkup` |
| `name` | string | localised |
| `description` | string | localised, short |
| `duration_minutes` | integer | |
| `bookable_online` | boolean | |

### Slot
| field | type | notes |
|---|---|---|
| `start` | string (date-time) | |
| `end` | string (date-time) | |
| `service_id` | string | |
| `available` | boolean | |

### BookingRequest (frontend → backend)
| field | type | required | notes |
|---|---|---|---|
| `service_id` | string | yes | |
| `slot_start` | string (date-time) | yes | must match an available slot |
| `name` | string | yes | 1–100 chars |
| `phone` | string | yes | digits, `+`, spaces; 9–15 digits |
| `preferred_language` | `th`/`en`/`lo` | no | default `th` |
| `note` | string | no | max 500 chars; UI warns "do not include medical history" |
| `consent_pdpa` | boolean | yes | must be `true`; UI checkbox not pre-ticked |
| `consent_version` | string | yes | id of the privacy notice text shown |

### Booking (backend → frontend)
| field | type | notes |
|---|---|---|
| `reference` | string | short code shown to the visitor, e.g. `BKN-7Q4K2` |
| `status` | `pending` / `confirmed` / `cancelled` | |
| `service_id` | string | |
| `slot_start` | string (date-time) | |

The booking response never echoes name or phone back.

### LeadRequest (contact form → CRM)
| field | type | required | notes |
|---|---|---|---|
| `name` | string | yes | |
| `phone` | string | one of phone / line_id | |
| `line_id` | string | one of phone / line_id | |
| `topic` | string | yes | e.g. `booking`, `checkup-package`, `other` |
| `message` | string | no | max 1000 chars |
| `source_page` | string | no | path of the page |
| `consent_pdpa` | boolean | yes | must be `true` |
| `consent_version` | string | yes | |

### Error
```json
{ "error": { "code": "slot_unavailable", "message": "localised human message", "field": "slot_start" } }
```
Codes: `validation_error` (400), `consent_required` (400), `not_found` (404), `slot_unavailable` (409), `rate_limited` (429), `server_error` (500).

## 2. Endpoints

| Method | Path | Purpose | Success |
|---|---|---|---|
| GET | `/api/v1/health` | uptime check | 200 `{ "status": "ok" }` |
| GET | `/api/v1/services` | list services | 200 `Service[]` |
| GET | `/api/v1/slots?service_id=&date=` | slots for one day | 200 `Slot[]` |
| POST | `/api/v1/bookings` | create booking | 201 `Booking` |
| POST | `/api/v1/leads` | contact form → CRM | 201 `{ "id": "..." }` |

No endpoint returns personal data to the public site. Staff/admin endpoints are out of this contract and must require authentication.

## 3. Frontend behaviour agreed with backend
- On any network error or 5xx, the UI shows the fallback contact block (phone + LINE) and keeps what the visitor typed.
- On `409 slot_unavailable`, the UI reloads slots for that date and asks the visitor to pick again.
- On `429`, the UI shows "please try again in a minute" and disables the button for 60 s.
- Until the API exists, the frontend uses `site/mock/*.json` with exactly these shapes.

## 4. Change log
- v0.1 (2026-12-13, Claude): first draft for review by Codex (task T-101).
