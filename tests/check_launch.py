#!/usr/bin/env python3
"""Pre-launch check (not part of CI, run on launch day): python3 tests/check_launch.py [YYYY-MM-DD]

Fails when the review figure on the home pages (T-217) was read more than 30 days before the launch date,
so a stale "5.0 from 12 reviews" never goes live. Re-read the Google Maps listing, update the three home pages
and docs/sources/reviews.md, then run this again."""
import datetime as dt
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOC = (ROOT / "docs/sources/reviews.md").read_text(encoding="utf-8")


def read_date():
    m = re.search(r"(\d{4}-\d{2}-\d{2})", DOC) or re.search(r"(\d{1,2}) (?:Dec|December) (\d{4})", DOC)
    if not m:
        sys.exit("docs/sources/reviews.md: no read date found")
    if m.lastindex == 1:
        return dt.date.fromisoformat(m.group(1))
    return dt.date(int(m.group(2)), 12, int(m.group(1)))


def main():
    launch = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
    read = read_date()
    age = (launch - read).days
    if age > 30:
        sys.exit(f"FAIL: review figure read {read} is {age} days before launch {launch}; re-read the listing first")
    print(f"OK: review figure read {read}, {age} days before launch {launch}")


if __name__ == "__main__":
    main()
