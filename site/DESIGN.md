# DESIGN.md — เว็บคลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร

> สรุปภาษาไทย: ทุกหน้าและทุกชิ้นส่วนของเว็บต้องทำตามไฟล์นี้ ใช้สี ตัวอักษร ระยะ จาก `assets/css/tokens.css`
> ห้ามใส่ค่าสีหรือขนาดตัวอักษรเองในหน้า ดูตัวอย่างจริงที่ `design-system/index.html`

Strictly follow this file for every page and component. Owner: Claude (frontend). Created in T-201.

Files:

| File | What it holds |
|---|---|
| `assets/css/tokens.css` | `@font-face`, colour, type, spacing, radius, shadow, motion tokens. The only place raw values live. |
| `assets/css/base.css` | Reset, element defaults, `.container`, `.section`, `.grid` (4 → 12 columns), helpers, skip link, `.placeholder`. |
| `assets/css/components.css` | Buttons, header, language switch, cards, service list, doctor card, notices, emergency bar, badge, form fields, consent checkbox, footer, reveal. |
| `assets/js/reveal.js` | Optional fade-in on scroll. Pages work without it. |
| `assets/js/validate.js` | Form checks that mirror `docs/openapi.yaml` (Thai messages). Also runs in Node tests. |
| `assets/js/api.js` | The only code that calls `/api/v1`; mock mode reads `site/mock/` until `window.BKN_API_BASE` is set. |
| `assets/js/forms.js` | Error summary, field errors, phone + LINE fallback, 60 s pause after 429. |
| `assets/fonts/` | Self-hosted WOFF2 (Noto Sans Thai, Noto Sans Thai Looped, Noto Sans Lao; SIL OFL 1.1, see `OFL.txt`). |
| `design-system/index.html` | Living style guide: every token and component on one page. |
| `design-system/tools/check_contrast.py` | WCAG contrast check of the token pairs; exit 1 on failure (for CI). |

Load order on every page:

```html
<link rel="preload" href="/site/assets/fonts/NotoSansThaiLooped.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site/assets/css/tokens.css">
<link rel="stylesheet" href="/site/assets/css/base.css">
<link rel="stylesheet" href="/site/assets/css/components.css">
<script src="/site/assets/js/reveal.js" defer></script>  <!-- only if the page uses .reveal -->
```

Pages use relative paths. URL layout (T-202):

```
site/index.html          landing page (Thai)
site/privacy/index.html  PDPA privacy notice (draft)
site/404.html            not-found page
site/robots.txt          Disallow all until launch
site/design-system/      style guide (noindex)
../colorectal-risk-quiz/ quiz stays at the repo root, unchanged
```
Until launch every page carries `<meta name="robots" content="noindex, nofollow">`. Remove it, add canonical/hreflang and a sitemap only when the owner approves going public and the domain is known (Q-02).

## 1. Feel and concept

- Personality: calm, precise, warm — a senior doctor explaining clearly to an older patient and their family.
- Layout concept: an editorial clinic directory. Content set as readable rows and columns on a real grid
  (service list, schedules, documents to bring), not a stack of identical centred cards.
- References (structure and restraint only, not effects): Minimal Gallery / Land-book healthcare listings for calm
  directory layouts; GOV.UK-style forms for clear labels and errors in words. Owner may send screenshots of sites he likes
  (REQUIREMENTS Q-09) and this section will be updated.

## 2. Colour tokens

Colours are taken from the existing quiz page (`colorectal-risk-quiz/`) until official brand assets are confirmed (Q-09).

| Token | Hex | Use |
|---|---|---|
| `--c-navy-900` | `#0B2A4A` | headings, primary buttons, logo mark |
| `--c-navy-700` | `#164B7A` | links, info notices |
| `--c-navy-500` | `#2F6A9E` | hover borders, icons |
| `--c-navy-200` | `#C9D7E6` | secondary text on navy panels and footer |
| `--c-navy-100` | `#EAF1F7` | tinted surface, badges |
| `--c-navy-050` | `#F4F7FA` | alternating section background |
| `--c-red-600` | `#C82835` | emergency button only |
| `--c-red-700` | `#B3202C` | error and emergency text |
| `--c-gray-900` | `#17212B` | body text |
| `--c-gray-600` | `#55667A` | secondary text |
| `--c-gray-400` | `#7D8FA1` | input borders |
| `--c-gray-200` | `#DCE5ED` | dividers, card borders |
| `--c-green-700` / `--c-amber-700` | `#197548` / `#8A5600` | success / warning text on their tints |

Rules:
- Components use the semantic roles (`--color-text`, `--color-primary`, `--color-emergency` …), never raw hex.
- Text contrast ≥ 4.5:1, UI borders ≥ 3:1. Run `python3 site/design-system/tools/check_contrast.py` after any colour change.
- Red only for emergency and errors. One accent per screen. No gradients behind text.

## 3. Typography (self-hosted)

- Body: **Noto Sans Thai Looped** 400/600 (looped Thai is easier for older readers). Latin glyphs included.
- Headings: **Noto Sans Thai** 600/700 (loopless).
- Lao: **Noto Sans Lao**, applied automatically to any element with `lang="lo"`.
- Sizes (mobile → desktop, fluid): body 18 · small 16 (minimum) · lead 19→22 · h4 20→22 · h3 22→24 · h2 28→36 · h1 34→52 px.
- Line height 1.65 body (room for Thai upper/lower marks), 1.3 headings. Reading width ≤ 38em.
- Thai headings: short lines, explicit `<br>` where needed, `text-wrap: balance`, never a break inside a word.

## 4. Spacing and layout

- 8 px base: `--space-1` 4 … `--space-10` 120 px.
- Section padding 64 px mobile → 120 px desktop (`.section`). Content max 1200 px (`.container`).
- Grid: 4 columns mobile, 12 columns from 768 px (`.grid` + `.span-*`). Use asymmetry (5 + 7) where it helps reading.
- Test widths: 360, 390, 768, 1280, 1440 px. No sideways scroll at any width.

## 5. Components

- **Buttons** (`.btn--primary`, `.btn--outline`, `.btn--emergency`): height ≥ 48 px, radius 12 px. A secondary action is a text link (`.link-arrow`), not a second pill.
- **Header** (`.site-header`): logo left; language switch, phone and LINE right; sticky. On mobile long labels hide.
- **Emergency** (`.emergency-bar`, `--fixed` on mobile): always reachable on mobile. National EMS number 1669; the clinic's own number when confirmed (Q-08).
- **Cards** (`.card`): 1 px border, 12 px radius, no heavy shadow.
- **Service list** (`.service-list`): editorial rows, whole row clickable, one-line "who it is for".
- **Doctor card** (`.doctor-card`): real photo 4:5 with consent, นพ./พญ. + name, specialty as registered with the Medical Council, languages, schedule link.
- **Notices** (`.notice--info|success|warning|danger`): icon + bold label + text; never colour alone.
- **Forms**: label above field, 18 px text, hint under label, error in words (`.field--invalid .field__error`, `aria-invalid`, `aria-describedby`).
  PDPA consent (`.check--consent`) never pre-ticked. No free-text symptom field by default.
- **Forms that send data**: error summary at top (`.error-summary`, takes focus), `[data-field]` boxes with `.field__error`,
  a `.fallback` block with phone + LINE shown on network error or 5xx (typed data kept), `.rate-limit` notice on 429.
  Never show a booking as confirmed: the API returns `pending` only.
- **Icons**: one line set (Lucide-style), 1.5 px stroke, `aria-hidden="true"`. No emoji.
- **Ink panel + task index** (`.panel-ink`, `.task-index`): one navy field per page holding "what do you need today" rows. Added in T-202.
- **Contact list** (`.contact-list`): label / value rows for phone, LINE, address, hours.
- **Draft banner** (`.draft-banner`): on pages whose text is not approved yet (privacy notice).
- **Placeholder** (`.placeholder`): marks any fact the clinic has not confirmed. A page with a `.placeholder` must not go live.

## 6. Motion

- 150–250 ms ease-out for hover and focus. Reveal (`.reveal` + `reveal.js`) at most 300 ms, once.
- All motion off under `prefers-reduced-motion`. No parallax on text, no 3D, no autoplay video with sound.

## 7. Imagery

- Real photos of the clinic and team, with written consent. No AI-generated people or rooms, no stock "smiling doctor".
- Every image has `alt`, `width` and `height`; below-the-fold images use `loading="lazy"`; home page under ~1.5 MB.
- Logos: only official files approved by the network (Q-09). Until then the header uses a neutral placeholder mark.

## 8. Voice

- Thai: polite, plain, factual. English and Lao are translated from the approved Thai and checked by a native speaker.
- Clinic name always: คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร.
- Banned in copy (Thai medical-facility advertising rules): เพียง เท่านั้น พิเศษ ฟรี ล้ำสมัย ครบวงจร เหนือกว่า สูงกว่า เก่งที่สุด กูรู;
  no superlatives, guarantees, cure claims or result promises. Prices, discounts and packages only in approved wording.
- Treat every public page as advertising: final Thai copy goes to the licensing office for approval before launch.

## 8b. Languages (T-205)

- Thai at `site/`, English at `site/en/`, Lao at `site/lo/`. Same markup and components; only text changes.
- Every page header has `.lang-switch` (ไทย / EN / ລາວ) with `aria-current="true"` on the page language.
- Lao pages: `lang="lo"` on `<html>`; the official clinic name stays in Thai script inside `lang="th"`.
- Foreign-language pages show and dial the phone in international form (`+66 96 293 2888`, `tel:+66962932888`).
- Link to a Thai-only page from another language with a short "(in Thai)" / "(ພາສາໄທ)". Today only the colorectal quiz is Thai-only.
- Inner pages (T-207): `booking/`, `contact/` and `privacy/` exist in all three languages. The Thai page is the source:
  edit it, add any new Thai text to `STRINGS` in `site/i18n/build_pages.py`, then run `python site/i18n/build_pages.py`.
  The script writes `en/<page>/` and `lo/<page>/`, takes their header and footer from that language's landing page,
  sets the switcher and `hreflang` links to the same page in each language, and stops if Thai text is left untranslated.
- Form scripts take their words from `assets/js/i18n.js` (th / en / lo, chosen by `<html lang>`), which every form page loads first.
  `api.js` sends the page language as `Accept-Language`, and in mock mode reads `mock/services.<lang>.json`.
- English and Lao text was written by Claude: a native reader should check it before launch. The translated privacy notice says the Thai notice applies.

## 9. Don't

1. No AI-template hero: pill tag + two-line headline with one coloured word + filled and outline pill buttons + stats row.
2. No made-up numbers, ratings, reviews or testimonials.
3. No decorative gradient blobs, glassmorphism or neon.
4. Not everything centred: use the grid.
5. No AI-generated or stock people.
6. No emoji as icons.
7. One radius family (6 / 12 / 20 px); not pill-shaped everything.
8. No break inside a Thai word in headings.
9. No raw hex or px font sizes in page CSS: add a token instead.
10. No fonts, scripts or trackers loaded from third-party CDNs.
