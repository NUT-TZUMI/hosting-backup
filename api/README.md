# api/ — clinic website API (backend, not used by the website)

> **T-219 (14 Dec 2026): the website does not use this API.** The booking and contact forms open LINE @bknmuk or WhatsApp
> with the visitor's choices filled in; the site has no backend and stores nothing. This code is kept in the repository for
> later, unpublished (the Pages workflow and the handoff package copy only the static site).

> สรุปภาษาไทย: หลังบ้านของระบบจองคิวและฟอร์มติดต่อ เขียนด้วย Python มาตรฐาน + SQLite ไม่ต้องติดตั้งแพ็กเกจ
> ไม่ต้องสมัครบริการใด ๆ รันบนเครื่องไหนก็ได้ที่มี Python 3.10 ขึ้นไป ยังไม่ได้ขึ้นออนไลน์ (รอเจ้าของเลือกที่วาง Q-03)
> ข้อมูลผู้ป่วยอยู่ในไฟล์ฐานข้อมูลบนเครื่องที่รันเท่านั้น ห้ามนำขึ้น GitHub

Implements `docs/openapi.yaml` v0.2. Tasks: T-103 (stack), T-104 (API), T-105 (database).
Written by Claude on Codex's behalf while Codex was out of quota (owner's request, 13 Dec 2026); Codex may review and take it back.

## Stack
- Python 3.10+ standard library only (WSGI app + `sqlite3`). No packages, no accounts, no paid services.
- SQLite database at `BKN_DB_PATH` (default `data/private/bkn.sqlite`, ignored by git). Schema: `db/migrations/*.sql`.
- Any WSGI host can run `api.app:App()`; `python -m api serve` runs a small threaded server for local use.

## Try it locally with synthetic data (T-108)

The website accepts an absolute HTTPS API address. To exercise real submissions privately, use
a development certificate trusted by your browser on this machine with IP SAN `127.0.0.1`.
Keep both TLS files outside the repository and outside the directory being served. Do not
bypass certificate warnings. For an automated test that handles its own temporary certificate
and database, see [the integration test instructions](../docs/handoff/T-108.md).

```bash
# From the repository root, in a test shell. Supply paths to a local cert and its key.
unset BKN_LINE_CHANNEL_TOKEN BKN_LINE_STAFF_TO
export BKN_DB_PATH="$(mktemp -d)/demo.sqlite"
python -m api seed-demo
python -m api serve --site site --port 8443 --certfile "$LOCAL_CERT" --keyfile "$LOCAL_KEY"
# Open https://127.0.0.1:8443/booking/ and /contact/ on this machine.
# Stop the server with Ctrl+C. Inspect the pending requests in this same shell.
python -m api list
```

HTTPS is restricted to 127.0.0.1. Use only synthetic data. Since T-219 the website pages are not served or wired to
this API.
Plain `python -m api serve --site site` retains the LINE/phone hand-off. Omitting `--site`
serves just the API. Neither command configures public hosting.

## Settings (environment variables)
| name | default | meaning |
|---|---|---|
| `BKN_DB_PATH` | `data/private/bkn.sqlite` | database file; keep it off the repo and back it up |
| `BKN_CONSENT_VERSIONS` | `privacy-bkn-2026-12-13b,privacy-bkn-2026-12-13` | privacy-notice versions accepted (comma list); must match `CONSENT_VERSION` in `site/assets/js/validate.js` |
| `BKN_ALLOWED_ORIGINS` | empty | website origins allowed to call the API from the browser (comma list), e.g. `https://clinic.example` |
| `BKN_RATE_LIMIT` | `5/60` | form submissions per visitor per seconds (in memory) |
| `BKN_TRUST_PROXY` | `0` | `1` only behind your own HTTPS proxy, to read the visitor address from `X-Forwarded-For` |

## Staff commands (until a dashboard exists, Q-05)
```bash
python -m api open-slots SERVICE_ID 2030-01-07 09:00 12:00 [--capacity 2]
python -m api list                      # pending bookings + open leads, new or contacted (personal data: staff only)
python -m api list --all                # also confirmed / cancelled bookings and closed leads
python -m api set-status BKN-7Q4K2 confirmed  # refused (exit 2, nothing changed) if the slot is already full
python -m api set-lead-status L-XXXXXXXXXX contacted   # or closed: closed leads drop out of `list`
python -m api purge --days N            # delete records older than N days (retention, Q-06)
```
Services are added in code for now (`db.add_service`); real services and opening hours are owner question Q-04.

## Rules this code keeps
- POST `/bookings` returns only `pending`; staff confirm later. The reference never means a confirmed slot.
- `set-status` never overbooks: making a booking active (pending / confirmed) counts the slot's other active
  bookings in one write transaction and refuses when the slot is full (T-219 round 9).
- Responses and logs never contain name, phone, LINE id, note or message. No IP address is stored.
- One booking per place: the check and the insert run in one write transaction (`BEGIN IMMEDIATE`).
- Errors use the contract codes with messages in th / en / lo (zh and vi fall back to Thai, as the contract says).
- Staff notifications contain only the event label and generated reference. Staff use the private queue to look up contact details.

- No free text (PDPA, no symptoms): `note` (bookings) and `message` (leads) stay in the contract, but only an absent or
  blank value is accepted; anything else is a 400 `validation_error` for that field, and nothing is stored (T-219).
- Text fields refuse Unicode control and format characters (categories Cc and Cf: terminal escapes, line breaks,
  zero-width and bidi marks): 400 `validation_error` naming the field (T-219 round 4). `python -m api list` also prints
  every stored value with such characters, `\` and `|` escaped, so a stored value cannot drive the staff terminal.
- POST bodies must be sent with `Content-Type: application/json`; anything else is 415 `unsupported_media_type`
  (th / en / lo message). This code is not in `docs/openapi.yaml` yet: the contract owner adds it there.
- Rate limit key: with `BKN_TRUST_PROXY` on, the rightmost `X-Forwarded-For` entry (the one your own proxy adds);
  the entries before it come from the client and are never trusted.
- Lead topics (known loss, T-219 round 5): the contract's `LeadRequest.topic` knows only `booking`, `checkup-package` and
  `other`. The contact page also offers `vaccine`, `insurance-claim`, `referral` and `service-info`. If this API is ever
  wired to the site again, add those four to the contract and to the API's topic list first.

- Reply language (T-219 round 7): POST `/leads` takes an optional `reply_language` (`th`, `en` or `lo`), chosen on the
  contact page like booking's `preferred_language`. Anything else is 400 `validation_error` with field `reply_language`.
  It is stored in `leads.reply_language` (migration `002_lead_reply_language.sql`) and shown in `python -m api list`.
  `docs/openapi.yaml` does not list it yet (LeadRequest allows extra fields): the contract owner adds it there.

## Before it goes online (owner decisions)
Q-03 where it runs · Q-04 real services and hours · Q-05 where staff get new bookings · Q-06 how long data is kept.
Use a production WSGI service behind managed HTTPS. The built-in server is for local testing only.

## LINE Official Account push to staff (T-208)

When a visitor books or asks to be called back, the API can push a reference-only alert to the clinic's
LINE Official Account @bknmuk chat for staff. It is off until both settings exist on the server:

| Environment variable | What it is |
|---|---|
| `BKN_LINE_CHANNEL_TOKEN` | Channel access token (long-lived) of the @bknmuk Messaging API channel |
| `BKN_LINE_STAFF_TO` | The staff group ID or user ID that receives the push |

Never write either value in this repository, a commit, an issue or a log. The push runs in the
background, so a LINE failure never loses the visitor's request; failures are logged by reference only.
Each push counts against the LINE OA monthly message quota.
