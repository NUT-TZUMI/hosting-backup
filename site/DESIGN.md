# DESIGN.md — คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร (final spec, as built in T-209, updated T-212 / T-213 / T-218 / T-217 / T-219 round 17 / T-221, last updated 20 Dec 2026)

> (T-221, 20 ธ.ค. 2569) เว็บโรงพยาบาลกรุงเทพขอนแก่นเปลี่ยนหน้าตาใหม่เป็นโทนสว่าง เว็บคลินิกจึงเปลี่ยนตาม: แถบบนสีฟ้าอ่อนพร้อมเส้นไล่สีแดงไปกรมท่า
> แถวโลโก้สีขาว เมนูพื้นสว่าง การ์ดข้อมูลสีขาวคู่ไทล์ทางลัดและรูปทีมมุมโค้ง ปุ่มแคปซูลทุกปุ่ม แผงสีขาวลอยบนพื้นเทาอ่อน
> ส่วนท้ายสีเทาอมฟ้าพร้อมภาพวาดสะพานมิตรภาพและหอแก้วมุกดาหาร แถบล่างกรมท่าเข้มกับแผงขาว "ในเครือ BDMS" แท็บลอยขอบขวา
> ข้อ 0 ด้านล่างคือสเปกปัจจุบัน ส่วนที่เขียนถึงแถบโค้งกรมท่าในข้อ 1 ถึง 10 เป็นประวัติของ T-209 ถ้าขัดกันให้ถือข้อ 0
>
> สรุปภาษาไทย (T-209): เว็บคลินิกต้องดูเป็น "ครอบครัวเดียวกัน" กับเว็บโรงพยาบาลกรุงเทพขอนแก่น คือแถบบนสีกรมท่าเข้ม (เวลาเปิด สายด่วนโรงพยาบาลกรุงเทพ 1719 ภาษา)
> แถวโลโก้สีขาวกับปุ่มโทรสีแดง แถบกรมท่าโค้งลงมา รูปจริงเป็นตัวนำ ไทล์ทางลัดซ้อนบนรอยต่อ การ์ดบริการมีไอคอน แถบส่งต่อโรงพยาบาล 1719
> แถบผู้ป่วยลาว แถบ LINE @bknmuk พร้อม QR การ์ดแผนที่ ส่วนท้ายกรมท่าพร้อมโลโก้ BKN และ BDMS ปุ่ม LINE ลอยมุมขวาล่าง
> (T-218) ทุกจุดที่มี LINE @bknmuk มี WhatsApp ของคลินิกอยู่ข้างกัน เบอร์เดียวกับโทรศัพท์ 096-293-2888 (wa.me/66962932888)
> (T-217) หน้าแรกมีส่วน "ความประทับใจของผู้รับบริการ" รีวิวจริง 5 รายการจาก Google Maps คัดลอกตามต้นฉบับ แสดงคะแนน 5.0 จาก 12 รีวิว พร้อมวันที่และลิงก์ ไม่มีรูปภาพ
> การ์ดเลื่อนด้านข้างพร้อมปุ่มก่อนหน้า/ถัดไป ไม่เลื่อนเอง ต้องผ่านการอนุมัติโฆษณาก่อนเปิดเว็บ (ข้อ 13)
> หัวข้อตัวหนาใหญ่ ลูกเล่นเคลื่อนไหว 30 แบบ (T-219 รอบ 11) ปิดทั้งหมดเมื่อผู้ใช้ตั้งค่าลดการเคลื่อนไหว เนื้อหาอ่านได้แม้ไม่มี JavaScript
> ค่าสี ตัวอักษร ระยะ ความโค้ง อยู่ใน `assets/css/tokens.css` เท่านั้น

Strictly follow this file for every page and component. It started from the design helper's spec
(kept outside this repository) and records what was built. Owner: Claude (frontend). T-201, T-209.

Files:

| File | What it holds |
|---|---|
| `assets/css/tokens.css` | `@font-face`, colour, type, spacing, radius, shadow, motion tokens. The only place raw values live. |
| `assets/css/base.css` | Reset, element defaults, `.container`, `.section`, `.grid` (4 to 12 columns), helpers, skip link. |
| `assets/css/components.css` | Shared parts every page uses: icons, buttons (`.btn--line`, `.btn--on-navy`), phone pill, utility bar, header row, menu drawer, navy band and curve, language chips, cards, notices, emergency strip, forms, footer, floating LINE button. Works without motion.css and without JS. |
| `assets/css/motion.css` | The animation library (33 `m-*` effects since T-219 round 11, see section 6). All off under `prefers-reduced-motion: reduce` and in print. |
| `assets/css/home.css` | Sections of the home page and the 404 page; loaded last so it can tune motion.css (back-to-top position). |
| `assets/js/motion.js` | Runs the `m-*` entrances (IntersectionObserver), splits titles into words, ripple, back-to-top (no count-up since T-219 round 4). Loaded in `<head>` without `defer` so hidden-before-entrance states apply before first paint; if it is missing nothing is hidden. |
| `assets/js/reviews.js` | T-217: previous / next buttons of the reviews row on the home pages (hidden without JS; no autoplay; jumps without smooth scroll under reduced motion). |
| `assets/js/reveal.js` | Sticky logo row (`.site-header.is-stuck`), menu drawer (Escape / tap outside closes, Tab stays inside while open, closes past 1024 px), floating LINE hides over the LINE band and footer, `aria-current` on the phone action bar (the old `.reveal` fade was removed in T-219 round 4). |
| `assets/icons/sprite.svg` | Font Awesome Free 6.7.2 symbols (CC BY 4.0, `assets/icons/LICENSE-icons.txt`; brands `line` and, since T-218, `whatsapp`). Use: `<svg class="icon" aria-hidden="true"><use href="assets/icons/sprite.svg#i-phone"/></svg>`. |
| `assets/img/` | Real photos (WebP, each under 120 KB), BKN and BDMS logos, LINE QR. Sources in `assets/img/SOURCES.md`. |
| `assets/fonts/` | Self-hosted WOFF2 (Noto Sans Thai, Noto Sans Thai Looped, Noto Sans Lao; SIL OFL 1.1). |
| `design-system/index.html` | Living style guide, now with the T-209 parts. |
| `tests/test_home.py`, `tests/home.page.test.js` | Checks for the home and 404 page (facts, photos, animation count, scripts in jsdom). |

Load order on the home and 404 page:

```html
<link rel="preload" href="assets/fonts/NotoSansThai.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/NotoSansThaiLooped.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/tokens.css">
<link rel="stylesheet" href="assets/css/base.css">
<link rel="stylesheet" href="assets/css/components.css">
<link rel="stylesheet" href="assets/css/motion.css">
<link rel="stylesheet" href="assets/css/home.css">      <!-- home and 404 only -->
<script src="assets/js/motion.js"></script>
<script src="assets/js/reveal.js" defer></script>
<script src="assets/js/reviews.js" defer></script>   <!-- home pages only (T-217) -->
```

Inner pages need tokens, base, components; add motion.css + motion.js for the header and footer animations and reveal.js
for the sticky row, menu and floating LINE button. Header and footer of the inner pages: the Thai pages carry their own
copy; `site/i18n/build_pages.py` copies each language's home-page header and footer into the EN / LO booking, contact and
privacy pages, one folder deeper (`./#services` becomes `../#services`). Lao pages also preload `NotoSansLao.woff2`.

Until launch every page keeps `<meta name="robots" content="noindex, nofollow">`.

---

## 0. T-221 (20 Dec 2026): the hospital's current look

The hospital redesigned bangkokhospital.com/th/khonkaen in 2026: the navy curve band is gone and the site is light, with
white cards on a near-white page. The owner asked for "style นี้" on 20 Dec 2026, so the clinic follows the new look.
This section is the current spec; where sections 1 to 10 describe the navy curve look, this section wins. Content, links,
the LINE / WhatsApp hand-off, noindex, the 33 animations and every text rule stay as they were.

### 0.1 Reference board (read in the owner's Chrome, 20 Dec 2026, desktop 1280 px)

| Seen on the hospital site | How the clinic does it |
|---|---|
| Top strip `#F5F8FF` with a 5 px rule from red to navy under it | `.utility-bar` light, `::after` with `--gradient-rule` (`--rule-h` 5 px) |
| White logo row; red phone icon with navy bold "1719" | White `.site-header__main`; `.phone-pill` white pill, gray-200 border, red icon, navy bold number |
| Light nav row, navy links, chevrons | `.header-band` on `--c-page`, navy links, red underline on hover / current |
| Hero: info card on the left (white to faint blue, 0.67 px `#E8EBF6` border, radius 16), quick tiles card under it with the first tile red, big rounded photo on the right | `.hero__side` holds `.hero__text` (`--gradient-card`) and the quick tiles; `.hero__media` rounded `--radius-lg`; desktop grid 5fr / 7fr |
| Services: title block left, icon cards right | `.services > .container` grid 4fr / 8fr, sticky title from 1024 px |
| Packages / news on a big white panel, radius about 24 | `.reviews`, `.referral`, `.line-band` sit in white panels (`--radius-lg`, gray-200 border, `--shadow-2`) |
| Cards radius 12, soft blue-tinted shadows | `.card`, `.service-card`: `--shadow-1` (rgba of navy), no grey shadows |
| Red gradient pill for the main call | `.btn--emergency` `--gradient-red`; primary buttons `--gradient-navy`; every button `--radius-pill` |
| Footer: a drawing of the region above slate columns, then a navy bottom bar with a white "MEMBER OF BDMS" panel | `assets/img/footer-mukdahan.svg` (drawn for this site: hills, the Mekong, the 2nd Friendship Bridge, Mukdahan Tower) above `--color-footer` slate `#556978`; `.site-footer__bottom` navy-950 bar; `.site-footer__member` white panel with the BDMS logo in its own colours |
| Right-edge floating tabs (↑, CHAT) | `.float-line` white side tab "แชท LINE" with the LINE glyph; `.m-back-to-top-hop` white ↑ tab above it (48 px on phones, where the phone bar carries LINE) |
| Font aktiv-grotesk-thai (Adobe, licensed) | Not copied: self-hosted Noto Sans Thai / Looped / Lao stay |

### 0.2 Tokens changed (all in `tokens.css`)

| Token | Value | Use |
|---|---|---|
| `--c-navy-950` | `#002261` | footer bottom bar |
| `--c-navy-900` | `#002D73` | headings, nav text, primary buttons, theme colour |
| `--c-navy-700` | `#0147A3` | icons, links, tile labels |
| `--c-navy-100` / `--c-sky-100` | `#E7EDFF` | tints |
| `--c-navy-050` / `--c-sky-050` | `#F5F8FF` | top strip, tinted rows |
| `--c-red-700` / `--c-red-600` / `--c-red-500` | `#96010B` / `#BE000D` / `#D40004` | call and emergency only |
| `--c-gray-900` | `#363636` | body text |
| `--c-gray-200` | `#E8EBF6` | card and panel borders |
| `--c-page` (`--color-bg`) | `#FBFBFC` | page background; `--color-surface` is white for cards and panels |
| `--c-slate-600` (`--color-footer`) | `#556978` | footer columns |
| `--gradient-rule`, `--gradient-red`, `--gradient-navy`, `--gradient-card` | as in tokens.css | the 5 px rule, the red and navy pills, the hero card |
| Type | h1 44, h2 34, h3 24, display 32 to 44 px | bigger, bolder headings like the hospital's |
| `--radius-lg` | 24 px | panels and the hero photo; cards keep 12 to 16 px |

Contrast: `design-system/tools/check_contrast.py` has the T-221 pairs (text on `--c-page`, white on slate 5.71:1, white on
navy-950 14.98:1, white on red-500 5.52:1); 44 of 44 pairs pass.

### 0.3 Phones (390 px)

Info card first (headline, LINE button, call / WhatsApp), then the tiles in one white card (2 x 2, first tile red), then the
photo (max 32vh). Panels keep side gutters. The footer drawing is shifted to show the bridge end and the tower
(`background-position: 72% bottom`). No sideways scroll, no tap target under 44 px, no text under 16 px on the TH, EN and
LO home pages and the inner pages checked on 20 Dec 2026 (form radio and check boxes are wrapped by their labels).

### 0.4 Don't (adds to section 9)

1. No navy curve bands, curve masks or curve tops: `.curve-wrap`, `.site-footer__curve`, `.referral__curve` and
   `.hero__cut` stay in the markup for now but are hidden.
2. No copying of the hospital's images, logo artwork, icons, font files or code; only layout, colour values, spacing and
   component shapes, read from the live page.
3. Gradients only from the four tokens above, never behind body text, never as blobs.
4. No raw hex outside `tokens.css` (the site tests check this).

---

## 1. Feel and concept

- Personality: the Mukdahan branch of a big, trusted hospital, with a small-town warm smile. Confident navy, clear red for
  "call now", sky-blue air, real faces of the place. Bold headings that speak first; body text that an older reader in
  Mukdahan or Savannakhet reads without glasses.
- Layout concept: "the hospital's front door, brought to Mukdahan". The curved navy header band of
  bangkokhospital.com/th/khonkaen sits on top of every page; under it, a photo-led hero, a row of quick-action tiles that
  overlap the curve (like the hospital's ค้นหาแพทย์ / ทำนัด / ติดต่อ row), then service cards with solid icons, a navy
  referral band to Bangkok Hospital Khon Kaen, a LINE band, a visit card, and the navy footer with BKN + BDMS logos.
- Signature (spend boldness here, keep the rest quiet): the curve. One curve shape is reused as the header edge, the bottom of
  the hero photo mask, the top of the referral band and the top of the footer. Same path, same depth token `--curve-h`.
  That repetition is what makes the site read as one family with the hospital site instead of a template.
- Playful layer: small "ดุ๊กดิ๊ก" motions on icons, buttons and the floating LINE button (catalogue by the motion helper,
  slots listed in section 6). Playful in motion, serious in words.

### Reference board

| Reference | Take | Do not copy |
|---|---|---|
| bangkokhospital.com/th/khonkaen (home) | Utility row: logo left; search, quick links, red phone "โทร 1719", menu (bars) right. Blue header band with a curved lower edge (`blue-header-curve.svg`, labelled "CTA Curve"). Hero banner, then "บริการของเรา" grid with "ดูทั้งหมด", "ติดต่อเรา", network link. Footer: ติดต่อเรา / พูดคุยกับเรา / ข้อเสนอแนะ / Google Maps / privacy / cookie, "MEMBER OF" + BDMS logo. | The shopping cart, currency picker and "เลือกโรงพยาบาล" drawer (we are one branch). The hero carousel (auto-rotating slides hurt older readers). Their broken links (`tel:undefined`, `privacy-policy-undefined`). |
| Hospital page for our clinic (`/content/1732869908-bkn`) | Our service names as the hospital lists them; hours, phone, 1719; the hospital's own clinic photo (`imported_5ca8c045…jpg`). | The packages and news blocks: those are hospital packages. |
| Hospital doctor profile | Info rows with a small icon each (`doctor-center.svg`, `doctor-specialty.svg`, `doctor-language.svg`): icon + label + value. Action trio นัดหมาย / โทรนัด / PDF. | Repeating the same buttons twice on one screen. |
| Hospital package page | Clear price block, "แชทผ่าน LINE" button beside the phone number, grouped lists with headings instead of tabs. | Cart and "ซื้อเลย" (no online payment on our site). |
| design-md-refs/airbnb | Photo-led trust, big rounded photo panels, one clear booking path. | Pink, Cereal type, marketplace density. |
| design-md-refs/apple | Restraint: one idea per section, generous space, large confident type. | Black hero, product-style scroll stunts. |
| ui-ux-pro-max: Medical Clinic / Senior Care rows | Trust and authority, large text, big tap targets, simple navigation, booking always one tap away. | Their palette (#0077B6): brand stays BDMS navy + red. |

---

## 2. Colour tokens

Base palette (5 named colours): **BDMS navy** `#092C74`, **BDMS red** `#B31C27`, **Sky** `#E6F2FD` / `#8CC4F0`,
**White** `#FFFFFF`, **Ink** `#14213D`. Two guests with strict jobs: **LINE green** (LINE only) and **Sun** (decoration only).

| Token | Hex | Use |
|---|---|---|
| `--c-navy-950` | `#061A47` | footer background |
| `--c-navy-900` | `#092C74` | curved header band, headings, primary buttons, solid icons |
| `--c-navy-700` | `#1F4FA3` | links, primary hover |
| `--c-navy-500` | `#3D7BD6` | hover borders, secondary icon tone (UI only) |
| `--c-navy-200` | `#C5D6F2` | secondary text on navy bands and footer |
| `--c-sky-400` | `#5AA9E6` | decoration only: curve highlight line, doodles, dots |
| `--c-sky-300` | `#8CC4F0` | decoration: second curve layer, duo-tone icon back |
| `--c-sky-200` | `#CFE6FA` | curve edge on white, card hover wash |
| `--c-sky-100` (= `--c-navy-100`) | `#E6F2FD` | icon tiles, tint cards, language chip active |
| `--c-sky-050` (= `--c-navy-050`) | `#F3F8FE` | alternating "sky" sections |
| `--c-red-600` | `#B31C27` | phone pill and phone icon (like the hospital's red phone), emergency button; one red thing per screen |
| `--c-red-700` | `#941621` | red hover, error text on tint |
| `--c-red-050` | `#FDEEEF` | emergency bar, error tint |
| `--c-line-600` | `#00873C` | LINE button fill (white text) |
| `--c-line-700` | `#006B30` | LINE hover, green text |
| `--c-line-500` | `#06C755` | LINE logo bubble only, never behind text |
| `--c-wa-600` (= `--color-wa-icon`) | `#128C7E` | T-218: WhatsApp glyph only (on white, 4.14:1 as a UI graphic); never behind text, never a button fill |
| `--c-sun-400` | `#FFC233` | sparkles, the clock icon beside the opening hours, focus ring on navy; never text |
| `--c-gray-900` | `#14213D` | body text (navy-tinted, never pure black) |
| `--c-gray-600` | `#4E5D78` | secondary text |
| `--c-gray-400` | `#7A879E` | input borders |
| `--c-gray-200` | `#DCE4F0` | dividers, card borders |
| status | green `#197548`/`#F2F8F5`, amber `#8A5600`/`#FFF7E8`, info `#1F4FA3` on `#EEF5FB` | notices |

Semantic roles (components use only these): all old `--color-*` roles kept, plus `--color-band`, `--color-band-text`,
`--color-band-muted`, `--color-footer`, `--color-accent`, `--color-line-cta(-hover)`, `--color-icon`, `--color-icon-tile`,
`--color-decor`, `--color-decor-warm`.

Contrast (WCAG 2.1, computed by `site/design-system/tools/check_contrast.py`, all pass):

| Pair | Ratio | Need |
|---|---|---|
| body `#14213D` on white / sky-050 / sky-100 | 15.97 / 14.96 / 14.06 | 4.5 |
| muted `#4E5D78` on white / sky-050 | 6.64 / 6.22 | 4.5 |
| navy-900 heading on white / sky-100 | 12.93 / 11.38 | 4.5 |
| link navy-700 on white / sky-050 / sky-100 | 7.76 / 7.27 / 6.83 | 4.5 |
| white on navy-900 (header band, primary button) | 12.93 | 4.5 |
| white on navy-950 (footer) | 16.85 | 4.5 |
| navy-200 on navy-900 / navy-950 | 8.79 / 11.45 | 4.5 |
| white on red-600 (phone pill, emergency) | 6.75 | 4.5 |
| red-600 text on white | 6.75 | 4.5 |
| red-700 on red-050 (emergency bar) | 7.79 | 4.5 |
| white on LINE green `#00873C` | 4.63 | 4.5 |
| WhatsApp button: navy-900 text on white / on sky-050 (hover) | 12.93 / 12.11 | 4.5 |
| WhatsApp glyph `#128C7E` on white | 4.14 | 3.0 |
| LINE text `#006B30` on white | 6.68 | 4.5 |
| navy on sun sticker | 8.01 | 4.5 |
| navy-500 icon/border on white | 4.20 | 3.0 |
| gray-400 input border on white | 3.63 | 3.0 |
| focus `#1D6FD1` on white | 4.95 | 3.0 |
| sky-300 / sun on navy (decor, large) | 6.94 / 8.01 | 3.0 |

Rules:
- Red is for "call" and "emergency" and errors only. One red element per screen (header phone pill counts).
- LINE green appears only on things that open LINE @bknmuk.
- WhatsApp (T-218): the button `.btn--wa` is white with navy text and a navy-500 border; the WhatsApp colour is on the glyph
  only. The only WhatsApp address anywhere is `https://wa.me/66962932888` (the clinic phone 096-293-2888).
- Sky colours are backgrounds and decoration, never text.
- No gradient behind text. The one allowed gradient: a 2-stop navy-900 to navy-700 inside the header band, top to bottom,
  under white text (both stops pass 4.5:1).

---

## 3. Typography (self-hosted, already in `assets/fonts/`)

| Role | Family | Weight | Size mobile / desktop | Line height |
|---|---|---|---|---|
| Display (hero headline only) | Noto Sans Thai | 700 (`--fw-heavy`) | 40 / 72 px (`--fs-display`) | 1.22 |
| h1 (inner pages) | Noto Sans Thai | 700 | 36 / 60 px | 1.3 |
| h2 (section) | Noto Sans Thai | 700 | 30 / 46 px | 1.3 |
| h3 (card title) | Noto Sans Thai | 700 | 22 / 28 px | 1.3 |
| h4 | Noto Sans Thai | 700 | 20 / 24 px | 1.3 |
| Kicker (one short line above an h2, optional) | Noto Sans Thai | 700, navy-700 | 17 / 20 px | 1.3 |
| Lead | Noto Sans Thai Looped | 400 | 19 / 23 px | 1.65 |
| Body | Noto Sans Thai Looped | 400, 600 for emphasis | 18 / 18 px | 1.65 |
| Small (captions, legal) | Noto Sans Thai Looped | 400 | 16 px minimum | 1.6 |
| Buttons | Noto Sans Thai | 700 | 18 px | 1.3 |
| Lao (`lang="lo"`) | Noto Sans Lao | same weights | same sizes | 1.75 body |

- Bold BDMS tone = heavy, large, navy, left-aligned, short lines. Headings say something concrete
  ("เปิดทุกวัน 08.00–20.00 น."), not slogans.
- Weight: the WOFF2 subsets are variable 400–700, so `--fw-heavy` is 700 (T-219 round 4; it asked for 800 and drew 700). To get real 800, re-subset
  `NotoSansThai[wdth,wght].ttf` (github.com/notofonts/thai, OFL) to Thai + Basic Latin + punctuation with wght 400–800,
  keep the file name, change the `@font-face` range in `tokens.css` to `400 800` and `--fw-heavy` to 800. Add `font-synthesis: none` in base.css
  so no browser fakes a bold.
- Thai headings: explicit `<br>` at word boundaries plus `text-wrap: balance`; never break inside a word; no letter-spacing
  on Thai; no italics anywhere; no ALL-CAPS labels (English pages use sentence case).
- Numbers that matter (phone, hours, 1719, 1669) are set in the heading face at 700 so they read as headings.
- English pages use the same families (both subsets carry Basic Latin). Lao blocks get `lang="lo"` and `--font-lao`.

---

## 4. Spacing and layout grid

- 8 px base: `--space-1` 4 ... `--space-10` 120 px. Section padding `--section-pad` 64 px mobile to 120 px desktop.
- Text container `--container` 1216 px. (T-219: the one photo band shows its 1000 px photo at no more than its natural size, centred on the navy band; the old `--container-wide` token is gone.)
- Grid: 4 columns under 768 px, 12 columns from 768 px; gutter 16 to 32 px (`--gutter`).
- Rhythm by section type (so pages are not a stack of identical blocks):
  1. Navy curved band (header, referral band, footer): white text, curve edge `--curve-h` 28 to 72 px.
  2. White section with photo split 6 + 6 or 7 + 5.
  3. Sky section (`--color-bg-alt`) with cards.
  Never two sky sections in a row; never two navy bands in a row.
- Alignment: left-aligned text everywhere; centred only for the 404 number and the LINE QR caption.
- Breakpoints to test: 360, 390, 768, 1024, 1280, 1440 px. No sideways scroll. Tap targets 48 px (`--tap`).
- Mobile bottom area holds the emergency strip; the floating LINE button sits `--float-offset` above it.

---

## 5. Components

### 5.1 Header with curve (`.site-header`, `.utility-bar`, `.site-header__main`, `.header-band`, `.curve`)
- Row 1, white, 72 px (60 px after scroll, `--header-h-compact`): logo pair left (Bangkok Hospital Khon Kaen logo first, thin
  vertical rule, then clinic name lockup; both marks the same height, transparent background, never a white box).
  Right: language chips ไทย / EN / ລາວ (`--radius-pill`, active chip sky-100 + navy text), red phone pill
  "โทร 096-293-2888" (red phone icon like the hospital's `phone-solid-red`, white text on red-600), menu button (bars icon)
  under 1024 px.
- Row 2, navy band: quick links as icon + label buttons in white: นัดหมาย, บริการ, ผู้ป่วยจาก สปป.ลาว, ติดต่อ / แผนที่.
  On desktop they sit in the band; on mobile the band shows only the curve and the page title, and the links move into the
  menu drawer.
- The band ends in the curve: an inline SVG at the band's bottom, `preserveAspectRatio="none"`, height `--curve-h`,
  `fill: var(--color-band)`, with a 2 px `--c-sky-300` highlight stroke following the same path. Path (viewBox 0 0 1440 80):
  `M0 0H1440V24C1140 74 300 74 0 24Z` (shallow downward smile). Redraw it; do not hotlink the hospital's SVG.
- Sticky: row 1 only. The band scrolls away.
- Menu drawer (mobile): full-height sheet from the right, white, links 56 px tall with icons, the phone pill, LINE button and
  (T-218) the white WhatsApp button at the bottom, close button 48 px. Focus is trapped and returned.
- As built (T-213, `reveal.js`): `<details>` so it opens without JS; the menu button reports `aria-expanded`; while open, Tab and
  Shift+Tab loop between the menu button and the panel links; Escape closes and puts focus back on the menu button; a tap
  outside or on a link closes it; it also closes when the window grows past 1024 px (the button disappears there). On phones the
  panel keeps its last link above the action bar (5.9b).

### 5.2 Hero with real photo (`.hero`)
- Desktop: 12-col grid, text 6 cols left, photo 6 cols right bleeding to the container edge; photo panel `--radius-lg` with the
  curve cut into its bottom edge (CSS `mask` or SVG `clipPath` using the same path). Mobile: photo first (16:10), text below.
- Text: display headline (2 to 3 short lines), one primary action (LINE, green) with the contact line under it, one lead
  sentence, then the open line with a still clock icon ("เปิดทุกวัน 08.00–20.00 น."; no dot since T-219 round 4).
- No pill tag above the headline, no stats row, no outline-pill twin button.
- As built (T-212, "cinematic"): the hero is a navy stage (`.hero--cinema .hero__stage`): one linear gradient navy-950 -> navy-900
  (-> a touch of navy-700 at the far bottom), no blobs, no glass, no blur. The header curve sits on navy-950 on the home page
  (`body.page-home`), so the header band and the hero read as one stage. White display headline, sky-300 kicker with a sun rule,
  navy-200 lead, (T-219) one white contact line under the LINE button, "โทร หรือ WhatsApp 096-293-2888" / "Call or WhatsApp
  +66 96 293 2888" / "ໂທ ຫຼື WhatsApp +66 96 293 2888", where "โทร" (tel:) and "WhatsApp" (wa.me) are two underlined 48 px links
  (`.hero__contact`; T-218 had a separate phone line and WhatsApp line), an open pill (white 10 % fill + 20 % border). Photo: the clinic team in front of
  the clinic (`team-clinic-front.webp`, 60 KB, staff only), in a `figure` with a small caption "ทีมงานของคลินิก" and a navy fade
  at its bottom (and at its left edge on desktop, where it bleeds to the container edge, 5 + 7 columns). The stage ends in the
  signature curve, filled with the services sky and traced with a sky line; the 4 quick tiles rise 32 px (96 px on desktop)
  onto the stage. Phones: headline, LINE button and phone link first, the photo after them (max 30 vh); 640-1023 px photo first.

### 5.3 Quick-action tiles (`.quick-tiles`)
- 4 tiles that overlap the curve by half their height (negative margin = `--curve-h`), white, `--radius`, `--shadow-2`,
  icon in a 56 px sky-100 circle tile + label 20 px bold navy. Mirrors the hospital's ค้นหาแพทย์ / ทำนัด / ติดต่อ row.
- Tiles: นัดหมาย (booking page; T-219 round 6, was "นัดหมายทาง LINE", a second LINE button right under the hero's), โทรคลินิก,
  เส้นทางมาคลินิก, ผู้ป่วยจาก สปป.ลาว. 2 x 2 on mobile, 4 in a row from 768 px. The phone number in the call tile never
  breaks (`.tile__hint--phone`, nowrap; 14 px and 12 px tile padding under 360 px so "+66 96 293 2888" fits at 320 px).

### 5.4 Service cards with icon (`.service-card`)
- White card, 1 px `--color-line`, `--radius`, padding 24 px; icon tile 56 px (`--color-icon-tile` circle, navy solid icon
  28 px); h3 name; one line who it is for; whole card is one link (LINE or the service's info). As built (T-212): each clinic
  service card opens the booking page with that service chosen, `booking/?service=ID` (the en / lo home pages link their own
  `en/booking/`, `lo/booking/`): general, checkup, vaccine, consult, telemedicine, anti-ageing, insurance-claim, referral (the
  same IDs as the booking page's choices). T-219 round 5: the cards are exactly the rows of the clinic table in
  `docs/sources/facts.md` (9, the emergency card included; `site/tests/test_facts.py`); the separate lab-test card and booking
  choice are gone, and the referral service has its own card. T-219 round 6: one name per language for it on the card, the
  booking choice, the menus and the band heading: "ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น" / "Referral to Bangkok Hospital Khon Kaen" /
  "ສົ່ງຕໍ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ" (the card's line still names the sourced Referral Center work). A card has a line under its
  name only when it adds sourced words: telemedicine "พบแพทย์ผ่านวิดีโอที่คลินิก" / "See a doctor by video at the clinic." /
  "ພົບທ່ານໝໍຜ່ານວິດີໂອທີ່ຄລີນິກ.", anti-ageing (preventive care), fax claim in the source's words ("แฟกซ์เคลมได้ที่คลินิก
  ไม่ต้องสำรองจ่ายล่วงหน้า (ขึ้นอยู่กับเงื่อนไขของกรมธรรม์)" / "Fax claims at the clinic, with no upfront payment (subject
  to your policy terms)."), referral, emergency; general, check-up, vaccine and consultation have none. The emergency card's link name ends with a hidden " (โทร 1669)" / " (call 1669)" /
  " (ໂທ 1669)", as the other cards end with "(นัดบริการนี้)". Visible arrow "นัดบริการนี้" / "Book this service" / "ນັດບໍລິການນີ້", and the link name ends
  with the same words for screen readers. The emergency card still calls 1669. LINE stays one tap away in the services lead,
  hero, Lao band, LINE band, footer and the phone action bar. Hover: lift `--lift`,
  `--shadow-lift`, border navy-500, icon plays its slot animation.
- Grid: 1 column under 480 px, 2 columns to 1024 px, 3 columns above. The first card (ตรวจรักษาโรคทั่วไป) spans 2 columns on
  desktop with a photo, so the grid is not identical cards.
- Only services the Mukdahan clinic provides (from the hospital clinic page and the clinic knowledge base). Hospital-only
  services appear only in the referral band.

### 5.5 Referral band "ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น" (`.referral`, `.hotline`)
- Navy band with the curve on top (flipped path), white h2, one sentence on how the clinic coordinates referral to Bangkok
  Hospital Khon Kaen (ศูนย์รับส่งผู้ป่วย / Referral Center is listed as a clinic service on the hospital page), hotline 1719 set
  large in the heading face, a white outline button "เว็บไซต์โรงพยาบาลกรุงเทพขอนแก่น" (opens bangkokhospital.com/th/khonkaen),
  and a photo of the hospital (from the hospital website) in a `--radius-lg` panel. Icons: hospital, truck-medical.
- Desktop 7 + 5; mobile stacked, photo last.

### 5.6 LINE CTA band (`.line-band`)
- Sky-050 section. Left: h2 "แชท LINE @bknmuk" / "Chat on LINE @bknmuk" / "ແຊັດ LINE @bknmuk" (T-219 round 6, was "ทัก"),
  3 short rows with check icons for what you can do in LINE (ask, book a time, ask prices), the green LINE button (LINE logo +
  "เพิ่มเพื่อน LINE @bknmuk" / "Add @bknmuk on LINE" / "ເພີ່ມໝູ່ LINE @bknmuk", the one add-friend wording on every page and
  the quiz). As built the QR card is on the left and the text on the right, so the band does not repeat the referral band's text-left split. QR card (768 px and up): QR code for `https://line.me/R/ti/p/@bknmuk` (as built: the repo's own `line-oa-qr.png`, self-hosted), 200 px, white card, caption "สแกนด้วยมือถือ".
- T-219: no "@bknmuk" chat bubble with typing dots above the heading (it looked like a live chat that is not there), no
  yellow sticker on the QR card and no tilt on hover; the card is still and plain.
- Only @bknmuk. Never the old personal link.

### 5.7 Visit / map card (`.visit-card`)
- White card `--radius-lg`, split: photo left (as built: the clinic's entrance door with its logo, because the clinic front is the hero photo) (from the clinic Facebook page or the hospital clinic page), info
  right as hospital-style info rows (icon + label + value): location-dot ที่อยู่, clock เวลาทำการ, phone โทร, LINE, and (T-218)
  WhatsApp (096-293-2888 on the Thai page, +66 96 293 2888 on EN / LO).
  Button "เปิดใน Google Maps" (opens https://maps.app.goo.gl/CEeWfKvtxEbkavT38). No embedded Google Map iframe (no
  third-party load at runtime).
- As built: the what-to-bring list is left out (no source). A booking notice sits under the card: "นัดหมาย หรือ
  ฝากให้คลินิกติดต่อกลับ" / "Book an appointment or ask the clinic to contact you." (T-219 round 6: no claim that booking
  shortens the wait, no source for it).

### 5.8 Footer with BKN + BDMS logos (`.site-footer`)
- Navy-950, curve on top. Column 1: logo pair in white versions, clinic name, "ในเครือโรงพยาบาลกรุงเทพขอนแก่น", address. Column 2: ติดต่อ (phone, 1719, LINE,
  WhatsApp (T-218), map); the icon row is Facebook, LINE, WhatsApp, Maps. Column 3: links (นัดหมาย, ฝากให้คลินิกติดต่อกลับ, Savannakhet guide, ประกาศความเป็นส่วนตัว). Bottom row: "Member of" + BDMS logo
  (white), copyright line. Text white / navy-200. T-219 round 4: "Member of BDMS" appears once (the bottom row; the column-1 line
  no longer repeats it) and the Facebook link once (the icon row; it left the links column). The footer is the same on every
  page of a language (`site/tests/test_polish.py` checks it; EN / LO inner pages copy it from `en/index.html` / `lo/index.html`).

### 5.9 Floating LINE button (`.float-line`)
- Like the hospital's floating chat button. Fixed bottom-right, `--float-offset` inset; on mobile it sits above the emergency
  strip (`bottom: calc(strip height + offset + safe-area)`).
- Desktop: pill `--radius-pill`, LINE green `--c-line-600`, LINE logo + "แชท LINE", 56 px tall, `--shadow-float`.
  Mobile: 60 px circle, logo only; the "แชท LINE" text is visually hidden there (not removed), followed by a visually hidden " @bknmuk ของคลินิก" suffix, so the accessible name starts with the desktop label (no aria-label, WCAG 2.5.3).
- Hidden while the LINE band or the footer is in view (no duplicate CTA on screen). Animation slots: `float-line-enter`,
  `float-line-nudge`.
- T-213: hidden on phones (under 768 px) wherever the phone action bar exists (`.mobile-bar ~ .float-line`), because on a
  390 px screen the circle sat on top of service text and the bar already has LINE. Still shown from 768 px up.

### 5.9b Phone action bar (`.mobile-bar`, T-213, chat sheet T-218)
- Under 768 px, a white bar fixed to the bottom with 4 equal buttons, each 68 px tall (`--mbar-h`, plus the safe-area inset
  under it): นัดหมาย (booking page), โทร (096-293-2888; +66 on en / lo), แชท / Chat / ແຊັດ (LINE + WhatsApp, see below), and a
  red 1669 button ("1669" over "ฉุกเฉิน", white on red-600, read as "1669 ฉุกเฉิน" in shown order with no hidden suffix, round 12).
  Labels 16 px bold (15 px under 360 px); the phone number and "LINE หรือ WhatsApp" are in visually-hidden text so every button
  has a full name.
- T-218 chat button: five buttons do not fit a 320 px phone with visible labels ("WhatsApp" and "Emergency" need about 80 px
  each; five columns give 64 px), so LINE and WhatsApp share one button. It is a `<details class="mobile-bar__chat">`: the
  `summary` is the bar button (comment-dots icon), and a small white sheet opens above the bar with two full-width 48 px
  buttons, "แชท LINE @bknmuk" (green) and "แชท WhatsApp" (white, navy text, WhatsApp glyph). It opens without JavaScript and
  with Enter / Space; `reveal.js` adds `aria-expanded`, Escape (focus back on the chat button) and closing on a tap outside or
  on one of its links. 4 columns stay at 80 px or more at 320 px. The sheet's button colours are set with two classes
  (`.mobile-bar__sheet .btn--wa`) so the footer's `.site-footer a { color: white }` cannot turn them white. `aria-current="page"` marks the button of the page you are on.
- It lives inside the shared footer (before the floating LINE button), so `build_pages.py` copies it into every en / lo inner
  page; the `<nav>` stays in the footer's flow as a spacer and only its list is fixed, so nothing is covered at the end of the
  page.
- Emergency: 1669 is always one tap away in the bar. Where the bar exists the emergency strip stops being fixed on phones and
  sits in the page above the footer, as on desktop (`body:has(.mobile-bar)`); browsers without `:has` keep the fixed strip
  under the bar, which then covers it, and 1669 is still in the bar. Back-to-top sits above the bar
  (`bottom: calc(var(--mbar-h) + ...)`). The open menu drawer lies above the bar.
- 768-1023 px keep the T-209 behaviour: fixed emergency strip with the floating LINE circle above it.

### 5.10 Kept components (restyle only)
Buttons (`.btn--primary` navy, `.btn--line` new, `.btn--wa` white with navy text and WhatsApp glyph (T-218), `.btn--emergency` red, `.btn--outline` and `.btn--on-navy`), `.link-arrow`
(arrow drawn as an icon, not a typed "→"), notices, emergency bar, forms, error summary, fallback, rate-limit notice,
badge. (T-219: the unused draft banner, contact list, doctor card, service list, task index and ink panel were removed.) Button radius `--radius` 16 px; only the floating button, phone pill and
language chips are pills.

### 5.11 Icons
- Font Awesome **Free** 6 (solid style, matching the hospital's solid FA Pro set), as an SVG sprite in
  `assets/icons/sprite.svg` (self-hosted, no icon font, no CDN). Licence: CC BY 4.0 for icons, keep the attribution
  comment in the sprite file. LINE logo from FA Free brands (`line`); WhatsApp glyph from FA Free brands (`whatsapp`, T-218),
  noted in `LICENSE-icons.txt`; brand logos only mark links to that service.
- Sizes: 20 px in buttons, 24 px in info rows, 28 px in tiles. `fill: currentColor`, `aria-hidden="true"`; the label carries
  the meaning.
- Mapping from the hospital set: `phone-solid-red` -> `phone` in red; `magnifying-glass-solid` -> `magnifying-glass`;
  `bars-regular` -> `bars`; `caret-right-solid` -> `caret-right`; `doctor-center/specialty/language` -> `hospital`,
  `stethoscope`, `language`.
- Service icons as built (only icons in the sprite): ตรวจรักษาโรคทั่วไป `stethoscope`; ตรวจสุขภาพ `heart-pulse`; วัคซีน `syringe`;
  บริการให้คำปรึกษา `user-doctor`; ศูนย์รับส่งผู้ป่วย `hospital`; บริการ Telemedicine `mobile-screen`; เวชศาสตร์ชะลอวัย `shield-heart`;
  แฟกซ์เคลมประกัน `file-medical`; อุบัติเหตุฉุกเฉิน `kit-medical` (red tile, calls 1669); referral band `truck-medical` / `hospital`;
  แบบประเมินมะเร็งลำไส้ `notes-medical`. Info rows: `location-dot`, a drawn clock (for `m-clock-tick`), `phone`, `line`, `language`,
  `bridge`, `money-bill`.


### 5.12 Patient impressions (`.reviews`, `.review-card`, T-217)
- White section right after the services sky and before the first-aid photo band (sky -> white -> photo, so no two sky
  sections touch). `id="reviews"` on all three home pages.
- Head: h2 "ความประทับใจของผู้รับบริการ" / "What patients say" / "ຄວາມປະທັບໃຈຂອງຜູ້ມາໃຊ້ບໍລິການ"; the rating line "5.0 ★★★★★ เฉลี่ยจาก 12 รีวิวบน
  Google Maps (ข้อมูล ณ 13 ธ.ค. 2569)" (EN "average of 12 Google Maps reviews (as of December 13, 2026)" since T-219, LO "13 ທັນວາ 2026", AD like the Lao guide). The stars are
  decorative (`aria-hidden`, amber-700, 6.16:1); screen readers get "คะแนน 5.0 จาก 5" / "Rated 5.0 out of 5" / "ຄະແນນ 5.0 ຈາກ 5".
  Link "อ่านรีวิวทั้งหมดบน Google Maps" to the clinic listing (`rel="noopener"`, same tab). Under the row, one line:
  "ความเห็นจากผู้รับบริการแต่ละราย ประสบการณ์ของแต่ละคนอาจแตกต่างกัน".
- 5 cards, quotes copied as written from the listing (`docs/sources/reviews.md` holds the source, the date read, the left-out
  reviews and the advertising rules). Each card: big sky quote mark, the quote, an initial in a sky circle, "คุณ ป." and
  "รีวิวบน Google Maps". No date on the card, no reviewer name, photo or profile link, no images anywhere in the section.
  EN / LO cards show a plain translation; one line under the rating says "Translated from Thai reviews." / "ແປຈາກຣີວິວພາສາໄທ."
  (T-219 round 4: once, not on every card) (the Lao page keeps no Thai
  script except the clinic name, so the Thai original is not repeated there or on the English page; the link leads to it).
- Sliding row: `.reviews__viewport` (`role="region"`, `aria-label`, `tabindex="0"`, so arrow keys scroll it) holds a flex
  `ul` with CSS scroll snap. 85 % wide cards on phones (the next one peeks), 2 from 640 px, 3 from 1024 px; no page overflow at
  320 px. Previous / next buttons (48 px circles, `aria-label`, `aria-controls="reviews-viewport"`) are `hidden` in the HTML and
  shown by `reviews.js`; at the row ends they get `aria-disabled="true"` (they stay focusable). No autoplay. Without JS the row
  still scrolls sideways.
- Motion: h2 `m-title-rise`, rating `m-fade-up`, cards `m-stagger` (slide in one after another), buttons `m-jelly`; smooth scroll
  only under `prefers-reduced-motion: no-preference`.
- Tests: `tests/test_reviews.py`, `tests/reviews.page.test.js`.

---

## 6. Motion

Principles (the catalogue of 30 to 48 named animations is written by the motion helper; this section is the law it follows):

1. Playful in motion, calm in reading. Motion lives on icons, buttons, tiles, stickers and the floating button, never on body
   text or headings while they are being read.
2. One orchestrated entrance per page (`hero-*` slots: curve draws, headline pops line by line, tiles drop in with
   `--stagger`). Everything else answers the person: hover, tap, focus, scroll into view, form result.
3. Durations: hover/press 150 to 220 ms; "pop" and wiggle 420 to 640 ms with `--ease-spring` / `--ease-bounce`; nothing
   over 800 ms except the one-time curve draw.
4. Only `transform` and `opacity` (plus SVG stroke-dashoffset for the curve). No layout-shifting animation, no scroll-jacking,
   no parallax on text, no 3D, no autoplay video.
5. Idle motions that start by themselves: at most 2 on screen, and each ends within 5 s (duration x runs + delay, WCAG 2.2.2,
   checked by `site/tests/test_motion_time.py`), then still. No `infinite` anywhere.
6. `prefers-reduced-motion: reduce`: tokens drop to 0 ms (in `tokens.css`); the catalogue must also remove transforms so
   elements simply appear. Content never depends on motion.
7. Slot names: `area-element-verb` in kebab case (e.g. `hero-title-pop`, `card-hover-wiggle`). `page-plan.md` names the slot
   for every section; the motion helper fills each slot with one animation from the catalogue.

Slots named in the original `page-plan.md` (the first plan, kept for the record; section "Animations in use" below is what is
built). Struck slots have no motion now: removed on purpose or never built (round 11 check against `motion.css` and the HTML):
`header-curve-draw`, `header-phone-ring`, `header-shrink`, `lang-chip-press`, `menu-drawer-slide`, `hero-title-pop`,
`hero-photo-reveal`, ~~`hero-open-dot-pulse`~~ (read as "open now" at any hour), `hero-cta-bounce`, `tile-drop-in`,
`tile-icon-wiggle`, ~~`tile-press-squish`~~ (never built; tiles lift and glow instead), `section-kicker-slide`, `card-rise-in`,
`card-hover-wiggle`, `card-icon-spin-pop`, ~~`referral-curve-wave`~~ (the referral curve is still), `referral-ambulance-drive`,
`referral-number-pop`, ~~`line-band-bubble-pop`~~ (fake typing bubble removed), ~~`line-qr-shine`~~ (the QR card is still),
`line-check-tick`, `visit-pin-drop`, `visit-clock-tick`, `footer-logo-fade`, `float-line-enter`, `float-line-nudge`,
`float-line-hide`, `emergency-bar-slide-up`, `btn-press`, `link-arrow-nudge`, `form-step-slide`, `form-field-shake`,
~~`form-success-confetti-soft`~~ (no celebration for a request that is still pending), ~~`form-check-tick`~~ (`m-check-draw`
removed), `notice-pop`, `lao-doodle-wave` (sky doodle; no national flags as icons), `404-number-wobble`, `404-curve-sway`,
~~`privacy-toc-highlight`~~ (the privacy page has no table of contents).

### Animations in use (T-209, checked again in T-212 / T-213)

**30** distinct animations after T-219 round 11 (T-212 / T-213 / T-217 added or dropped none; round 4 dropped `m-blink-dot` and `m-count-up`; round 11 dropped `m-tooltip-pop` (WCAG 1.4.13: the footer icon tips covered the hours line, could not be dismissed with Escape and vanished when hovered; the icons' `aria-label` names them); T-219 dropped `m-card-tilt`, `m-typing-dots` and,
on these pages, `m-line-bubble`, which removed the LINE band's fake typing bubble, its sticker and the card tilt; the phone action bar has no motion so
it is always there). 30 distinct classes from `motion.css` on the home pages (TH / EN / LO), the 404 page and the shared header and footer
(allowed: 30 to 48; the owner's floor of 30 is met). Checked by `tests/test_home.py`, which also checks that this file and `STATUS.md` state the same count. Every one is off under `prefers-reduced-motion: reduce` (motion.css block D,
plus motion.js does not split titles, count, ripple or squish), and entrance states only hide content under `html.m-js`, which
motion.js sets, so the page reads fully without JS. Every motion that starts by itself ends within 5 s (T-219 round 7, WCAG 2.2.2), set in `motion.css`.

| # | Class | Where it is used | Trigger |
|---|---|---|---|
| 1 | `m-fade-up` | Reviews rating line (T-217), hero kicker and lead, section leads, photo-band caption, Lao kicker, visit card, footer logo, emergency strip (slides up) | Scroll, once |
| 2 | `m-pop-in` | Service cards (each `li`), visit notice, floating LINE button, 404 number | Scroll, once |
| 3 | `m-title-rise` | Hero h1, h2 of services / reviews (T-217) / referral / LINE band / visit, 404 h1 (word chunks, never inside a Thai word) | Scroll, once |
| 4 | `m-stagger` | Review cards (T-217), header band links, quick tiles, referral list, Lao info rows, LINE check list, footer lists | Scroll, once |
| 5 | `m-curve-wave` | The navy header curve; the sky line under 404 | Load, once |
| 6 | `m-photo-kenburns` | Hero team photo (T-212), visit card door photo | Scroll, once + hover |
| 7 | `m-photo-reveal-mask` | Feature service card photo (reception), hospital photo in the referral band | Scroll, once |
| 8 | `m-wave-hand` | Hand icon in the "patients from Laos" heading | Scroll, once + hover |
| 9 | `m-float` | Mekong doodle in the Lao band; map icon on 404 | Once, 3.2 s |
| 10 | `m-scroll-cue` | White chevron at the bottom of the navy hero stage, above the tile row (desktop) | Twice, 3.6 s |
| 11 | `m-bounce-icon` | Service icons (consult, telemedicine, anti-ageing, fax claim, referral center, emergency), language tile, ambulance icon in the referral band, quiz row | Scroll, once + hover |
| 12 | `m-heartbeat` | Health check-up icon | 3 runs, 4.2 s |
| 13 | `m-stethoscope-swing` | General care icon (feature card) | Scroll, once + hover |
| 14 | `m-syringe-tap` | Vaccine icon | Scroll, once + hover |
| 15 | `m-wiggle-hover` | Map tile icon, footer icon links (Facebook, LINE, WhatsApp, Maps; no tooltip since round 11) | Hover / focus |
| 16 | `m-hover-lift` | Quick tiles, service cards, quiz row | Hover / focus inside |
| 17 | ~~`m-card-tilt`~~ | Removed in T-219 (LINE QR card is still) | - |
| 18 | `m-underline-draw` | Header band links (sun-yellow bar), footer links | Hover / focus |
| 19 | `m-arrow-nudge` | "นัดบริการนี้" arrows on service cards (T-212; was "ทัก LINE"), quiz row | Once, 3 s |
| 20 | `m-shine` | "เปิดใน Google Maps", hospital website button, 404 home button | Hover / focus |
| 21 | `m-jelly` | Review previous / next buttons (T-217), header phone pill, LINE buttons, emergency call button, floating LINE | Tap |
| 22 | `m-ripple` | Hero LINE button, LINE band button, 404 LINE button | Tap |
| 23 | `m-line-bubble` | T-219: only the LINE send buttons of the booking and contact pages (not counted here); the LINE band bubble is gone | Scroll, once + hover |
| 24 | ~~`m-typing-dots`~~ | Removed in T-219 with the bubble (it suggested someone was typing) | - |
| 25 | `m-phone-ring` | Phone icons: header pill, hero "Call" link (`--loop`: once more after 1 s, 5 s in all), call tile, visit card, 404 | Scroll, once + hover |
| 26 | `m-map-pin-drop` | Address pin in the visit card | Scroll, once |
| 27 | `m-clock-tick` | Opening-hours clock in the visit card | Scroll, once + hover |
| 28 | ~~`m-blink-dot`~~ | Removed in T-219 round 4: a blinking dot beside the hours read as "open now" at any hour. A still sun-coloured clock icon (`#i-clock`) sits beside "เปิดทุกวัน 08.00–20.00 น." instead | - |
| 29 | `m-calendar-flip` | "นัดหมาย" tile icon only (round 9: not on the booking date field, so the form does not move) | Scroll, once + hover |
| 30 | `m-focus-glow` | Quick tiles (keyboard focus) | Focus |
| 31 | ~~`m-count-up`~~ | Removed in T-219 round 4: counting "20 minutes" up from 0 showed wrong travel times mid-count (home visit card and the Savannakhet guides). The number is plain text | - |
| 32 | `m-badge-pulse` | Hotline 1719 card in the referral band | Once, 2.6 s |
| 33 | ~~`m-tooltip-pop`~~ | Removed in T-219 round 11 (WCAG 1.4.13): the tip covered the footer hours, could not be dismissed with Escape and vanished when hovered. The footer icon links keep their `aria-label` | - |
| 34 | `m-sticker-peel` | 404 sticker (T-219: the QR card sticker is gone) | Scroll, once + hover |
| 35 | `m-lang-switch-flip` | Wrapper of the language chips (ไทย / EN / ລາວ) | Load, once + hover |
| 36 | `m-back-to-top-hop` | Back-to-top button, bottom-left on home pages (the floating LINE button owns bottom-right) | Scroll + hover |

Total: **30** distinct animations (allowed 30 to 48; since round 11 the test regex in `tests/test_home.py` reads every class
selector in `motion.css`, so `m-ripple`, which only appears inside selector lists, is counted too). Used only on the form pages: `m-progress-steps`, `m-shake-error`,
`m-line-bubble`. Removed from `motion.css` in T-219 because no page used them: `m-card-tilt`, `m-typing-dots`, `m-skeleton-shimmer`,
`m-toggle-squish`, `m-check-draw`, `m-confetti-mini`; in round 4 `m-blink-dot` and `m-count-up`; in round 11 `m-tooltip-pop`
(the library now has 33 effects).

Own CSS motion outside the library (also off under reduced motion): header row drop-in when it sticks (`header-drop`), menu drawer
slide (`drawer-in`), floating LINE hide/show transition, and (T-217) smooth scrolling of the reviews row (`scroll-behavior` /
`behavior: "smooth"`, off under reduced motion).

---

## 7. Imagery (real photos only, from the 3 sources)

Sources allowed (the owner's instruction of 13 Dec 2026, see `assets/img/SOURCES.md`): bangkokhospital.com/th/khonkaen pages; the clinic Facebook page (id 61561921286725); the
Bangkok Hospital Khon Kaen Facebook page. Download, compress to WebP (and JPEG fallback), self-host in `assets/img/`.

Choose photos that show:
1. The Mukdahan clinic front / signage (hero, visit card).
2. Staff at work at the clinic: reception, nurse with vaccine tray, doctor at desk (service cards, LINE band).
3. Community work by the clinic team: health checks and first-aid units at events (optional strip; groups, no patient close-ups).
4. Bangkok Hospital Khon Kaen building / ambulance (referral band).

Rules:
- No photo where a patient's face is clear or any patient data, screen or chart is visible. Staff faces are fine.
- Skip posters and promo graphics that carry prices or dates (they expire and need ad approval); photos only.
- The hospital clinic page image `static.bangkokhospital.com/uploads/2025/06/imported_5ca8c045a58be984db9a19f5e2e65a07.jpg`:
  use only if it is a photo, not a text poster.
- Crops: hero 4:3 desktop / 16:10 mobile; cards 3:2; referral 4:5; visit 1:1. `object-fit: cover`, focal point set with
  `object-position`.
- Every `<img>` has Thai `alt`, `width`, `height`, `loading="lazy"` below the fold, `decoding="async"`. Hero under 180 KB,
  whole home page under 1.5 MB.
- No AI-generated people or rooms, no stock "smiling doctor", no illustrations of people. Decorative doodles (sky lines,
  sun sparkles, curve echoes) are SVG shapes, not characters.
- Logos: Bangkok Hospital Khon Kaen logo and clinic logo taken from the hospital site / Facebook pages as transparent SVG or
  PNG; BDMS logo `static.bangkokhospital.com/uploads/2020/03/bdms-logo.svg` (download and self-host).
- If a needed photo is not available, the layout drops the photo column (text-led version), never a grey placeholder box.

---

## 8. Voice

- Thai first: polite, plain, short sentences; speaks like the clinic's own nurse on the phone. English and Lao are translated
  from the approved Thai and checked by a native speaker.
- Clinic name always exactly: คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร (English: Bangkok Khon Kaen Clinic, Mukdahan Branch).
- Facts only from the 3 sources and the owner's knowledge base. Unknown = leave out (no placeholders on pages).
- Buttons say what happens: "แชท LINE", "โทร 096-293-2888", "เปิดใน Google Maps", "ส่งคำขอนัด".

Banned words in page copy (Thai medical-advertising approval):
เพียง, เท่านั้น, พิเศษ, ฟรี, ล้ำสมัย, ครบวงจร, เหนือกว่า, สูงกว่า, เก่งที่สุด, กูรู, GURU, ความสวยรอไม่ได้.
Also avoid: ที่สุด, อันดับ 1, หายขาด, การันตี, รับประกัน, 100%, ไม่มีผลข้างเคียง, ไม่เจ็บ, เห็นผลทันที, เชี่ยวชาญ (use
ผู้ชำนาญการ only with approval), best, No.1, guarantee, cure, painless, free. No prices, discounts or promotions on the site
unless approved wording. No made-up numbers, ratings, reviews or patient counts. Real reviews only as in 5.12: quoted as
written, with the source, the date read and an exact count, and on the approval list (section 13).

---

## 9. Don't (anti-AI-formula rules)

1. No template hero: pill tag above + two-line headline with one coloured or italic word + filled pill and outline pill
   buttons + stats row.
2. No made-up numbers, stars, reviews, testimonials, "10,000+ patients". (The T-217 reviews are real, sourced and dated; see 5.12.)
3. No gradient blobs, glassmorphism, neon glow, purple/pink AI gradients, gradient text.
4. No emoji as icons; one icon set (Font Awesome Free solid) at fixed sizes.
5. No grid of identical cards with the same soft grey shadow; vary span (feature card), and use navy-tinted shadows only.
6. Not everything centred; left-aligned text on a real 12-column grid.
7. No ALL-CAPS eyebrow above every heading; at most one kicker line per 3 sections; no "01 / 02 / 03" unless the content is
   a real sequence (booking steps are).
8. No middle-dot meta strings ("A · B · C") and no typed "→" glued to link text (use the arrow icon).
9. No stock or AI people, no illustrated doctors, no 3D blobs.
10. No auto-rotating carousel, no autoplay video, no motion on text being read, no infinite loops.
11. No pure black `#000`; body text is `--c-gray-900`, headings navy. No cream backgrounds; the page is `#FBFBFC` with white panels (T-221).
12. No third-party runtime loads (fonts, icons, maps, analytics) and no Google Maps iframe.
13. Red only for call / emergency / errors; LINE green only for LINE; WhatsApp colour only on the WhatsApp glyph.
14. ~~No pill-shaped everything: pills only for the floating LINE button, phone pill and language chips.~~ T-221: every
    button is a pill, as on the hospital site; cards and panels stay rounded rectangles.
15. No break inside a Thai word; no letter-spacing or italics on Thai.
16. Never the old personal LINE link; only @bknmuk. WhatsApp only `https://wa.me/66962932888`, never another number.
17. Hospital-only services never appear as clinic services; they live in the referral band.

---

## 10. Taken from the hospital website

| Element | Where on bangkokhospital.com/th/khonkaen | How we reproduce it |
|---|---|---|
| Curved blue header | `blue-header-curve.svg` ("CTA Curve") under the header on every page | Navy band + inline SVG curve (our own path), `--curve-h`; reused at hero photo, referral band, footer |
| Red phone call-to-action | `phone-solid-red.svg` + "โทร 1719" in the header | Red phone pill "โทร 096-293-2888" in header row 1; 1719 shown in referral band and footer |
| Quick links with icons | Header row: ค้นหาแพทย์ / ทำนัด / ติดต่อ | Quick-action tiles overlapping the curve: นัดหมาย / โทรคลินิก / เส้นทางมาคลินิก / ผู้ป่วยจาก สปป.ลาว |
| Menu (bars) and search icons | `bars-regular.svg`, `magnifying-glass-solid.svg` | FA Free `bars` for the mobile drawer; no search (one small site) |
| Solid Font Awesome icon style | `/images/fa/*.svg` (FA Pro solid/regular) | FA Free 6 solid as self-hosted SVG sprite |
| Floating chat button | Bottom-right chat button (per owner brief; it is a script widget, not in the fetched markup) | Floating LINE button, pill on desktop, circle on mobile |
| "บริการของเรา" grid + "ดูทั้งหมด" | Home page services section | Service cards with icon tiles; feature card spans 2 columns |
| Info rows with small icons | Doctor page: `doctor-center`, `doctor-specialty`, `doctor-language` | Visit card and Lao section info rows: icon + label + value |
| "แชทผ่าน LINE" beside phone | Package page action area | LINE button (green) + phone text link pair in hero and visit card |
| Grouped lists under headings, no tabs | Package page "รายการตรวจสุขภาพ", "คำแนะนำและการเตรียมตัว" | What-to-bring list, privacy page sections, booking steps |
| Footer: ติดต่อเรา / Google Maps / privacy / "MEMBER OF" BDMS | Footer of every page | Navy-950 footer with curve, logo pair, contact, links, "Member of" + BDMS logo |
| Light-blue section backgrounds | `banner-gradient.webp`, `about-gradient.webp` behind hero and contact | Flat sky-050 / sky-100 sections (no gradient image behind text) |
| Thin utility bar | Top bar with hotline, search and contact icons | Navy-950 utility bar: hours with a still clock icon, "สายด่วนโรงพยาบาลกรุงเทพ 1719", language chips |
| Logo top left | Bangkok Hospital Khon Kaen B+ logo in the white header | The hospital's own `bkn.svg` (self-hosted) + thin rule + clinic name; white version in the footer |
| Navy + red brand | Bangkok Hospital B+ mark (red top, navy bottom) | `--c-navy-900` `#092C74` + `--c-red-600` `#B31C27` (owner's BDMS design system); eyedrop to confirm |

Not taken: cart and currency, hospital selector, hero carousel, package "ซื้อเลย", news feed, doctor search (the clinic has
no doctor list of its own; doctors' Mukdahan schedules stay on the hospital site).

---

## 11. Languages (T-205, T-207, T-209)

- Thai at `site/`, English at `site/en/`, Lao at `site/lo/`. Same markup and components; only text changes.
- Every page header has `.lang-switch` (ไทย / EN / ລາວ) with `aria-current="page"` on the page language (T-219; was "true").
- Lao pages: `lang="lo"` on `<html>`; the official clinic name stays in Thai script inside `lang="th"`.
- Foreign-language pages show and dial the phone in international form (`+66 96 293 2888`, `tel:+66962932888`).
- Link to a Thai-only page from another language with a short "(in Thai)" / "(ພາສາໄທ)". No page of this site is Thai-only today
  (the colorectal quiz has TH / EN / LO since T-219 round 6); the marker is used for the hospital's Thai website.
- Inner pages (T-207): `booking/`, `contact/` and `privacy/` exist in all three languages. The Thai page is the source:
  edit it, add any new Thai text to `STRINGS` in `site/i18n/build_pages.py`, then run `python site/i18n/build_pages.py`.
  The script writes `en/<page>/` and `lo/<page>/`, takes their header and footer from that language's landing page,
  sets the switcher and `hreflang` links to the same page in each language, and stops if Thai text is left untranslated.
- Form scripts take their words from `assets/js/i18n.js` (th / en / lo, chosen by `<html lang>`), which every form page loads first.
  The forms have no backend (T-219): `line.js` builds the LINE / WhatsApp message in the page language.
- English and Lao text was written by Claude: a native reader should check it before launch. The translated privacy notice says the Thai notice applies.
- T-209 home pages: the three languages carry the same sections, cards, rows and animations (checked by `tests/test_home.py`).
  New Lao and English lines written in T-209 (telemedicine, consult and anti-ageing lines, referral coordination line, LINE band rows,
  hours counts, photo caption, menu and tile labels) need the same native check. So do the T-217 review translations and labels.
- On the Lao home page Thai text appears only as the clinic's official name (test in `tests/test_i18n.py`), so the Thai-script
  address for drivers from `copy.lo.md` was left out.

---

## 12. As built (T-209)

Home page order (as built, T-219 round 5): utility bar (navy-950: hours with a still clock icon, hotline 1719, language chips) /
white logo row (BKN logo, rule, clinic name; red phone pill; menu button under 1024 px) / navy band with 5 quick links (desktop)
ending in the curve / hero (navy stage: clinic name kicker, h1, green LINE button, one "โทร หรือ WhatsApp" contact line, lead,
open line with a clock icon; photo of the clinic team in front of the clinic, `team-clinic-front.webp`, captioned
"ทีมงานของคลินิก") / 4 quick tiles straddling the stage's curve / services (sky): feature card with reception photo spans
2 x 2 on desktop, 8 icon cards (9 cards in all, one per row of the clinic table in `docs/sources/facts.md`), quiz row styled
apart / patient impressions (T-217) / full-width photo of the
clinic's first-aid team / referral band (navy, arch on top): text, hospital services list, LINE + hospital website buttons,
hospital photo with the 1719 card over it / patients from Laos (white): Lao line, 4 info cards / LINE band (sky): QR card + rows +
button / visit card (door photo, address with 49000, hours, phone, LINE, Google Maps button) and the booking notice / emergency
strip / footer (navy-950, arch on top, logos white, contact list with 1719 and 1669, links incl. the clinic Facebook page,
"Member of" BDMS) / floating LINE button.

Decisions taken while building (safe option each time):
- Hero headline follows the copy helper (`copy.th.md`: "พบแพทย์ในตัวเมืองมุกดาหาร"); the clinic name sits above it as the hero kicker.
  Small labels on the page: 2 (hero kicker, Lao band kicker).
- Telemedicine is listed as "บริการ Telemedicine" with a neutral line (source: clinic Facebook banner, 19 May 2026); no claim of
  specialists by video. Consult and anti-ageing lines use the wording of the clinic Facebook post of 5 May 2026.
- "สิ่งที่ควรนำมาด้วย" was removed: no source. Insurer list and FAQ from the copy file are not on the home page (page plan).
- The X-ray room photo, the opening-day photos with guests and the waiting-room photo with a guest are not used.
- The kicker rule is sky blue, not red, so red stays for call / emergency (one red pill per screen).
- Mobile: the emergency strip is one slim line (about 62 px) with "โทร 1669"; the floating LINE circle sits above it; the
  phone pill is in the sticky logo row, the LINE button is the first thing under the headline. (T-213: under 768 px the phone
  action bar replaces the fixed strip and the floating circle, see 5.9b.)
- Sticky header: only the white logo row returns (fixed) once the whole header has scrolled away; the band scrolls away.
- 404 page (`404.html`, one file for every language since T-219 round 9; `en/404.html` and `lo/404.html` are gone): a tiny inline script in `<head>` sets `<base>` to the folder of that
  404 file (path up to the last `/site/`, or `site/` beside the last `/colorectal-risk-quiz/`), so CSS, images and links work at any depth. The skip link's markup says `404.html#main`, and a
  one-line inline script right after it points it at the page's own address plus `#main`, so under `<base>` it never leaves the
  page (T-219 round 4). GitHub Pages serves only the artifact root `404.html`: `.github/workflows/pages.yml` copies
  `site/404.html` there with `sed` (replacing the fallback `:"/";document.head`), setting its base to `/<repo>/site/`, and checks
  the result with `grep`; `site/tests/test_home.py` runs the same `sed` on the page.
- `site/i18n/build_pages.py` copies the header, emergency strip and footer from `en/index.html` and `lo/index.html`; the blocks keep
  `<header class="site-header">`, a single-level `<div class="emergency-bar ...">` and `<ul class="lang-switch" aria-label="...">`
  for its regexes, and the floating LINE button lives inside the footer so inner pages get it too.

Page weight, Thai home page (bytes on disk; gzip in brackets): HTML 45 KB (8 KB); CSS tokens + base + components + motion + home
93 KB (24 KB); JS motion + reveal 9 KB (4 KB); icon sprite 39 KB (11 KB); BKN logo 19 KB; hero photo 106 KB; fonts preloaded
66 KB (Lao page +32 KB). First screen about 377 KB raw, about 240 KB over the wire. Below the fold, lazy: reception 34 KB, first-aid
team 57 KB, hospital 101 KB, door 24 KB, QR 1 KB, BDMS logo 28 KB. Whole home page about 620 KB.

### T-212 / T-213 (13 Dec 2026)

- Hero: navy stage + team photo (5.2). The photo band of the first-aid team now fades into navy at its bottom, so it runs into
  the referral band's arch; the referral band is a navy-900 -> navy-950 linear gradient. No other section changed colour.
- Service cards open booking with the service chosen (5.4). The Lao band links the Savannakhet travel guide built in T-216
  (`savannakhet/` in each language: "คู่มือเดินทางสำหรับผู้ป่วยจากสะหวันนะเขต" / "Travel guide for patients from Savannakhet" /
  "ຄູ່ມືການເດີນທາງສຳລັບຄົນເຈັບຈາກສະຫວັນນະເຂດ");
- Phone action bar on home, 404, booking, contact and privacy in TH / EN / LO (5.9b); floating LINE hidden on phones, back-to-top
  above the bar, drawer focus loop (5.1).
- Page weight after T-212 (bytes on disk; first screen = HTML, 5 CSS, 2 JS, icon sprite, BKN logo, preloaded fonts, hero photo):
  TH 344 KB, EN 337 KB, LO 376 KB raw, about 180 KB over the wire (gzip on text). The hero photo is 60 KB (was 106 KB).
  Whole home page (every asset it can load) TH 590 KB, EN 583 KB, LO 622 KB raw. `tests/test_home.py` keeps the first screen
  under 450 KB.
- `clinic-front.webp` was removed in T-219 round 6 (no page used it; see `assets/img/SOURCES.md`).

Still to do by someone with a normal browser: screenshots at 360 / 390 / 768 / 1024 / 1440 px (no browser could run in this
sandbox), eyedrop the hospital navy, and a native Lao and English read.

### T-218 (13 Dec 2026): WhatsApp beside LINE

Source: the clinic owner. The clinic's WhatsApp is its phone 096-293-2888, so every WhatsApp link is `https://wa.me/66962932888`
(with `?text=` only where a message is prefilled). Lao patients commonly use WhatsApp.

Contact routes now (every page in TH / EN / LO):

| Place | LINE @bknmuk | WhatsApp |
|---|---|---|
| Menu drawer, footer list and footer icon row | yes | yes ("แชท WhatsApp" / "Chat on WhatsApp" / "ແຊັດ WhatsApp") |
| Phone bar (under 768 px) | in the chat sheet | in the chat sheet (5.9b) |
| Home: hero, Lao band, visit card | hero, visit card (the Lao band has no LINE button since T-219 round 4: the LINE band follows it) | hero: "WhatsApp" link in the contact line under LINE (T-219); Lao band: the white WhatsApp button; visit card row with the number |
| Booking and contact hand-off | `#line-main`, `a.line-send` | `#wa-main`, `a.wa-send` |
| Savannakhet guide, callback section | prefilled `oaMessage` (the extra outline "Add @bknmuk" button is gone since T-219 round 4) | the same prefilled text, `wa.me/66962932888?text=` |
| Privacy notice | paragraph | paragraph on WhatsApp added (TH source, EN / LO in `build_pages.py`) |
| Style guide | sample | sample |

Not added, to keep the page calm: the booking quick tile, the services lead line, the referral band button, the LINE QR
band (a LINE-only band) and the floating LINE button (desktop only; one floating button).

Hand-off (`line.js`): `a.wa-send` goes through the same `check()` as `a.line-send` (same errors, same consent), builds the same
message (`message(form)`) and puts it in `?text=` with `encodeURIComponent`; when the check fails or JS is off the link is the
plain `https://wa.me/66962932888` with nothing personal in it. `after()` shows the same note, which now says "กดส่งในแอป LINE
หรือ WhatsApp ..." (nothing reaches the clinic until the visitor presses Send; T-219: without the app installed, the link opens
LINE's or WhatsApp's website, which receives the filled-in text). No "sent" screen.
`build_pages.py` now also moves `../assets/` to `../../assets/` inside the page body, for the WhatsApp icon on generated pages.
Tests: `tests/test_whatsapp.py`, `tests/whatsapp.page.test.js`. A native reader should still check the new EN / LO lines.

### T-219 (13 Dec 2026): fixes from the strict review

Launch hygiene:
- Root `index.html` (link page): title "ลิงก์เว็บไซต์ · คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร"; link colour navy-900 `#092C74`
  (12.93:1 on white; the old `#0a6` green failed AA).
- `.github/workflows/pages.yml` runs only by hand (`workflow_dispatch`, no push trigger): publishing needs the owner's launch
  decision (section 13). The job copies the repo-root `robots.txt` (`Disallow: /`) to the artifact root and checks it is there.
  There is one `robots.txt` only (the one under `site/` was removed in T-219 round 22, so none is forgotten at launch).
- Every HTML page (site, quiz, root) has `<meta name="referrer" content="strict-origin-when-cross-origin">`.

WhatsApp on the colorectal quiz (TH / EN / LO): a white "แชท WhatsApp" / "Chat on WhatsApp" / "ແຊັດ WhatsApp" button
(`.btn--wa`, navy text, navy-500 border, glyph `--c-wa-600`) beside "เพิ่มเพื่อน LINE @bknmuk" in the result screen; the quiz
sprite got the same `i-whatsapp` symbol (FA Free 6.7.2 brands, noted in its `LICENSE-icons.txt`). The quiz English page calls
"+66 96 293 2888" like the English site, its footer also shows "Bangkok Khon Kaen Clinic, Mukdahan Branch", and its privacy line
reads "Your answers are scored on your own device and are not sent or stored anywhere." The 404 page also got the WhatsApp
button beside their LINE button.

Privacy and consent:
- The privacy notice no longer says "nothing is sent until you press Send". It says the message reaches the clinic only when you
  press Send, and that without the app the link opens LINE's or WhatsApp's website, which receives the filled-in text. Each
  privacy page prints its id in a small last line: "ฉบับของประกาศ: privacy-bkn-2026-12-13b" / "Version: ..." / "ສະບັບຂອງປະກາດ: ...".
- The consent box on booking and contact (still unticked) also covers sending the request through LINE or WhatsApp when the
  visitor uses those buttons ("... and that my request is sent through LINE or WhatsApp if I use those buttons.").

Tap targets: the visit card's linked values (`a.info-row__value`: phone, LINE, WhatsApp) are `inline-flex` with
`min-height: var(--tap)`; the source list of the Savannakhet guide gives each item a 44 px row (its links sit inside sentences).

Copy (English wording from the review; Thai / Lao changed only where they had the same problem, no new facts):
- EN hero lead (round 5) "A Bangkok Hospital Khon Kaen network clinic with doctors on site and Lao-speaking staff.
  Book ahead on LINE, WhatsApp or by phone." (LO lead now names WhatsApp too, like the Thai). "General medical care" (no "by doctors") on the card,
  and the booking choice. Vaccines (round 5, sourced wording): "Vaccinations to build immunity."
  Anti-aging card: "Anti-aging medicine and preventive care." (round 8: the same meaning as the Thai line and facts.md; US spelling; the Thai line is the
  clinic's own Facebook wording and stays).
- One English name for the fax-claim service everywhere: "Direct billing to insurers (fax claim)" (home card and meta
  description, booking choice, contact topic, Savannakhet guide). Card line (round 6, the source's words only): "Fax claims at the clinic,
  with no upfront payment (subject to your policy terms)."
- Reviews: "average of 12 Google Maps reviews (as of December 13, 2026)" (round 4; TH "เฉลี่ยจาก", LO "ສະເລ່ຍຈາກ"); review 1 in English "Good, quick service and
  friendly staff." (also in `docs/sources/reviews.md`).
- Health check-up card: the chest X-ray is gone in all three languages; no file in the repo gives a source for it (see
  `assets/img/SOURCES.md`). The visit card's "12 hours a day, 7 days a week" count-up is gone (it only repeated 08.00-20.00).
- Booking / contact failure notices and the "can't be booked online yet" line are sentences instead of slash lists:
  "Try again, call +66 96 293 2888, or send the request on LINE @bknmuk or WhatsApp." / "Not sent: the system is down right
  now. What you typed is still here. Try again, call +66 96 293 2888, or send it on LINE @bknmuk or WhatsApp." / "This service
  can't be booked online yet. Message us on LINE @bknmuk or WhatsApp, or ask our staff to contact you." (round 12: "contact", since the form also takes a LINE ID) (`booking.js` joins the links
  with the new `word_or`, `word_or_last` and `sentence_end` keys in `i18n.js`). The contact page's success heading, shown only
  after the server answers 2xx, is "Request received".
- `i18n.js`: "Try again in 1 second" (`retry_in_one`, used by `forms.js` for the last second); a full slot reads
  "09:00 (full)" / "(เต็ม)" / "(ເຕັມ)".
- Savannakhet guide (EN): "This follows the Thailand–Laos agreement on cross-border traffic, which covers Mukdahan and
  Savannakhet as border areas." (round 5: the passport rule is stated once, in the row's value) and "Tell us your insurer and the service you need, and our staff will check what
  your policy covers." (the extra "As per your policy terms." line is gone).

Clean-up:
- LINE band: the typing-dots bubble, the QR sticker and the card tilt are gone (5.6, section 6: 30 animations after round 11).
- Photo band (`team-first-aid-event.webp`, 1000 x 452): never drawn larger than its natural size. The image is capped at 1000 px
  wide and 28.25 rem (452 px) tall and centred; from 1040 px it gets rounded top corners and sits on a band whose lower 55 % is
  `--color-band` navy, so it reads as a photo set into the referral band, not a stretched banner. The navy fade covers only the
  photo; the caption box is held to the photo's width. On phones and tablets it still runs edge to edge.
- Dead CSS removed (no selector without a use in any page or script): `.doctor-card*`, `.draft-banner`, `.task-index*`,
  `.service-list*`, `.contact-list`, `.placeholder`, `.panel-ink`, `.card--link` / `.card__cover`, `.icon--lg` / `.icon--xl`,
  `.section--tint`, `.span-8` / `.span-12`, `.mobile-bar__item--line`, `.info-row__extra`, `.qr-card__sticker`,
  `.line-band__chat`, the six unused motion effects, the unlinked `assets/icons/icons.css` and the unused `--container-wide` token.
  The style guide (`design-system/`) no longer shows the row list or the doctor card, and its yellow "[ใส่ข้อมูลจริง]" samples
  now show the clinic's real phone, hours and address. `site/tests/test_polish.py` keeps the CSS free of unused selectors.
- Language switcher: `aria-current="page"` (was "true") on every page, in `build_pages.py`, `components.css` and `motion.css`.
- `validate.js` cites the real sources of the service list instead of a "facts-ledger" that is not in the repo.

Content Security Policy: no meta tag; the header for hospital IT comes from `tools/handoff.py` (`CSP-header.txt`, inline scripts
by hash, computed from the files actually shipped). A meta tag in the pages would have to allow (1) the inline `<base>` script of
the 404 page, which the Pages workflow rewrites with `sed` at deploy time, so a fixed hash would break the Pages 404 page; (2) the inline `window.QUIZ` data of the three quiz pages (a hash per page, to be redone on every wording change);
and (3) the 14 `style` attributes of each Savannakhet guide page and the style guide's inline styles (`'unsafe-inline'`). The
site makes no network requests of its own (T-219: no backend), so `connect-src 'none'` fits. Set the CSP at launch, on the
host that serves the files, preferably as an HTTP header rather than a meta tag (`docs/handoff/SECURITY-TH.md`). The referrer policy is set on every page.

Tests: `site/tests/test_polish.py`, quiz checks in `tests/test_quiz.py` and `site/tests/test_whatsapp.py`.

### T-219 round 4 (13 Dec 2026): findings of the fourth strict review

- API: every text field refuses Unicode control and format characters (Cc, Cf) with a 400 for that field; the staff listing
  (`python -m api list`) prints stored values escaped; POST without `Content-Type: application/json` is 415
  `unsupported_media_type` (th / en / lo). See `api/README.md`.
- Referral band: "…และช่วยประสานข้อมูลการรักษาและผลตรวจที่เกี่ยวข้องให้ทีมแพทย์ปลายทาง" / "…and helps send your treatment
  records and relevant test results to the receiving medical team." / Lao equivalent; no promise of complete information.
- Phone bar: the English "Emergency" label scales with its 80 px column under 390 px (`components.css`, measured with fontTools).
- Opening hours: the blinking dot is gone on every page (a still clock icon instead); no fact counts up (section 6: 30 after round 11).
- Clutter: no LINE button in the Lao band (the LINE band follows); "Member of BDMS" and the Facebook link once in the footer;
  the Savannakhet callback cluster keeps the prefilled LINE and WhatsApp buttons and the phone button only.
- Dead code: `.reveal` CSS, reveal.js part 1, `--dur-reveal`, `.textarea`, and the typed "→" fallback of `.link-arrow` (every
  `.link-arrow` carries the arrow icon, "กลับหน้าแรก" / "Back to the home page" included). `test_polish.py` now also fails on
  a selector whose classes only appear in a script's strings (as `.js .reveal` did).
- Every page: `theme-color` `#092C74`, `og:type`, `og:site_name` (the clinic name), `og:locale` (th_TH / en_US / lo_LA),
  `og:title` and `og:description` equal to the page's title and description (no `og:url` / `og:image` until the domain is
  known), and `assets/img/favicon.svg`, the B+ mark cut from `logo-bkn.svg` (paths unchanged). Quiz pages have `x-default`.
- Names: TH contact topic "แฟกซ์เคลมประกัน"; EN "Vaccination" and "Health check-up" everywhere; the contact page heading equals
  its menu label ("ฝากให้คลินิกติดต่อกลับ" / "Ask the clinic to contact you" / "ຝາກໃຫ້ຄລີນິກຕິດຕໍ່ກັບ").
- English: US dates ("December 13, 2026"), "callback", guide rows end with a period, "Lao ordinary passport holders don't need a
  visa (…).", "or by scanning a QR code.", fax-claim row "Subject to your policy terms." (as TH / LO).
- LINE / WhatsApp send buttons that open a new window say so to screen readers ("(เปิดหน้าต่างใหม่)" / "(opens in a new window)" /
  "(ເປີດໜ້າຕ່າງໃໝ່)"), as the quiz buttons do. The brand lockup has a visually hidden separator, the privacy notice shows its
  date next to the version id, the 404 skip link points at the page itself under `<base>`, and `--fw-heavy` is 700.
- Pages workflow: every action is pinned to a commit SHA (`checkout` v4.2.2 as in `pr-checks.yml`, `upload-pages-artifact`
  v3.0.1, `deploy-pages` v4.0.5). No `*.md` is published.

### T-219 round 5 (13 Dec 2026): findings of the fifth strict review

- Clinic services follow `docs/sources/facts.md` ("Clinic services" table): 9 home cards, one per row (general, health check-up,
  vaccination, consultation, telemedicine, anti-ageing, fax claim, referral center, emergencies). Vaccination says only
  "วัคซีนเสริมภูมิคุ้มกันโรค" / "Vaccinations to build immunity." / "ວັກຊີນເສີມພູມຄຸ້ມກັນພະຍາດ." (no named vaccines); the
  check-up says only "ตรวจเช็กสุขภาพที่คลินิก" / "Health check-ups at the clinic." / "ກວດເຊັກສຸຂະພາບທີ່ຄລີນິກ." (no blood or urine
  detail); the consultation line is "ให้คำปรึกษาด้านสุขภาพ" and the record and test-result coordination moved to the new
  referral-center card (`booking/?service=referral`, icon `hospital`). The lab-test card, its booking choice, its `build_pages.py`
  strings and its id in `validate.js` `SERVICES` (and so the `?service=` whitelist) are gone; the API's synthetic service list
  is untouched. The Savannakhet guide no longer lists example results (blood, X-ray, ultrasound, echo).
  `site/tests/test_facts.py` checks the cards against the table and keeps the removed items off every TH / EN / LO page.
- Emergency card: the link name ends with a hidden " (โทร 1669)" / " (call 1669)" / " (ໂທ 1669)".
- Savannakhet guide (TH / EN / LO): the passport rule is stated once in its row (the "more" line only names the agreement),
  and "about 20 minutes" appears once, in the checklist row (lead, route-sketch description and its "~20" label dropped);
  the sources list still records it.
- English: straight apostrophes and quotes on every English page (the reviews note, the quiz's "yes" / "no" lines).
- Root `index.html`: each link is at least 44 px tall (`li a{display:inline-block;min-height:44px;padding:.6rem 0}`).
- Structured data (JSON-LD, home pages): `name` is the Thai clinic name and `alternateName` "Bangkok Khon Kaen Clinic, Mukdahan
  Branch" on all three; the English page gives the English address it already prints ("35 Phithak Phanom Khet Road, Mueang
  Mukdahan, Mukdahan") and the hospital's English name as `alternateName`. The Thai and Lao pages keep the Thai address on
  purpose: it is the clinic's postal address as written in Thailand.
- Photos: `team-clinic-front-640.webp` and `hospital-building-khonkaen-640.webp` (640 x 427, made with Pillow) are offered
  through `srcset` / `sizes` beside the full files, so small screens at 1x download about a third of the bytes.
- Quiz (`colorectal-risk-quiz/`): its `motion.css` keeps only the 10 effects the quiz uses (fade-up, pop-in, title-rise,
  stagger, heartbeat, hover-lift, jelly, ripple, line-bubble, phone-ring); no `infinite` loop is left (the heartbeat runs
  3 times, like the site's idle loops); `--fw-heavy` is 700 in its `tokens.css`. `site/tests/test_polish.py` runs the
  dead-selector check over the quiz too. The scoring block of `quiz.js` is unchanged (sha256-pinned in `tests/test_quiz.py`).
- `.github/workflows/pages.yml`: the stale "no recorded SHA" comment is gone (every action is pinned).

### T-219 round 6 (14 Dec 2026): one wording per fact

- Telemedicine says "at the clinic" everywhere (cards, booking choice, route cards); fax claims use only the source's words,
  and the Savannakhet guide adds one instruction ("Tell our staff your insurer when you book."), not a promise.
- Opening hours have one form per language on every page: "เปิดทุกวัน 08.00–20.00 น." / "Open every day, 08:00–20:00" /
  "ເປີດທຸກມື້ 08:00–20:00 ໂມງ" (quiz included). English dates use `en-US` (`i18n.js`).
- Menus: the referral link carries the full name; from 1024 to 1279 px the band links are 16 px with 12 px padding, and the
  English band row shows from 1280 px (16 px), below that its links are in the menu button. English hero headline:
  `max(29px, min(--fs-display, 9vw))` with `text-wrap: balance`, so "in Mukdahan town" is one line at 320 px.
- The form LINE buttons on booking and contact use the sprite's LINE logo (`#i-line`) inside `.m-line-bubble`.
- Screen readers hear the rating as one sentence: "Rated 5.0 out of 5, the average of 12 Google Maps reviews (as of ...)".
- Weight: unused symbols left the two icon sprites (39 and 16 symbols stay; `site/tests/test_round6.py` fails on an unused
  one); `clinic-front.webp` removed. Meta descriptions are at most 155 characters (tested).
- Code: the overridden first `.emergency-bar` block is gone; `motion.css` and `quiz.css` take every colour from `tokens.css`.
- Staff CLI: `python -m api set-lead-status ID contacted|closed`; `list` hides closed leads (`list --all` shows everything).

### T-219 round 7 (14 Dec 2026)

- Label in name (WCAG 2.5.3): links and buttons with visible text carry no `aria-label`; extra words for screen readers
  follow the visible text in a `.visually-hidden` span (header hotline and phone pill, brand link, floating LINE, hero
  call / WhatsApp links, quiz LINE / WhatsApp). On phones the long words of the header links are clipped, not
  `display: none`, so the name stays whole. Checked by `site/tests/test_contact_facts.py`.
- Motion (WCAG 2.2.2): every animation ends within 5 s (float, arrow nudge, badge pulse and the hero ring play once, the
  scroll cue twice, the heartbeat three times); `site/tests/test_motion_time.py` parses the CSS and fails on more.
- Booking: on the referral path the progress bar gains a "route" step, so its numbers match the step headings
  (1 service, 2 route, 3 day and time, 4 details, 5 send). The date picker allows today to 90 days ahead.
- Contact: "language for our reply" (TH / EN / LO, page language first) goes into the LINE / WhatsApp text (the unused
  API also takes it as `reply_language`).
- 404: `site/404.html` shows an English or Lao block when the missing address is under `/en/` or `/lo/`.
- One wording per fact: "สายด่วนโรงพยาบาลกรุงเทพ 1719" / "Bangkok Hospital hotline 1719" / "ສາຍດ່ວນໂຮງໝໍກຸງເທບ 1719";
  "ศูนย์รับส่งผู้ป่วยทั่วไป (Referral Center)" and its EN / LO forms; footer "ในเครือ" / "Member of" / "ໃນເຄືອ" BDMS.
  Contact facts and where each came from: `docs/sources/facts.md`.

### T-219 round 8 (14 Dec 2026)

- Hero photo caption sits on its own navy backing (`rgba(6, 26, 71, .88)`), so its contrast no longer depends on the photo.
- Lao address: one form, without the sub-district word "ຕາແສງເມືອງມຸກດາຫານ"; English anti-aging card "Anti-aging medicine and preventive care.";
  "call 1669 (in Thailand)". New `docs/sources/facts.md` rows: clinic Facebook page, retention of personal data.
- Focus: `:focus-visible` keeps a 2 px transparent outline beside the box-shadow ring, so forced-colors mode shows focus.
- CI regenerates the EN / LO inner pages and fails when they differ from the committed files.

### T-219 round 9 (14 Dec 2026)

- Screen readers: a split heading's hidden text treats `<br>` as a space ("See a doctor in Mukdahan town"; Thai / Lao lines
  also get a space), in `site/assets/js/motion.js` and the quiz copy (WCAG 1.3.1, tested with the literal titles).
- Wording: the empty-day note and the past-date error say "the chosen day" in TH / EN / LO; the Savannakhet guides use the
  home page's referral-center sentence and "เปิดใน Google Maps" / "ເປີດໃນ Google Maps". Every 1719 link on EN / LO pages
  (header, menu, footer, body) carries "(from Thai phones)" / "(ໂທຈາກເບີໄທ)", visually hidden where it is not printed.
- Booking: no calendar flip on the date field; the confirmation hides the visit-mode term and its value together.
- One 404 page (`site/404.html`) for all languages; `en/404.html` and `lo/404.html` were deleted.
- Focus: no `outline: none` except the base `:focus` rule; focus targets keep a transparent outline (tested).
- API sample data (API tests only, not the website): the routed sample service is "referral" (`mock-referral`), not a specialist sample (rule 9.17).
- API: `set-status` refuses to make a booking active when its slot is full (exit 2); since T-219 `serve` has no
  site option (the website is static). CI's regeneration check also catches untracked files.

### T-219 rounds 10 to 17 (14 Dec 2026): static only, offline hand-off

- Owner's decision (14 Dec): no server. The booking and contact forms check the input on the device and open LINE OA @bknmuk
  or WhatsApp with the request as prefilled text; the visitor presses Send. `api.js`, the API mode, `site/mock/` and their
  strings and tests are gone; `api/` and `db/` stay in the repository, unused and unpublished.
- Offline copy for hospital IT: `tools/package.py` inlines the icons each page uses, embeds the fonts as data URIs and makes
  folder links name `index.html`, so the folder opens by double-click and drops under any path. `tools/handoff.py` zips it with
  the one-page security summary, the test report, the CSP header and a Thai README. The 404 page points `#…` icon references
  at its own address, because under `<base>` they would name the site folder.
- Forms: Enter in a one-line field presses the LINE button with the same checks (`BKNForms.enterInField`, caught as a key
  because a form with several fields and no submit button is never submitted by Enter; not while Thai or Lao text is being
  composed). A submit event, if any, is cancelled, so the details never go into the address.
- 404 page: the last `/site/` (or `/colorectal-risk-quiz/`) in the address sets the base and only the part after it can switch
  the language, so a hospital path such as `/en/khonkaen/` changes neither.

### T-217 (13 Dec 2026): patient impressions

Section 5.12 on the three home pages, between services and the photo band. Sources and rules: `docs/sources/reviews.md`.
Section ids on the home pages are now services, reviews, referral, lao, line, visit.

---

## 13. Before launch: advertising approval (พ.ร.บ.สถานพยาบาล พ.ศ. 2541 มาตรา 38)

Advertising a medical facility needs approval before it is published (Medical Facilities Act B.E. 2541, section 38). The
site stays `noindex` and unannounced until the owner has the approval and approves the launch. Send these with the
application, as built, in Thai (and the EN / LO pages if they are to be published too):

| Part | Pages | Notes for the reviewer |
|---|---|---|
| Whole home page copy, services, referral band, Lao band, visit card | `site/index.html`, `en/`, `lo/` | Banned words checked by `site/tests` (section 8). |
| Patient impressions (T-217) | home pages, section `#reviews` | 5 real Google Maps reviews quoted as written, rating 5.0 from 12 reviews with the date read (13 ธ.ค. 2569) and a link; no images (หมวด ก ข้อ 23), exact count with source (หมวด ร ข้อ 19); one-person-view note. Source file `docs/sources/reviews.md`. |
| Savannakhet travel guide | `site/savannakhet/` (TH / EN / LO) | Facts and official sources listed on the page. |
| Booking, contact, privacy pages | `site/booking/`, `site/contact/`, `site/privacy/` | No prices or promotions. |
| Colorectal risk questionnaire | `colorectal-risk-quiz/` (TH / EN / LO) | Scoring as on the original page (sha256 pinned in `tests/test_quiz.py`); results stay on the device; needs the clinic doctor's sign-off. |

If the office asks for changes, change the Thai page first, then EN / LO, and update this table.

On launch day, run `python3 tests/check_launch.py YYYY-MM-DD`: it fails when the review figure is more than 30 days old.
The privacy notice id is `privacy-bkn-2026-12-13b` since the notice named WhatsApp (T-218). The pages send no consent id
(T-219: nothing is sent); the unused API still lists both ids in `BKN_CONSENT_VERSIONS`.
