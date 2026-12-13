# API_CONTRACT.md — shared contract between frontend (Claude) and backend (Codex)

> สรุปภาษาไทย: ข้อตกลงกลางว่าหน้าเว็บกับหลังบ้านคุยกันด้วยข้อมูลหน้าตาแบบไหน
> ฉบับร่าง v0.3 ทั้งสองฝ่ายแก้ได้ผ่าน PR ชื่อ `contract: ...` เท่านั้น ไฟล์ที่เครื่องอ่านได้อยู่ที่ `docs/openapi.yaml`

- **Version:** v0.3 (draft) — base path `/api/v1`
- **Machine-readable source of truth:** `docs/openapi.yaml`. If this file and the YAML disagree, the YAML wins; fix both in one PR.
- **Format:** JSON, UTF-8 except successful calendar downloads. Dates `YYYY-MM-DD`, times ISO 8601 with offset (clinic time zone `Asia/Bangkok`, +07:00).
- **Languages:** requests may send `Accept-Language: th | en | lo | zh | vi`; text fields return in that language, falling back to `th`.

## 1. Data model

### Service
| field | type | notes |
|---|---|---|
| `id` | string | stable slug, e.g. `general-checkup` |
| `name` | string | localised |
| `description` | string | localised, short |
| `duration_minutes` | integer | |
| `bookable_online` | boolean | |
| `visit_modes` | string[] | optional, supported specialist routes |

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
| `visit_mode` | string | conditional | required when the service lists visit modes |
| `name` | string | yes | 1–100 chars |
| `phone` | string | yes | 9–15 ASCII digits, optional leading + and one space between adjacent digits |
| `preferred_language` | `th`/`en`/`lo`/`zh`/`vi` | no | default `th` |
| `tracking_requested` | boolean | no | default false, opt in to a private receipt |
| `note` | string | no | max 500 chars; UI warns "do not include medical history" |
| `consent_pdpa` | boolean | yes | must be `true`; UI checkbox not pre-ticked |
| `consent_version` | string | yes | id of the privacy notice text shown |

### Booking (backend → frontend)
| field | type | notes |
|---|---|---|
| `tracking_code` | string | only when tracking_requested was true, issued once |
| `reference` | string | short code shown to the visitor, e.g. `BKN-7Q4K2` |
| `status` | `pending` / `confirmed` / `cancelled` | |
| `service_id` | string | |
| `slot_start` | string (date-time) | |
| `visit_mode` | string | present if submitted |

**Staff confirmation:** POST returns only `pending`. A reference acknowledges a request, never a confirmed slot or authority to pay. A later staff decision may confirm or cancel. Serialize only the documented fields. Never echo personal data in success or error bodies.

**Specialist routes:** offer `hospital_in_person` (travel independently to Khon Kaen) or `clinic_telemedicine` (attend Mukdahan clinic for a Microsoft Teams consultation). Require an explicit supported choice if the service advertises routes. Reject missing or unsupported choices with 400. The backend must check service eligibility and availability at write time. Existing single-site services without visit_modes keep the original flow. If no slot is available, offer a staff callback via the lead form with topic booking, without inventing a slot or submitting a second request automatically.

### Private progress and calendar

- At booking creation, accept an optional boolean `tracking_requested`. Only a true value
  returns `tracking_code` once. Use 16 random bytes as 26 uppercase unpadded Base32 characters.
  The database keeps a digest only. Older bookings without the code continue through staff.
- For either read, POST a JSON object containing exactly `reference` and `tracking_code` over
  HTTPS. No query parameters. Never send the code to analytics, logs, LINE or staff notifications.
  Display it for private copying on the receipt. Do not put it in browser storage or a URL.
  A reference, phone number or name alone cannot open a request. Lost code → contact staff.
- Status returns `received_at`, `updated_at`, `status`, `slot_start`, `slot_end`, optional
  `visit_mode` and `calendar_available`. Display receipt and the current staff decision only.
  A pending request cannot be added to the calendar. Cancellation overrides any earlier confirmation.
- Calendar requires an explicit user action. Recheck current confirmation and future start
  on every download. Return a generic private .ics attachment with UTC times, no patient,
  service, route, tracking code, contact information or booking reference. Imported events
  are snapshots and do not update automatically. Users may need to remove cancelled events.
- Status access ends 24 hours after slot end or earlier on deletion. Both reads use
  Cache-Control no-store and the POST rate limit. Invalid, expired or unavailable records
  return the same 404, including calendar requests for pending, cancelled or past visits.
  Malformed JSON, query parameters or an unexpected body shape return 400.
  All failures use the existing JSON error envelope.

### LeadRequest (contact form → CRM)
| field | type | required | notes |
|---|---|---|---|
| `name` | string | yes | |
| `phone` | string | at least one of phone / line_id | |
| `line_id` | string | at least one of phone / line_id | |
| `topic` | string | yes | e.g. `booking`, `checkup-package`, `other` |
| `preferred_language` | string | no | th, lo, en, zh or vi as selected by the visitor |
| `assistance` | string | no | travel, referral, telemedicine, vaccine, insurance-claim or service-info |
| `message` | string | no | max 1000 chars |
| `source_page` | string | no | path of the page |
| `consent_pdpa` | boolean | yes | must be `true` |
| `consent_version` | string | yes | |

For a Savannakhet travel callback, use topic `other`, assistance `travel` and the visitor’s
chosen language. Never infer nationality from the phone prefix. Omit unused options.
The staff queue displays these fields. The API response still contains only the lead ID.

Both requests require a nonblank name and current notice version. Consent must be true. Omit unused contact fields, never send empty placeholders. Leads accept either or both nonblank contact methods. Use the same phone rules as booking. Keep health details out of free text. Send only the source path, without query parameters. The lead response contains only id.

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
| POST | `/api/v1/bookings/status` | private progress | 200 `BookingProgress` |
| POST | `/api/v1/bookings/calendar` | confirmed future appointment | 200 `text/calendar` |
| POST | `/api/v1/leads` | contact form → CRM | 201 `{ "id": "..." }` |

No endpoint returns personal data to the public site. Staff/admin endpoints are out of this contract and must require authentication.

## 3. Frontend behaviour agreed with backend
- On any network error or 5xx, the UI shows the fallback contact block (phone + LINE) and keeps what the visitor typed.
- On `409 slot_unavailable`, the UI reloads slots for that date and asks the visitor to pick again.
- On `429`, the UI shows "please try again in a minute" and disables the button for 60 s.
- Until the API exists, the frontend uses `site/mock/*.json` with exactly these shapes.

## 4. Change log
- v0.3 (proposed, T-110) adds opt-in guest receipts, status and calendar reads, and callback preferences. Unchanged v0.2 submissions keep the original response shape.
- v0.2 (proposed, T-101): staff-confirmed bookings, route selection, five locales, tightened contact and response validation. Update mocks to omit blank fields and return pending at creation.
- v0.1 (2026-12-13, Claude): first draft for review by Codex (task T-101).
