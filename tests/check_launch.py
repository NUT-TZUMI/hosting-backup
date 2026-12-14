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


MONTHS = {name.lower(): i for i, name in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], 1)}
MONTHS.update({name[:3]: i for name, i in list(MONTHS.items())})
MONTHS["sept"] = 9
MONTH = r"(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)\.?"
PATTERNS = (
    (re.compile(r"\b(\d{4})-(\d{2})-(\d{2})(?:[T ][0-9:.]+(?:Z|[+-]\d{2}:?\d{2})?)?\b"), "ymd"),   # ISO date or date-time
    (re.compile(r"\b(\d{1,2}) " + MONTH + r",? (\d{4})\b", re.I), "dmy"),                       # 13 Dec 2026, 13 December 2026
    (re.compile(r"\b" + MONTH + r" (\d{1,2}),? (\d{4})\b", re.I), "mdy"),                        # December 13, 2026, Dec 13 2026
)


def parse_date(text):
    """The first date in text (by position): full ISO (2026-12-13, 2026-12-13T09:00+07:00) or any English month name,
    full or short, day first or month first. None when there is none."""
    found = []
    for pattern, order in PATTERNS:
        for m in pattern.finditer(text):
            g = m.groups()
            try:
                if order == "ymd":
                    day = dt.date(int(g[0]), int(g[1]), int(g[2]))
                elif order == "dmy":
                    day = dt.date(int(g[2]), MONTHS[g[1].lower()], int(g[0]))
                else:
                    day = dt.date(int(g[2]), MONTHS[g[0].lower()], int(g[1]))
            except (ValueError, KeyError):
                continue
            found.append((m.start(), day))
    return min(found)[1] if found else None


def read_date():
    day = parse_date(DOC)
    if day is None:
        sys.exit("docs/sources/reviews.md: no read date found")
    return day


def main():
    launch = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
    read = read_date()
    age = (launch - read).days
    if age > 30:
        sys.exit(f"FAIL: review figure read {read} is {age} days before launch {launch}; re-read the listing first")
    print(f"OK: review figure read {read}, {age} days before launch {launch}")


if __name__ == "__main__":
    main()
