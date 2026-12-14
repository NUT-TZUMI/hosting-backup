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
            if a.get("aria-current") == "page":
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


    def test_form_pages_are_honest_and_clean(self):
        """T-209: default mode is a LINE/phone hand-off; no mock banner, no draft notice, no free text, no banned words."""
        banned = ("เพียง", "เท่านั้น", "พิเศษ", "ฟรี", "ล้ำสมัย", "ครบวงจร", "เหนือกว่า", "สูงกว่า", "เก่งที่สุด", "กูรู",
                  "Sssqv7DXV_", "[ตัวอย่าง]", "MOCK-", "โหมดทดลอง", "mock-banner", "<textarea", "ห้ามใช้จริง", "ฉบับร่าง",
                  "privacy-draft", "Test mode", "Draft", "ໂໝດທົດລອງ", "ສະບັບຮ່າງ")
        for lang in ("", "en/", "lo/"):
            for page in ("booking", "contact", "privacy"):
                path = SITE / f"{lang}{page}" / "index.html"
                html = path.read_text(encoding="utf-8")
                for word in banned:
                    self.assertNotIn(word, html, f"{path}: {word}")
                self.assertIn("https://line.me/R/ti/p/@bknmuk", html, path)
                if page != "privacy":
                    self.assertIn('<meta name="bkn-api-base" content="">', html, path)
                    self.assertIn('id="line-main"', html, path)
                    self.assertRegex(html, r'href="tel:(0962932888|\+66962932888)"', path)

    def test_english_wording(self):
        """T-211: English pages use the clinic's English name, US spelling as on bangkokhospital.com, and no ad words."""
        ad_words = re.compile(r"\b(free|best|special|comprehensive|one-stop|guarantee[sd]?|leading|cutting-edge|state-of-the-art)\b", re.I)
        uk = re.compile(r"\b(ageing|anaemia|diarrhoea|organisation|centre|colour|programme)\b", re.I)
        paths = sorted((SITE / "en").rglob("*.html")) + [SITE.parent / "colorectal-risk-quiz/en/index.html"]
        for path in paths:
            html = path.read_text(encoding="utf-8")
            text = " ".join(t for lang, t in parse(path).text if lang != "th")
            script = " ".join(re.findall(r"<script>(.*?)</script>", html, re.S))  # the quiz keeps its words in window.QUIZ
            self.assertIn("Bangkok Khon Kaen Clinic, Mukdahan Branch", text, path)
            for words in (text, script):
                self.assertIsNone(ad_words.search(words), path)
                self.assertIsNone(uk.search(words), path)

    def test_booking_route_text(self):
        """T-214: route and ?service= texts exist in th/en/lo, Lao has no Thai, English uses US spelling,
        and nothing names a tool or price the owner's sources do not give."""
        js = (SITE / "assets/js/i18n.js").read_text(encoding="utf-8")
        blocks = dict(re.findall(r"\n    (th|en|lo): \{(.*?)\n    \}", js, re.S))
        self.assertEqual(sorted(blocks), ["en", "lo", "th"])
        keys = {lang: dict(re.findall(r'(\w+): "([^"]*)"', body)) for lang, body in blocks.items()}
        wanted = [f"mode_{m}{part}" for m in ("hospital_in_person", "clinic_telemedicine") for part in ("", "_where", "_travel", "_what")]
        wanted += ["route_where", "route_travel", "route_what", "route_not_online", "contact_back", "service_picked", "service_not_online"]
        for lang in ("th", "en", "lo"):
            for key in wanted:
                self.assertTrue(keys[lang].get(key, "").strip(), f"{lang}.{key}")
        clinic_th = "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร"   # round 7: Lao pages name the clinic in Thai, as on every LO page
        self.assertIn(clinic_th, keys["lo"]["mode_clinic_telemedicine_where"])
        for key in wanted:
            self.assertIsNone(THAI.search(keys["lo"][key].replace(clinic_th, "")), f"lo.{key}")
            self.assertTrue(LAO.search(keys["lo"][key]), f"lo.{key}")
            self.assertIsNone(THAI.search(keys["en"][key]), f"en.{key}")
            for lang in ("th", "en", "lo"):
                self.assertNotRegex(keys[lang][key], r"Teams|บาท|฿|ບາດ|\bfree\b|ฟรี|พิเศษ|เท่านั้น|เพียง", f"{lang}.{key}")
        self.assertNotRegex(" ".join(keys["en"][k] for k in wanted), r"\b(ageing|centre|organisation|programme)\b")
        self.assertIn("{service}", keys["th"]["service_picked"])
        for lang in ("en", "lo"):
            for page in ("booking",):
                html = (SITE / lang / page / "index.html").read_text(encoding="utf-8")
                self.assertIn('id="service-picked"', html)
                self.assertIn('id="step-mode"', html)
                self.assertIn('href="tel:1669"', html)


if __name__ == "__main__":
    unittest.main()
