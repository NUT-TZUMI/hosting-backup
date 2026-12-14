"""T-219 round 9: focus outlines, 1719 suffix, guide wording, booking field and confirmation, mock services.
Run: python -m unittest discover -s site/tests -p 'test_*.py'"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
QUIZ = ROOT / "colorectal-risk-quiz"
HOMES = {"th": SITE / "index.html", "en": SITE / "en/index.html", "lo": SITE / "lo/index.html"}
GUIDES = {"th": SITE / "savannakhet/index.html", "en": SITE / "en/savannakhet/index.html",
          "lo": SITE / "lo/savannakhet/index.html"}


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def text_of(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()


def css_rules(css: str):
    """(selector, body) for every plain rule, @media blocks flattened."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for m in re.finditer(r"([^{}@]+)\{([^{}]*)\}", css):
        yield m.group(1).strip(), m.group(2)


class FocusOutline(unittest.TestCase):
    def test_no_outline_none_except_the_base_focus_rule(self):
        """forced-colors mode drops box-shadow: an `outline: none` / `0` would leave no focus ring at all."""
        sheets = list((SITE / "assets/css").glob("*.css")) + list((QUIZ / "assets/css").glob("*.css"))
        self.assertGreaterEqual(len(sheets), 4)
        found = []
        for sheet in sheets:
            for selector, body in css_rules(read(sheet)):
                if re.search(r"(?:^|;|\s)outline(?:-style|-width)?\s*:\s*(?:none|0(?:px)?)\s*(?:;|!|$)", body.strip()):
                    found.append((sheet.name, selector))
        self.assertEqual(found, [("base.css", ":focus")], "use `outline: 2px solid transparent` instead")
        base = read(SITE / "assets/css/base.css")
        self.assertRegex(base, r":focus-visible \{ outline: 2px solid transparent;")

    def test_inline_styles_do_not_remove_outlines(self):
        for p in list(SITE.rglob("*.html")) + list(QUIZ.rglob("*.html")):
            if "tests" in p.parts:
                continue
            self.assertNotRegex(read(p), r"outline\s*:\s*(none|0)", str(p))


class Hotline1719(unittest.TestCase):
    SUFFIX = {"en": "(from Thai phones)", "lo": "(ໂທຈາກເບີໄທ)"}

    def test_every_1719_link_on_en_and_lo_pages_says_from_thai_phones(self):
        pages = [p for p in SITE.rglob("*.html") if "tests" not in p.parts and "mock" not in p.parts]
        pages += list(QUIZ.rglob("*.html"))
        counted = 0
        for p in pages:
            html = read(p)
            lang = re.search(r'<html lang="(\w+)"', html).group(1)
            if lang not in self.SUFFIX:
                continue
            for link in re.findall(r'<a [^>]*href="tel:1719"[^>]*>.*?</a>', html, re.S):
                counted += 1
                self.assertIn(self.SUFFIX[lang], text_of(link), f"{p}: {link[:160]}")
        self.assertGreaterEqual(counted, 24, "header, menu and footer on 5 pages in 2 languages, plus body links")


class GuideWording(unittest.TestCase):
    def test_guides_use_the_home_referral_sentence(self):
        for code, home in HOMES.items():
            sentence = re.search(r"<p>([^<]*\(Referral Center\)[^<]*)</p>", read(home)).group(1)
            self.assertIn(sentence, read(GUIDES[code]), code)

    def test_guides_map_button_uses_the_common_label(self):
        label = {"th": "เปิดใน Google Maps", "en": "Open in Google Maps", "lo": "ເປີດໃນ Google Maps"}
        for code, guide in GUIDES.items():
            html = read(guide)
            button = re.search(r'<a class="btn btn--primary btn--lg[^"]*" href="https://maps\.app\.goo\.gl/[^"]*"[^>]*>.*?</a>',
                               html, re.S).group(0)
            self.assertEqual(text_of(button), label[code], code)
            self.assertNotRegex(html, r"เปิดแผนที่ใน Google Maps|ເປີດແຜນທີ່ໃນ Google Maps", code)


class Booking(unittest.TestCase):
    PAGES = {"th": SITE / "booking/index.html", "en": SITE / "en/booking/index.html", "lo": SITE / "lo/booking/index.html"}

    def test_date_field_does_not_flip(self):
        for code, p in self.PAGES.items():
            field = re.search(r'<div class="[^"]*" data-field="date">', read(p)).group(0)
            self.assertNotIn("m-calendar-flip", field, code)
        self.assertIn("m-calendar-flip", read(HOMES["th"]), "the booking tile keeps its flip")

    def test_no_slots_note_and_past_date_say_the_chosen_day(self):
        want = {"th": "วันที่เลือกไม่มีเวลาว่าง", "en": "No available times on the chosen day.", "lo": "ມື້ທີ່ເລືອກບໍ່ມີເວລາວ່າງ"}
        for code, p in self.PAGES.items():
            note = re.search(r'<p class="notice notice--info" id="slot-note" hidden>(.*?)</p>', read(p), re.S).group(1)
            self.assertTrue(text_of(note).startswith(want[code]), f"{code}: {note}")
        js = read(SITE / "assets/js/i18n.js")
        past = dict(re.findall(r'\n    (th|en|lo): \{.*?date_past: "([^"]*)"', js, re.S))
        self.assertEqual(past, {"th": "วันที่เลือกผ่านไปแล้ว กรุณาเลือกวันนี้หรือวันถัดไป",
                                "en": "The chosen day has passed. Please choose today or a later day.",
                                "lo": "ມື້ທີ່ເລືອກຜ່ານໄປແລ້ວ ກະລຸນາເລືອກມື້ນີ້ ຫຼື ມື້ຕໍ່ໄປ"})
        self.assertNotIn("ມື້ນີ້", past["lo"].split()[0], "'today has passed' would contradict 'choose today'")

    def test_confirmation_mode_term_and_value_start_hidden_together(self):
        for code, p in self.PAGES.items():
            self.assertRegex(read(p), r'<dt id="done-mode-row" hidden>[^<]+</dt><dd id="done-mode" hidden></dd>', code)


class MockServices(unittest.TestCase):
    def test_samples_are_clinic_services_not_hospital_specialists(self):
        """DESIGN 9.17: hospital-only services never appear as clinic services, not even in mock data."""
        for name in ("services.json", "services.en.json", "services.lo.json"):
            data = json.loads(read(SITE / "mock" / name))
            self.assertEqual([s["id"] for s in data], ["mock-general", "mock-referral", "mock-phone-only"], name)
            text = json.dumps(data, ensure_ascii=False)
            self.assertNotRegex(text, r"(?i)specialist|เฉพาะทาง|ຊ່ຽວຊານ", name)
            routed = data[1]
            self.assertEqual(routed["visit_modes"], ["clinic_telemedicine", "hospital_in_person"], name)
        for p in (ROOT / "api/db.py", SITE / "mock/booking-created.json", SITE / "mock/slots.json"):
            self.assertNotIn("mock-specialist", read(p), p)


if __name__ == "__main__":
    unittest.main()
