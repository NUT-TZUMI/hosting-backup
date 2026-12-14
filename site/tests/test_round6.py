"""T-219 round 6 review fixes: one wording per fact in TH / EN / LO, the source's own words for telemedicine and
fax claims, short meta descriptions, no unused icons, no dead CSS or stale file references.
Run: python3 -m unittest discover -s site/tests -p 'test_*.py'"""
import html as H
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
QUIZ = ROOT / "colorectal-risk-quiz"
LANGS = {"th": SITE, "en": SITE / "en", "lo": SITE / "lo"}


def read(path):
    return path.read_text(encoding="utf-8")


def pages():
    """Every page a visitor can open (site, design system and quiz)."""
    return sorted(p for p in list(SITE.rglob("*.html")) + list(QUIZ.rglob("*.html")) if "tests" not in p.parts)


def lang_pages(code):
    """The site pages of one language (TH lives at the site root, EN / LO in their folders)."""
    base = LANGS[code]
    if code == "th":
        return sorted(p for p in SITE.rglob("*.html") if p.relative_to(SITE).parts[0] not in ("en", "lo", "tests", "design-system", "mock"))
    return sorted(base.rglob("*.html"))


def text(html):
    return H.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(script|style)\b.*?</\1>", "", html, flags=re.S)))


class Wording(unittest.TestCase):
    longMessage = False

    def test_telemedicine_says_by_video_at_the_clinic(self):
        words = {"th": "พบแพทย์ผ่านวิดีโอที่คลินิก", "en": "by video at the clinic", "lo": "ພົບທ່ານໝໍຜ່ານວິດີໂອທີ່ຄລີນິກ"}
        for code, base in LANGS.items():
            for page in ("index.html", "booking/index.html"):
                html = read(base / page)
                self.assertIn(words[code], html, msg=f"{code} {page}")
                self.assertNotRegex(html, r"(ผ่านวิดีโอ|by video|ຜ່ານວິດີໂອ)(\)|\.|<|\s*\()", msg=f"{code} {page}: 'by video' without 'at the clinic'")
        js = read(SITE / "assets/js/i18n.js")
        for phrase in ("พบแพทย์ผ่านวิดีโอที่คลินิก", "See a doctor by video at the clinic", "ພົບທ່ານໝໍຜ່ານວິດີໂອທີ່ຄລີນິກ"):
            self.assertIn(phrase, js)

    def test_one_name_for_the_referral_service(self):
        names = {"th": "ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น", "en": "Referral to Bangkok Hospital Khon Kaen", "lo": "ສົ່ງຕໍ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ"}
        for code, name in names.items():
            home = read(LANGS[code] / "index.html")
            self.assertIn(f'?service=referral">{name}<', home, msg=code)                   # card
            self.assertIn(f'id="referral-h" class="m-title-rise">{name}<', home, msg=code)  # band heading
            self.assertIn(f'choice__title">{name}<', read(LANGS[code] / "booking/index.html"), msg=code)
            for path in lang_pages(code):
                html = read(path)
                for nav in re.findall(r'href="[^"]*#referral"><svg[^>]*>.*?</svg><span>([^<]*)</span>', html):
                    self.assertEqual(nav, name, msg=str(path))
            for other in ("Hospital referral", "Referral center<", ">ส่งต่อโรงพยาบาล<", ">ສົ່ງຕໍ່ໂຮງໝໍ<", "(Referral Center)<span"):
                self.assertNotIn(other, home, msg=f"{code}: {other}")

    def test_one_form_of_the_opening_hours(self):
        """Every 08–20 on a page reads as the language's one form: before it "เปิดทุกวัน " / "Open every day, " /
        "ເປີດທຸກມື້ ", after it " น." / nothing / " ໂມງ" (the hidden-on-phones part of the top bar counts)."""
        forms = {"th": ("เปิดทุกวัน ", "08.00–20.00", " น."), "en": ("open every day, ", "08:00–20:00", ""),
                 "lo": ("ເປີດທຸກມື້ ", "08:00–20:00", " ໂມງ")}
        quiz = {"th": QUIZ / "index.html", "en": QUIZ / "en/index.html", "lo": QUIZ / "lo/index.html"}
        for code, (before, hours, after) in forms.items():
            for path in lang_pages(code) + [quiz[code]]:
                html = read(path)
                body = text(html)
                found = [m.start() for m in re.finditer(r"08[.:]00\s*[–-]\s*20[.:]00", body)]
                self.assertTrue(found, msg=str(path))
                for i in found:
                    self.assertEqual(body[i - len(before):i].lower(), before, msg=f"{path}: {body[max(0, i - 30):i + 20]!r}")
                    self.assertEqual(body[i:i + len(hours)], hours, msg=str(path))
                    self.assertEqual(body[i + len(hours):i + len(hours) + len(after)], after, msg=str(path))
        for path in lang_pages("en"):
            self.assertNotRegex(read(path), r"Open daily|Every day, 08|open every day 08|Open every day 08", msg=str(path))

    def test_line_add_friend_wording(self):
        for path in pages():
            html = read(path)
            self.assertNotRegex(html, r"แอดไลน์|ແອດ LINE|Add LINE @|เพิ่มเพื่อน @bknmuk", msg=str(path))
        self.assertIn('Add @bknmuk on LINE<span class="visually-hidden"> (opens in a new window)</span></a>', read(QUIZ / "en/index.html"))
        self.assertIn("Add @bknmuk on LINE</a>", read(SITE / "404.html"))   # English block of the one 404 page
        self.assertIn("เพิ่มเพื่อน LINE @bknmuk</a>", read(SITE / "index.html"))
        self.assertIn("เพิ่มเพื่อน LINE @bknmuk</a>", read(SITE / "404.html"))
        self.assertIn("ເພີ່ມໝູ່ LINE @bknmuk</a>", read(SITE / "lo/index.html"))

    def test_form_line_buttons_use_the_line_icon(self):
        for code, base in LANGS.items():
            for page in ("booking", "contact"):
                html = read(base / page / "index.html")
                button = re.search(r'<a class="btn btn--line[^"]*line-send[^>]*>.*?</a>', html, re.S).group(0)
                self.assertIn("sprite.svg#i-line", button, msg=f"{code} {page}")
                self.assertNotIn("<path", button, msg=f"{code} {page}: no drawn chat bubble")

    def test_meta_descriptions_are_short(self):
        for path in pages():
            html = read(path)
            for name in ("description", "og:description"):
                m = re.search(r'<meta (?:name|property)="%s" content="([^"]*)"' % name, html)
                if m:
                    self.assertLessEqual(len(H.unescape(m.group(1))), 155, msg=f"{path} {name}")

    def test_inner_page_links_have_no_dot_segments(self):
        for path in pages():
            self.assertNotIn(".././", read(path), msg=str(path))


class Layout(unittest.TestCase):
    def test_home_hero_kicker_hidden_under_640(self):
        css = read(SITE / "assets/css/home.css")
        self.assertRegex(css, r"@media \(max-width: 639px\) \{ \.page-home \.hero__kicker \{ display: none; \} \}")
        self.assertRegex(read(SITE / "assets/css/components.css"), r"\.header-band__name \{\s*display: block;")

    def test_phone_tile_never_breaks(self):
        css = read(SITE / "assets/css/home.css")
        self.assertRegex(css, r"\.tile__hint--phone \{ white-space: nowrap;")
        for code, base in LANGS.items():
            for page in ("index.html", "404.html") if code == "th" else ("index.html",):   # one 404 page (round 9)
                self.assertRegex(read(base / page), r'<span class="tile__hint tile__hint--phone">(096-293-2888|\+66 96 293 2888)</span>',
                                 msg=f"{code} {page}")


class Weight(unittest.TestCase):
    def test_every_sprite_symbol_is_used(self):
        for sprite, root in ((SITE / "assets/icons/sprite.svg", SITE), (QUIZ / "assets/icons/sprite.svg", QUIZ)):
            ids = re.findall(r'<symbol id="([^"]+)"', read(sprite))
            used = set()
            for f in root.rglob("*"):
                if f.suffix in (".html", ".js", ".css") and "tests" not in f.parts:
                    s = read(f)
                    used |= set(re.findall(r"sprite\.svg#([\w-]+)", s)) | set(re.findall(r"#(i-[\w-]+)", s))
            self.assertEqual([i for i in ids if i not in used], [], msg=str(sprite))
            self.assertEqual(sorted(u for u in used if u.startswith("i-") and u not in ids), [], msg=f"{sprite}: missing")

    def test_no_unused_photo(self):
        self.assertFalse((SITE / "assets/img/clinic-front.webp").exists())


class Code(unittest.TestCase):
    def test_one_emergency_bar_rule(self):
        css = read(SITE / "assets/css/components.css")
        self.assertEqual(len(re.findall(r"^\.emergency-bar \{", css, re.M)), 1)

    def test_no_raw_hex_outside_tokens(self):
        for folder in (SITE / "assets/css", QUIZ / "assets/css"):
            for css in folder.glob("*.css"):
                if css.name == "tokens.css":
                    continue
                self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b", read(css)), [], msg=str(css))
        self.assertNotIn("--m-amber", read(SITE / "assets/css/motion.css"))

    def test_comments_point_to_files_in_the_repo(self):
        for path in list((SITE / "assets").rglob("*.css")) + list((SITE / "assets").rglob("*.js")) + \
                list((QUIZ / "assets").rglob("*.css")) + list((QUIZ / "assets").rglob("*.js")):
            s = read(path)
            for stale in ("catalogue.md", "demo.html", "clinic-web-redesign", "partials/"):
                self.assertNotIn(stale, s, msg=f"{path}: {stale}")


if __name__ == "__main__":
    unittest.main()
