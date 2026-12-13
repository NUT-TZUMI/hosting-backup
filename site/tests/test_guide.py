"""Savannakhet patient guide (T-216): three languages, noindex, @bknmuk only, phone links, dated sources, no ad words.
Run: python -m unittest discover -s site/tests -p 'test_*.py'"""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

SITE = Path(__file__).resolve().parents[1]
GUIDES = {"th": SITE / "savannakhet/index.html", "en": SITE / "en/savannakhet/index.html", "lo": SITE / "lo/savannakhet/index.html"}
BANNED = "เพียง เท่านั้น พิเศษ ฟรี ล้ำสมัย ครบวงจร เหนือกว่า สูงกว่า เก่งที่สุด กูรู".split()
CHECKED = {"th": "ตรวจสอบล่าสุด", "en": "Last checked", "lo": "ກວດສອບລ່າສຸດ"}
VERIFY = {"th": "ตรวจสอบข้อกำหนดล่าสุดกับด่านตรวจคนเข้าเมืองก่อนเดินทาง",
          "en": "Check the latest requirements with the immigration checkpoint before you travel",
          "lo": "ກວດສອບຂໍ້ກຳນົດລ່າສຸດກັບດ່ານກວດຄົນເຂົ້າເມືອງກ່ອນເດີນທາງ"}
MAP = "https://maps.app.goo.gl/CEeWfKvtxEbkavT38"


class Doc(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang, self.tags, self.stack, self.sources_links, self.in_sources = None, [], [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        self.tags.append((tag, a))
        if tag == "section":
            self.in_sources = self.in_sources + 1 if (self.in_sources or a.get("id") == "sources") else 0
        if tag == "a" and self.in_sources:
            self.sources_links.append(a.get("href", ""))

    def handle_endtag(self, tag):
        if tag == "section" and self.in_sources:
            self.in_sources -= 1

    def links(self):
        return [a.get("href", "") for t, a in self.tags if t == "a"]


def parse(path):
    d = Doc()
    d.feed(path.read_text(encoding="utf-8"))
    return d


class Guide(unittest.TestCase):
    def test_pages_exist_with_language_and_noindex(self):
        for code, path in GUIDES.items():
            self.assertTrue(path.is_file(), path)
            d = parse(path)
            self.assertEqual(d.lang, code, path)
            robots = [a for t, a in d.tags if t == "meta" and a.get("name") == "robots"]
            self.assertEqual(len(robots), 1, path)
            self.assertIn("noindex", robots[0]["content"], path)
            self.assertNotIn("<iframe", path.read_text(encoding="utf-8"), path)
            self.assertFalse([a for t, a in d.tags if t == "script" and a.get("src", "").startswith("http")], path)

    def test_hreflang_and_canonical(self):
        for code, path in GUIDES.items():
            d = parse(path)
            alts = {a["hreflang"]: a["href"] for t, a in d.tags if t == "link" and a.get("rel") == "alternate"}
            self.assertEqual(set(alts), {"th", "en", "lo", "x-default"}, path)
            for k, href in alts.items():
                target = (path.parent / href).resolve() / "index.html"
                self.assertEqual(target, GUIDES["th" if k == "x-default" else k].resolve(), f"{path} {k}")
            self.assertEqual([a["href"] for t, a in d.tags if t == "link" and a.get("rel") == "canonical"], ["./"], path)

    def test_line_is_the_clinic_account_only(self):
        for path in GUIDES.values():
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("Sssqv7DXV", html, path)
            lines = [h for h in parse(path).links() if "line.me" in h]
            self.assertIn("https://line.me/R/ti/p/@bknmuk", lines, path)
            callback = [h for h in lines if h.startswith("https://line.me/R/oaMessage/%40bknmuk/?")]
            self.assertEqual(len(callback), 1, path)
            for h in lines:
                self.assertTrue(h == "https://line.me/R/ti/p/@bknmuk" or h.startswith("https://line.me/R/oaMessage/%40bknmuk/?"), h)
            text = unquote(callback[0].split("?", 1)[1])
            self.assertTrue(re.search("ลาว|Lao|ລາວ", text), text)

    def test_phone_links(self):
        for code, path in GUIDES.items():
            links = parse(path).links()
            self.assertIn("tel:0962932888" if code == "th" else "tel:+66962932888", links, path)
            for number in ("tel:1719", "tel:1669", "tel:1178"):
                self.assertIn(number, links, path)
            if code != "th":
                self.assertNotIn("tel:0962932888", links, path)

    def test_map_link_without_embed(self):
        for path in GUIDES.values():
            self.assertIn(MAP, parse(path).links(), path)
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("maps.google.com/maps?", html, path)
            self.assertNotIn("google.com/maps/embed", html, path)

    def test_sources_section_and_checked_date(self):
        for code, path in GUIDES.items():
            d = parse(path)
            self.assertTrue([h for h in d.sources_links if h.startswith("https://")], path)
            html = path.read_text(encoding="utf-8")
            self.assertIn(CHECKED[code], html, path)
            self.assertIn('<time datetime="2026-12-13">', html, path)
            self.assertIn(VERIFY[code], html, path)
        self.assertIn("ตรวจสอบล่าสุด: <time datetime=\"2026-12-13\">13 ธ.ค. 2569</time>", GUIDES["th"].read_text(encoding="utf-8"))

    def test_no_banned_words_and_kip_not_refused(self):
        for path in GUIDES.values():
            html = path.read_text(encoding="utf-8")
            for word in BANNED:
                self.assertNotIn(word, html, f"{path}: {word}")
            for phrase in ("ไม่รับเงินกีบ", "ບໍ່ຮັບເງິນກີບ", "kip is not accepted", "do not accept kip"):
                self.assertNotIn(phrase, html, path)

    def test_clinic_name_kept(self):
        self.assertIn("คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร", GUIDES["th"].read_text(encoding="utf-8"))
        self.assertIn("Bangkok Khon Kaen Clinic, Mukdahan Branch", GUIDES["en"].read_text(encoding="utf-8"))
        self.assertIn('<span lang="th">คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร</span>', GUIDES["lo"].read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
