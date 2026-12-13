"""T-219: fixes from the strict review (launch hygiene, privacy wording, tap targets, English copy, dead CSS).

Run: python3 -m unittest discover -s site/tests -p 'test_*.py'
"""
import pathlib
import re
import unittest

SITE = pathlib.Path(__file__).resolve().parents[1]
ROOT = SITE.parent
HOMES = {"th": SITE / "index.html", "en": SITE / "en" / "index.html", "lo": SITE / "lo" / "index.html"}
NOTICE_ID = "privacy-bkn-2026-12-13b"


def read(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def all_pages():
    pages = [p for p in SITE.rglob("*.html") if "tests" not in p.parts]
    pages += sorted((ROOT / "colorectal-risk-quiz").rglob("*.html")) + [ROOT / "index.html"]
    return pages


class LaunchHygiene(unittest.TestCase):
    longMessage = False

    def test_root_page_title_and_link_colour(self):
        html = read(ROOT / "index.html")
        self.assertIn("<title>เว็บสำรอง · คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร</title>", html)
        self.assertIn("a{color:#092C74}", html)   # navy-900 on white: 12.93:1

    def test_pages_workflow_is_manual_and_ships_robots(self):
        wf = read(ROOT / ".github/workflows/pages.yml")
        on = wf[wf.index("\non:"): wf.index("permissions:")]
        self.assertIn("workflow_dispatch", on)
        self.assertNotIn("push", on)
        self.assertIn("robots.txt", wf)
        for path in (ROOT / "robots.txt", SITE / "robots.txt"):
            self.assertIn("Disallow: /", read(path).splitlines(), path)

    def test_referrer_policy_on_every_page(self):
        for path in all_pages():
            self.assertIn('<meta name="referrer" content="strict-origin-when-cross-origin">', read(path), msg=str(path))


class PrivacyNotice(unittest.TestCase):
    def test_notice_id_printed_and_matches_the_consent_version(self):
        js = read(SITE / "assets/js/validate.js")
        self.assertIn(f'CONSENT_VERSION = "{NOTICE_ID}"', js)
        for lang, label in (("", "ฉบับของประกาศ:"), ("en/", "Version:"), ("lo/", "ສະບັບຂອງປະກາດ:")):
            self.assertIn(f"{label} {NOTICE_ID}", read(SITE / f"{lang}privacy/index.html"))

    def test_no_claim_that_nothing_is_sent(self):
        en = read(SITE / "en/privacy/index.html")
        self.assertNotIn("Nothing is sent", en)
        self.assertNotIn("nothing is sent", en)
        self.assertIn("Nothing reaches the clinic until you press Send. If the app is not installed, the link opens "
                      "LINE's or WhatsApp's website, which receives the filled-in text.", en)
        self.assertNotIn("ข้อมูลยังไม่ถูกส่ง", read(SITE / "privacy/index.html"))
        self.assertIn("ข้อมูลจะยังไม่ถึงคลินิกจนกว่าคุณจะกดส่ง", read(SITE / "privacy/index.html"))

    def test_consent_names_line_and_whatsapp_and_stays_unticked(self):
        for page in ("booking", "contact"):
            for lang in ("", "en/", "lo/"):
                html = read(SITE / f"{lang}{page}/index.html")
                box = re.search(r'<input type="checkbox" name="consent_pdpa"[^>]*>', html).group(0)
                self.assertNotIn("checked", box)
                label = html[html.index(box): html.index("</label>", html.index(box))]
                self.assertIn("LINE", label)
                self.assertIn("WhatsApp", label)
            self.assertIn("and that my request is sent through LINE or WhatsApp if I use those buttons.",
                          read(SITE / f"en/{page}/index.html"))


class TapTargets(unittest.TestCase):
    def test_info_row_links_are_tall_enough(self):
        css = read(SITE / "assets/css/home.css")
        rule = re.search(r"a\.info-row__value \{([^}]*)\}", css).group(1)
        self.assertIn("display: inline-flex", rule)
        self.assertIn("min-height: var(--tap)", rule)


if __name__ == "__main__":
    unittest.main()
