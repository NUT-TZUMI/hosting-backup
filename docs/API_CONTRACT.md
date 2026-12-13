# API_CONTRACT.md — shared contract between frontend (Claude) and backend (Codex)

> สรุปภาษาไทย: ข้อตกลงกลางว่าหน้าเว็บกับหลังบ้านคุยกันด้วยข้อมูลหน้าตาแบบไหน
> ฉบับร่าง v0.1 ทั้งสองฝ่ายแก้ได้ผ่าน PR ชื่อ `contract: ...` เท่านั้น ไฟล์ที่เครื่องอ่านได้อยู่ที่ `docs/openapi.yaml`

- **Version:** v0.2 (draft) — base path `/api/v1`
- **Machine-readable source of truth:** `docs/openapi.yaml`. If this file and the YAML disagree, the YAML wins; fix both in one PR.
- **Format:** JSON, UTF-8. Dates `YYYY-MM-DD`, times ISO 8601 with offset (clinic time zone `Asia/Bangkok`, +07:00).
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

### Smart Appointment (T-112, additive)

`GET /api/v1/slots/next?service_id=...&date=YYYY-MM-DD` is a read-only suggestion.
Include exactly one `visit_mode` for services advertising routes and omit it otherwise.
Reject invalid dates, unexpected parameters and missing or unsupported choices with 400.
Unknown or inactive service → 404. Phone-only services and no openings → 200 with an empty list.
Rate limiting and internal failures use the existing 429 and 500 error envelopes.

Search 14 calendar days starting on the later of the selected date and today in Asia/Bangkok.
Return the earliest future available Slot per date, up to three distinct days in order.
Both specialist routes use the existing service capacity. No patient or contact fields are needed.
Show the selected route, let the visitor open a suggested day via the existing daily slot list
and explicitly choose a time. A suggestion neither reserves a slot nor submits a request.
If another visitor books it, follow the existing 409 flow. On no results, offer a callback.
Keep normal day selection usable if this optional extension is absent or offline.

### BookingRequest (frontend → backend)
| field | type | required | notes |
|---|---|---|---|
| `service_id` | string | yes | |
| `slot_start` | string (date-time) | yes | must match an available slot |
| `visit_mode` | string | conditional | required when the service lists visit modes |
| `name` | string | yes | 1–100 chars |
| `phone` | string | yes | 9–15 ASCII digits, optional leading + and one space between adjacent digits |
| `preferred_language` | `th`/`en`/`lo`/`zh`/`vi` | no | default `th` |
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
| `visit_mode` | string | present if submitted |

**Staff confirmation:** POST returns only `pending`. A reference acknowledges a request, never a confirmed slot or authority to pay. A later staff decision may confirm or cancel. Serialize only the documented fields. Never echo personal data in success or error bodies.

**Specialist routes:** offer `hospital_in_person` (travel independently to Khon Kaen) or `clinic_telemedicine` (attend Mukdahan clinic for a Microsoft Teams consultation). Require an explicit supported choice if the service advertises routes. Reject missing or unsupported choices with 400. The backend must check service eligibility and availability at write time. Existing single-site services without visit_modes keep the original flow. If no slot is available, offer a staff callback via the lead form with topic booking, without inventing a slot or submitting a second request automatically.

### LeadRequest (contact form → CRM)
| field | type | required | notes |
|---|---|---|---|
| `name` | string | yes | |
| `phone` | string | at least one of phone / line_id | |
| `line_id` | string | at least one of phone / line_id | |
| `topic` | string | yes | e.g. `booking`, `checkup-package`, `other` |
| `message` | string | no | max 1000 chars |
| `source_page` | string | no | path of the page |
| `consent_pdpa` | boolean | yes | must be `true` |
| `consent_version` | string | yes | |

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
| GET | `/api/v1/slots/next` | first openings on distinct dates | 200 `Slot[]` (0–3) |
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
- v0.2 (proposed, T-101): staff-confirmed bookings, route selection, five locales, tightened contact and response validation. Update mocks to omit blank fields and return pending at creation.
- v0.1 (2026-12-13, Claude): first draft for review by Codex (task T-101).
