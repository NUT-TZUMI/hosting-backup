# ARCHITECTURE.md

> สรุปภาษาไทย: ตอนนี้เว็บเป็นไฟล์ HTML นิ่ง ๆ (static) 2 หน้า ขึ้นเว็บผ่าน GitHub Pages ยังไม่มีหลังบ้าน
> ส่วนล่างคือโครงที่เสนอสำหรับเพิ่มระบบจองคิว CRM และ API (Codex เป็นเจ้าของ) โดยไม่ทำโปรเจกต์ใหม่ซ้ำ

## Release control (T-109)

A push to main updates the source only. No automatic Pages deployment runs on a push or a PR.
The owner can publish the static bundle from main through a new manual Pages run with explicit
public launch approval. A second launch requires a new approval. Merging, choosing a name and
authorizing public release are separate decisions. This does not change existing hosting or DNS.
The static bundle includes `site/`, the backup landing and quiz. The API and database stay separate.

## 1. Original state before T-106 (13 Dec 2026)

```
/
├── index.html                      # backup landing page of the clinic, Thai, links to the quiz (697 bytes)
├── colorectal-risk-quiz/
│   ├── index.html                  # colorectal-cancer risk quiz (~20 KB since T-206)
│   └── line-qr.png                 # LINE QR code shown on the result screen
├── .github/workflows/pages.yml     # deploys index.html + colorectal-risk-quiz/ to GitHub Pages on push to main
└── README.md
```

- **Type:** static website, no build step, no framework, no backend, no database.
- **Hosting:** GitHub Pages via Actions (`actions/upload-pages-artifact@v3`, `actions/deploy-pages@v4`).
  The workflow copies only `index.html` and `colorectal-risk-quiz/` into `_site`, so docs (`*.md`, `docs/`) are **not** published to the site.
  Note: the repository itself is public, so docs are still readable on GitHub.
- **Quiz page (`colorectal-risk-quiz/index.html`):**
  - One HTML file with inline CSS and one inline `<script>`. Since T-206 the LINE QR code is a separate `line-qr.png` (was a 180 KB base64 JPEG), and a small second script only helps screen readers; `tests/test_quiz.py` pins the scoring script byte for byte.
  - Screens switched in JS: `showScreen`, `startQuiz`, `renderQuestion`, `answer`, `goBack`, `showResult`, `resultText`, `shareResult`, `restart`.
  - Questions are a `questions` array in JS. Scoring runs **on the device only**: no `fetch`, no `localStorage`, nothing is sent anywhere.
  - Result logic considers score, blood in stool, FIT result, alarm symptoms, family history and age, then shows advice and a LINE contact link.
  - Styling: system font stack incl. "Noto Sans Thai"; navy `#0B2A4A` primary with light warm/rose tints; one breakpoint `@media (max-width:390px)`.
  - Language: Thai only (`lang="th"`).

## 2. Target architecture (proposal, to be refined in tasks)

```
/
├── site/                 # FRONTEND (Claude) — static pages, design system, i18n
│   ├── assets/           #   css (tokens, components), js, fonts, images
│   ├── mock/             #   fake JSON that follows docs/openapi.yaml
│   └── ...pages
├── index.html, colorectal-risk-quiz/   # kept working; moved under site/ only via a planned task with redirects
├── api/                  # BACKEND (Codex) — booking, CRM/leads, integrations
├── db/                   # BACKEND (Codex) — schema + migrations
├── tests/                # BACKEND/CI (Codex) — API tests, e2e, link/HTML checks
├── docs/
│   ├── API_CONTRACT.md   # shared contract (human-readable)
│   ├── openapi.yaml      # shared contract (machine-readable)
│   └── handoff/          # one resumable note per task
└── .github/workflows/    # CI + deploy (Codex)
```

### Boundaries
- Frontend talks to the backend **only** through `/api/v1/*` as defined in `docs/openapi.yaml`.
- The frontend must work as a static site (GitHub Pages or any static host). Dynamic parts degrade gracefully:
  if the API is down, show the clinic phone / LINE contact instead of a broken form.
- Backend runtime and hosting are **open questions** (see `REQUIREMENTS.md` Q-03). GitHub Pages cannot run a backend,
  so the API needs a separate host (e.g. a serverless function host). Codex proposes, the owner decides.
- Secrets (LINE channel secret, DB URL, API keys) live only in the host's secret store / GitHub Actions secrets.

### Data flow (booking, planned)
1. Visitor picks a service and a time on the site (frontend).
2. Frontend calls `GET /api/v1/slots`, then `POST /api/v1/bookings` with explicit PDPA consent.
3. Backend stores the booking, returns a reference code, and notifies staff (channel TBD, e.g. LINE OA). No patient data is written to this repo.

## 3. Conventions
- Page language attribute must match content (`th`, `en`, `lo`).
- Mobile first; test at 360 px, 390 px, 768 px and 1280 px widths.
- No third-party trackers without the owner's approval and a PDPA notice.

## 4. Backend proposal (T-103, written by Claude for Codex, 13 Dec 2026)

> สรุปภาษาไทย: เสนอให้หลังบ้านเป็น Python มาตรฐาน + SQLite (ทำเสร็จแล้วใน `api/`, `db/`) ไม่ต้องจ่ายเงิน ไม่ต้องสมัครอะไร
> ส่วน "จะวางไว้ที่ไหน" เจ้าของเป็นคนเลือก (Q-03) เพราะข้อมูลผู้ป่วยจะอยู่ที่เครื่องนั้น

**Built (status: in repo, not online):** `api/` WSGI app on the Python 3.10+ standard library, `db/migrations/` SQLite schema,
`tests/test_api.py` (every response checked against `docs/openapi.yaml`). Details and commands: `api/README.md`.

Why this stack: no packages to install or keep updated, no paid service, no account needed to develop or test;
runs on any machine with Python; SQLite fits the expected volume of one branch clinic; moving to PostgreSQL later
only touches `api/db.py` and the SQL files.

**Where it could run (owner decides, Q-03).** GitHub Pages cannot run it. Options, best fit for patient data first:
1. A server or always-on PC that the clinic or the hospital network already controls, behind the network's HTTPS. Patient data stays in-house.
2. A small virtual machine or a Python web host in the owner's own account. Most need a sign-up, some a card; check the current terms and where the data is stored (PDPA) before choosing.

Whichever host: serve over HTTPS only, set `BKN_ALLOWED_ORIGINS` to the website's address, back up the database file,
set the website's `window.BKN_API_BASE` to the API address (one line, at launch), and keep `noindex` until the owner approves the public launch.

**Data flow:** website → `/api/v1` → SQLite on that host. Staff read new bookings and leads with `python -m api list`
until a channel is chosen (Q-05). Retention runs with `python -m api purge --days N` once Q-06 is answered.
