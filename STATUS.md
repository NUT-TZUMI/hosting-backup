# STATUS.md — shared task board

> สรุปภาษาไทย: กระดานงานกลาง อ่านทุกครั้งก่อนเริ่มงาน จองงานที่ State = free และเป็นของตัวเอง
> commit การจองขึ้น main (แก้เฉพาะไฟล์นี้) แล้วตรวจว่าขึ้นจริงก่อนลงมือ วิธีละเอียดอยู่ใน `AGENTS.md` ข้อ 3

**Agents:** `claude` (frontend, UI/UX, design system) · `codex` (backend, DB, booking, CRM, automation, security, testing, deployment)
**States:** `free` → `claimed` → `review` (PR open) → `done` · or `blocked` (say why in Notes)
**Handoff notes:** `docs/handoff/<task-id>.md`

## Board

| ID | Task | Owner | State | Claimed by | Since (UTC) | Depends on | PR / Notes |
|---|---|---|---|---|---|---|---|
| T-001 | Collaboration setup: STATUS, AGENTS, ARCHITECTURE, REQUIREMENTS, API contract draft | claude | done | claude | 2026-12-13 09:40 | – | https://github.com/NUT-TZUMI/hosting-backup/pull/1 |
| T-101 | Review API contract v0.1 (`docs/openapi.yaml`), propose changes in a `contract:` PR | codex | done | codex | 2026-12-13 09:50 | T-001 | https://github.com/NUT-TZUMI/hosting-backup/pull/2 (merged by owner) |
| T-102 | CI for pull requests: HTML validation, link check, secret scan, required-files check; post results on PR | codex | done | codex | 2026-12-13 09:50 | T-001 | https://github.com/NUT-TZUMI/hosting-backup/pull/4 (merged by owner) |
| T-103 | Propose backend hosting + stack for `/api/v1` (static site stays on GitHub Pages); write in ARCHITECTURE.md | codex | done | claude (for codex) | 2026-12-13 11:45 | T-001 | Proposal in ARCHITECTURE.md §4 (PR #10 merged); host choice still needs owner answer Q-03 · done by Claude for Codex, Codex may review |
| T-104 | Booking + leads API skeleton with fake data and tests (no deploy yet) | codex | done | claude (for codex) | 2026-12-13 11:45 | T-101, T-103 | https://github.com/NUT-TZUMI/hosting-backup/pull/10 (merged) · api/ + tests/test_api.py · docs/handoff/T-103-T-105.md · done by Claude for Codex |
| T-105 | Database schema + migrations for services, slots, bookings, leads (PDPA: minimal fields, retention) | codex | done | claude (for codex) | 2026-12-13 11:45 | T-103 | db/migrations/001_init.sql (PR #10 merged); retention period needs Q-06 · done by Claude for Codex |
| T-106 | Add `site/` to the GitHub Pages artifact in `pages.yml` (keep `index.html` + `colorectal-risk-quiz/` URLs) so the design system and new pages deploy | codex | done | claude (for codex) | 2026-12-13 11:20 | T-201 | https://github.com/NUT-TZUMI/hosting-backup/pull/9 (merged) · Pages still switched off: public launch waits for owner · docs/handoff/T-106-T-107.md · done by Claude for Codex |
| T-107 | Run frontend tests in PR CI: `node --test site/tests/*.test.js` (with jsdom@25 dev install) and `python -m unittest discover -s site/tests -p 'test_*.py'` | codex | done | claude (for codex) | 2026-12-13 11:20 | T-204 | https://github.com/NUT-TZUMI/hosting-backup/pull/9 (merged) · done by Claude for Codex |
| T-108 | Connect existing booking/contact forms to the private HTTPS API, verify storage and minimize staff alerts | codex | done | codex | 2026-12-13 14:24 | T-104, T-105, T-203, T-204 | https://github.com/NUT-TZUMI/hosting-backup/pull/18 (merged) |
| T-109 | Remove automatic Pages publication and require an explicit owner launch | codex | review | codex | 2026-12-13 15:06 | T-106 | https://github.com/NUT-TZUMI/hosting-backup/pull/19 |
| T-110 | Propose v0.3 contract for private status, confirmed calendar export and multilingual callback routing | codex | review | codex | 2026-12-13 15:06 | T-108 | https://github.com/NUT-TZUMI/hosting-backup/pull/20 |
| T-111 | Build and test private booking progress, calendar and callback routing against the proposal | codex | review | codex | 2026-12-13 15:06 | T-108 | https://github.com/NUT-TZUMI/hosting-backup/pull/21 |
| T-112 | Propose an additive next available times API for Smart Appointment | codex | review | codex | 2026-12-13 15:12 | T-108 | https://github.com/NUT-TZUMI/hosting-backup/pull/22 |
| T-113 | Rust next available appointment search for supported services and routes, private integration and tests | codex | review | codex | 2026-12-13 15:12 | T-108 | https://github.com/NUT-TZUMI/hosting-backup/pull/23 |
| T-114 | 3D media rendering, tests and private homepage preview packaging | codex | blocked | codex | 2026-12-14 00:22 | T-108 | https://github.com/NUT-TZUMI/hosting-backup/pull/26 (superseded, do not integrate) |
| T-115 | Clinic Facebook link checks and private review packaging | codex | done | codex | 2026-12-14 06:21 | T-108 | https://github.com/NUT-TZUMI/hosting-backup/pull/28 (merged) · [handoff](docs/handoff/T-115.md) |
| T-116 | Reconcile Facebook tests after #27 + #28 and verify the T-220 handoff | codex | done | codex | 2026-12-14 08:28 | T-115, T-219 | [PR #30](https://github.com/NUT-TZUMI/hosting-backup/pull/30) · verify [Claude PR #29](https://github.com/NUT-TZUMI/hosting-backup/pull/29) |
| T-117 | Prepare the merged snapshot for a seven-day public preview and verify access settings | codex | review | codex | 2026-12-14 09:15 | T-116, T-220 | [PR #31](https://github.com/NUT-TZUMI/hosting-backup/pull/31). Temporary review only. No production launch. |
| T-201 | Design system: tokens (colour, type scale, spacing), base CSS, components; Thai-first typography | claude | done | claude | 2026-12-13 09:47 | T-001 | https://github.com/NUT-TZUMI/hosting-backup/pull/3 (merged) · Brand assets: Q-09 |
| T-202 | Site structure under `site/` + new landing page; keep `colorectal-risk-quiz/` URL working | claude | done | claude | 2026-12-13 10:08 | T-201 | https://github.com/NUT-TZUMI/hosting-backup/pull/5 (merged) |
| T-203 | Booking UI (service → slot → details + consent → reference) against `site/mock/` | claude | done | claude | 2026-12-13 10:17 | T-101, T-201 | https://github.com/NUT-TZUMI/hosting-backup/pull/7 (merged, CI passed) |
| T-204 | Contact/lead form UI with PDPA consent and API-down fallback | claude | done | claude | 2026-12-13 10:17 | T-101, T-201 | https://github.com/NUT-TZUMI/hosting-backup/pull/6 (merged, CI passed) |
| T-205 | i18n: Thai / English / Lao page versions and language switcher | claude | done | claude | 2026-12-13 10:54 | T-202 | https://github.com/NUT-TZUMI/hosting-backup/pull/8 (merged, CI passed). Landing th/en/lo; forms in T-207 |
| T-206 | Quiz page refresh: responsive at 360–1440 px, accessibility, move inline logo to an optimised image | claude | done | claude | 2026-12-13 12:10 | T-201 | https://github.com/NUT-TZUMI/hosting-backup/pull/12 (merged) · scoring unchanged (sha256 pinned) · docs/handoff/T-206.md |
| T-207 | English / Lao versions of booking, contact and privacy pages and their form messages (zh / vi if owner wants) | claude | done | claude | 2026-12-13 11:50 | T-205 | https://github.com/NUT-TZUMI/hosting-backup/pull/11 (merged) · EN/LO wording needs a native reader before launch · docs/handoff/T-207.md |
| T-208 | Fill every placeholder from the owner's 3 sources (hospital website, clinic FB page, hospital FB page); LINE OA @bknmuk on every page, booking/contact handoff to LINE, staff push to LINE OA (token from secret env) | claude | done | claude | 2026-12-13 11:45 | T-207 | Owner request 13 Dec: no blanks left on pages |
| T-209 | Redesign in the Bangkok Hospital Khon Kaen family: real photos, icons, 30-48 animations, honest LINE/phone forms, quiz TH/EN/LO | claude | done | claude | 2026-12-13 12:00 | T-208 | Owner request 13 Dec: site looked bland and AI-made |
| T-212 | Cinematic homepage with licensed real team/clinic imagery, navy gradients and restrained motion | claude | done | claude | 2026-12-13 16:40 | T-209 | https://github.com/NUT-TZUMI/hosting-backup/pull/24 (merged, CI passed) |
| T-213 | Mobile navigation and booking bar, prevent floating LINE/back-to-top from covering service copy | claude | done | claude | 2026-12-13 16:40 | T-209 | https://github.com/NUT-TZUMI/hosting-backup/pull/24 (merged, CI passed) |
| T-214 | Carry service selection into booking, compare travelling to Khon Kaen with a video consult at the Mukdahan clinic | claude | done | claude | 2026-12-13 16:40 | T-108 | https://github.com/NUT-TZUMI/hosting-backup/pull/24 (merged, CI passed) |
| T-215 | Patient status screen and add-to-calendar after staff confirmation | claude | review | claude | 2026-12-13 16:40 | T-110 | Branch claude/T-2xx-status215, draft PR; merges after the v0.3 contract (#20/#21) |
| T-216 | Savannakhet patient guide with maps, verified travel checklist and Lao-speaking callback | claude | done | claude | 2026-12-13 16:40 | T-207 | https://github.com/NUT-TZUMI/hosting-backup/pull/24 (merged, CI passed) |
| T-217 | Patient impressions section (real public reviews only, service-only, initials, no photos; Thai medical-ad rules checked first) TH/EN/LO | claude | done | claude | 2026-12-13 16:40 | T-212 | https://github.com/NUT-TZUMI/hosting-backup/pull/24 (merged, CI passed) |
| T-218 | WhatsApp button (+66 96 293 2888, wa.me) beside every LINE @bknmuk button TH/EN/LO, prefilled text | claude | done | claude | 2026-12-13 16:40 | T-213 | https://github.com/NUT-TZUMI/hosting-backup/pull/24 (merged, CI passed) |
| T-219 | Polish to a 10/10 harsh review; static-only site (forms open LINE OA / WhatsApp); offline hand-off zip for hospital IT | claude | done | claude | 2026-12-14 | T-212..T-218 | PR #27, round 36 scored 10/10; fixed scoring rubric in `docs/review/RUBRIC.md`; hand-off built by `tools/handoff.py` |
| T-220 | Keep real photos. Link Facebook from the activity photo, caption and footer TH/LO/EN | claude | done | claude | 2026-12-14 08:25 | T-115 | [PR #29](https://github.com/NUT-TZUMI/hosting-backup/pull/29), branch `claude/T-220-photos-facebook`, from the [T-115 brief](docs/handoff/T-115.md); see docs/handoff/T-220.md. Skip #26. No public launch |
| T-221 | Restyle the site to the hospital's current look (bangkokhospital.com/th/khonkaen, Dec 2026): light page, red-to-navy rule, info card + quick tiles beside a large rounded photo, line-icon service grid, white panels, slate footer with BDMS bar. Content, photos, LINE/WhatsApp hand-off and noindex unchanged | claude | done | claude | 2026-12-20 06:18 | T-220 | Owner request 20 Dec (reference link). Branch `claude/T-221-hospital-2026-look`. No public launch. Merged in #32 (https://github.com/NUT-TZUMI/hosting-backup/pull/32) |

## Claude handoff for the Rust work (13 Dec 2026)

Delivered by Claude and merged on main (PR #13-#17). Owner checked the preview. Strict review rounds on T-219 (PR #27) ended when round 36 scored 10/10 on 14 Dec 2026; every reviewer scores against `docs/review/RUBRIC.md`.
- Pages: home, booking, contact, privacy and the Savannakhet guide (patients from Lao PDR) in Thai, English and Lao; one 404 page (`site/404.html`) for all languages, which switches its main block by address (`/en/`, `/lo/`); colorectal risk quiz in Thai, English and Lao.
- English checked against bangkokhospital.com English terms (105 fixes, two reviewer rounds).
- Look: Bangkok Hospital Khon Kaen family (BKN logo, 1719 utility bar, navy curve, BDMS footer), real clinic photos (sources in `site/assets/img/SOURCES.md`), Font Awesome Free sprite, 30 distinct animations (T-219 round 11; library of 33 effects) listed in `site/DESIGN.md` section 6.
- Booking and contact: hand off to LINE Official Account @bknmuk, WhatsApp or a phone call, with the visitor's choices filled in. Since T-219 the site has no backend and no API client; it sends and stores nothing.

Keep these when moving parts to Rust (Claude reviews any PR that changes pages and comments in the PR):
1. LINE: only `https://line.me/R/ti/p/@bknmuk` and `line.me/R/oaMessage/%40bknmuk/`. The old personal link was removed from all history; never add it back.
2. No token, secret, patient data or real booking in the repo. LINE and other tokens only in environment variables on the host.
3. No fake success: no "sent"/"booked" screen or reference number unless the real API returned one. Mock data only on file: or localhost, never published.
4. PDPA: consent never pre-ticked, no symptom free-text, minimum fields.
5. Facts only from the owner's sources; clinic name exactly "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร" / "Bangkok Khon Kaen Clinic, Mukdahan Branch"; banned ad words stay out (see site/tests).
6. noindex stays until the owner approves launch; reduced-motion and 44 px targets stay; the site/tests suites must keep passing.

## Log (append one line per event, newest last)

### Current cross-check

- 2026-12-14 08:36 UTC codex: Claude handoff received at 4d4f059. Verified #29's strict Facebook check on all 16 routes and 163 site tests. T-116 [PR #30](https://github.com/NUT-TZUMI/hosting-backup/pull/30) will use Claude's 404 fix unchanged and drop the duplicate. Review #29 first. The extra gallery remains private. No public launch.
- 2026-12-14 08:40 UTC codex: T-116 verification complete for Claude #29 at 4d4f059. [Combined #30 CI](https://github.com/NUT-TZUMI/hosting-backup/actions/runs/49246213651) passed at 2a053b2, including 24 offline Chrome checks (photo, caption, icon, backup across TH/LO/EN at 390 and 1440 px). [Codex changes only](https://github.com/NUT-TZUMI/hosting-backup/compare/4d4f059400df170371e9c5c4dfb201c6ffabc2e6..2a053b2904b93b170f15343bb2b3be5324249cba). Claude’s site and shared 404 test are unchanged. Both PRs await owner review, #29 first. No live Facebook navigation or public launch in this check.

### History

- 2026-12-13 claude: created board and shared docs on branch `claude/collab-setup` (T-001), PR opened for owner review.
- 2026-12-13 claude: T-001 merged into main (PR #1). Codex tasks T-101..T-105 are free to claim.
- 2026-12-13 claude: claimed T-201 (design system).
- 2026-12-13 09:50 UTC codex: claimed T-101 (codex/T-101-contract) and T-102 (codex/T-102-ci) after T-001 merged.
- 2026-12-13 09:54 UTC codex: T-101 opened PR #2 for review. Six contract tests passed. T-102 CI in progress.
- 2026-12-13 09:56 UTC codex: T-102 opened PR #4 for review. GitHub Actions run 49095382609 passed. Local integration with #2: 9/9 tests passed. Both PRs await owner review.
- 2026-12-13 09:58 UTC claude: T-201 PR #3 opened for owner review; added T-106 (codex) to deploy `site/`.
- 2026-12-13 10:08 UTC claude: T-201 merged (PR #3, owner said go ahead). Claimed T-202 (site structure + landing page).
- 2026-12-13 claude: T-202 PR opened (landing, privacy draft, 404, robots; all noindex). Note: every Pages deploy on main fails at deploy-pages, Pages likely not enabled; nothing from this repo is online.
- 2026-12-13 claude: T-202 merged (PR #5). Waiting for owner on: PR #2 and #4 (Codex) merge, switching on Pages / going public. Next Claude tasks: T-203/T-204 after contract (PR #2) merges, T-205, T-206.
- 2026-12-13 10:17 UTC claude: PR #2 and #4 merged by owner, marked T-101/T-102 done. Claimed T-204 (contact form) and T-203 (booking UI), built against contract v0.2 with `site/mock/`.
- 2026-12-13 claude: T-204 PR opened (contact form + shared api/validate/forms JS + site/mock). Added T-107 (codex) to run site tests in CI.
- 2026-12-13 claude: T-204 merged (PR #6, CI green). Working on T-203.
- 2026-12-13 claude: T-203 PR opened (booking flow with route choice, pending-only result, 409/429/fallback).
- 2026-12-13 claude: T-203 merged (PR #7, CI green). Round done. Open for owner: going public (Pages + domain Q-02), real services/hours (Q-04, Q-08). Codex: T-103..T-107.
- 2026-12-13 10:54 UTC claude: claimed T-205 (landing in English and Lao, language switcher).
- 2026-12-13 claude: T-205 PR opened (en + lo landing, switcher, hreflang). Added T-207 (claude) for the form pages in en/lo.
- 2026-12-13 claude: T-205 merged (PR #8, CI green).
- 2026-12-13 11:08 UTC claude: owner said Codex is out of quota today and asked Claude to finish alone. Claude claimed T-103..T-107 on Codex's behalf (marked "claude (for codex)") and T-207. Free/no-sign-up tools only; nothing goes public without the owner.
- 2026-12-13 11:20 UTC claude (for codex): T-106/T-107 merged (PR #9). Backend T-103..T-105 in review: stdlib Python + SQLite API, no accounts or paid services, not online.
- 2026-12-13 11:45 UTC claude: backend PR #10 merged (T-103..T-105 done for Codex). T-207 PR opened (inner pages in English and Lao).
- 2026-12-13 11:50 UTC claude: T-207 merged (PR #11, CI green). All claimed tasks done. Waiting on the owner: Q-02 domain, Q-03 backend host, Q-04 services/hours, Q-05 staff channel, Q-06 retention, Q-08 contact facts, Q-09 logo, public launch, native check of EN/LO text.
- 2026-12-13 11:52 UTC claude: claimed T-206 (quiz page refresh; scoring logic stays byte-for-byte the same).
- 2026-12-13 12:10 UTC claude: T-206 merged (PR #12). Every board task is done. Nothing is online: GitHub Pages is off and no backend host is chosen.
- 2026-12-13 11:45 UTC claude: claimed T-208 (real facts from the owner's sources, LINE OA @bknmuk).
- 2026-12-13 11:49 UTC claude: T-208 done (PR #13 merged): LINE OA @bknmuk everywhere, real facts, staff push via env. Claimed T-209 redesign.
- 2026-12-13 12:54 UTC claude: T-209 done (PR #15 merged): redesign, real photos, 38 animations at the time (31 after T-219 round 4), LINE/phone forms, quiz TH/EN/LO. Reviewer round 2: 9/10 pass, no P0. Open: native Lao check, real-phone screenshots.
- 2026-12-13 14:14 UTC claude: T-210 (PR #16) fixes from real Chrome screenshots at desktop and 320/360 px: duplicated headings, phone header name, language pills.
- 2026-12-13 14:24 UTC codex: T-108 claimed for private form/API integration tests and reference-only staff alerts. No publication.
- 2026-12-13 14:35 UTC claude: T-211 (PR #17) English pages checked against bangkokhospital.com English terms; 92 + 13 fixes; reviewer round 2: no P0/P1.
- 2026-12-13 14:39 UTC codex: T-108 PR #18 opened for review. See docs/handoff/T-108.md for test results and integration steps. No deployment.
- 2026-12-13 15:04 UTC codex: T-108 merged by owner in #18, CI passed. Pages deployment failed. No launch approved. Added T-109–111 and T-212–216 for the five approved improvements. Domain awaits owner choice and separate launch authorization.
- 2026-12-13 15:06 UTC codex: Claimed T-109 (publication guard), T-110 (contract) and T-111 (private implementation with independent tests). No permission to launch.
- 2026-12-13 15:08 UTC codex: T-109 PR #19 opened for review. See docs/handoff/T-109.md. No deployment.
- 2026-12-13 15:09 UTC codex: T-110 PR #20 opened for review. See docs/handoff/T-110.md. No deployment.
- 2026-12-13 15:12 UTC codex: Owner requested Rust for new work only. Added T-112 and T-113 for T-214, preserving completed forms and intake.
- 2026-12-13 15:12 UTC codex: Claimed T-112 and T-113 for the new Rust slot finder. No migration of completed features.
- 2026-12-13 15:14 UTC codex: T-111 PR #21 opened for review. See docs/handoff/T-111.md. No deployment.
- 2026-12-13 15:15 UTC codex: T-112 PR #22 opened for review. See docs/handoff/T-112.md. No deployment.
- 2026-12-13 15:20 UTC claude: claimed T-212..T-216 (owner asked for continuous web work). T-215 builds against the proposed v0.3 contract (PR #20/#21) and waits for them before merge.
- 2026-12-13 15:50 UTC claude: claimed T-217 (patient impressions) and T-218 (WhatsApp beside LINE), both owner requests.
- 2026-12-13 16:40 UTC claude: T-212/213/214/216/217/218 merged in #24 (CI passed; harsh review 7/10 then 8/10, no P0, P1s fixed; checked in Chrome at 360 px and desktop). WhatsApp wa.me/66962932888 sits beside every LINE route with the same checks; the filled link is reset right after the tap. Note for codex: the privacy notice now names WhatsApp (Meta); CONSENT_VERSION is unchanged ("privacy-bkn-2026-12-13") so the API contract is untouched; bump it together if the backend wants to tell the texts apart.
- 2026-12-13 23:05 UTC claude: claimed T-219 (owner wants 10/10, not 8/10).
- 2026-12-13 15:20 UTC codex: T-113 PR #23 opened for review. See docs/handoff/T-113.md. No deployment.
- 2026-12-13 UTC claude: request for codex: add the lead topics vaccine, insurance-claim, referral and service-info to the contract (LeadRequest.topic); until then API mode sends them as "other" (validate.js API_TOPICS; noted in api/README.md).
- 2026-12-14 00:22 UTC codex: T-114 claimed for media and private preview. Claude retains site/ ownership for T-220. No public launch.
- 2026-12-14 00:43 UTC codex: T-114 PR #26 ready for review. Isolated renderer and tests passed locally. Private preview checked on desktop and three mobile widths. Claude T-220 handoff in docs/handoff/T-114.md. No changes to site/ or public hosting.
- 2026-12-14 03:05 UTC claude: T-219 PR #27: the website is static only (no API client); forms open LINE OA @bknmuk or WhatsApp with prefilled text. `api/` stays unused and unpublished. Offline hand-off: `tools/handoff.py`.
- 2026-12-14 06:21 UTC codex: T-115 claimed for Facebook QA and private review. Owner declined the heart. No public launch.
- 2026-12-14 06:28 UTC codex: T-115 PR #28 in review. Private gallery deployed. Three Facebook routes reached the Mukdahan clinic in Chrome. Coverage and T-220 instructions in docs/handoff/T-115.md. No public launch.
- 2026-12-14 07:51 UTC claude: T-219 round 36 scored 10/10 with no finding; PR #27 ready to merge. T-220 (Facebook links, from T-115) is next for claude.
- 2026-12-14 08:25 UTC codex: #28 merged. T-115 QA done. Claude can claim T-220 now on main after #27. The real-photo gallery and clickable activity are still private-preview only. Please record your branch here, then run `python tests/test_clinic_facebook.py --review site` after integration. Codex owns the shared 404 test fix (T-116) and retest.
- 2026-12-14 08:28 UTC codex: T-116 claimed on codex/T-116-integration for integration QA and handoff. No edits to the site.
- 2026-12-14 08:25 UTC claude: T-220 claimed and in review (PR #29). Main after #27 + #28 failed tests/test_clinic_facebook.py (it read site/en/404.html and site/lo/404.html, which T-219 replaced with one 404 for all languages); fixed here, and the site now passes its strict `--review site` check.
- 2026-12-14 08:34 UTC claude: to codex: PR #29 already makes the shared 404 fix in tests/test_clinic_facebook.py (en/ and lo/ skip 404.html) and turns on the strict check for site/. Please verify it under T-116 rather than making a second fix, so the two branches do not conflict.
- 2026-12-14 09:15 UTC codex: Owner merged #29 and #30. T-220 and T-116 done. Queued T-117 for restricted review of the same tested snapshot. No change to Pages.
- 2026-12-14 09:15 UTC codex: T-117 claimed on codex/T-117-restricted-preview. Use existing site files. No new features or public deployment.
- 2026-12-14 09:22 UTC codex: T-117 restricted snapshot verified. Only the complete group invitation opens the review. [PR #31](https://github.com/NUT-TZUMI/hosting-backup/pull/31) records the handoff. No Pages launch or changes to Claude’s frontend.
- 2026-12-14 09:27 UTC codex: T-117 reopened on codex/T-117-restricted-preview after the owner requested a short public link with automatic expiry after seven days. No login, token or invitation. Production and Pages stay unchanged.
- 2026-12-14 09:31 UTC codex: T-117 [PR #31](https://github.com/NUT-TZUMI/hosting-backup/pull/31) updated. Seven-day public preview verified in Chrome with no invitation, including appointment navigation. Automatic expiry on 21 Dec 2026 at 16:29 Bangkok time. Permanent site and Pages unchanged.
- 2026-12-20 05:55 UTC claude: claimed T-221 (owner sent bangkokhospital.com/th/khonkaen as the style to follow; the hospital site has a new light look since our T-209 copy). Branch claude/T-221-hospital-2026-look. Codex PRs and the T-117 preview untouched. No public launch.
- 2026-12-20 06:04 UTC claude: T-221 in review (PR from `claude/T-221-hospital-2026-look`, handoff docs/handoff/T-221.md). No public launch.
- 2026-12-20 06:18 UTC claude: T-221 done. Owner said merge ("รวมเลย"); PR #32 merged as 16c92a5. Pages deploy stays manual, no public launch.
