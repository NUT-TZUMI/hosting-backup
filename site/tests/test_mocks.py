"""Every file in site/mock/ must match docs/openapi.yaml.
Run: python -m unittest discover -s site/tests -p 'test_*.py'   (needs tests/ci-requirements.txt)"""
import json
import unittest
from pathlib import Path

import yaml
from openapi_schema_validator import OAS30Validator

ROOT = Path(__file__).resolve().parents[2]
DOC = yaml.safe_load((ROOT / "docs/openapi.yaml").read_text(encoding="utf-8"))
MOCK = ROOT / "site/mock"


def schema(ref_or_schema):
    return dict(ref_or_schema, components=DOC["components"])


def response(path, method, code):
    resp = DOC["paths"][path][method]["responses"][code]
    if "$ref" in resp:
        resp = DOC["components"]["responses"][resp["$ref"].rsplit("/", 1)[1]]
    return resp["content"]["application/json"]["schema"]


def check(test, sch, file):
    data = json.loads((MOCK / file).read_text(encoding="utf-8"))
    errors = [e.message for e in OAS30Validator(schema(sch)).iter_errors(data)]
    test.assertEqual(errors, [], file)
    return data


class Mocks(unittest.TestCase):
    def test_services(self):
        data = check(self, response("/services", "get", "200"), "services.json")
        self.assertTrue(any(s.get("visit_modes") for s in data), "one service shows the route choice")
        # T-208: the preview shows the clinic's real services (hospital site, owner's knowledge base), no "[ตัวอย่าง]"
        self.assertEqual([s["name"] for s in data][0], "ตรวจรักษาโรคทั่วไปโดยแพทย์")
        for lang, mark in (("en", ""), ("lo", "")):   # T-207: same services, translated names
            other = check(self, response("/services", "get", "200"), f"services.{lang}.json")
            self.assertEqual([(s["id"], s.get("visit_modes"), s["bookable_online"]) for s in other],
                             [(s["id"], s.get("visit_modes"), s["bookable_online"]) for s in data])
            self.assertTrue(all(s["name"] and "[" not in s["name"] for s in other), lang)

    def test_slots(self):
        data = check(self, response("/slots", "get", "200"), "slots.json")
        services = {s["id"] for s in json.loads((MOCK / "services.json").read_text(encoding="utf-8"))}
        self.assertTrue({s["service_id"] for s in data} <= services)

    def test_created(self):
        check(self, response("/bookings", "post", "201"), "booking-created.json")
        check(self, response("/leads", "post", "201"), "lead-created.json")

    def test_errors(self):
        codes = {}
        for f in ("error-slot-unavailable.json", "error-rate-limited.json", "error-server.json"):
            codes[f] = check(self, response("/bookings", "post", "409"), f)["error"]["code"]
        self.assertEqual(codes["error-slot-unavailable.json"], "slot_unavailable")
        self.assertEqual(codes["error-rate-limited.json"], "rate_limited")
        self.assertEqual(codes["error-server.json"], "server_error")

    def test_no_personal_data(self):
        for f in MOCK.glob("*.json"):
            text = f.read_text(encoding="utf-8")
            for key in ('"name":', '"phone":', '"line_id":', '"note":'):
                if not f.name.startswith("services") or key != '"name":':
                    self.assertNotIn(key, text, f.name)




class MockOnlyLocal(unittest.TestCase):
    def test_mock_mode_is_local_only_and_not_published(self):
        root = Path(__file__).resolve().parents[2]
        api = (root / "site/assets/js/api.js").read_text(encoding="utf-8")
        self.assertIn('root.location.protocol === "file:"', api)
        self.assertIn("!LOCAL ? null", api, "?mock= must do nothing on the published site")
        self.assertIn("--exclude 'mock/'", (root / ".github/workflows/pages.yml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
