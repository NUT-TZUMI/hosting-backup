"""Appointment status page (T-215): three languages, noindex, private code never in a URL or storage, mocks in the
proposed v0.3 shape (Codex PR #20/#21). Run: python -m unittest discover -s site/tests -p 'test_*.py'"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
PAGES = {"th": SITE / "status/index.html", "en": SITE / "en/status/index.html", "lo": SITE / "lo/status/index.html"}
JS = (SITE / "assets/js/status.js").read_text(encoding="utf-8")
BANNED = "เพียง เท่านั้น พิเศษ ฟรี ล้ำสมัย ครบวงจร เหนือกว่า สูงกว่า เก่งที่สุด กูรู".split()
LINE = "https://line.me/R/ti/p/@bknmuk"

# BookingProgress from docs/openapi.yaml v0.3 as proposed in PR #20. Used until that contract is on main.
PROGRESS_V03 = {
    "type": "object", "additionalProperties": False,
    "required": ["status", "received_at", "updated_at", "slot_start", "slot_end", "calendar_available"],
    "properties": {
        "status": {"type": "string", "enum": ["pending", "confirmed", "cancelled"]},
        "received_at": {"type": "string", "format": "date-time"},
        "updated_at": {"type": "string", "format": "date-time"},
        "slot_start": {"type": "string", "format": "date-time"},
        "slot_end": {"type": "string", "format": "date-time"},
        "visit_mode": {"type": "string", "enum": ["hospital_in_person", "clinic_telemedicine"]},
        "calendar_available": {"type": "boolean"},
    },
    "allOf": [{"anyOf": [{"properties": {"status": {"type": "string", "enum": ["confirmed"]}}},
                         {"properties": {"calendar_available": {"type": "boolean", "enum": [False]}}}]}],
}


def progress_schema():
    """The contract's BookingProgress once it is on main, else the proposed copy above."""
    try:
        import yaml
        doc = yaml.safe_load((ROOT / "docs/openapi.yaml").read_text(encoding="utf-8"))
        comp = doc["components"]["schemas"]
        if "BookingProgress" in comp:
            return dict(comp["BookingProgress"], components=doc["components"])
    except (ImportError, OSError, KeyError):
        pass
    return PROGRESS_V03


class StatusPages(unittest.TestCase):
    def test_three_languages_noindex_and_links(self):
        for lang, path in PAGES.items():
            html = path.read_text(encoding="utf-8")
            self.assertIn(f'<html lang="{lang}">', html, path)
            self.assertIn('<meta name="robots" content="noindex, nofollow">', html, path)
            self.assertIn('<meta name="referrer" content="no-referrer">', html, path)
            self.assertIn('<meta name="bkn-api-base" content="">', html, path)
            for code in ("th", "en", "lo", "x-default"):
                href = re.search(rf'<link rel="alternate" hreflang="{code}" href="([^"]*)">', html).group(1)
                target = (path.parent / href).resolve() / "index.html"
                self.assertEqual(target, PAGES["th" if code == "x-default" else code].resolve(), path)
            for js in ("i18n", "validate", "api", "forms", "status"):
                self.assertIn(f'assets/js/{js}.js"></script>', html, path)
            self.assertLess(html.index("assets/js/api.js"), html.index("assets/js/status.js"), path)
            self.assertIn("assets/css/motion.css", html, path)

    def test_static_contact_and_emergency(self):
        for lang, path in PAGES.items():
            html = path.read_text(encoding="utf-8")
            off = html[html.index('id="status-off"'): html.index("</div>\n\n", html.index('id="status-off"'))]
            tel = "tel:0962932888" if lang == "th" else "tel:+66962932888"
            self.assertIn(f'href="{tel}"', off, path)
            self.assertIn(f'href="{LINE}"', off, path)
            self.assertIn('href="tel:1669"', off, path)
            self.assertIn('data-mode="off"', off, path)

    def test_form_cannot_put_the_code_in_a_url(self):
        for path in PAGES.values():
            html = path.read_text(encoding="utf-8")
            form = html[html.index('<form id="status-form"'): html.index("</form>")]
            self.assertIn('method="post"', form, path)
            self.assertNotIn("action=", form, path)
            self.assertIn('data-mode="api"', form, path)
            self.assertIn(" hidden>", form.split("\n", 1)[0], path)
            for tag in re.findall(r"<input[^>]*>", form):
                self.assertNotRegex(tag, r'\sname="', path)
                self.assertIn('autocomplete="off"', tag, path)
            for field in ("st-reference", "st-code"):
                self.assertRegex(form, rf'<label class="field__label" for="{field}">[^<]+</label>', path)

    def test_copy_rules(self):
        for lang, path in PAGES.items():
            html = path.read_text(encoding="utf-8")
            for word in BANNED + ["Sssqv7DXV_", "MOCK-", "<textarea"]:
                self.assertNotIn(word, html, f"{path}: {word}")
        en = PAGES["en"].read_text(encoding="utf-8")
        self.assertIn("Bangkok Khon Kaen Clinic, Mukdahan Branch", en)
        self.assertIn("Canceled", en)
        self.assertNotIn("Cancelled", en)
        for path in (PAGES["en"], PAGES["lo"]):
            html = path.read_text(encoding="utf-8")
            self.assertNotIn("096-293-2888", html, path)
        self.assertIn("คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร", PAGES["th"].read_text(encoding="utf-8"))
        for word in BANNED:
            self.assertNotIn(word, JS, word)


class StatusScript(unittest.TestCase):
    def test_code_only_in_post_body(self):
        self.assertIn('BASE + "/bookings/status"', JS)
        self.assertIn('method: "POST"', JS)
        self.assertIn("JSON.stringify({ reference: access.reference, tracking_code: access.tracking_code })", JS)
        self.assertIn('cache: "no-store"', JS)
        self.assertIn('credentials: "omit"', JS)
        code = re.sub(r"/\*.*?\*/|//[^\n]*", "", JS, flags=re.S)    # rules below apply to code, not comments
        for bad in ("localStorage", "sessionStorage", "document.cookie", "pushState", "replaceState",
                    "location.hash", "location.href =", "location.search =", "document.title", "indexedDB",
                    "sendBeacon", "gtag", "dataLayer", "console.log"):
            self.assertNotIn(bad, code, bad)

    def test_mock_and_live_follow_api_js(self):
        self.assertIn("API.isMock ? new URLSearchParams", JS, "mock scenario read only when api.js allowed mock mode")
        self.assertIn('API.mode === "live" ? liveBase()', JS)
        self.assertIn(r"/^https:\/\/[^\s]+$/i", JS, "live only with a real https base")

    def test_calendar_file_is_generic(self):
        ics = JS[JS.index("function buildIcs"): JS.index("function download")]
        for field in ("SUMMARY:", "LOCATION:", "DTSTART:", "DTEND:", "UID:"):
            self.assertIn(field, ics)
        for bad in ("tracking_code", "reference", "visit_mode", "service"):
            self.assertNotIn(bad, ics, bad)
        self.assertIn('calendar_title: "นัดหมาย คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร"', JS)
        self.assertIn("35 ถนนพิทักษ์พนมเขต ต.เมืองมุกดาหาร อ.เมืองมุกดาหาร จ.มุกดาหาร 49000", JS)
        self.assertIn('p.status === "confirmed" && p.calendar_available === true', JS)


class StatusMocks(unittest.TestCase):
    def test_mocks_match_booking_progress(self):
        from openapi_schema_validator import OAS30Validator
        schema = progress_schema()
        seen = {}
        for name in ("status-confirmed.json", "status-pending.json", "status-cancelled.json"):
            data = json.loads((SITE / "mock" / name).read_text(encoding="utf-8"))
            errors = [e.message for e in OAS30Validator(schema).iter_errors(data)]
            self.assertEqual(errors, [], name)
            seen[data["status"]] = data
        self.assertEqual(set(seen), {"pending", "confirmed", "cancelled"})
        self.assertTrue(seen["confirmed"]["calendar_available"])
        self.assertFalse(seen["pending"]["calendar_available"])
        self.assertFalse(seen["cancelled"]["calendar_available"])
        self.assertGreater(seen["confirmed"]["slot_start"], "2030", "future start so the calendar test stays valid")

    def test_not_found_is_the_error_envelope(self):
        data = json.loads((SITE / "mock/status-not-found.json").read_text(encoding="utf-8"))
        self.assertEqual(set(data), {"error"})
        self.assertEqual(data["error"]["code"], "not_found")
        for f in (SITE / "mock").glob("status-*.json"):
            text = f.read_text(encoding="utf-8")
            for key in ('"name"', '"phone"', '"reference"', '"tracking_code"', '"line_id"', '"note"'):
                self.assertNotIn(key, text, f.name)


if __name__ == "__main__":
    unittest.main()
