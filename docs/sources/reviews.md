# Sources: patient impressions section (T-217)

Used by the "ความประทับใจของผู้รับบริการ" / "What patients say" / "ຄວາມປະທັບໃຈຂອງຜູ້ມາໃຊ້ບໍລິການ" section on
`site/index.html`, `site/en/index.html` and `site/lo/index.html`. The quotes on the Thai page must stay exactly as below
(`site/tests/test_reviews.py` compares them with this file).

## Listing

- Clinic listing on Google Maps: https://maps.app.goo.gl/CEeWfKvtxEbkavT38 (the same link as the visit card's "เปิดใน Google Maps").
- Read by Claude on 13 Dec 2026 (13 ธ.ค. 2569).
- Rating shown on the listing that day: 5.0 stars, 12 reviews. The page says this exactly, with the date and a link to the listing.
  Update the number and the date together if the section is kept after the listing changes.

## Chosen reviews

Chosen because they talk only about the service experience. Each reviewer is shown by one initial only: no full name,
no profile photo, no link to the reviewer. The text is copied as written on the listing, spelling included; nothing is
added, cut or corrected. The relative date is the one Google Maps showed on 13 Dec 2026; the page does not show it
(the cards say only "รีวิวบน Google Maps", so no date is guessed).

| # | Shown as | Relative date on 13 Dec 2026 | Text (Thai, verbatim) | Where it appears |
|---|---|---|---|---|
| 1 | คุณ ป. | about 1 month before | บริการดี รวดเร็ว เจ้าหน้าที่เป็นกันเอง | Google Maps listing above |
| 2 | คุณ C. | about 2 months before | เจ้าหน้าที่น่ารักมาก ให้คำแนะนำดีมากค่ะ | Google Maps listing above |
| 3 | คุณ A. | about 3 months before | คุณหมอใจดี เป็นกันเอง น่ารักมากค่ะ | Google Maps listing above |
| 4 | คุณ จ. | about 2 years before | คุณหมอน่ารักมากค่ะ พนักงานบริการดีมากค่ะ | Google Maps listing above |
| 5 | คุณ A. | about 2 years before | เป็นอีกหนึ่งทางเลือกที่น่าสนใจและแนะนำบอกต่อกันค่ะ | Google Maps listing above |

English and Lao pages show a translation of each quote; one line under the rating says "Translated from Thai reviews." /
"ແປຈາກຣີວິວພາສາໄທ." (T-219 round 4: once for the section, not on every card). The initials there are P., C., A., J., A. (English) and ປ., C., A., ຈ., A. (Lao).
The translations were written by Claude and kept plain and close to the Thai; a native English and Lao reader should
check them before launch.

| # | English | Lao |
|---|---|---|
| 1 | Good, quick service and friendly staff. | ບໍລິການດີ ໄວ ພະນັກງານເປັນກັນເອງ |
| 2 | The staff are lovely and gave really good advice. | ພະນັກງານໜ້າຮັກຫຼາຍ ໃຫ້ຄຳແນະນຳດີຫຼາຍ |
| 3 | The doctor is kind, friendly and really nice. | ທ່ານໝໍໃຈດີ ເປັນກັນເອງ ໜ້າຮັກຫຼາຍ |
| 4 | The doctor is really nice. The staff give great service. | ທ່ານໝໍໜ້າຮັກຫຼາຍ ພະນັກງານບໍລິການດີຫຼາຍ |
| 5 | Another option worth considering, and I'd recommend it. | ເປັນອີກທາງເລືອກໜຶ່ງທີ່ໜ້າສົນໃຈ ແລະ ແນະນຳບອກຕໍ່ກັນ |

## Left out on purpose

Reviewers' names are not recorded here.

- One review praising a named doctor's skill at Bangkok Hospital Khon Kaen: it is a claim about treatment quality and it
  names a doctor, and it is about the hospital, not this clinic.
- One review with the word "ยอดเยี่ยม": a superlative, kept out of advertising copy.
- Short or empty reviews (star rating only, or one or two words): nothing to quote.

## Thai medical-advertising rules checked

Guideline: กรมสนับสนุนบริการสุขภาพ (Department of Health Service Support), "แนวทาง ข้อความการโฆษณาหรือประกาศเกี่ยวกับสถานพยาบาล",
https://hss.moph.go.th/fileupload/2568-A00369.pdf (checked by Claude on 13 Dec 2026).

- หมวด ก ข้อ 23: review pictures and before / after pictures are allowed only when the person is a real patient of this
  facility, the picture is not edited, there is written consent, and a caption says it is one person's example and how
  long after treatment it was taken. This section therefore has no images at all: no photos, no screenshots of reviews,
  no reviewer avatars (the initial is a plain letter in a circle).
- หมวด ร ข้อ 19: claiming numbers such as "รีวิวเพียบกว่า 10000 เคส" is not allowed without evidence. The page states the count
  exactly ("5.0 ... เฉลี่ยจาก 12 รีวิวบน Google Maps (ข้อมูล ณ 13 ธ.ค. 2569)") with a link to the listing, and uses no "many" or
  "lots of reviews" wording.
- Each quote is one person's view; the section carries the line "ความเห็นจากผู้รับบริการแต่ละราย ประสบการณ์ของแต่ละคนอาจแตกต่างกัน"
  (EN / LO equivalents) so no result is promised.
- The site's banned words (DESIGN.md section 8) are not used in the section's own text; the five quotes contain none of them.
- พระราชบัญญัติสถานพยาบาล พ.ศ. 2541 มาตรา 38 (Medical Facilities Act B.E. 2541, section 38): advertising a facility needs
  approval before it is published. This section is on the pre-launch approval list in `site/DESIGN.md` (section 13) and goes
  to the approving office with the rest of the site before launch. It is not public: every page keeps `noindex` until the
  owner approves launch.

## Before launch: permission to quote

Section 38 approval covers this section as advertising; submit it with the rest of the site. The guideline's written-consent
rule (หมวด ก ข้อ 23) is about review pictures, and no pictures are used, but the reviewers did not agree to their words being
quoted in the clinic's own advertising. Plan: get the approval first; the clinic may also ask each reviewer through Google
(owner reply) before launch. Re-read the listing and update the 5.0 / 12 figure and its date just before launch.
