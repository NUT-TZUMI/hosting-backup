# Review rubric (fixed for every reviewer)

Use this file for every strict review of the clinic website (`site/`, `colorectal-risk-quiz/`, root `index.html`) and the
Python API (`api/`, `db/`), plus the hand-off tools (`tools/package.py`, `tools/handoff.py`, `docs/handoff/SECURITY-TH.md`).
It keeps scores comparable between rounds. Written in T-219 round 7 (14 Dec 2026). Since T-219 round 16 the website is
static only: it has no API client, and the API is kept in the repository but not used or published.

## 1. Score

- Start at 10. Each open **P0** sets the score to at most 4. Each open **P1** takes 1 point, each **P2** takes 0.5
  (at most 2 points for all P2 together). A failing check in section 3 is a P1.
- Items in section 5 (owner-only) and choices in section 6 (settled) are never deducted. Re-opening a settled choice
  needs a new fact (a source, a law, a measured failure), not a preference; report it as a note, not a finding.
- Every finding names the file and line (or page and element), the rule it breaks, and the smallest fix.

## 2. Always keep (breaking one is at least a P1; a P0 where marked)

1. Clinic name exactly "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร" / "Bangkok Khon Kaen Clinic, Mukdahan Branch"
   (Lao pages use the Thai name, marked `lang="th"`).
2. LINE only `https://line.me/R/ti/p/@bknmuk` and `https://line.me/R/oaMessage/%40bknmuk/`. Any other LINE account: P0.
3. WhatsApp only `https://wa.me/66962932888` (the clinic phone 096-293-2888). Any other number: P0.
4. No invented facts: every service, contact value and claim traces to `docs/sources/facts.md` or
   `docs/sources/reviews.md`. An unsourced medical or price claim: P0.
5. No Thai banned advertising words (lists in `site/tests`), no prices or promotions, no superlatives.
6. TH / EN / LO say the same thing; one wording per fact in each language (section 6).
7. `<meta name="robots" content="noindex, nofollow">` on every page until the owner launches. Missing: P0.
8. No secrets, tokens, patient data or real bookings in the repository (public repo). Any: P0.
9. No fake success: no "sent" / "booked" screen or reference; the site only opens LINE or WhatsApp. Any: P0.
10. PDPA: consent never pre-ticked, no free-text or symptom field, minimum fields; the API refuses free text.
11. `prefers-reduced-motion: reduce` turns every motion off; no animation runs longer than 5 s or loops forever.
12. Tap targets at least 44 px; text and UI contrast WCAG 2.1 AA; label in name (2.5.3); keyboard and focus visible.
13. US English on English pages.
14. Do not change `docs/openapi.yaml`, `docs/API_CONTRACT.md` or the Rust code from this branch (other team).

## 3. Checks the reviewer must run (all must pass)

```sh
cd <worktree>
python3 -m unittest discover -s tests
python3 -m unittest discover -s site/tests -p 'test_*.py'
JSDOM_PATH=<path>/node_modules/jsdom node --test site/tests/*.test.js
JSDOM_PATH=<path>/node_modules/jsdom python3 -m unittest discover -s tests
python3 tests/check_repo.py
python3 site/design-system/tools/check_contrast.py
python3 site/i18n/build_pages.py && git status --short   # must show no change: EN / LO inner pages are generated
```

Also look at the pages at 320, 360, 768, 1024 and 1440 px in TH / EN / LO, with and without reduced motion, and
with a screen reader or the accessibility tree for the header, forms and 404.

## 4. Severity

- **P0**: wrong or invented medical, contact or legal fact; another LINE / WhatsApp address; personal data or a
  secret in the repo; fake success; index or publish before the owner's launch; a form that sends data without
  consent; the API storing free text or echoing personal data.
- **P1**: a WCAG 2.1 / 2.2 AA failure; a broken link, form path or language switch; TH / EN / LO that disagree on a
  fact; a failing check from section 3; a test that no longer guards what it claims; an always-keep rule broken
  without data harm.
- **P2**: wording drift (two forms of one fact), copy or translation polish, code health (dead CSS, stale comment or
  doc), a missing test for a working behavior, layout nits that do not block use.

## 5. Owner-only (not deducted; list them as "waiting on the owner")

- Advertising approval under the Medical Facilities Act B.E. 2541 s.38 before anything is published.
- A native Lao reader and a native English reader for the EN / LO wording.
- Permission to quote the Google Maps reviewers; refreshing the rating figure on launch day (`tests/check_launch.py`).
- Launch decisions: domain, hosting, canonical URLs, sitemap, `og:image`, Content Security Policy and other HTTP
  headers, removing `noindex`, switching on the manual Pages workflow.
- Hospital IT: where the files go (5LAB under bangkokhospital.com or a separate domain), HTTPS, the CSP header from
  `tools/handoff.py`, and the 404 setting.
- Clinic confirmation of: the telemedicine source post (address not recorded), the services taken off for lack of a
  source, the colorectal quiz scoring (doctor sign-off), and the owner-supplied facts in `docs/sources/facts.md`.
- Whether prefilled LINE `oaMessage` links (and prefilled WhatsApp text) are allowed by the clinic's LINE OA policy.
- Only if a backend is ever used again: backend decisions Q-03 to Q-06, the LINE channel token, and the contract gaps
  for the other team (`reply_language` on leads, the 415 error code, topics sent as `other`, T-110 / T-111 / T-215).

## 6. Settled decisions (made on purpose; do not deduct)

| Decision | Reason |
|---|---|
| Services without a source page were removed (MRI, endoscopy, sleep test, dengue vaccine, lab card, named vaccines) | No invented facts; they return with a source |
| No lab-test card or booking choice | No source for a separate lab service |
| Vaccination text is generic ("วัคซีนภูมิคุ้มกันโรค"), no vaccine names | The source names no vaccines |
| Fax-claim text uses the source's words verbatim, with "subject to your policy terms" | Avoid a promise the source does not make |
| Telemedicine is "by video at the clinic" everywhere | That is how the source and the owner describe it |
| No count-up numbers, no open-now dot, no auto-rotating carousel | They showed wrong values mid-motion or misled ("open now" at night) |
| Footer shows BDMS once ("ในเครือ" / "Member of" / "ໃນເຄືອ"); Facebook as the icon (clinic share link) plus one "backup link" row (profile.php) | Less clutter; one footer per language; T-115 / T-220 asked for the share link with the page ID as an independent fallback |
| No CSP meta tag; the CSP is a header from `tools/handoff.py` (`CSP-header.txt`) | headers belong to the host; the header lists the inline scripts by hash and keeps `style-src 'unsafe-inline'` for style attributes |
| Pages workflow runs only by hand (`workflow_dispatch`) | Publishing is the owner's launch decision |
| The API refuses free text (`note`, `message`): 400 unless absent or blank | PDPA: no symptoms collected |
| Consent version `privacy-bkn-2026-12-13b`; the API also accepts the earlier id | The notice now names WhatsApp; cached pages still work |
| One wording per fact (hours, 1719 hotline, referral service and center, add-friend, telemedicine) | Consistency across pages and languages, tested |
| 1719: "สายด่วนโรงพยาบาลกรุงเทพ 1719" / "Bangkok Hospital hotline 1719" / "ສາຍດ່ວນໂຮງໝໍກຸງເທບ 1719" | Round 7 single form; EN / LO add "(from Thai phones)" |
| Unused sprite symbols pruned, with a test | Page weight; the test stops dead symbols coming back |
| Links with visible text have no `aria-label`; extra words in a `.visually-hidden` suffix | WCAG 2.5.3, tested for every labelled control |
| Every animation ends within 5 s; idle motions play once (scroll cue twice, heartbeat three times) | WCAG 2.2.2, tested by parsing the CSS |
| EN / LO booking, contact and privacy pages are generated by `site/i18n/build_pages.py` | One source of truth (Thai page) |
| The 404 page switches its main block by address (`/en/`, `/lo/`); header and footer stay Thai | Pages serves one 404 file; a static switch, no motion |
| Lead topics outside the contract go to the API as `other` | The contract has three topics; documented in `api/README.md` |
| Booking dates from today to 90 days ahead | No open-ended requests the clinic cannot plan |
| Lao pages name the clinic in Thai (`lang="th"`) | The clinic has no official Lao name |
| Quiz scoring rules unchanged (sha256 pinned in `tests/test_quiz.py`) | Clinical rules need the doctor's sign-off |
| English hospital site is not linked; the Thai one is, marked "(in Thai)" | No English page was confirmed |
| Hero photo caption on its own navy backing (round 8) | Contrast does not depend on the photo behind it |
| Lao address without the sub-district word "ຕາແສງເມືອງມຸກດາຫານ": one form, "35 ຖະໜົນພິທັກພະນົມເຂດ ເມືອງມຸກດາຫານ ແຂວງມຸກດາຫານ 49000 ປະເທດໄທ" (round 8) | One wording per fact; matches `docs/sources/facts.md` |
| One 404 page, `site/404.html`, for all languages; no `en/404.html` or `lo/404.html` (round 9) | Pages serves only the root 404; copies drifted |
| No calendar flip on the booking date field; the flip stays on the "นัดหมาย" tile only (round 9) | Form fields do not move |
| `python -m api set-status` refuses (exit 2) to make a booking active when its slot is full (round 9) | Staff can never overbook a slot |
| Lead ids are `L-` + 10 hex characters (round 10) | 40 bits keeps collisions negligible; docs say `L-XXXXXXXXXX` |
| Fixed bottom bars reserve `scroll-padding-bottom` (round 10) | WCAG 2.4.11: a focused field is never hidden behind the phone bar or the emergency strip |
| Footer icon links have no tooltips; their `aria-label` names them (round 11) | WCAG 1.4.13: the hover tip covered the hours line, could not be dismissed with Escape and vanished when hovered |
| Reply-language options use autonyms only (ไทย / English / ລາວ), each with its own `lang`, no bracketed glosses (round 11) | WCAG 3.1.2: one `<option>` cannot hold two languages |
| API only: rate limit 5 posts per 60 s, `Retry-After` = the window (round 12) | one window everywhere; the website does not use the API |
| Phone bar 1669 button reads "1669 ฉุกเฉิน" in shown order, no suffix (round 12) | WCAG 2.5.3 |
| Privacy notice names the right to complain to the PDPC office (round 12) | PDPA s.23(6) and s.73 |
| Privacy notice id stays `privacy-bkn-2026-12-13b` after the 14 Dec edit (round 13) | the edit only names a right the law already gives; what is collected and consented to did not change, so a new consent id would only break stored consents and the other team's accepted list |
| No consent id on the forms (round 14, T-219) | the site sends nothing; the consent box only gates opening LINE or WhatsApp, and the privacy notice says what happens after |
| The website is static only: no API client, no `fetch`, no storage, forms open LINE OA @bknmuk or WhatsApp with prefilled text (round 16) | owner's decision 14 Dec 2026: hospital security must see no server and no stored patient data; the visitor presses Send in the app |
| `api/`, `db/` stay in the repository, unused and unpublished (round 16) | owner's decision: keep the code, publish only the static files |
| The hand-off copy is built by `tools/package.py`: icons inlined per page, fonts as data URIs, folder links name `index.html` (round 16) | it must open by double-clicking on a PC (file:// blocks external `<use>`, web fonts and folder links) and drop under any path unchanged; the repository files keep the normal form |
| Root `index.html` is a link page; the site's home is `site/index.html` (round 16) | README-TH says so; the hospital places the folder where it wants |
| The 404 page finds its files from `/site/` or `/colorectal-risk-quiz/` in the address; README-TH scopes the server's 404 to those two folders (round 16) | a page served for any address cannot know its own folder otherwise; the hospital keeps its own 404 elsewhere |
| `robots.txt` matters only when the folder is a domain root; under a hospital path the noindex meta is the guard (round 16) | RFC 9309: crawlers read robots.txt only at the host root |

## 7. Report format

Score, then findings grouped P0 / P1 / P2 (file:line, rule, fix), then "waiting on the owner" (section 5 items
still open), then the checks run with their results.
