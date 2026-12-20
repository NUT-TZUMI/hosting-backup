"""Home and 404 pages after the redesign (T-209): facts, family look, photos, animations, three languages.
Run: python -m unittest discover -s site/tests -p 'test_*.py'"""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
HOMES = {"th": SITE / "index.html", "en": SITE / "en/index.html", "lo": SITE / "lo/index.html"}
# T-219 round 9: one 404 page for every language (its main block switches by address); en/404 and lo/404 are gone
NOT_FOUND = {"th": SITE / "404.html"}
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
        for name in ("ตรวจสุขภาพ", "ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น", "แฟกซ์เคลมประกัน", "วัคซีนภูมิคุ้มกันโรค", "อุบัติเหตุฉุกเฉิน"):
            self.assertRegex(th, re.escape(f">{name}") + r"(<span class=\"visually-hidden\">[^<]*</span>)?</a></h3>", name)
        self.assertIn('<h2 id="referral-h" class="m-title-rise">ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น</h2>', th)
        counts = {code: len(parse(p).find("article", "service-card")) for code, p in HOMES.items()}
        self.assertEqual(set(counts.values()), {9}, counts)

    def test_same_sections_in_every_language(self):
        def ids(path):
            return [a["id"] for t, a in parse(path).tags if t == "section" and "id" in a]
        self.assertEqual(ids(HOMES["th"]), ["services", "reviews", "referral", "lao", "line", "visit"])
        for code in ("en", "lo"):
            self.assertEqual(ids(HOMES[code]), ids(HOMES["th"]), code)
            for cls in ("info-row", "tile", "service-card"):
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
        known = set(re.findall(r"\.(m-[a-z0-9-]+)", css))  # every class selector, also inside selector lists (m-ripple)
        used = set()
        for path in PAGES:
            for a in parse(path).find():
                used |= {c for c in a.get("class", "").split() if c in known}
        used -= {"m-sr", "m-w", "m-host", "m-arrow", "m-hand", "m-done", "m-play", "m-ripple__wave", "m-phone-ring--loop"}
        self.assertGreaterEqual(len(used), 30, sorted(used))
        self.assertLessEqual(len(used), 48, sorted(used))
        # round 11: the count the docs state is the count the pages use
        design = (SITE / "DESIGN.md").read_text(encoding="utf-8")
        self.assertIn(f"**{len(used)}** distinct animations", design)
        self.assertIn(f"Total: **{len(used)}** distinct animations", design)
        status = (SITE.parent / "STATUS.md").read_text(encoding="utf-8")
        self.assertIn(f"{len(used)} distinct animations", status)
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

    def test_pages_workflow_rewrites_the_404_base(self):
        # .github/workflows/pages.yml copies site/404.html to the artifact root with sed; run that same sed here
        import shutil, subprocess
        if not shutil.which("sed"):
            self.skipTest("sed not installed")
        yml = (SITE.parent / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        expr = re.search(r"sed '([^']+)' site/404\.html > _site/404\.html", yml).group(1)
        expr = expr.replace("${{ github.event.repository.name }}", "hosting-backup")
        out = subprocess.run(["sed", expr, str(SITE / "404.html")], capture_output=True, text=True, check=True).stdout
        self.assertEqual(out.count('/hosting-backup/site/'), 1)
        self.assertIn(':"/hosting-backup/site/";document.head.appendChild(b)', out)

    def test_404_pages(self):
        for code, path in NOT_FOUND.items():
            d = parse(path)
            html = path.read_text(encoding="utf-8")
            self.assertEqual(d.tags[0][1].get("lang"), code, path)
            # the base script sits before the first relative URL so CSS and links work from any depth
            self.assertLess(html.index("createElement(\"base\")"), html.index("<link "), path)
            self.assertIn('href="404.html#main"', html, path)   # without JS
            self.assertIn('var u=location.href.split("#")[0]', html, path)
            self.assertIn('document.querySelector(".skip-link").href=u+"#main"', html, path)
            self.assertIn("document.querySelectorAll('use[href^=\"#\"]')", html, path)   # inlined icons in the offline copy
            self.assertTrue(d.find("a", href="./"), path)
        for code in ("en", "lo"):
            self.assertFalse((SITE / code / "404.html").exists(), f"{code}/404.html: site/404.html serves every language")

    def test_chrome_blocks_stay_copyable(self):
        """site/i18n/build_pages.py copies these blocks with non-greedy regexes."""
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            em = re.search(r'<div class="emergency-bar[^"]*".*?</div>', html, re.S).group(0)
            self.assertNotIn("<div", em[4:], path)
            self.assertEqual(html.count('<header class="site-header">'), 1, path)
            self.assertEqual(html.count("<footer"), 1, path)
            self.assertRegex(html, r'<ul class="lang-switch" aria-label="[^"]*">', path)



# ---------- T-212 / T-213 ----------
SERVICE_IDS = ["general", "checkup", "vaccine", "consult", "telemedicine", "anti-ageing", "insurance-claim", "referral"]
BOOK_WORDS = {"th": "นัดบริการนี้", "en": "Book this service", "lo": "ນັດບໍລິການນີ້"}
CHROME_PAGES = {  # every page that carries the shared header and footer -> its language
    **{p: c for c, p in HOMES.items()}, **{p: c for c, p in NOT_FOUND.items()},
    **{SITE / page / "index.html": "th" for page in ("booking", "contact", "privacy")},
    **{SITE / c / page / "index.html": c for c in ("en", "lo") for page in ("booking", "contact", "privacy")},
}
CLINIC_TEL = {"th": "tel:0962932888", "en": "tel:+66962932888", "lo": "tel:+66962932888"}


def booking_page(code):
    return SITE / ("" if code == "th" else code) / "booking/index.html"


def media_blocks(css, query):
    """Bodies of every @media block whose condition contains `query` (brace matched)."""
    out, i = [], 0
    while True:
        i = css.find("@media", i)
        if i < 0:
            return out
        open_ = css.index("{", i)
        cond, depth, j = css[i:open_], 1, open_ + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        if query in cond:
            out.append(css[open_ + 1: j - 1])
        i = j


class CinematicHome(unittest.TestCase):
    def test_service_cards_open_booking_with_the_service(self):
        for code, path in HOMES.items():
            html = path.read_text(encoding="utf-8")
            links = re.findall(r'<a class="service-card__link" href="([^"]*)"', html)
            self.assertEqual(len(links), 9, code)
            self.assertEqual(links[-1], "tel:1669", "the emergency card still calls 1669")
            ids = []
            for href in links[:-1]:
                m = re.fullmatch(r"booking/\?service=([a-z-]+)", href)
                self.assertTrue(m, (code, href))
                ids.append(m.group(1))
            self.assertEqual(ids, SERVICE_IDS, code)
            # each ID is a real choice on the booking page of the same language
            target = booking_page(code)
            self.assertTrue(target.is_file(), target)
            radios = set(re.findall(r'name="service_id" value="([^"]+)"', target.read_text(encoding="utf-8")))
            self.assertTrue(set(ids) <= radios, (code, set(ids) - radios))
            # visible arrow and the screen-reader hint say it opens booking, not LINE
            arrows = re.findall(r'<span class="link-arrow m-arrow-nudge" aria-hidden="true">([^<]*)<', block(html, '<ul class="service-grid">', "</ul>"))
            self.assertEqual(arrows.count(BOOK_WORDS[code]), 8, (code, arrows))
            for card in re.findall(r'<a class="service-card__link" href="booking/[^"]*">.*?</a>', html):
                self.assertIn('class="visually-hidden"', card, code)
                self.assertNotIn("LINE", card, code)
            # a LINE route stays visible on the page
            self.assertGreaterEqual(html.count('href="https://line.me/R/ti/p/@bknmuk"'), 4, code)

    def test_lao_band_links_to_the_savannakhet_guide(self):
        for code, path in HOMES.items():
            lao = block(path.read_text(encoding="utf-8"), '<section class="section lao"', "</section>")
            self.assertRegex(lao, r'<a class="link-arrow" href="savannakhet/">', code)

    def test_hero_is_a_navy_stage_with_a_real_team_photo(self):
        """T-221: the hospital's current first screen: a light info card and the quick-tile card on the left, the team photo right."""
        css = (SITE / "assets/css/home.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"\.hero__stage \{[^}]*background: none", "no navy stage since T-221")
        self.assertRegex(css, r"\.hero__text \{[^}]*--gradient-card", "the info card")
        for banned in ("radial-gradient", "backdrop-filter", "blur("):
            self.assertNotIn(banned, css, "no gradient blobs, no glassmorphism")
        for code, path in HOMES.items():
            hero = block(path.read_text(encoding="utf-8"), '<section class="hero hero--cinema"', "</section>")
            img = re.search(r"<img [^>]*>", hero).group(0)
            self.assertIn("assets/img/team-clinic-front.webp", img, code)
            self.assertIn('fetchpriority="high"', img, code)
            self.assertIn('class="hero__cut"', hero, code)
            side = block(hero, '<div class="hero__side">', '<figure class="hero__media')
            self.assertIn('<div class="hero__text">', side, code)
            self.assertIn('<nav class="quick-tiles"', side, code)

    def test_first_screen_stays_light(self):
        """HTML + CSS + JS + sprite + logo + preloaded fonts + hero photo, raw bytes, under ~450 KB per home page."""
        for code, path in HOMES.items():
            html = path.read_text(encoding="utf-8")
            files = {path}
            for ref in re.findall(r'<link rel="(?:stylesheet|preload)" href="([^"]+)"', html) + re.findall(r'<script src="([^"]+)"', html):
                files.add((path.parent / ref).resolve())
            files.add((path.parent / re.search(r'src="([^"]*logo-bkn\.svg)"', html).group(1)).resolve())
            files.add((path.parent / re.search(r'href="([^"]*sprite\.svg)#', html).group(1)).resolve())
            hero = block(html, '<section class="hero hero--cinema"', "</section>")
            files.add((path.parent / re.search(r'<img src="([^"]+)"', hero).group(1)).resolve())
            total = sum(f.stat().st_size for f in files)
            self.assertLess(total, 450_000, (code, total))


class PhoneActionBar(unittest.TestCase):
    def test_bar_on_every_page_with_the_shared_footer(self):
        for path, code in CHROME_PAGES.items():
            html = path.read_text(encoding="utf-8")
            footer = block(html, '<footer class="site-footer">', "</footer>")
            bar = block(footer, '<nav class="mobile-bar"', "</nav>")
            hrefs = re.findall(r'href="([^"]+)"', bar)
            book = [h for h in hrefs if h.rstrip("/").endswith("booking")]
            self.assertEqual(len(book), 1, (path, hrefs))
            self.assertEqual((path.parent / book[0] / "index.html").resolve(), booking_page(code).resolve(), path)
            self.assertIn(CLINIC_TEL[code], hrefs, path)
            self.assertIn(LINE, hrefs, path)
            self.assertIn("tel:1669", hrefs, path)
            self.assertRegex(bar, r'<nav class="mobile-bar" aria-label="[^"]+">', path)
            # the bar comes before the floating LINE button, so `.mobile-bar ~ .float-line` can hide it
            self.assertLess(footer.index('class="mobile-bar"'), footer.index('class="float-line'), path)
            # 1669 is still on the page outside the bar too (emergency strip)
            self.assertIn('href="tel:1669"', block(html, '<div class="emergency-bar', "</div>"), path)
            for word in BANNED:
                self.assertNotIn(word, bar, path)

    def test_phone_css_keeps_text_clear_and_1669_reachable(self):
        comp = (SITE / "assets/css/components.css").read_text(encoding="utf-8")
        phone = "".join(media_blocks(comp, "max-width: 767px"))
        self.assertRegex(phone, r"\.mobile-bar ~ \.float-line \{\s*display: none;", "floating LINE hidden when the bar exists")
        self.assertRegex(phone, r"\.mobile-bar__list \{[^}]*position: fixed;[^}]*bottom: 0;", "bar fixed to the bottom")
        self.assertIn("env(safe-area-inset-bottom", phone)
        self.assertNotRegex(phone, r"(emergency-bar|mobile-bar__item--emergency)[^{]*\{[^}]*display: none", "1669 never hidden")
        self.assertNotRegex(phone, r"\.mobile-bar(__list)? \{[^}]*display: none", "bar not hidden on phones")
        motion = (SITE / "assets/css/motion.css").read_text(encoding="utf-8")
        top = "".join(media_blocks(motion, "max-width: 767px"))
        self.assertRegex(top, r"\.m-back-to-top-hop[^{]*\{[^}]*bottom: calc\(var\(--mbar-h", "back-to-top above the bar")
        home = (SITE / "assets/css/home.css").read_text(encoding="utf-8")
        self.assertRegex(home, r"\.has-emergency-bar \.m-back-to-top-hop \{[^}]*var\(--mbar-h\)")
        self.assertIn("--mbar-h:", (SITE / "assets/css/tokens.css").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
