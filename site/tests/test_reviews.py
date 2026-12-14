"""Patient impressions section on the home pages (T-217).
Run: python -m unittest discover -s site/tests -p 'test_*.py'"""
import base64
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
SOURCES = ROOT / "docs/sources/reviews.md"
HOMES = {"th": SITE / "index.html", "en": SITE / "en/index.html", "lo": SITE / "lo/index.html"}
LISTING = "https://maps.app.goo.gl/CEeWfKvtxEbkavT38"
BANNED = "เพียง เท่านั้น พิเศษ ฟรี ล้ำสมัย ครบวงจร เหนือกว่า สูงกว่า เก่งที่สุด กูรู".split()
HEADINGS = {"th": "ความประทับใจของผู้รับบริการ", "en": "What patients say", "lo": "ຄວາມປະທັບໃຈຂອງຜູ້ມາໃຊ້ບໍລິການ"}
# Reviewers' full names must never appear in the repo, so the test keeps them encoded, not as text.
FORBIDDEN = [base64.b64decode(x).decode("utf-8") for x in (
    "4Lib4Li04LiV4Li04LiK4Lix4Lii", "Q2hhcmVlcmF0", "QXJkd2ljaGFp", "4LiI4Li44Lis4Liy4Lin4Lij4Lij4LiT",
    "QXJvb25yYXQ=", "VGhpdGFzYW4=", "SmlkYXBh", "4LiZ4Lik4Lih4Lil")]


def section(html):
    i = html.index('<section class="section reviews" id="reviews"')
    return html[i: html.index("</section>", i) + len("</section>")]


class Texts(HTMLParser):
    """Visible text per element class we care about."""

    def __init__(self):
        super().__init__()
        self.stack, self.quotes, self.text = [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.stack.append((tag, a.get("class", "")))
        if tag == "blockquote":
            self.quotes.append("")

    def handle_endtag(self, tag):
        while self.stack:
            t, _ = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, data):
        if any(t == "blockquote" for t, _ in self.stack):
            self.quotes[-1] += data
        if data.strip():
            self.text.append(data.strip())


def parse(fragment):
    p = Texts()
    p.feed(fragment)
    return p


def source_quotes():
    """The Thai quotes from the 'Chosen reviews' table of docs/sources/reviews.md, in order."""
    md = SOURCES.read_text(encoding="utf-8")
    table = md[md.index("## Chosen reviews"): md.index("## Left out on purpose")]
    rows = [r for r in table.splitlines() if re.match(r"\|\s*\d+\s*\|", r)]
    quotes = [r.split("|")[4].strip() for r in rows if re.search("[฀-๿]", r.split("|")[4])]
    return quotes


class Reviews(unittest.TestCase):
    def test_section_on_every_home_page_after_services(self):
        for code, path in HOMES.items():
            html = path.read_text(encoding="utf-8")
            sec = section(html)
            self.assertIn(f'<h2 id="reviews-h" class="m-title-rise">{HEADINGS[code]}</h2>', sec, code)
            self.assertLess(html.index('id="services"'), html.index('id="reviews"'), code)
            self.assertLess(html.index('id="reviews"'), html.index('id="visit"'), code)
            self.assertIn("reviews.js", html, code)

    def test_five_cards_quotes_match_the_sources_file(self):
        expected = source_quotes()
        self.assertEqual(len(expected), 5, expected)
        th = parse(section(HOMES["th"].read_text(encoding="utf-8")))
        self.assertEqual([q.strip() for q in th.quotes], expected)
        for code in ("en", "lo"):
            sec = section(HOMES[code].read_text(encoding="utf-8"))
            self.assertEqual(sec.count('<li class="review-card"'), 5, code)
            self.assertEqual(len(parse(sec).quotes), 5, code)
            note = "Translated from Thai reviews." if code == "en" else "ແປຈາກຣີວິວພາສາໄທ."
            self.assertEqual(sec.count(note), 1, code)            # T-219 round 4: once under the heading
            self.assertIn(f'<p class="reviews__tr">{note}</p>', sec, code)
            self.assertNotIn("review-card__tr", sec, code)
            md = SOURCES.read_text(encoding="utf-8")
            for q in parse(sec).quotes:
                self.assertIn(q.strip(), md, (code, q))   # translations are recorded in the sources file too
        self.assertEqual(section(HOMES["th"].read_text(encoding="utf-8")).count('<li class="review-card"'), 5)

    def test_no_full_names_in_site_or_docs(self):
        for base in (SITE, ROOT / "docs"):
            for f in base.rglob("*"):
                if f.is_file() and f.suffix in (".html", ".md", ".js", ".css", ".json", ".py", ".txt", ".yaml", ".svg"):
                    text = f.read_text(encoding="utf-8", errors="ignore").lower()
                    for name in FORBIDDEN:
                        self.assertNotIn(name.lower(), text, f)

    def test_rating_count_date_and_link(self):
        for code, path in HOMES.items():
            sec = section(path.read_text(encoding="utf-8"))
            links = re.findall(r'<a [^>]*href="([^"]+)"[^>]*>', sec)
            self.assertEqual(links, [LISTING], code)
            a = re.search(r'<a [^>]*href="%s"[^>]*>' % re.escape(LISTING), sec).group(0)
            self.assertIn('rel="noopener"', a)
            self.assertNotIn("target=", a)
            self.assertIn("5.0", sec)
            self.assertIn("12", sec)
            self.assertIn('<time datetime="2026-12-13">', sec)
            stars = re.search(r'<span class="reviews__score" aria-hidden="true">[^<]*<span class="reviews__stars">★★★★★</span></span>', sec)
            self.assertTrue(stars, code)
            # T-219 round 6: what a screen reader says (the stars are hidden) reads as one sentence
            rating = re.search(r'<p class="reviews__rating[^"]*">(.*?)</p>', sec).group(1)
            spoken = re.sub(r"<[^>]+>", "", re.sub(r'<span class="reviews__score" aria-hidden="true">.*?</span></span>', "", rating))
            said = {"th": "คะแนน 5.0 จาก 5 เฉลี่ยจาก 12 รีวิวบน Google Maps (ข้อมูล ณ 13 ธ.ค. 2569)",
                    "en": "Rated 5.0 out of 5, the average of 12 Google Maps reviews (as of December 13, 2026)",
                    "lo": "ຄະແນນ 5.0 ຈາກ 5 ສະເລ່ຍຈາກ 12 ຣີວິວໃນ Google Maps (ຂໍ້ມູນ ວັນທີ 13 ທັນວາ 2026)"}[code]
            self.assertEqual(spoken, said, code)
        th = section(HOMES["th"].read_text(encoding="utf-8"))
        self.assertIn("จาก 12 รีวิวบน Google Maps (ข้อมูล ณ", th)
        self.assertIn("อ่านรีวิวทั้งหมดบน Google Maps", th)
        self.assertIn("ความเห็นจากผู้รับบริการแต่ละราย ประสบการณ์ของแต่ละคนอาจแตกต่างกัน", th)
        for word in ("เพียบ", "มากมาย", "หลายร้อย", "many reviews", "lots of"):
            self.assertNotIn(word, th + section(HOMES["en"].read_text(encoding="utf-8")))

    def test_no_images_and_no_reviewer_details(self):
        for code, path in HOMES.items():
            sec = section(path.read_text(encoding="utf-8"))
            for tag in ("<img", "<picture", "<video", "background-image", "<iframe"):
                self.assertNotIn(tag, sec, (code, tag))
            # cards show the source label only: no guessed dates
            for word in ("เดือนก่อน", "ปีก่อน", "months ago", "years ago", "ເດືອນກ່ອນ", "ປີກ່ອນ"):
                self.assertNotIn(word, sec, (code, word))

    def test_carousel_markup_is_accessible(self):
        for code, path in HOMES.items():
            sec = section(path.read_text(encoding="utf-8"))
            view = re.search(r'<div class="reviews__viewport"[^>]*>', sec).group(0)
            for attr in ('id="reviews-viewport"', 'role="region"', 'tabindex="0"', "aria-label="):
                self.assertIn(attr, view, (code, attr))
            self.assertIn('<div class="reviews__controls" hidden>', sec, code)   # shown by JS only
            btns = re.findall(r'<button [^>]*>', sec)
            self.assertEqual(len(btns), 2, code)
            for b in btns:
                self.assertIn('type="button"', b)
                self.assertIn('aria-controls="reviews-viewport"', b)
                self.assertRegex(b, r'aria-label="[^"]{3,}"')
            self.assertIn('<ul class="reviews__track m-stagger">', sec, code)
            self.assertNotIn("autoplay", sec.lower())

    def test_css_sizes_snap_and_reduced_motion(self):
        css = (SITE / "assets/css/home.css").read_text(encoding="utf-8")
        part = css[css.index("Patient impressions (T-217)"):]
        self.assertIn("scroll-snap-type: x mandatory", part)
        self.assertIn("scroll-snap-align: start", part)
        self.assertRegex(part, r"\.reviews__btn \{[^}]*width: var\(--tap\); height: var\(--tap\)")
        self.assertIn("(min-width: 1024px) { .review-card { flex-basis: calc((100% - 2 * var(--space-4)) / 3); } }", part)
        self.assertRegex(part, r"\.review-card \{[^}]*flex: 0 0 85%; min-width: 0")
        self.assertRegex(part, r"\.reviews__viewport \{[^}]*overflow-x: auto")
        # smooth scrolling only when motion is welcome
        smooth = part.index("scroll-behavior: smooth")
        self.assertGreater(smooth, part.index("prefers-reduced-motion: no-preference"))
        js = (SITE / "assets/js/reviews.js").read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion: reduce", js)
        self.assertNotRegex(js, r"setInterval|setTimeout")   # no autoplay

    def test_own_words_have_no_banned_ad_words(self):
        for code, path in HOMES.items():
            p = parse(section(path.read_text(encoding="utf-8")))
            words = " ".join(p.text)
            for word in BANNED + ["ยอดเยี่ยม", "ที่สุด"]:
                self.assertNotIn(word, words, (code, word))

    def test_sources_file_records_rules_and_exclusions(self):
        md = SOURCES.read_text(encoding="utf-8")
        for bit in (LISTING, "13 Dec 2026", "5.0", "12 reviews", "hss.moph.go.th/fileupload/2568-A00369.pdf",
                    "หมวด ก ข้อ 23", "หมวด ร ข้อ 19", "มาตรา 38", "ยอดเยี่ยม", "Short or empty"):
            self.assertIn(bit, md, bit)
        design = (SITE / "DESIGN.md").read_text(encoding="utf-8")
        self.assertIn("## 13. Before launch: advertising approval", design)
        self.assertIn("Patient impressions (T-217)", design[design.index("## 13. Before launch"):])


if __name__ == "__main__":
    unittest.main()
