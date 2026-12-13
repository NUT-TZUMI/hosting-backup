"""Run with python -m unittest discover -s tests -p test_contract.py."""
from pathlib import Path
import unittest

import yaml
from openapi_schema_validator import OAS30Validator
from openapi_spec_validator import validate

DOC = yaml.safe_load((Path(__file__).resolve().parents[1] / "docs/openapi.yaml").read_text())
COMMON = dict(name="SYNTHETIC", consent_pdpa=True, consent_version="demo")
REQUEST = dict(COMMON, service_id="test", phone="+856 00 00000000",
               slot_start="2030-01-01T08:00:00+07:00")
RESULT = dict(reference="TEST", status="pending", service_id="test",
              slot_start=REQUEST["slot_start"])


def valid(schema, value):
    # Keep references local to the reviewed document.
    return OAS30Validator(dict(schema, components=DOC["components"])).is_valid(value)


def request(path):
    return DOC["paths"][path]["post"]["requestBody"]["content"]["application/json"]["schema"]


def created(path):
    return DOC["paths"][path]["post"]["responses"]["201"]["content"]["application/json"]["schema"]


class Contract(unittest.TestCase):
    def test_document(self):
        validate(DOC)

    def test_leads(self):
        lead = dict(COMMON, topic="other")
        for extra in ({}, {"line_id": " "}, {"phone": "+" * 9}):
            self.assertFalse(valid(request("/leads"), dict(lead, **extra)))
        for extra in ({"line_id": "test"}, {"phone": "000000000"},
                      {"line_id": "test", "phone": "000000000"}):
            self.assertTrue(valid(request("/leads"), dict(lead, **extra)))

    def test_phone(self):
        for phone in (" " * 9, "+" * 9, "0" * 8, "0" * 16, "000+000000"):
            self.assertFalse(valid(request("/bookings"), dict(REQUEST, phone=phone)))
        for phone in ("0" * 9, "+" + "0" * 15, REQUEST["phone"]):
            self.assertTrue(valid(request("/bookings"), dict(REQUEST, phone=phone)))

    def test_consent(self):
        for path, body in (("/bookings", REQUEST), ("/leads", dict(COMMON, topic="other", line_id="test"))):
            for field, value in (("consent_pdpa", False), ("name", " "), ("consent_version", "")):
                self.assertFalse(valid(request(path), dict(body, **{field: value})))
            self.assertFalse(valid(request(path), {k:v for k,v in body.items() if k != "consent_pdpa"}))

    def test_modes_languages(self):
        for mode in ("hospital_in_person", "clinic_telemedicine"):
            for lang in ("th", "lo", "en", "zh", "vi"):
                self.assertTrue(valid(request("/bookings"), dict(REQUEST, visit_mode=mode, preferred_language=lang)))
        self.assertFalse(valid(request("/bookings"), dict(REQUEST, visit_mode="other")))

    def test_creation(self):
        self.assertTrue(valid(created("/bookings"), RESULT))
        self.assertTrue(valid(created("/leads"), {"id": "test"}))
        for status in ("confirmed", "cancelled"):
            self.assertFalse(valid(created("/bookings"), dict(RESULT, status=status)))
        for field in ("phone", "name", "note"):
            self.assertFalse(valid(created("/bookings"), dict(RESULT, **{field:"TEST"})))
            self.assertFalse(valid(created("/leads"), {"id":"test", field:"TEST"}))
