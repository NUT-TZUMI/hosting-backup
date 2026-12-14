"""Every hospital service in the home pages' referral band, and every clinic service card, has a source row in
docs/sources/facts.md; items taken off for want of a source stay off every TH / EN / LO page."""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
FACTS = (ROOT / "docs/sources/facts.md").read_text(encoding="utf-8")
HOSPITAL_PART, CLINIC_PART = FACTS.split("## Clinic services", 1)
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

    def test_vaccine_and_checkup_use_the_sourced_words(self):
        th, en, lo = ((ROOT / p).read_text(encoding="utf-8") for p in HOMES)
        self.assertIn("วัคซีนเสริมภูมิคุ้มกันโรค", th)
        self.assertIn("ตรวจเช็กสุขภาพ", th)
        self.assertIn("Vaccinations to build immunity.", en)
        self.assertIn("Health check-ups at the clinic.", en)
        self.assertIn("ວັກຊີນເສີມພູມຄຸ້ມກັນພະຍາດ", lo)
        self.assertIn("ກວດເຊັກສຸຂະພາບ", lo)


if __name__ == "__main__":
    unittest.main()
