"""Every hospital service named in the home pages' referral band has a source row in docs/sources/facts.md."""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
FACTS = (ROOT / "docs/sources/facts.md").read_text(encoding="utf-8")
ROWS = [l for l in FACTS.splitlines() if l.startswith("| ") and "bangkokhospital.com" in l or l.startswith("| ") and "same page" in l]


class ReferralFactsSourced(unittest.TestCase):
    def test_each_language_lists_exactly_the_sourced_items(self):
        self.assertEqual(len(ROWS), 6)
        for page in ("site/index.html", "site/en/index.html", "site/lo/index.html"):
            html = (ROOT / page).read_text(encoding="utf-8")
            block = re.search(r'<ul class="referral__list[^"]*">(.*?)</ul>', html, re.S).group(1)
            self.assertEqual(block.count("<li"), len(ROWS), page)

    def test_unsourced_items_stay_off(self):
        for page in ("site/index.html", "site/en/index.html", "site/lo/index.html"):
            html = (ROOT / page).read_text(encoding="utf-8")
            for word in ("MRI", "พยาธิใบไม้ตับ", "ໃບໄມ້ຕັບ", "liver fluke", "ไข้เลือดออก", "ໄຂ້ເລືອດອອກ", "Dengue"):
                self.assertNotIn(word, html, (page, word))


if __name__ == "__main__":
    unittest.main()
