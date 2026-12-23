"""Contract examples for T-110 use synthetic values only."""
import unittest

from test_contract import DOC, COMMON, REQUEST, RESULT, created, request, valid


class JourneyContract(unittest.TestCase):
    def test_opt_in_and_existing_clients(self):
        self.assertTrue(valid(request("/bookings"), REQUEST))
        self.assertTrue(valid(request("/bookings"), dict(REQUEST, tracking_requested=True)))
        self.assertFalse(valid(request("/bookings"), dict(REQUEST, tracking_requested="true")))
        self.assertTrue(valid(created("/bookings"), RESULT))
        self.assertTrue(valid(created("/bookings"), dict(RESULT, tracking_code="A" * 26)))
        self.assertFalse(valid(created("/bookings"), dict(RESULT, tracking_code="short")))

    def test_private_access_shape_and_media(self):
        access = DOC["components"]["schemas"]["TrackingAccess"]
        data = dict(reference="BKN-AAAAA", tracking_code="A" * 26)
        self.assertTrue(valid(access, data))
        for other in ({"reference": data["reference"]}, dict(data, phone=REQUEST["phone"]),
                      dict(data, tracking_code="0" * 26), dict(data, tracking_code="A" * 25)):
            self.assertFalse(valid(access, other))
        for endpoint, media in (("status", "application/json"), ("calendar", "text/calendar")):
            methods = DOC["paths"]["/bookings/" + endpoint]
            self.assertEqual(list(methods), ["post"])
            self.assertEqual(methods["post"]["requestBody"]["$ref"], "#/components/requestBodies/TrackingAccess")
            self.assertEqual(list(methods["post"]["responses"]["200"]["content"]), [media])

    def test_private_progress_and_calendar(self):
        progress = DOC["components"]["schemas"]["BookingProgress"]
        body = dict.fromkeys(["received_at", "updated_at", "slot_start", "slot_end"], REQUEST["slot_start"])
        body.update(status="confirmed", calendar_available=True)
        self.assertTrue(valid(progress, body))
        for status in ("pending", "cancelled"):
            self.assertFalse(valid(progress, dict(body, status=status)))
            self.assertTrue(valid(progress, dict(body, status=status, calendar_available=False)))
        for field in ("reference", "name", "phone", "tracking_code", "note", "service_id"):
            self.assertFalse(valid(progress, dict(body, **{field: "SYNTHETIC"})))

    def test_callback(self):
        lead = dict(COMMON, topic="other", phone=REQUEST["phone"], preferred_language="lo", assistance="travel")
        self.assertTrue(valid(request("/leads"), lead))
        self.assertFalse(valid(request("/leads"), dict(lead, assistance="unknown")))
        self.assertFalse(valid(request("/leads"), dict(lead, preferred_language="unknown")))
