"""Every hospital service in the home pages' referral band, and every clinic service card, has a source row in
docs/sources/facts.md; items taken off for want of a source stay off every TH / EN / LO page."""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
FACTS = (ROOT / "docs/sources/facts.md").read_text(encoding="utf-8")
HOSPITAL_PART, CLINIC_PART = FACTS.split("## Clinic services", 1)
CLINIC_PART, QUIZ_PART = CLINIC_PART.split("\n## Colorectal cancer risk questionnaire", 1)
QUIZ_PART = QUIZ_PART.split("\n## Contact facts", 1)[0]   # T-219 round 7: contact facts follow (test_contact_facts.py)
HOMES = ("site/index.html", "site/en/index.html", "site/lo/index.html")


def table_rows(text):
    """Data rows of the first markdown table in text (header and separator left out)."""
    rows = [l for l in text.splitlines() if l.startswith("| ")]
    return [r for r in rows[1:] if not r.startswith("|---")]


ROWS = table_rows(HOSPITAL_PART)
CLINIC_ROWS = table_rows(CLINIC_PART)
# first column of the clinic table -> the service card that shows it (booking ?service= id, or the 1669 card)
ROW_TO_CARD = {"General medical care": "general", "Health consultation": "consult", "Vaccination": "vaccine",
               "Anti-ageing and preventive care": "anti-ageing", "Accidents and emergencies": "tel:1669",
               "Referral center": "referral", "Health check-up": "checkup", "Direct billing to insurers": "insurance-claim",
               "Telemedicine": "telemedicine"}


def all_pages():
    return [p for p in SITE.rglob("*.html") if "tests" not in p.parts] + sorted((ROOT / "colorectal-risk-quiz").rglob("*.html"))


class ReferralFactsSourced(unittest.TestCase):
    def test_each_language_lists_exactly_the_sourced_items(self):
        self.assertEqual(len(ROWS), 6)
        for page in HOMES:
            html = (ROOT / page).read_text(encoding="utf-8")
            block = re.search(r'<ul class="referral__list[^"]*">(.*?)</ul>', html, re.S).group(1)
            self.assertEqual(block.count("<li"), len(ROWS), page)

    def test_unsourced_items_stay_off(self):
        for page in HOMES:
            html = (ROOT / page).read_text(encoding="utf-8")
            for word in ("MRI", "พยาธิใบไม้ตับ", "ໃບໄມ້ຕັບ", "liver fluke", "ไข้เลือดออก", "ໄຂ້ເລືອດອອກ", "Dengue"):
                self.assertNotIn(word, html, (page, word))


class ClinicServicesSourced(unittest.TestCase):
    """T-219 round 5: the home service cards are exactly the clinic services in facts.md's clinic table."""

    def test_cards_match_the_clinic_table(self):
        self.assertEqual(len(CLINIC_ROWS), 9)
        wanted = []
        for row in CLINIC_ROWS:
            item = row.split("|")[1].strip()
            key = next((k for k in ROW_TO_CARD if item.startswith(k)), None)
            self.assertTrue(key, f"facts.md row with no card: {item}")
            wanted.append(ROW_TO_CARD[key])
        for page in HOMES:
            html = (ROOT / page).read_text(encoding="utf-8")
            grid = re.search(r'<ul class="service-grid">(.*?)</ul>', html, re.S).group(1)
            self.assertEqual(grid.count('<article class="service-card'), len(CLINIC_ROWS), page)
            hrefs = re.findall(r'<a class="service-card__link" href="([^"]*)"', grid)
            cards = [h if h.startswith("tel:") else h.split("service=", 1)[1] for h in hrefs]
            self.assertEqual(sorted(cards), sorted(wanted), page)

    def test_removed_items_stay_off_every_page(self):
        removed = (
            # named vaccine list
            "HPV", "shingles", "งูสวัด", "ງູສະຫວັດ", "4 สายพันธุ์", "4-strain", "9-strain", "ໄຂ້ຫວັດໃຫຍ່ 4",
            # the separate lab-test service
            "service=lab", 'value="lab"', "Laboratory tests", "ตรวจทางห้องปฏิบัติการ", "ກວດວິເຄາະທາງຫ້ອງທົດລອງ",
            # the "blood and urine" check-up detail
            "blood and urine", "Blood and urine", "เลือดและปัสสาวะ", "ผลเลือด", "ກວດເລືອດ ແລະ", "ຜົນເລືອດ",
        )
        for path in all_pages():
            html = path.read_text(encoding="utf-8")
            for word in removed:
                self.assertNotIn(word, html, (str(path.relative_to(ROOT)), word))
        js = (SITE / "assets/js/validate.js").read_text(encoding="utf-8")
        self.assertNotIn('"lab"', re.search(r"var SERVICES = \[[^\]]*\]", js).group(0))

    def test_cards_add_sourced_words_or_say_nothing(self):
        """T-219 round 6: a card line that only repeats the card's name is gone (general, check-up, vaccine,
        consultation); telemedicine and fax claim use the source's own words (docs/sources/facts.md)."""
        th, en, lo = ((ROOT / p).read_text(encoding="utf-8") for p in HOMES)
        for html, words in ((th, ("พบแพทย์ผ่านวิดีโอที่คลินิก", "แฟกซ์เคลมได้ที่คลินิก ไม่ต้องสำรองจ่ายล่วงหน้า (ขึ้นอยู่กับเงื่อนไขของกรมธรรม์)")),
                            (en, ("See a doctor by video at the clinic.", "Fax claims at the clinic, with no upfront payment (subject to your policy terms).")),
                            (lo, ("ພົບທ່ານໝໍຜ່ານວິດີໂອທີ່ຄລີນິກ.", "ແຟັກເຄລມໄດ້ທີ່ຄລີນິກ ບໍ່ຕ້ອງສຳຮອງຈ່າຍລ່ວງໜ້າ (ຂຶ້ນກັບເງື່ອນໄຂຂອງສັນຍາປະກັນໄພ)."))):
            for w in words:
                self.assertIn(f'<p class="service-card__desc">{w}</p>', html)
        for gone in ("วัคซีนเสริมภูมิคุ้มกันโรค", "ตรวจเช็กสุขภาพ", "Vaccinations to build immunity.", "Health check-ups at the clinic.",
                     "ວັກຊີນເສີມພູມຄຸ້ມກັນພະຍາດ", "ກວດເຊັກສຸຂະພາບ", "participating insurers", "check your coverage",
                     "บริษัทที่ร่วมบริการ", "เช็กเงื่อนไขให้", "ບໍລິສັດທີ່ຮ່ວມບໍລິການ"):
            for html in (th, en, lo):
                self.assertNotIn(gone, html)

    def test_quiz_criteria_have_a_source_row(self):
        """T-219 round 6: the questionnaire's criteria are recorded with their origin and the pinned scoring."""
        rows = table_rows(QUIZ_PART)
        self.assertEqual(len(rows), 1)
        for words in ("0d1713b", "riskLevel()", "sha256", "tests/test_quiz.py"):
            self.assertIn(words, rows[0])


if __name__ == "__main__":
    unittest.main()
