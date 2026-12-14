"""T-219 round 11: no footer tooltips (WCAG 1.4.13), autonym language options (WCAG 3.1.2), docs and style guide
match the live site. Run: python -m unittest discover -s site/tests -p 'test_*.py'"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
QUIZ = ROOT / "colorectal-risk-quiz"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def pages():
    """Every public page: the site (not tests or the style guide), the quiz and the root backup page."""
    found = [p for p in SITE.rglob("*.html") if p.relative_to(SITE).parts[0] not in ("tests", "design-system")]
    return sorted(found + list(QUIZ.rglob("*.html")) + [ROOT / "index.html"])


class NoTooltips(unittest.TestCase):
    def test_no_tooltip_on_any_page(self):
        for path in pages():
            html = read(path)
            self.assertNotIn("m-tooltip-pop", html, path)
            self.assertNotIn("data-tip", html, path)

    def test_footer_icon_links_keep_their_names(self):
        for path in pages():
            html = read(path)
            if "site-footer__icons" not in html:
                continue
            icons = re.search(r'<ul class="site-footer__icons">(.*?)</ul>', html, re.S).group(1)
            links = re.findall(r"<a [^>]*>", icons)
            self.assertEqual(len(links), 4, path)
            for tag in links:
                self.assertRegex(tag, r'aria-label="[^"]+"', path)

    def test_tooltip_css_is_gone(self):
        for sheet in list((SITE / "assets/css").glob("*.css")) + list((QUIZ / "assets/css").glob("*.css")):
            css = read(sheet)
            self.assertNotIn("m-tooltip-pop", css, sheet)
            self.assertNotIn("m-tip-pop", css, sheet)
            self.assertNotIn("attr(data-tip)", css, sheet)


class LanguageOptions(unittest.TestCase):
    AUTONYM = {"th": "ไทย", "en": "English", "lo": "ລາວ"}
    ORDER = {"th": ["th", "lo", "en"], "en": ["en", "th", "lo"], "lo": ["lo", "th", "en"]}

    def test_reply_language_options_are_autonyms(self):
        for lang in ("th", "en", "lo"):
            for page in ("booking", "contact"):
                path = SITE / (page if lang == "th" else f"{lang}/{page}") / "index.html"
                html = read(path)
                select = re.search(r'<select[^>]*id="(?:bk|lead)-lang"[^>]*>(.*?)</select>', html, re.S).group(1)
                options = re.findall(r"<option ([^>]*)>([^<]*)</option>", select)
                values = [re.search(r'value="(\w+)"', attrs).group(1) for attrs, _ in options]
                self.assertEqual(values, self.ORDER[lang], path)
                for attrs, text in options:
                    value = re.search(r'value="(\w+)"', attrs).group(1)
                    self.assertEqual(text, self.AUTONYM[value], path)
                    self.assertNotRegex(text, r"[()\[\]]", path)
                    marked = re.search(r'lang="(\w+)"', attrs)
                    if value == lang:
                        self.assertIsNone(marked, (path, value))
                    else:
                        self.assertIsNotNone(marked, (path, value))
                        self.assertEqual(marked.group(1), value, path)


class DocsAndStyleGuide(unittest.TestCase):
    def test_agents_and_architecture_say_pages_runs_by_hand(self):
        workflow = read(ROOT / ".github/workflows/pages.yml")
        self.assertIn("workflow_dispatch", workflow)
        self.assertNotRegex(workflow, r"(?m)^\s*push:")
        agents = read(ROOT / "AGENTS.md")
        self.assertNotIn("on every push", agents)
        self.assertNotIn("later `site/`", agents)
        self.assertIn("workflow_dispatch", agents)
        arch = read(ROOT / "ARCHITECTURE.md")
        summary = arch[:arch.index("## 2.")]
        self.assertIn("by hand only", summary)
        for path in ("savannakhet/", "line-oa-qr.png", "api/", "db/migrations/", "404.html"):
            self.assertIn(path, summary)
        self.assertTrue((QUIZ / "line-oa-qr.png").is_file())
        self.assertNotIn("line-qr.png", summary.replace("line-oa-qr.png", ""))

    def test_status_lists_one_404_and_the_guide(self):
        status = read(ROOT / "STATUS.md")
        line = next(l for l in status.splitlines() if l.startswith("- Pages:"))
        self.assertIn("Savannakhet guide", line)
        self.assertIn("one 404 page", line)
        self.assertFalse((SITE / "en/404.html").exists() or (SITE / "lo/404.html").exists())

    def test_design_slot_list_strikes_what_is_not_built(self):
        design = read(SITE / "DESIGN.md")
        slots = design[design.index("Slots named in the original"):design.index("### Animations in use")]
        for gone in ("hero-open-dot-pulse", "form-success-confetti-soft", "line-band-bubble-pop", "line-qr-shine",
                     "form-check-tick", "privacy-toc-highlight", "referral-curve-wave", "tile-press-squish"):
            self.assertIn(f"~~`{gone}`~~", slots, gone)

    def test_style_guide_copy_matches_the_site(self):
        guide = read(SITE / "design-system/index.html")
        for stale in ("9–10 หลัก", "หายใจไม่ออก", "ส่งคำขอนัดแล้ว", "[บริการ", "brand__mark", "#0B2A4A", "ดูวิธีเตรียมตัว",
                      "รอยืนยัน", "ขัดข้อง", "ได้รับข้อมูลแล้ว", "openapi"):   # T-219: no backend, no such states
            self.assertNotIn(stale, guide, stale)
        messages = read(SITE / "assets/js/validate.js")
        phone = re.search(r'phone_invalid: "([^"]+)"', messages).group(1)
        self.assertIn(phone, guide)
        booking = read(SITE / "booking/index.html")
        for live in ("กดส่งในแอป LINE หรือ WhatsApp เพื่อส่งคำขอ เจ้าหน้าที่จะตอบกลับเพื่อยืนยันเวลา",
                     "เจ็บหน้าอก หายใจลำบาก หมดสติ"):
            self.assertIn(live, booking)
            self.assertIn(live, guide)
        tokens = read(SITE / "assets/css/tokens.css")
        for name, value in re.findall(r"<strong>([a-z]+-\d+)</strong><code>(#[0-9A-F]{6})</code>", guide):
            self.assertRegex(tokens, rf"--c-{name}:\s*{value};", name)




class EmergencyButtonName(unittest.TestCase):
    """WCAG 2.5.3: the phone bar's 1669 button is read in the order it is shown ("1669 ฉุกเฉิน")."""

    def test_number_is_not_hidden_and_no_suffix_repeats_it(self):
        import pathlib
        site = pathlib.Path(__file__).resolve().parents[1]
        for p in site.rglob("*.html"):
            t = p.read_text(encoding="utf-8")
            self.assertNotIn('mobile-bar__num" aria-hidden', t, p)
            self.assertNotRegex(t, r'mobile-bar__num">1669</span><span>[^<]*<span class="visually-hidden">', str(p))


if __name__ == "__main__":
    unittest.main()
