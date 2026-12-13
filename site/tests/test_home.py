"""Home and 404 pages after the redesign (T-209): facts, family look, photos, animations, three languages.
Run: python -m unittest discover -s site/tests -p 'test_*.py'"""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
HOMES = {"th": SITE / "index.html", "en": SITE / "en/index.html", "lo": SITE / "lo/index.html"}
NOT_FOUND = {"th": SITE / "404.html", "en": SITE / "en/404.html", "lo": SITE / "lo/404.html"}
PAGES = list(HOMES.values()) + list(NOT_FOUND.values())
LINE = "https://line.me/R/ti/p/@bknmuk"
FACEBOOK = "https://www.facebook.com/profile.php?id=61561921286725"
BANNED = "เพียง เท่านั้น พิเศษ ฟรี ล้ำสมัย ครบวงจร เหนือกว่า สูงกว่า เก่งที่สุด กูรู".split()
CATALOGUE = SITE.parents[0] / "site/assets/css/motion.css"


class Doc(HTMLParser):
    """Collects tags with attributes, visible text, and the text inside chosen containers."""

    def __init__(self):
        super().__init__()
        self.tags, self.text, self.stack, self.skip = [], [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if tag in ("script", "style", "title"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "title"):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.text.append(data.strip())

    def find(self, tag=None, cls=None, **attrs):
        out = []
        for t, a in self.tags:
            if tag and t != tag:
                continue
            if cls and cls not in a.get("class", "").split():
                continue
            if all(a.get(k) == v for k, v in attrs.items()):
                out.append(a)
        return out


def parse(path):
    d = Doc()
    d.feed(path.read_text(encoding="utf-8"))
    return d


def block(html, start, end):
    i = html.index(start)
    return html[i: html.index(end, i) + len(end)]


class HomePages(unittest.TestCase):
    def test_not_launched(self):
        for path in PAGES:
            self.assertIn('<meta name="robots" content="noindex, nofollow">', path.read_text(encoding="utf-8"), path)

    def test_real_logo_not_placeholder(self):
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            header = block(html, '<header class="site-header">', "</header>")
            self.assertIn("assets/img/logo-bkn.svg", header, path)
            self.assertNotIn("brand__mark", header, path)
            footer = block(html, '<footer class="site-footer">', "</footer>")
            self.assertIn("assets/img/logo-bdms.svg", footer, path)

    def test_phone_numbers_where_the_review_asked(self):
        for code, path in HOMES.items():
            html = path.read_text(encoding="utf-8")
            header = block(html, '<header class="site-header">', "</header>")
            footer = block(html, '<footer class="site-footer">', "</footer>")
            self.assertIn('href="tel:1719"', header, path)
            self.assertIn('href="tel:1719"', footer, path)
            self.assertIn('href="tel:1669"', block(html, '<div class="emergency-bar', "</div>"), path)
            self.assertIn("phone-pill", header, path)
            tel = "tel:0962932888" if code == "th" else "tel:+66962932888"
            self.assertIn(f'href="{tel}"', header, path)
            # the emergency service card calls 1669, not LINE
            card = block(html, "service-card--emergency", "</article>")
            self.assertIn('href="tel:1669"', card, path)
            self.assertNotIn("line.me", card, path)

    def test_services_and_referral_wording(self):
        th = HOMES["th"].read_text(encoding="utf-8")
        for name in ("ตรวจสุขภาพ", "ตรวจทางห้องปฏิบัติการ", "แฟกซ์เคลมประกัน", "วัคซีนภูมิคุ้มกันโรค", "อุบัติเหตุฉุกเฉิน"):
            self.assertRegex(th, re.escape(f">{name}") + r"(<span class=\"visually-hidden\">[^<]*</span>)?</a></h3>", name)
        self.assertIn('<h2 id="referral-h" class="m-title-rise">ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น</h2>', th)
        counts = {code: len(parse(p).find("article", "service-card")) for code, p in HOMES.items()}
        self.assertEqual(set(counts.values()), {9}, counts)

    def test_same_sections_in_every_language(self):
        def ids(path):
            return [a["id"] for t, a in parse(path).tags if t == "section" and "id" in a]
        self.assertEqual(ids(HOMES["th"]), ["services", "referral", "lao", "line", "visit"])
        for code in ("en", "lo"):
            self.assertEqual(ids(HOMES[code]), ids(HOMES["th"]), code)
            for cls in ("info-row", "tile", "service-card", "m-count-up"):
                self.assertEqual(len(parse(HOMES[code]).find(cls=cls)), len(parse(HOMES["th"]).find(cls=cls)), (code, cls))

    def test_at_most_two_small_labels(self):
        for path in HOMES.values():
            d = parse(path)
            labels = d.find(cls="kicker") + d.find(cls="hero__kicker") + d.find(cls="eyebrow-rule")
            self.assertLessEqual(len(labels), 2, path)

    def test_address_facebook_and_line(self):
        for code, path in HOMES.items():
            html = path.read_text(encoding="utf-8")
            self.assertIn("49000", block(html, '<section class="section visit"', "</section>"), path)
            self.assertIn("49000", block(html, '<footer class="site-footer">', "</footer>"), path)
            self.assertIn(f'href="{FACEBOOK}"', block(html, '<footer class="site-footer">', "</footer>"), path)
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("Sssqv7DXV_", html, path)
            for href in re.findall(r'href="(https?://line\.me[^"]*)"', html):
                self.assertEqual(href, LINE, path)

    def test_copy_rules(self):
        for path in PAGES:
            text = " ".join(parse(path).text)
            for word in BANNED:
                self.assertNotIn(word, text, (path, word))
            for marker in ("[ใส่", "[ตัวอย่าง]", "[Sample]", "lorem", "TODO"):
                self.assertNotIn(marker, path.read_text(encoding="utf-8"), (path, marker))

    def test_photos(self):
        for path in PAGES:
            imgs = parse(path).find("img")
            self.assertTrue(imgs, path)
            for a in imgs:
                self.assertIn("width", a, (path, a))
                self.assertIn("height", a, (path, a))
                self.assertIn("alt", a, (path, a))
                self.assertNotIn("xray", a["src"], "the X-ray room photo must not suggest an X-ray service")
                f = (path.parent / a["src"]).resolve()
                self.assertTrue(f.is_file(), f)
                self.assertLess(f.stat().st_size, 120_000, f)
        for path in HOMES.values():
            main = block(path.read_text(encoding="utf-8"), '<main id="main">', "</main>")
            imgs = re.findall(r"<img [^>]*>", main)
            self.assertIn('fetchpriority="high"', imgs[0], path)
            self.assertNotIn('loading="lazy"', imgs[0], path)
            for tag in imgs[1:]:
                self.assertIn('loading="lazy"', tag, path)
        listed = (SITE / "assets/img/SOURCES.md").read_text(encoding="utf-8")
        for f in (SITE / "assets/img").iterdir():
            if f.suffix in (".webp", ".png", ".svg"):
                self.assertIn(f.name, listed, f)

    def test_animations(self):
        css = CATALOGUE.read_text(encoding="utf-8")
        known = set(re.findall(r"^\s*\.?(m-[a-z0-9-]+)[ ,:.{]", css, re.M))
        used = set()
        for path in PAGES:
            for a in parse(path).find():
                used |= {c for c in a.get("class", "").split() if c in known}
        used -= {"m-sr", "m-w", "m-host", "m-arrow", "m-hand", "m-done", "m-play", "m-ripple__wave", "m-phone-ring--loop", "m-toggle-squish__track"}
        self.assertGreaterEqual(len(used), 30, sorted(used))
        self.assertLessEqual(len(used), 48, sorted(used))
        self.assertIn("prefers-reduced-motion: reduce", css)
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            self.assertIn("assets/js/motion.js", html, path)
            self.assertIn("assets/css/motion.css", html, path)

    def test_structured_data(self):
        for path in HOMES.values():
            raw = re.search(r'<script type="application/ld\+json">(.*?)</script>', path.read_text(encoding="utf-8"), re.S).group(1)
            data = json.loads(raw)
            self.assertEqual(data["telephone"], "+66-96-293-2888")
            self.assertEqual(data["openingHours"], "Mo-Su 08:00-20:00")
            self.assertEqual(data["address"]["postalCode"], "49000")
            self.assertIn(LINE, data["sameAs"])
            self.assertIn(FACEBOOK, data["sameAs"])

    def test_404_pages(self):
        for code, path in NOT_FOUND.items():
            d = parse(path)
            html = path.read_text(encoding="utf-8")
            self.assertEqual(d.tags[0][1].get("lang"), code, path)
            # the base script sits before the first relative URL so CSS and links work from any depth
            self.assertLess(html.index("createElement(\"base\")"), html.index("<link "), path)
            self.assertIn('href="404.html#main"', html, path)
            self.assertTrue(d.find("a", href="./"), path)

    def test_chrome_blocks_stay_copyable(self):
        """site/i18n/build_pages.py copies these blocks with non-greedy regexes."""
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            em = re.search(r'<div class="emergency-bar[^"]*".*?</div>', html, re.S).group(0)
            self.assertNotIn("<div", em[4:], path)
            self.assertEqual(html.count('<header class="site-header">'), 1, path)
            self.assertEqual(html.count("<footer"), 1, path)
            self.assertRegex(html, r'<ul class="lang-switch" aria-label="[^"]*">', path)


if __name__ == "__main__":
    unittest.main()
