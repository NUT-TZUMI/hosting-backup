"""Language versions (T-205): th / en / lo landing pages, switcher and hreflang.
Run: python -m unittest discover -s site/tests -p 'test_*.py'"""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
LANDINGS = {"th": SITE / "index.html", "en": SITE / "en/index.html", "lo": SITE / "lo/index.html"}
PAGES = sorted(p for p in SITE.rglob("*.html") if "design-system" not in p.parts)
THAI = re.compile("[฀-๿]")
LAO = re.compile("[຀-໿]")
OFFICIAL_NAME = ("คลินิกเวชกรรมกรุงเทพขอนแก่น", "สาขามุกดาหาร", "คลินิกเวชกรรม", "กรุงเทพขอนแก่น", "ไทย")  # name + the switcher label


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang, self.alternates, self.switch, self.current = None, {}, [], []
        self.stack, self.text, self.in_switch, self.in_script = [], [], False, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "link" and a.get("rel") == "alternate" and "hreflang" in a:
            self.alternates[a["hreflang"]] = a["href"]
        if tag == "ul" and "lang-switch" in a.get("class", ""):
            self.in_switch = True
        if tag == "a" and self.in_switch:
            self.switch.append(a.get("hreflang"))
            if a.get("aria-current") == "true":
                self.current.append(a.get("hreflang"))
        if tag in ("script", "title"):      # <title> keeps the official Thai name; it cannot carry lang
            self.in_script = True
        if tag not in ("br", "meta", "link", "input", "img"):
            self.stack.append(a.get("lang"))

    def handle_endtag(self, tag):
        if tag == "ul":
            self.in_switch = False
        if tag in ("script", "title"):
            self.in_script = False
        if tag not in ("br", "meta", "link", "input", "img") and self.stack:
            self.stack.pop()

    def handle_data(self, data):
        if not self.in_script and data.strip():
            own = next((l for l in reversed(self.stack) if l), None)
            self.text.append((own, data.strip()))


def parse(path):
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    return p


class I18n(unittest.TestCase):
    def test_landing_lang_and_hreflang(self):
        for code, path in LANDINGS.items():
            p = parse(path)
            self.assertEqual(p.lang, code, path)
            self.assertEqual(set(p.alternates), {"th", "en", "lo", "x-default"}, path)
            for target_code, href in p.alternates.items():
                target = (path.parent / href).resolve()
                target = target / "index.html" if target.is_dir() else target
                expected = LANDINGS["th" if target_code == "x-default" else target_code].resolve()
                self.assertEqual(target, expected, f"{path}: {target_code}")

    def test_switcher_on_every_page(self):
        for path in PAGES:
            p = parse(path)
            self.assertEqual(p.switch, ["th", "en", "lo"], path)
            self.assertEqual(len(p.current), 1, path)
            self.assertEqual(p.current[0], p.lang, path)

    def test_english_pages_have_no_untagged_thai(self):
        for path in sorted((SITE / "en").rglob("index.html")):
            p = parse(path)
            self.assertEqual(p.lang, "en", path)
            leftovers = [t for lang, t in p.text if THAI.search(t) and lang != "th"]
            self.assertEqual(leftovers, [], path)

    def test_lao_inner_pages(self):
        for path in sorted((SITE / "lo").rglob("index.html")):
            p = parse(path)
            self.assertEqual(p.lang, "lo", path)
            self.assertEqual([t for lang, t in p.text if THAI.search(t) and lang != "th"], [], path)
            self.assertTrue(any(LAO.search(t) for _, t in p.text), path)

    def test_inner_pages_link_to_their_translations(self):
        """T-207: every language has booking, contact and privacy; switcher and hreflang point to the same page."""
        for page in ("booking", "contact", "privacy"):
            paths = {"th": SITE / page / "index.html", "en": SITE / "en" / page / "index.html", "lo": SITE / "lo" / page / "index.html"}
            for code, path in paths.items():
                p = parse(path)
                self.assertEqual(set(p.alternates), {"th", "en", "lo", "x-default"}, path)
                for target_code, href in p.alternates.items():
                    target = (path.parent / href).resolve() / "index.html"
                    self.assertEqual(target, paths["th" if target_code == "x-default" else target_code].resolve(), path)

    def test_lao_page_is_lao_except_the_official_name(self):
        p = parse(LANDINGS["lo"])
        leftovers = [t for lang, t in p.text if THAI.search(t) and lang != "th"]
        self.assertEqual(leftovers, [])
        self.assertTrue(sum(1 for _, t in p.text if LAO.search(t)) > 30)
        thai_bits = [t for lang, t in p.text if lang == "th"]
        self.assertTrue(all(any(n in t for n in OFFICIAL_NAME) for t in thai_bits), thai_bits)

    def test_foreign_pages_use_international_phone(self):
        for code in ("en", "lo"):
            for path in sorted((SITE / code).rglob("index.html")):
                html = path.read_text(encoding="utf-8")
                self.assertNotIn('href="tel:0962932888"', html, path)
                self.assertNotIn("096-293-2888", html, path)
                self.assertIn('href="tel:+66962932888"', html, path)


if __name__ == "__main__":
    unittest.main()
