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


# ---------- review fixes (P1 / P2) ----------
H1 = {"th": "คู่มือเดินทางสำหรับผู้ป่วยจากสะหวันนะเขต", "en": "Travel guide for patients from Savannakhet",
      "lo": "ຄູ່ມືເດີນທາງ ສຳລັບຄົນເຈັບຈາກສະຫວັນນະເຂດ"}
HOMES = {"th": SITE / "index.html", "en": SITE / "en/index.html", "lo": SITE / "lo/index.html"}
PRIVACY = [SITE / "privacy/index.html", SITE / "en/privacy/index.html", SITE / "lo/privacy/index.html"]
CHROME = [SITE / f for f in ("index.html", "404.html", "booking/index.html", "contact/index.html", "privacy/index.html",
                              "savannakhet/index.html")]
CHROME += [SITE / c / f.relative_to(SITE) for c in ("en", "lo") for f in list(CHROME) if f.name != "404.html"]   # one 404 (round 9)


def block(html, start, end):
    i = html.index(start)
    return html[i: html.index(end, i) + len(end)]


class ReviewFixes(unittest.TestCase):
    def test_documents_say_passport_and_no_border_pass_or_hours_claims(self):
        words = {"th": ("หนังสือเดินทาง (passport)", "3 วัน", "เวลาเปิด-ปิดด่าน</span>"),
                 "en": ("Your passport", "3 days", "Checkpoint hours"),
                 "lo": ("ໜັງສືຜ່ານແດນ (passport)", "3 ມື້", "ເວລາເປີດ-ປິດດ່ານ</span>")}
        for code, path in GUIDES.items():
            html = path.read_text(encoding="utf-8")
            check = block(html, '<section class="section" id="checklist"', "</section>")
            bring = check[check.index("<h3>"):]
            passport, days, hours = words[code]
            self.assertIn(passport, bring, path)
            self.assertNotIn(days, html, path)
            self.assertNotIn(hours, check, path)
            self.assertIn("Friendship Bridge" if code == "en" else ("สะพานมิตรภาพไทย-ลาว แห่งที่ 2" if code == "th" else "ຂົວມິດຕະພາບໄທ-ລາວ ແຫ່ງທີ 2"),
                          check[check.index('class="info-row__value"'):], path)
            self.assertEqual(html.count(VERIFY[code]), 1, f"{path}: say 'check the latest requirements' once")
            self.assertEqual(check.count('class="notice notice--info"'), 1, f"{path}: border-pass note")
            self.assertIn('href="tel:+6642674043"', block(check, '<div class="notice notice--warning', "</div>"), path)

    def test_visa_and_bus_rows(self):
        visa = {"th": "หนังสือเดินทางธรรมดาของ สปป.ลาว: ไม่ต้องขอวีซ่า", "en": "Lao ordinary passport holders don't need a visa (",
                "lo": "ໜັງສືຜ່ານແດນທຳມະດາຂອງ ສປປ ລາວ: ບໍ່ຕ້ອງຂໍວີຊາ"}
        bus = {"th": "(ข้อมูลปี 2564)</span>", "en": "(2021 data).</span>", "lo": "(ຂໍ້ມູນປີ 2021).</span>"}
        for code, path in GUIDES.items():
            html = path.read_text(encoding="utf-8")
            self.assertIn(visa[code], html, path)
            self.assertIn(bus[code], html, path)

    def test_thai_guide_international_numbers_and_thai_phone_notes(self):
        html = GUIDES["th"].read_text(encoding="utf-8")
        main = block(html, "<main", "</main>")
        for href, text in (("tel:+6642674043", "+66 42 674 043"), ("tel:+66962932888", "+66 96 293 2888")):
            self.assertIn(f'href="{href}"', main)
            self.assertIn(text, main)
        self.assertNotIn("tel:042674043", html)
        self.assertNotIn("042 674 043", html)
        self.assertIn('<a href="tel:1178">1178</a> (โทรจากเบอร์ไทย)', main)
        self.assertIn("1719 (โทรจากเบอร์ไทย)</a>", main)

    def test_callback_section(self):
        heads = {"en": "Ask Lao-speaking staff to contact you", "lo": "ໃຫ້ພະນັກງານທີ່ເວົ້າພາສາລາວຕິດຕໍ່ກັບ"}
        for code, path in GUIDES.items():
            html = path.read_text(encoding="utf-8")
            cb = block(html, '<section class="section section--alt" id="callback"', "</section>")
            self.assertIn('<a class="link-phone" href="tel:1669">', cb, path)
            self.assertNotIn("btn--emergency", cb, path)
            if code in heads:
                self.assertIn(f">{heads[code]}</h2>", cb, path)
            self.assertNotIn("ໂທກັບ", cb, path)
        msg = [h for h in parse(GUIDES["th"]).links() if "oaMessage" in h][0]
        text = unquote(msg.split("?", 1)[1])
        self.assertTrue(text.startswith("สวัสดี "), text)
        self.assertNotIn("ค่ะ", text)

    def test_route_sketch(self):
        for path in GUIDES.values():
            sketch = block(path.read_text(encoding="utf-8"), '<svg class="route-sketch"', "</svg>")
            sizes = [int(s) for s in re.findall(r"font-size:(\d+)px", sketch)]
            self.assertTrue(sizes and min(sizes) >= 19, (path, sizes))
            self.assertRegex(sketch, r'<text x="330" y="56"', path)
            self.assertIn("stroke:var(--c-navy-700)", sketch, path)
            self.assertNotIn("--c-red-600);stroke-width:5", sketch, path)
            for words in ("ไม่ตามมาตราส่วน", "not to scale", "Not to scale", "ບໍ່ຕາມມາດຕາສ່ວນ"):
                self.assertNotIn(words, sketch, path)

    def test_body_class_theme_colour_and_lao_font(self):
        for path in list(GUIDES.values()) + PRIVACY:
            html = path.read_text(encoding="utf-8")
            self.assertRegex(html, r'<body class="has-emergency-bar[" ]', path)
        for path in GUIDES.values():
            self.assertIn('<meta name="theme-color" content="#092C74">', path.read_text(encoding="utf-8"), path)
        for path in (GUIDES["lo"], SITE / "lo/booking/index.html"):
            self.assertIn('<link rel="preload" href="../../assets/fonts/NotoSansLao.woff2" as="font" type="font/woff2" crossorigin>',
                          path.read_text(encoding="utf-8"), path)

    def test_one_title_wording(self):
        for code, path in GUIDES.items():
            html = path.read_text(encoding="utf-8")
            self.assertIn(f"<title>{H1[code]} —", html, path)
            self.assertIn(f"<h1>{H1[code]}</h1>", html, path)
            lao = block(HOMES[code].read_text(encoding="utf-8"), '<p class="lao__guide">', "</p>")
            self.assertIn(f"<span>{H1[code]}</span>", lao, code)

    def test_guide_is_findable(self):
        for code, path in HOMES.items():
            tiles = block(path.read_text(encoding="utf-8"), '<nav class="quick-tiles"', "</nav>")
            self.assertIn('href="savannakhet/"', tiles, code)
        for path in CHROME:
            html = path.read_text(encoding="utf-8")
            self.assertNotRegex(html, r'href="[^"]*#lao"', path)
            for part in (block(html, '<div class="nav-drawer__panel">', "</nav>"), block(html, '<footer class="site-footer">', "</footer>")):
                hrefs = re.findall(r'href="([^"]*savannakhet/)"', part)
                self.assertEqual(len(hrefs), 1, path)
                lang_root = SITE / path.relative_to(SITE).parts[0] if path.relative_to(SITE).parts[0] in ("en", "lo") else SITE
                self.assertEqual((path.parent / hrefs[0]).resolve(), (lang_root / "savannakhet").resolve(), path)

    def test_service_cards_only_say_what_the_service_is(self):
        for code, path in HOMES.items():
            grid = block(path.read_text(encoding="utf-8"), '<ul class="service-grid">', "</ul>")
            descs = re.findall(r'<p class="service-card__desc">(.*?)</p>', grid, re.S)[:-1]  # the last card calls 1669
            # T-219 round 6: general, check-up, vaccine and consultation have no line (it only repeated the name)
            self.assertEqual(len(descs), 4, code)
            for d in descs:
                for words in ("LINE", "โทรนัด", "สอบถาม", "Call to book", "Ask on", "Contact us", "ໂທນັດ", "ສອບຖາມ"):
                    self.assertNotIn(words, d, (code, d))


    def test_english_booking_wording(self):
        js = (SITE / "assets/js/i18n.js").read_text(encoding="utf-8")
        self.assertIn('contact_back: "ask our staff to contact you"', js)   # T-219 wording
        self.assertIn('route_not_online: "This option can\'t be booked online yet. Message us on"', js)
        html = (SITE / "en/booking/index.html").read_text(encoding="utf-8")
        self.assertIn("<span>This service can't be booked online yet. Message us on</span>", html)
        self.assertIn('LINE @bknmuk</a> or <a href="https://wa.me/66962932888" rel="noopener">WhatsApp</a>, or '
                      '<a id="service-offline-contact" href="../contact/?topic=booking">ask our staff to contact you</a>.</p>', html)
        self.assertNotIn("T-215 status page", (SITE / "assets/css/components.css").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
