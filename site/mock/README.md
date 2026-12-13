# site/mock — fake API answers (contract v0.2)

Used by `site/assets/js/api.js` while `window.BKN_API_BASE` is not set. Every file follows the shapes in
`docs/openapi.yaml`, checked by `site/tests/test_mocks.py`. Service names are the clinic's real services (T-208); bookings and leads are fake (`MOCK-`).

| File | Shape |
|---|---|
| `services.json` | `Service[]` (one plain service, one with `visit_modes`, one not bookable online) |
| `slots.json` | `Slot[]` for one sample day; `api.js` moves them to the date asked for |
| `booking-created.json` | `201` body of `POST /bookings` (always `pending`) |
| `lead-created.json` | `201` body of `POST /leads` (`id` only) |
| `error-*.json` | `Error` bodies for 409 / 429 / 500 |

Scenarios in the browser: add `?mock=offline`, `?mock=409`, `?mock=429`, `?mock=500` or `?mock=empty` to a page address.
