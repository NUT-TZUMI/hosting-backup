# site/mock — fake API answers (contract v0.2)

Test data only (T-209): `site/assets/js/api.js` reads these files only when no real API base is set and the page
address has `?mock=<scenario>`. A normal visit never uses them: without a backend the booking and contact pages hand
the request to LINE @bknmuk and the phone. Every file follows the shapes in
`docs/openapi.yaml`, checked by `site/tests/test_mocks.py`. Service names are the clinic's real services (T-208); bookings and leads are fake (`MOCK-`).

| File | Shape |
|---|---|
| `services.json` | `Service[]` (one plain service, one with `visit_modes`, one not bookable online) |
| `slots.json` | `Slot[]` for one sample day; `api.js` moves them to the date asked for |
| `booking-created.json` | `201` body of `POST /bookings` (always `pending`) |
| `lead-created.json` | `201` body of `POST /leads` (`id` only) |
| `error-*.json` | `Error` bodies for 409 / 429 / 500 |

Scenarios in the browser: add `?mock=1` (normal), `?mock=offline`, `?mock=409`, `?mock=429`, `?mock=500` or `?mock=empty` to a page address.
