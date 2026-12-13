# ARCHITECTURE.md

> สรุปภาษาไทย: ตอนนี้เว็บเป็นไฟล์ HTML นิ่ง ๆ (static) 2 หน้า ขึ้นเว็บผ่าน GitHub Pages ยังไม่มีหลังบ้าน
> ส่วนล่างคือโครงที่เสนอสำหรับเพิ่มระบบจองคิว CRM และ API (Codex เป็นเจ้าของ) โดยไม่ทำโปรเจกต์ใหม่ซ้ำ

## 1. Current state (as found in the repo, 13 Dec 2026)

```
/
├── index.html                      # backup landing page of the clinic, Thai, links to the quiz (697 bytes)
├── colorectal-risk-quiz/
│   └── index.html                  # colorectal-cancer risk quiz, single self-contained page (~203 KB)
├── .github/workflows/pages.yml     # deploys index.html + colorectal-risk-quiz/ to GitHub Pages on push to main
└── README.md
```

- **Type:** static website, no build step, no framework, no backend, no database.
- **Hosting:** GitHub Pages via Actions (`actions/upload-pages-artifact@v3`, `actions/deploy-pages@v4`).
  The workflow copies only `index.html` and `colorectal-risk-quiz/` into `_site`, so docs (`*.md`, `docs/`) are **not** published to the site.
  Note: the repository itself is public, so docs are still readable on GitHub.
- **Quiz page (`colorectal-risk-quiz/index.html`):**
  - One HTML file with inline CSS and one inline `<script>`; the logo image is embedded as a base64 JPEG.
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
