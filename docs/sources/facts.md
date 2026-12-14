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
