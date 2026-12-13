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


class EnglishCopy(unittest.TestCase):
    longMessage = False

    def test_home_wording(self):
        en = read(HOMES["en"])
        for text in ("A Bangkok Hospital Khon Kaen network clinic with doctor-led care and Lao-speaking staff. "
                     "Book ahead on LINE, WhatsApp or by phone.",
                     ">General medical care<", "Vaccines include 4-strain flu, 9-strain HPV and shingles.",
                     "Healthy-aging and preventive care.", ">Direct billing to insurers (fax claim)<",
                     "Use your health insurance with participating insurers, subject to your policy terms. "
                     "Our staff check your coverage before your visit.",
                     "average from 12 Google Maps reviews (as of", "<p>Good, quick service and friendly staff.</p>"):
            self.assertIn(text, en, msg=text)
        self.assertNotIn("by doctors", en)
        self.assertIn("| 1 | Good, quick service and friendly staff. |", read(ROOT / "docs/sources/reviews.md"))

    def test_one_name_for_direct_billing(self):
        for page in ("index.html", "booking/index.html", "contact/index.html", "savannakhet/index.html"):
            html = read(SITE / "en" / page)
            self.assertNotRegex(html, r"(?i)insurance fax claim|fax claims|fax claim \(direct billing\)", msg=page)
            self.assertIn("Direct billing to insurers (fax claim)", html, msg=page)

    def test_failure_and_offline_lines(self):
        booking, contact = read(SITE / "en/booking/index.html"), read(SITE / "en/contact/index.html")
        strip = lambda h: re.sub(r"<[^>]+>", "", h)
        self.assertIn("Try again, call +66 96 293 2888, or send the request on LINE @bknmuk or WhatsApp.", strip(booking))
        self.assertIn("Not sent: the system is down right now. What you typed is still here. Try again, call "
                      "+66 96 293 2888, or send it on LINE @bknmuk or WhatsApp.", strip(contact))
        self.assertIn("This service can't be booked online yet. Message us on LINE @bknmuk or WhatsApp, or ask us "
                      "to call you back.", strip(booking))
        self.assertIn(">Request received</h2>", contact)
        for lang in ("", "en/", "lo/"):
            for page in ("booking", "contact"):
                fallback = re.search(r'<div class="notice notice--warning fallback".*?</div>',
                                     read(SITE / f"{lang}{page}/index.html"), re.S).group(0)
                self.assertNotIn("</a> / <a", fallback, msg=f"{lang}{page}: no slash lists")

    def test_savannakhet_wording(self):
        html = read(SITE / "en/savannakhet/index.html")
        self.assertIn("The Thailand–Laos agreement on cross-border traffic covers Mukdahan and Savannakhet and "
                      "requires a passport at permanent border crossings.", html)
        self.assertIn("Tell us your insurer and the service you need, and our staff will check what your policy covers.", html)
        self.assertNotIn("As per your policy terms.", html)

    def test_i18n_plural_and_full(self):
        js = read(SITE / "assets/js/i18n.js")
        self.assertIn('retry_in_one: "Try again in 1 second"', js)
        self.assertIn('full: "(full)"', js)
        self.assertEqual(js.count("retry_in_one:"), 3)
        self.assertIn('"retry_in_one"', read(SITE / "assets/js/forms.js"))


class HomeFacts(unittest.TestCase):
    longMessage = False

    def test_no_unsourced_chest_xray_and_no_hours_count(self):
        for lang, path in HOMES.items():
            html = read(path)
            self.assertNotRegex(html, r"(?i)x-ray|เอกซเรย์|ເອັກສະເຣ", msg=lang)
            self.assertNotIn('data-count-to="12"', html, msg=lang)
            self.assertNotIn('data-count-to="7"', html, msg=lang)
            self.assertIn('data-count-to="20"', html, msg=lang)   # minutes from the bridge stays

    def test_hero_has_one_contact_line_with_two_links(self):
        for lang, path in HOMES.items():
            html = read(path)
            line = re.search(r'<p class="hero__contact">.*?</p>', html).group(0)
            self.assertEqual(len(re.findall(r"<a ", line)), 2, msg=lang)
            self.assertRegex(line, r'href="tel:(0962932888|\+66962932888)"', msg=lang)
            self.assertIn('href="https://wa.me/66962932888"', line, msg=lang)
            hero = html[html.index('<section class="hero'):html.index("</section>", html.index('<section class="hero'))]
            self.assertEqual(hero.count('class="link-phone'), 2, msg=lang)
        self.assertIn(">Call</a>", read(HOMES["en"]))
        css = read(SITE / "assets/css/home.css")
        self.assertRegex(css, r"\.hero__contact \.link-phone \{[^}]*min-height: var\(--tap\)")


def used_classes():
    """Class names used by any site page (class attributes, inline scripts) or any site script (string literals)."""
    used = set()
    for path in [p for p in SITE.rglob("*.html") if "tests" not in p.parts]:
        text = read(path)
        for value in re.findall(r'class="([^"]*)"', text):
            used.update(value.split())
        for script in re.findall(r"<script\b[^>]*>(.*?)</script>", text, re.S):
            used.update(re.findall(r"[\w-]+", script))
    for path in (SITE / "assets/js").glob("*.js"):
        for lit in re.findall(r'"([^"\n]*)"|\'([^\'\n]*)\'', read(path)):
            for part in lit:
                used.update(re.findall(r"[\w-]+", part))
    return used


class CleanUp(unittest.TestCase):
    longMessage = False

    def test_no_unused_class_selectors(self):
        used = used_classes()
        dead = {}
        for css in sorted((SITE / "assets/css").glob("*.css")):
            text = re.sub(r"/\*.*?\*/", "", read(css), flags=re.S)
            text = re.sub(r"url\([^)]*\)", "", text)
            for selector in re.findall(r"([^{}]+)\{", text):
                if selector.strip().startswith("@"):
                    continue
                for cls in re.findall(r"\.([a-zA-Z][\w-]*)", selector):
                    if cls not in used:
                        dead.setdefault(cls, css.name)
        self.assertEqual(dead, {}, msg=f"unused CSS classes: {dead}")
        self.assertFalse((SITE / "assets/icons/icons.css").exists())

    def test_line_band_is_plain(self):
        for lang, path in HOMES.items():
            html = read(path)
            band = html[html.index('<section class="section section--alt line-band"'):]
            band = band[:band.index("</section>")]
            for gone in ("m-typing-dots", "m-card-tilt", "m-sticker-peel", "line-band__chat", "qr-card__sticker"):
                self.assertNotIn(gone, band, msg=f"{lang}: {gone}")
        motion = read(SITE / "assets/css/motion.css")
        for gone in (".m-typing-dots", ".m-card-tilt", ".m-skeleton-shimmer", ".m-toggle-squish", ".m-check-draw", ".m-confetti-mini"):
            self.assertNotIn(gone, motion, msg=gone)

    def test_photo_band_never_upscales(self):
        html = read(HOMES["th"])
        img = re.search(r'<img src="assets/img/team-first-aid-event.webp"[^>]*>', html).group(0)
        self.assertIn('width="1000" height="452"', img)
        css = read(SITE / "assets/css/home.css")
        rule = re.search(r"\.photo-band img \{([^}]*)\}", css).group(1)
        self.assertIn("max-width: 1000px", rule)
        self.assertIn("28.25rem", rule)   # 452 px: never taller than the photo
        self.assertNotIn("30rem", rule)

    def test_language_switcher_marks_the_page(self):
        for path in [p for p in SITE.rglob("*.html") if "tests" not in p.parts]:
            html = read(path)
            self.assertNotIn('aria-current="true"', html, msg=str(path))
            switch = re.search(r'<ul class="lang-switch"[^>]*>.*?</ul>', html, re.S)
            if switch:
                self.assertEqual(switch.group(0).count('aria-current="page"'), 1, msg=str(path))
        for css in ("components.css", "motion.css"):
            self.assertNotIn('aria-current="true"', read(SITE / "assets/css" / css), msg=css)

    def test_validate_cites_real_sources(self):
        js = read(SITE / "assets/js/validate.js")
        self.assertNotIn("facts-ledger", js)
        self.assertIn("1732869908-bkn", js)

    def test_design_system_has_no_placeholders(self):
        html = read(SITE / "design-system/index.html")
        for gone in ('class="placeholder"', "doctor-card", "service-list"):
            self.assertNotIn(gone, html, msg=gone)


if __name__ == "__main__":
    unittest.main()
