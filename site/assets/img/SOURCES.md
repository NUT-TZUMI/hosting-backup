# Image sources (T-209, T-212)

Every image in this folder, where it came from, and who is in it. The owner's instruction of 13 Dec 2026 (the owner is the
clinic's doctor) allows reuse of images and content from the Bangkok Hospital Khon Kaen website and the clinic's and
hospital's Facebook pages, the owner's own organisation; the same three sources are named in `docs/sources/facts.md`.
Photos were picked so that no member of the public and no patient data can be recognised. The X-ray room photo
was left out so the site does not suggest an X-ray service. In line with that, the health check-up card no longer names a
chest X-ray (T-219): no file in this repository gives a source for an X-ray in the clinic's check-up, so the card says only what
`docs/sources/facts.md` sources (T-219 round 5: "ตรวจเช็กสุขภาพ" / "Health check-ups", no blood, urine or X-ray detail). The
Savannakhet guide no longer names example results either; it says the clinic coordinates treatment records and test results
for a referral (clinic Facebook post, 5 May 2026).

| File | Source page | Image / post | What it shows | People |
|---|---|---|---|---|
| `clinic-reception.webp` | https://www.facebook.com/profile.php?id=61561921286725&sk=photos | https://www.facebook.com/photo/?fbid=122179701134397376 | Reception counter inside the clinic | ไม่มีบุคคล |
| `clinic-entrance-door.webp` | https://www.facebook.com/profile.php?id=61561921286725&sk=photos | https://www.facebook.com/photo/?fbid=122100314396397376 | Clinic entrance door with logo | ไม่มีบุคคล |
| `team-clinic-front.webp` | https://www.facebook.com/profile.php?id=61561921286725&sk=photos | https://www.facebook.com/photo/?fbid=122095634186397376 | Clinic team (staff and managers) in a group photo in front of the clinic; home hero from T-212 | เจ้าหน้าที่และผู้บริหารของคลินิก (ใบหน้าชัด) ไม่ใช่ผู้ป่วย ไม่มีบุคคลทั่วไป |
| `team-clinic-front-640.webp` | same as `team-clinic-front.webp` | resized to 640 x 427 with Pillow (T-219 round 5) for the hero's `srcset` | Clinic team in front of the clinic | same as above |
| `team-first-aid-event.webp` | https://www.facebook.com/profile.php?id=61561921286725&sk=photos | https://www.facebook.com/photo/?fbid=122180039114397376 | Clinic first-aid team at a community event | เจ้าหน้าที่ 3 คน ไม่มีผู้ป่วย |
| `hospital-building-khonkaen.webp` | https://www.bangkokhospital.com/th/khonkaen | https://static.bangkokhospital.com/uploads/2026/09/190208-04-06-optimized.webp | Bangkok Hospital Khon Kaen building | ไม่มีบุคคลที่จำหน้าได้ |
| `hospital-building-khonkaen-640.webp` | same as `hospital-building-khonkaen.webp` | resized to 640 x 427 with Pillow (T-219 round 5) for the referral band's `srcset` | Bangkok Hospital Khon Kaen building | ไม่มีบุคคลที่จำหน้าได้ |
| `logo-bkn.svg` | https://www.bangkokhospital.com/th/khonkaen | https://static.bangkokhospital.com/uploads/2025/04/bkn.svg | Bangkok Hospital Khon Kaen logo | - |
| `favicon.svg` | https://www.bangkokhospital.com/th/khonkaen | cut from `logo-bkn.svg` (its B+ mark only, paths unchanged; T-219) | Favicon of every page (a copy sits in `colorectal-risk-quiz/assets/img/`) | - |
| `logo-bdms.svg` | https://www.bangkokhospital.com/th/khonkaen | https://static.bangkokhospital.com/uploads/2020/03/bdms-logo.svg | BDMS logo | - |
| `line-oa-qr.png` | this repository: `colorectal-risk-quiz/line-oa-qr.png` | same file, copied | QR code that opens https://line.me/R/ti/p/@bknmuk | - |
| `footer-mukdahan.svg` | this repository (T-221) | drawn for this site by Claude in SVG code, no outside artwork; Ho Kaeo Mukdahan redrawn 20 Dec 2026 to match its real shape (saucer deck, glass ball), checked against the photo File:Mukdahan Haw Kaew.JPG on Wikimedia Commons (looked at, not copied) | Mukdahan riverside above the footer: hills, the Mekong, the 2nd Thai-Lao Friendship Bridge, Mukdahan Tower, trees (a simple drawing in the spirit of the hospital site's regional footer drawing) | - |

Notes:
- Facebook file URLs (fbcdn) are signed and expire, so the photo's post page is listed instead.
- `clinic-entrance-door.webp`, `clinic-reception.webp`, `hospital-building-khonkaen.webp`, `team-clinic-front.webp` and
  `team-first-aid-event.webp` carry an embedded C2PA (Content Credentials) record added when they passed through Claude's
  file tools; it reads that Claude provided the file and may have created or modified it. The picture content comes from
  the sources listed here ("copied unchanged" below refers to the picture, not this metadata). The `-640` resized copies
  carry no record. The record is left in place on purpose; a Content Credentials viewer will show it.
- The same kind of record sits in the SVG files `logo-bkn.svg`, `logo-bdms.svg` (and the quiz's copy of `logo-bkn.svg`) and
  in both `sprite.svg` files, as a `<metadata><c2pa:manifest>` block of base64 at the end of the file. The drawing itself is
  the downloaded logo or icon set. The offline copy does not ship `sprite.svg` (it inlines only the symbols a page uses).
  `tests/test_package.py` fails if a shipped file carries such a record and is not named in this file.
- `team-first-aid-event.webp`: clinic staff only, at a sports event (clinic Facebook post, 9 May 2026).
- `team-clinic-front.webp` (added 13 Dec 2026, T-212): copied unchanged from the owner's picked set `clinic-web-redesign/img/` (sources.json), 1000 x 667, 60 KB. Everyone in it wears clinic or hospital staff uniform or badge; no patient and no member of the public. The building in this older photo may look different from the clinic front today (a May 2026 photo of the front was in the repository until T-219 round 6), so the page names it only as the clinic team, not as the current storefront.
- `clinic-front.webp` (front of the clinic, from https://www.facebook.com/photo/?fbid=122180749118397376) was removed on 14 Dec 2026 (T-219 round 6): no page used it after T-212. It is still in the git history if a wayfinding photo is needed.
- Logos are shown as transparent images, never in a white box; on the slate footer the BKN logo is turned white with a CSS filter. T-221: the BDMS mark keeps its own colours on the footer's "member of" panel, as on the hospital site.
- Icons are not here: `assets/icons/sprite.svg` is Font Awesome Free 6.7.2 (CC BY 4.0), see `assets/icons/LICENSE-icons.txt`.
