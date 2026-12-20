#!/usr/bin/env python3
"""Check WCAG 2.1 contrast of the design-token colour pairs used by the components.

Reads hex values from site/assets/css/tokens.css, so the check follows the tokens.
Exit code 1 if any pair fails, so CI (owned by Codex, T-102) can run it as-is:

    python3 site/design-system/tools/check_contrast.py

Owner: Claude (frontend). Task: T-201.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOKENS = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "css", "tokens.css"))

# (foreground token, background token, minimum ratio, where it is used)
# 4.5 = normal text, 3.0 = large text (>= 24 px or >= 19 px bold) and UI parts like borders/focus.
PAIRS = [
    ("--c-focus", "--c-white", 3.0, "focus ring on page (WCAG 1.4.11)"),
    ("--c-sun-400", "--c-navy-900", 3.0, "focus ring on navy (WCAG 1.4.11)"),
    ("--c-sky-300", "--c-navy-950", 4.5, "hero kicker, darkest end of the hero gradient"),
    ("--c-sky-300", "--c-navy-900", 4.5, "hero kicker: it sits in the top half of the hero, before the navy-900 stop at 62%"),
    ("--c-gray-900", "--c-white", 4.5, "body text on page"),
    ("--c-gray-900", "--c-navy-050", 4.5, "body text on alternate section"),
    ("--c-gray-600", "--c-white", 4.5, "muted text on page"),
    ("--c-gray-600", "--c-navy-050", 4.5, "muted text on alternate section"),
    ("--c-navy-900", "--c-white", 4.5, "headings"),
    ("--c-navy-700", "--c-white", 4.5, "links"),
    ("--c-navy-700", "--c-navy-050", 4.5, "links on alternate section"),
    ("--c-navy-700", "--c-navy-100", 4.5, "label / badge on tint"),
    ("--c-white", "--c-navy-900", 4.5, "primary button"),
    ("--c-white", "--c-navy-700", 4.5, "primary button hover"),
    ("--c-white", "--c-red-600", 4.5, "emergency button"),
    ("--c-white", "--c-red-700", 4.5, "emergency button hover"),
    ("--c-red-700", "--c-white", 4.5, "error text"),
    ("--c-red-700", "--c-red-050", 4.5, "danger notice / emergency bar"),
    ("--c-green-700", "--c-green-050", 4.5, "success colours (the quiz low-risk result uses the same pair)"),
    ("--c-amber-700", "--c-amber-050", 4.5, "warning notice / placeholder"),
    ("--c-navy-700", "--c-blue-050", 4.5, "info notice"),
    ("--c-gray-900", "--c-amber-050", 4.5, "body text inside warning notice"),
    ("--c-gray-900", "--c-red-050", 4.5, "body text inside danger notice"),
    ("--c-white", "--c-navy-900", 4.5, "white text and links on navy panel / footer"),
    ("--c-navy-200", "--c-navy-900", 4.5, "secondary text on navy panel / footer"),
    ("--c-navy-500", "--c-white", 3.0, "hover border on inputs/cards (UI)"),
    ("--c-gray-400", "--c-white", 3.0, "input / select / checkbox border (UI)"),
    ("--c-white", "--c-line-600", 4.5, "LINE button (white text on LINE green)"),
    ("--c-wa-600", "--c-white", 3.0, "WhatsApp glyph on the white WhatsApp button and chat sheet (UI graphic, T-218)"),
    ("--c-navy-900", "--c-white", 4.5, "WhatsApp button text (navy on white, T-218)"),
    ("--c-navy-900", "--c-navy-050", 4.5, "WhatsApp button text on hover (sky-050, T-218)"),
    ("--c-amber-700", "--c-white", 3.0, "review rating stars, decorative glyphs beside the 5.0 text (T-217)"),
    ("--c-navy-900", "--c-navy-100", 4.5, "reviewer initial in its sky circle (T-217)"),
    ("--c-navy-500", "--c-white", 3.0, "review prev / next button border (UI, T-217)"),
    ("--c-gray-600", "--c-white", 4.5, "review source line, note, and the dimmed prev / next icon at the row ends (T-217)"),
    ("--c-gray-900", "--c-page", 4.5, "body text on the near-white page (T-221)"),
    ("--c-gray-600", "--c-page", 4.5, "muted text on the near-white page (T-221)"),
    ("--c-navy-900", "--c-page", 4.5, "headings on the near-white page (T-221)"),
    ("--c-navy-700", "--c-page", 4.5, "links and tile labels on the near-white page (T-221)"),
    ("--c-navy-900", "--c-navy-050", 4.5, "top strip text, menu row hover (T-221)"),
    ("--c-white", "--c-slate-600", 4.5, "footer text and links on the slate area (T-221)"),
    ("--c-white", "--c-navy-950", 4.5, "footer bottom bar text (T-221)"),
    ("--c-white", "--c-red-500", 4.5, "light end of the red button gradient (T-221)"),
    ("--c-red-600", "--c-white", 3.0, "red phone icon and the first quick tile (UI graphic and bold label, T-221)"),
]


def load_tokens(path):
    css = open(path, encoding="utf-8").read()
    return {name: value for name, value in re.findall(r"(--c-[a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})", css)}


def luminance(hex_colour):
    def channel(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def ratio(fg, bg):
    a, b = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def main():
    tokens = load_tokens(TOKENS)
    failed = 0
    print(f"{'pair':<34} {'ratio':>6}  need  result  use")
    for fg, bg, need, use in PAIRS:
        if fg not in tokens or bg not in tokens:
            print(f"{fg} / {bg}: token missing in tokens.css")
            failed += 1
            continue
        r = ratio(tokens[fg], tokens[bg])
        ok = r >= need
        failed += not ok
        print(f"{fg + ' / ' + bg:<34} {r:6.2f}  {need:>4}  {'pass' if ok else 'FAIL':>6}  {use}")
    print(f"\n{len(PAIRS) - failed}/{len(PAIRS)} pairs pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
