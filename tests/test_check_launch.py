"""tests/check_launch.py reads the review date in any English month name or full ISO form (T-219 round 7)."""
import datetime as dt
import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("check_launch", pathlib.Path(__file__).resolve().parent / "check_launch.py")
check_launch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_launch)


class ParseDate(unittest.TestCase):
    def test_every_month_name_both_orders(self):
        names = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                 "November", "December"]
        for i, name in enumerate(names, 1):
            want = dt.date(2027, i, 9)
            for text in (f"Read on 9 {name} 2027.", f"Read on 9 {name[:3]} 2027", f"read {name} 9, 2027",
                         f"{name[:3]}. 9 2027", f"9 {name.upper()} 2027"):
                self.assertEqual(check_launch.parse_date(text), want, text)
        self.assertEqual(check_launch.parse_date("on 30 Sept 2027"), dt.date(2027, 9, 30))

    def test_iso_dates_and_times(self):
        self.assertEqual(check_launch.parse_date("read 2027-02-28"), dt.date(2027, 2, 28))
        self.assertEqual(check_launch.parse_date("at 2027-02-28T09:15:00+07:00"), dt.date(2027, 2, 28))
        self.assertEqual(check_launch.parse_date("at 2027-02-28T02:15Z"), dt.date(2027, 2, 28))

    def test_first_date_wins_and_bad_dates_are_skipped(self):
        self.assertEqual(check_launch.parse_date("Read 13 Dec 2026; checked again 2027-01-05"), dt.date(2026, 12, 13))
        self.assertEqual(check_launch.parse_date("2026-13-45 then 1 May 2027"), dt.date(2027, 5, 1))
        self.assertEqual(check_launch.parse_date("31 February 2027 or March 3, 2027"), dt.date(2027, 3, 3))
        self.assertIsNone(check_launch.parse_date("13 ธ.ค. 2569 only"))

    def test_the_real_source_file(self):
        self.assertEqual(check_launch.read_date(), dt.date(2026, 12, 13))


if __name__ == "__main__":
    unittest.main()
