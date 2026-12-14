# Sources for service facts on the home pages

Read by Claude on 13 Dec 2026 in Chrome (the pages render with JavaScript, so a plain fetch shows no services).
Every item in the home pages' referral band (`#referral`, TH / EN / LO) traces to one of these pages.
Anything without a source here was taken off the site.

| Item on the site | Source page | What the page says |
|---|---|---|
| Tertiary care with specialist doctors | https://www.bangkokhospital.com/th/khonkaen/about-us/our-story-bkn | สมรรถนะหลัก: การให้การดูแลรักษาผู้ป่วยในระดับตติยภูมิ |
| Surgery, including minimally invasive surgery with a 3D camera | same page | การผ่าตัดแผลเล็กผ่านกล้อง 3 มิติ |
| Heart and blood vessel care, including cardiac catheterization | same page | การดูแลผู้ป่วยโรคระบบหัวใจและหลอดเลือด ... การสวนหลอดเลือดหัวใจ |
| A gastrointestinal and liver center, and diagnostic imaging | https://www.bangkokhospital.com/th/khonkaen/center-clinic | ระบบทางเดินอาหาร ตับและถุงน้ำดี; ภาพวินิจฉัยทางการแพทย์ |
| Mammography | https://www.bangkokhospital.com/th/khonkaen (packages) | Package (Digital Mammogram With U/S Both Breast Side) |
| A mother and child center | https://www.bangkokhospital.com/th/khonkaen/center-clinic | แม่และเด็ก |

Taken off on 13 Dec 2026 because no source could be found (the clinic can confirm them and they can come back with a
source): MRI, gastrointestinal endoscopy, sleep tests, dengue vaccination arranged by the clinic, and the liver-fluke
urine test on the clinic's lab card.

The ad words on the source pages (for example "ครบวงจร") are not copied; the site uses plain wording.

The English home page links to the hospital's Thai site, https://www.bangkokhospital.com/th/khonkaen, labelled "(in Thai)":
no English page for Bangkok Hospital Khon Kaen was confirmed on 13 Dec 2026, so none is linked.

## Clinic services (home page service cards, booking options, TH / EN / LO)

Read by Claude on 13 Dec 2026 in Chrome.

| Item on the site | Source page | What the page says |
|---|---|---|
| General medical care | https://www.bangkokhospital.com/th/khonkaen/content/1732869908-bkn (updated 11 Jun 2568) | ตรวจรักษาโรคทั่วไป |
| Health consultation | same page; clinic Facebook post of 5 May 2026, https://www.facebook.com/photo/?fbid=122179701134397376 | บริการให้คำปรึกษา; ให้คำปรึกษาด้านสุขภาพ |
| Vaccination | same two pages | วัคซีนภูมิคุ้มกันโรค; วัคซีนเสริมภูมิคุ้มกันโรค |
| Anti-ageing and preventive care | same two pages | เวชศาสตร์ชะลอวัย; เวชศาสตร์ชะลอวัยและการดูแลสุขภาพเชิงป้องกัน |
| Accidents and emergencies (first care; call 1669) | same two pages | อุบัติเหตุฉุกเฉิน; ดูแลอุบัติเหตุและภาวะฉุกเฉินเบื้องต้น |
| Referral center, sharing treatment records and test results | same two pages | ศูนย์รับส่งผู้ป่วยทั่วไป (Referral Center); ประสานข้อมูลการรักษาและผลตรวจทางการแพทย์ |
| Health check-up | clinic Facebook post of 5 May 2026 (above) | ...ต้องการตรวจเช็กสุขภาพ... |
| Direct billing to insurers (fax claim), subject to the policy | https://www.bangkokhospital.com/th/khonkaen/content/1729064437-bkn | ใช้ แฟกซ์เคลม ได้แล้วที่คลินิก...โดยไม่ต้องสำรองจ่ายล่วงหน้า* (*ขึ้นอยู่กับเงื่อนไขของกรมธรรม์) |
| Telemedicine (video consult at the clinic) | the clinic's own doctor (site owner), who runs the service; a clinic Facebook banner of 19 May 2026 (post address not recorded) | พบแพทย์ผ่านวิดีโอ |

Taken off on 13 Dec 2026 because no source page could be found: the named vaccine list (4-strain flu, 9-strain HPV,
shingles), the separate lab-test service and the "blood and urine" check-up detail. The clinic can confirm them with
a source and they can come back.

## Colorectal cancer risk questionnaire (`colorectal-risk-quiz/`, TH / EN / LO)

Recorded on 14 Dec 2026 (T-219 round 6).

| Item on the site | Source | What the source says |
|---|---|---|
| The 8 questions and the scoring rules (which answers give the "blood", "FIT positive", "medium", "age 45+" and "low" results) | The clinic owner's own questionnaire page, added to this repository by the owner on 9 Dec 2026 (commit 0d1713b, "Add colorectal risk quiz backup"); `README.md` calls it the public backup copy of the clinic's quiz | No outside source (guideline or paper) for the criteria is recorded in the repository. The rules are kept exactly as the owner's page had them: `riskLevel()` in `colorectal-risk-quiz/assets/js/quiz.js`, pinned by its sha256 in `tests/test_quiz.py` (checked against the original rules for all 256 answer patterns). Any change needs the clinic doctor's sign-off. |

## Privacy notice: data subject rights (`site/privacy/`, TH / EN / LO)

| Item | Source |
|---|---|
| Withdraw consent, access, correction, deletion, restriction, portability, objection | Personal Data Protection Act B.E. 2562 (PDPA) ss.19 and 30–36, as summarised in the hospital's privacy policy https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn (commit da79242, T-208) |
| Complain to the Personal Data Protection Committee office (สคส. / PDPC) | PDPA s.73 (right to complain); s.23(6) requires the notice to tell people about it. Added in T-219 round 12 |

## Contact facts (every page, TH / EN / LO)

Recorded on 14 Dec 2026 (T-219 round 7). Each value is written the same way on every page; `site/tests/test_contact_facts.py`
fails if a page shows one of these values (or any `tel:` number) that this table does not hold. "Owner-supplied" means the
site owner (the clinic's doctor) gave it; no public page was found for it.

| Fact | Value on the pages | Where it came from |
|---|---|---|
| Opening hours | เปิดทุกวัน 08.00–20.00 น. / Open every day, 08:00–20:00 / ເປີດທຸກມື້ 08:00–20:00 ໂມງ | https://www.bangkokhospital.com/th/khonkaen/content/1732869908-bkn (updated 11 Jun 2568); also on the owner's quiz page, commit 0d1713b (9 Dec 2026) |
| Clinic phone, also WhatsApp | 096-293-2888 / +66 96 293 2888 (`tel:0962932888`, `tel:+66962932888`, `https://wa.me/66962932888`) | same hospital page; the owner's quiz page, commit 0d1713b. WhatsApp on the same number: owner request, T-218 (commit 90bba98) |
| Bangkok Hospital hotline | สายด่วนโรงพยาบาลกรุงเทพ 1719 / Bangkok Hospital hotline 1719 / ສາຍດ່ວນໂຮງໝໍກຸງເທບ 1719 (`tel:1719`) | the hospital page above (docs/handoff/T-208.md); on the pages since commit 77e014b (T-209); one wording since T-219 round 7 |
| Emergency number | 1669 (`tel:1669`) | Thailand's national emergency medical number (docs/handoff/T-208.md); since commit 93d1cc3 (T-201) |
| Clinic address | 35 ถนนพิทักษ์พนมเขต ต.เมืองมุกดาหาร อ.เมืองมุกดาหาร จ.มุกดาหาร 49000 / 35 Phithak Phanom Khet Road, Mueang Mukdahan, Mukdahan 49000, Thailand / 35 ຖະໜົນພິທັກພະນົມເຂດ ເມືອງມຸກດາຫານ ແຂວງມຸກດາຫານ 49000 ປະເທດໄທ | owner-supplied (the owner's clinic knowledge base, docs/handoff/T-208.md), first in commit db7f58b (T-202); the Savannakhet guide lists it as confirmed by the clinic on 9 Dec 2026 |
| Map link | https://maps.app.goo.gl/CEeWfKvtxEbkavT38 | owner-supplied (same knowledge base), commit da79242 (T-208) |
| Lao-speaking staff | มีเจ้าหน้าที่พูดภาษาลาวได้ / Lao-speaking staff / ເວົ້າພາສາລາວໄດ້ | owner-supplied (same knowledge base), commit da79242 (T-208); confirmed by the clinic on 9 Dec 2026 (Savannakhet guide) |
| Time from the bridge | ประมาณ 20 นาที / about 20 minutes / ປະມານ 20 ນາທີ (from the Second Thai–Lao Friendship Bridge) | owner-supplied (same knowledge base), commit da79242 (T-208); confirmed by the clinic on 9 Dec 2026 |
| Payment methods | เงินสด (เงินบาท) โอนธนาคารไทย บัตรเครดิต หรือสแกน QR Code / cash (Thai baht), transfer from a Thai bank account, credit card, QR code / ເງິນສົດ (ເງິນບາດ), ໂອນຜ່ານທະນາຄານໄທ, ບັດເຄຣດິດ ຫຼື ສະແກນ QR Code | owner-supplied (same knowledge base), commit da79242 (T-208); confirmed by the clinic on 9 Dec 2026 |
| Hospital address (data controller) | บริษัท โรงพยาบาลกรุงเทพขอนแก่น จำกัด เลขที่ 888 หมู่ 16 ถนนมะลิวัลย์ ตำบลในเมือง อำเภอเมือง จังหวัดขอนแก่น 40000 | https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn, commit da79242 (T-208) |
| Data Protection Officer (DPO) | 043-042-873 (`tel:043042873`, `tel:+6643042873`) | the same privacy policy page, commit da79242 (T-208) |
| Immigration checkpoint (Savannakhet guide only) | +66 42 674 043 (`tel:+6642674043`), hotline 1178 (`tel:1178`) | https://mukdahan.immigration.go.th/contact.php and https://mukdahan.immigration.go.th/muk_sev.php, commit fcd42bd (T-216) |
| Clinic Facebook page | https://www.facebook.com/profile.php?id=61561921286725 (footer backup link, JSON-LD `sameAs`) | one of the owner's three named sources (the clinic's own Facebook page), on the pages since commit 77e014b (T-209); the photo sources in site/assets/img/SOURCES.md use the same page |
| Clinic Facebook share link | https://www.facebook.com/share/1KH8uB7WfH/ (footer icon, linked activity photo and caption on the TH / EN / LO homepages, T-220) | supplied by the clinic and checked by Codex in T-115 (docs/handoff/T-115.md, merged in commit fcb9ff2): it opens the same clinic page, ID 61561921286725 |
| Retention of personal data | follows the hospital's privacy policy, which uses the medical-record retention period under the Medical Facilities Act B.E. 2541 as amended | https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn (docs/handoff/T-208.md line 17), commit da79242 (T-208) |
| Referral center wording | ศูนย์รับส่งผู้ป่วยทั่วไป (Referral Center) / general patient referral center (Referral Center) / ສູນຮັບສົ່ງຄົນເຈັບທົ່ວໄປ (Referral Center) | https://www.bangkokhospital.com/th/khonkaen/content/1732869908-bkn says "ศูนย์รับส่งผู้ป่วยทั่วไป (Referral Center)"; on the pages since commit da79242 (T-208); one wording since T-219 round 7 |
