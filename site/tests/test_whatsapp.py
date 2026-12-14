"""T-218: WhatsApp beside LINE @bknmuk on every page (TH / EN / LO).

The clinic's WhatsApp is its phone 096-293-2888: https://wa.me/66962932888, and no other number or host.
The phone bar keeps 4 columns (book, call, chat = LINE + WhatsApp sheet, 1669) so every button stays 44 px or more at 320 px.
"""
import pathlib
import re
import unittest
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

SITE = pathlib.Path(__file__).resolve().parents[1]
WA = "https://wa.me/66962932888"
LINE = "https://line.me/R/ti/p/@bknmuk"
BANNED = ("เพียง", "เท่านั้น", "พิเศษ", "ฟรี", "ล้ำสมัย", "ครบวงจร", "เหนือกว่า", "สูงกว่า", "เก่งที่สุด", "กูรู")
PAGES = sorted(p for p in SITE.rglob("*.html") if "tests" not in p.parts)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.meta = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("href"):
            self.hrefs.append(a["href"])
        if tag == "meta":
            self.meta.append(a)


def links(path):
    p = Links()
    p.feed(path.read_text(encoding="utf-8"))
    return p


def block(text, start, end):
    i = text.index(start)
    return text[i: text.index(end, i) + len(end)]


def px(value, root=16):
    m = re.fullmatch(r"([\d.]+)(px|rem)", value.strip())
    return float(m.group(1)) * (root if m.group(2) == "rem" else 1)


class EveryLinePageHasWhatsApp(unittest.TestCase):
    def test_pages_with_line_have_the_clinic_whatsapp(self):
        with_line = 0
        for path in PAGES:
            hrefs = links(path).hrefs
            if not any("line.me" in h for h in hrefs):
                continue
            with_line += 1
            wa = [h for h in hrefs if re.match(r"(https?:|whatsapp:)", h) and ("wa.me" in h or "whatsapp" in urlsplit(h).netloc.lower())]
            self.assertTrue(wa, f"{path}: LINE link without a WhatsApp link")
            for h in wa:
                u = urlsplit(h)
                self.assertEqual((u.scheme, u.netloc, u.path), ("https", "wa.me", "/66962932888"), f"{path}: {h}")
                self.assertIn(u.query.split("=", 1)[0], ("", "text"), h)
        self.assertGreaterEqual(with_line, 17, "home, booking, contact, privacy, guide in 3 languages, the one 404 page + style guide")

    def test_quiz_pages_have_the_clinic_whatsapp_too(self):
        # T-219: the colorectal quiz (TH / EN / LO) lives beside site/ and also offers LINE, so it offers WhatsApp too.
        quiz = SITE.parent / "colorectal-risk-quiz"
        pages = [quiz / "index.html", quiz / "en" / "index.html", quiz / "lo" / "index.html"]
        for path in pages:
            hrefs = links(path).hrefs
            line = [h for h in hrefs if "line.me" in h]
            wa = [h for h in hrefs if "wa.me" in h]
            self.assertTrue(line, path)
            self.assertEqual(wa, [WA] * len(line), path)
        for path in quiz.rglob("*"):
            if path.suffix in (".html", ".js", ".css"):
                for m in re.finditer(r"wa\.me/[^\s\"'?<)]*|api\.whatsapp\.com|whatsapp://", path.read_text(encoding="utf-8")):
                    self.assertEqual(m.group(0), "wa.me/66962932888", f"{path}: {m.group(0)}")

    def test_no_other_whatsapp_number_anywhere(self):
        files = [p for p in SITE.rglob("*") if p.suffix in (".html", ".js", ".css", ".json", ".py") and "tests" not in p.parts]
        for path in files:
            text = path.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r"wa\.me/[^\s\"'?<)]*|api\.whatsapp\.com|whatsapp://", text):
                self.assertEqual(m.group(0), "wa.me/66962932888", f"{path}: {m.group(0)}")

    def test_line_rules_still_hold(self):
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("Sssqv7DXV", html, path)
            for h in links(path).hrefs:
                if "line.me" in h:
                    self.assertTrue(h == LINE or h.startswith("https://line.me/R/oaMessage/%40bknmuk/?"), f"{path}: {h}")

    def test_pages_stay_noindex(self):
        for path in PAGES:
            robots = [m.get("content") for m in links(path).meta if m.get("name") == "robots"]
            self.assertEqual(len(robots), 1, path)
            self.assertTrue(robots[0].startswith("noindex"), path)   # style guide: "noindex"; pages: "noindex, nofollow"


class Wording(unittest.TestCase):
    WORDS = {"th": "แชท WhatsApp", "en": "Chat on WhatsApp", "lo": "ແຊັດ WhatsApp"}

    def lang(self, path):
        rel = path.relative_to(SITE).parts
        return rel[0] if rel[0] in ("en", "lo") else "th"

    def test_footer_and_sheet_use_the_agreed_words(self):
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            if '<nav class="mobile-bar"' not in html:
                continue
            footer = block(html, '<footer class="site-footer">', "</footer>")
            words = self.WORDS[self.lang(path)]
            self.assertIn(f'<span>{words}</span></a></li>', footer, path)          # footer contact list
            sheet = block(footer, '<div class="mobile-bar__sheet">', "</div>")
            self.assertIn(f"{words}</a>", sheet, path)
            for word in BANNED:
                self.assertNotIn(word, sheet, path)

    def test_foreign_pages_show_the_number_internationally(self):
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            row = re.search(r'<span class="info-row__label">WhatsApp</span><a class="info-row__value" href="[^"]+" rel="noopener">([^<]+)</a>', html)
            if row:
                self.assertEqual(row.group(1), "096-293-2888" if self.lang(path) == "th" else "+66 96 293 2888", path)

    def test_no_banned_words_near_whatsapp(self):
        for path in PAGES:
            for m in re.finditer(r'<a [^>]*(?:wa\.me|wa-send)[^>]*>(.*?)</a>', path.read_text(encoding="utf-8"), re.S):
                for word in BANNED:
                    self.assertNotIn(word, m.group(1), path)


class PhoneBar(unittest.TestCase):
    COMP = (SITE / "assets/css/components.css").read_text(encoding="utf-8")
    TOKENS = (SITE / "assets/css/tokens.css").read_text(encoding="utf-8")

    def token(self, name):
        return re.search(rf"{name}:\s*([^;]+);", self.TOKENS).group(1)

    def test_four_columns_of_44px_at_320px(self):
        height = px(self.token("--mbar-h"))
        self.assertGreaterEqual(height, 44)
        cols = int(re.search(r"\.mobile-bar__list \{[^}]*grid-template-columns: repeat\((\d+),", self.COMP).group(1))
        self.assertEqual(cols, 4)
        self.assertGreaterEqual(320 / cols, 44, "each button at least 44 px wide on a 320 px phone")
        for path in PAGES:
            html = path.read_text(encoding="utf-8")
            if '<nav class="mobile-bar"' not in html:
                continue
            bar = block(html, '<ul class="mobile-bar__list">', "</ul>")
            items = re.findall(r'<li>(?:<a|<details)', bar)
            self.assertEqual(len(items), cols, path)
            # visible label in every button (text outside .visually-hidden)
            visible = re.sub(r'<span class="visually-hidden">[^<]*</span>', "", bar)
            visible = re.sub(r'<div class="mobile-bar__sheet">.*?</div>', "", visible, flags=re.S)
            labels = [t for t in (re.sub(r"<[^>]+>", "", li).strip() for li in re.split(r"</li>", visible)) if t]
            self.assertEqual(len(labels), cols, path)
            self.assertTrue(all(len(t) >= 2 for t in labels), (path, labels))

    def test_sheet_buttons_are_tap_size_and_readable(self):
        self.assertGreaterEqual(px(self.token("--tap")), 44)
        self.assertRegex(self.COMP, r"\.mobile-bar__sheet \.btn \{[^}]*min-height: var\(--tap\)")
        # the bar sits in the footer: `.site-footer a { color: white }` must not turn the white WhatsApp button's text white
        rule = re.search(r"\.mobile-bar__sheet \.btn--wa, \.mobile-bar__sheet \.btn--wa:hover \{([^}]*)\}", self.COMP)
        self.assertIsNotNone(rule)
        self.assertIn("color: var(--c-navy-900)", rule.group(1))
        self.assertRegex(self.COMP, r"\.mobile-bar__chat > summary:focus-visible \.mobile-bar__item \{[^}]*box-shadow")

    def test_wa_colour_is_for_the_glyph_only(self):
        self.assertIn("--c-wa-600:", self.TOKENS)
        btn = re.search(r"\n\.btn--wa \{([^}]*)\}", self.COMP).group(1)
        self.assertIn("color: var(--c-navy-900)", btn)
        self.assertNotIn("wa", btn.replace("btn--wa", ""), "no brand colour behind the text")
        self.assertRegex(self.COMP, r"\.btn--wa \.icon, \.icon--wa \{ color: var\(--color-wa-icon\); \}")
        checker = (SITE / "design-system/tools/check_contrast.py").read_text(encoding="utf-8")
        self.assertIn('("--c-wa-600", "--c-white", 3.0', checker)


class Icon(unittest.TestCase):
    def test_sprite_and_attribution(self):
        sprite = (SITE / "assets/icons/sprite.svg").read_text(encoding="utf-8")
        self.assertIn('<symbol id="i-whatsapp" viewBox="0 0 448 512" fill="currentColor">', sprite)
        self.assertIn("Font Awesome Free 6.7.2", sprite)
        notes = (SITE / "assets/icons/LICENSE-icons.txt").read_text(encoding="utf-8")
        self.assertIn('"whatsapp"', notes)


if __name__ == "__main__":
    unittest.main()
