"""T-219 round 7: contact facts are sourced and written one way; link names start with their visible text.

- Every contact value shown on the pages (and every tel: number) is listed in docs/sources/facts.md, "Contact facts".
- WCAG 2.5.3 (label in name): a link, button or other control with aria-label has no visible text, or its visible
  text (normalized) is inside the label. The fix used on the site: no aria-label, a .visually-hidden suffix instead.
- One wording per fact: the 1719 hotline, the referral center, the footer "member of" line, the Lao brand link.
"""
from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
FACTS = (ROOT / "docs/sources/facts.md").read_text(encoding="utf-8")
CONTACT = FACTS[FACTS.index("## Contact facts"):]


def pages():
    out = [p for p in SITE.rglob("*.html") if "tests" not in p.parts and "mock" not in p.parts]
    return out + list((ROOT / "colorectal-risk-quiz").rglob("*.html")) + [ROOT / "index.html"]


def text_of(html: str) -> str:
    html = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html))


# fact -> values; each must appear on at least one page and in the Contact facts table
VALUES = {
    "hours": ["08.00–20.00", "08:00–20:00"],
    "clinic phone": ["096-293-2888", "+66 96 293 2888", "https://wa.me/66962932888"],
    "hotline": ["สายด่วนโรงพยาบาลกรุงเทพ 1719", "Bangkok Hospital hotline 1719", "ສາຍດ່ວນໂຮງໝໍກຸງເທບ 1719"],
    "address": ["35 ถนนพิทักษ์พนมเขต", "35 Phithak Phanom Khet Road", "49000"],
    "map": ["https://maps.app.goo.gl/CEeWfKvtxEbkavT38"],
    "lao staff": ["พูดภาษาลาวได้", "Lao-speaking staff", "ເວົ້າພາສາລາວໄດ້"],
    "bridge": ["20 นาที", "20 minutes", "20 ນາທີ"],
    "payment": ["เงินสด (เงินบาท)", "cash (Thai baht)", "ເງິນສົດ (ເງິນບາດ)"],
    "hospital address": ["888 หมู่ 16 ถนนมะลิวัลย์", "40000"],
    "dpo": ["043-042-873"],
    "facebook": ["https://www.facebook.com/profile.php?id=61561921286725", "https://www.facebook.com/share/1KH8uB7WfH/"],
    "referral center": ["ศูนย์รับส่งผู้ป่วยทั่วไป (Referral Center)", "general patient referral center (Referral Center)",
                        "ສູນຮັບສົ່ງຄົນເຈັບທົ່ວໄປ (Referral Center)"],
}


class ContactFacts(unittest.TestCase):
    def test_each_value_is_on_the_pages_and_in_facts_md(self):
        everything = "\n".join(p.read_text(encoding="utf-8") for p in pages())
        for fact, values in VALUES.items():
            for v in values:
                self.assertIn(v, everything, f"{fact}: {v!r} is no longer on any page (update the table and this test)")
                self.assertIn(v, CONTACT, f"{fact}: {v!r} is shown on the pages but not sourced in docs/sources/facts.md")

    def test_every_phone_number_on_the_pages_is_sourced(self):
        numbers = set()
        for p in pages():
            numbers.update(re.findall(r'href="(tel:[^"]*)"', p.read_text(encoding="utf-8")))
        self.assertGreaterEqual(len(numbers), 6)
        for n in sorted(numbers):
            self.assertIn(f"`{n}`", CONTACT, f"{n} is on a page but not in the Contact facts table")

    def test_every_row_names_where_it_came_from(self):
        rows = [r for r in CONTACT.splitlines() if r.startswith("| ") and not r.startswith("| Fact") and "---" not in r]
        self.assertGreaterEqual(len(rows), 12)
        for r in rows:
            origin = r.rstrip(" |").rsplit("|", 1)[-1]
            self.assertRegex(origin, r"https://|commit [0-9a-f]{7}|national emergency", r)


class OneWording(unittest.TestCase):
    def test_lao_pages_keep_the_thai_clinic_name(self):
        # settled: the clinic's name is the Thai one on Lao pages too, never a Lao rendering (round 33)
        root = Path(__file__).resolve().parents[2]
        for p in [*(root / "site/lo").rglob("*.html"), *(root / "colorectal-risk-quiz/lo").rglob("*.html")]:
            self.assertNotIn("ສາຂາມຸກດາຫານ", p.read_text(encoding="utf-8"), p)

    def test_1719_one_form_per_language(self):
        banned = ["รพ.กรุงเทพ", "สายด่วนโรงพยาบาลกรุงเทพขอนแก่น 1719", "สายด่วน 1719", "ສາຍດ່ວນໂຮງໝໍກຸງເທບຂອນແກ່ນ 1719",
                  "hotline (from Thai phones)", "ໂຮງໝໍກຸງເທບ (ໂທຈາກເບີໄທ)", "Call the Bangkok Hospital hotline"]
        for p in pages():
            html = p.read_text(encoding="utf-8")
            for b in banned:
                self.assertNotIn(b, html, f"{p}: {b}")
        spec = (Path(__file__).resolve().parents[1] / "DESIGN.md").read_text(encoding="utf-8")
        for b in ("สายด่วน รพ.กรุงเทพ", "สายด่วน 1719"):   # the spec quotes the pages' wording, not an older form (round 31)
            self.assertNotIn(b, spec)
        forms = {"th": "สายด่วนโรงพยาบาลกรุงเทพ", "en": "Bangkok Hospital hotline", "lo": "ສາຍດ່ວນໂຮງໝໍກຸງເທບ"}
        for p in SITE.rglob("*.html"):
            if "tests" in p.parts or "mock" in p.parts:
                continue
            html = p.read_text(encoding="utf-8")
            lang = re.search(r'<html lang="(\w+)"', html).group(1)
            for link in re.findall(r'<a [^>]*href="tel:1719"[^>]*>.*?</a>', html, re.S):
                self.assertIn(forms[lang], text_of(link), f"{p}: {link[:120]}")

    def test_referral_center_wording(self):
        for p in pages():
            t = text_of(p.read_text(encoding="utf-8"))
            for m in re.finditer(r"ศูนย์รับส่งผู้ป่วย|ສູນຮັບສົ່ງຄົນເຈັບ|[Rr]eferral [Cc]enter", t):
                window = t[max(0, m.start() - 40): m.end() + 30]
                self.assertRegex(window, r"ศูนย์รับส่งผู้ป่วยทั่วไป \(Referral Center\)|ສູນຮັບສົ່ງຄົນເຈັບທົ່ວໄປ \(Referral Center\)"
                                         r"|general patient referral center \(Referral Center\)", f"{p}: {window}")

    def test_footer_member_line_is_translated(self):
        want = {"th": "ในเครือ <img", "en": "Member of <img", "lo": "ໃນເຄືອ <img"}
        for p in SITE.rglob("*.html"):
            html = p.read_text(encoding="utf-8")
            if '<p class="site-footer__member">' not in html:
                continue
            lang = re.search(r'<html lang="(\w+)"', html).group(1)
            self.assertIn(f'<p class="site-footer__member">{want[lang]}', html, p)

    def test_lao_route_card_uses_the_thai_clinic_name(self):
        js = (SITE / "assets/js/i18n.js").read_text(encoding="utf-8")
        lo = js[js.index("\n    lo: {"):]
        self.assertIn('mode_clinic_telemedicine_where: "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร', lo)
        self.assertNotIn("Bangkok Khon Kaen Clinic", lo)


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
CONTROLS = {"a", "button", "summary", "input", "select", "textarea"}
ROLES = {"button", "link", "tab", "checkbox", "radio", "switch", "menuitem", "option"}


class Names(HTMLParser):
    """Collects elements with aria-label and their visible text (no aria-hidden, .visually-hidden, svg, script)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.found = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = (a.get("aria-hidden") == "true" or "visually-hidden" in (a.get("class") or "").split()
                  or tag in ("svg", "script", "style", "template"))
        node = {"tag": tag, "a": a, "hidden": hidden, "text": [], "line": self.getpos()[0]}
        if tag in VOID:
            if "aria-label" in a:
                self.found.append(node)
            return
        self.stack.append(node)

    def handle_endtag(self, tag):
        while self.stack:
            n = self.stack.pop()
            if "aria-label" in n["a"]:
                self.found.append(n)
            if n["tag"] == tag:
                break

    def handle_data(self, data):
        if any(n["hidden"] for n in self.stack):
            return
        for n in self.stack:
            n["text"].append(data)


def norm(s: str) -> str:
    return re.sub(r"\s+", "", s).lower()


class LabelInName(unittest.TestCase):
    def test_visible_text_is_in_every_control_label(self):
        checked, bad = 0, []
        for p in pages():
            parser = Names()
            parser.feed(p.read_text(encoding="utf-8"))
            for n in parser.found:
                control = n["tag"] in CONTROLS or n["a"].get("role") in ROLES
                if not control:
                    continue        # landmarks and groups (nav, region, list) name an area, not a control
                checked += 1
                visible = norm("".join(n["text"]))
                if visible and visible not in norm(n["a"]["aria-label"]):
                    bad.append(f"{p.relative_to(ROOT)}:{n['line']} <{n['tag']}> label={n['a']['aria-label']!r} visible={visible!r}")
        self.assertGreater(checked, 20, "icon-only controls still carry labels and are checked")
        self.assertEqual(bad, [])

    def test_header_links_name_starts_with_visible_text(self):
        """The fixed header, floating LINE and quiz links carry no aria-label any more (visually-hidden suffix)."""
        for p in pages():
            html = p.read_text(encoding="utf-8")
            for cls in ("utility-bar__hotline", "phone-pill", "float-line__btn", "brand"):
                for tag in re.findall(rf'<a class="{cls}[ "][^>]*>', html):
                    self.assertNotIn("aria-label", tag, f"{p}: {tag}")
            self.assertNotRegex(html, r'<a class="brand"[^>]*aria-label', p)

    def test_mobile_hides_long_words_from_view_only(self):
        css = (SITE / "assets/css/components.css").read_text(encoding="utf-8")
        self.assertNotRegex(css, r"\.utility-bar__hours-long \{ display: none")
        self.assertNotRegex(css, r"\.btn__label-long \{ display: none")

    def test_the_checker_catches_a_mismatch(self):
        parser = Names()
        parser.feed('<a href="tel:1" aria-label="Call the clinic">Call 1 <span class="visually-hidden">x</span></a>'
                    '<a href="#" aria-label="Menu"><svg><text>x</text></svg></a>')
        labels = [(n["a"]["aria-label"], norm("".join(n["text"]))) for n in parser.found]
        self.assertEqual(labels, [("Call the clinic", "call1"), ("Menu", "")])


if __name__ == "__main__":
    unittest.main()
