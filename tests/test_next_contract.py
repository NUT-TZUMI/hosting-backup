"""Examples of the new suggestion array. Daily slot and booking shapes remain unchanged."""
import unittest
from test_contract import DOC, valid


class NextContract(unittest.TestCase):
    def test_read_only_route(self):
        route = DOC["paths"]["/slots/next"]
        self.assertEqual(list(route), ["get"])
        self.assertEqual({p["name"] for p in route["get"]["parameters"] if p.get("required")},
                         {"service_id", "date"})
        self.assertEqual(set(route["get"]["responses"]), {"200", "400", "404", "429", "500"})

    def test_only_available_up_to_three(self):
        media = DOC["paths"]["/slots/next"]["get"]["responses"]["200"]["content"]
        schema = media["application/json"]["schema"]
        rows = [dict(service_id="sample", available=True, start=f"2030-01-0{n}T09:00:00+07:00",
                     end=f"2030-01-0{n}T09:30:00+07:00") for n in range(1, 5)]
        for length in range(4):
            self.assertTrue(valid(schema, rows[:length]))
        for bad in (rows, [rows[0], rows[0]], [dict(rows[0], available=False)], [{}]):
            self.assertFalse(valid(schema, bad))
