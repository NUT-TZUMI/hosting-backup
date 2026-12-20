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
        self.assertIn("<title>ลิงก์เว็บไซต์ · คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร</title>", html)
        self.assertIn("a{color:#002D73}", html)   # navy-900 on white (T-221: hospital navy), 13.4:1

    def test_pages_workflow_is_manual_and_ships_robots(self):
        wf = read(ROOT / ".github/workflows/pages.yml")
        on = wf[wf.index("\non:"): wf.index("permissions:")]
        self.assertIn("workflow_dispatch", on)
        self.assertNotIn("push", on)
        self.assertIn("robots.txt", wf)
        self.assertIn("Disallow: /", read(ROOT / "robots.txt").splitlines())
        # one robots.txt only, at the folder root: a second one under site/ would be forgotten at launch (round 22)
        self.assertFalse((SITE / "robots.txt").exists())

    def test_referrer_policy_on_every_page(self):
        for path in all_pages():
            self.assertIn('<meta name="referrer" content="strict-origin-when-cross-origin">', read(path), msg=str(path))


class PrivacyNotice(unittest.TestCase):
    def test_notice_id_printed_and_matches_the_consent_version(self):
        for lang, label in (("", "ฉบับของประกาศ:"), ("en/", "Version:"), ("lo/", "ສະບັບຂອງປະກາດ:")):
            self.assertIn(f"{label} {NOTICE_ID}", read(SITE / f"{lang}privacy/index.html"))

    def test_forms_say_which_fields_are_needed(self):
        # WCAG 3.3.2: the rule is stated before the fields, not only in the error summary (rounds 26-27)
        for lang, booking, contact in (("", "ต้องกรอกทุกช่อง", "ต้องกรอกทุกช่อง ส่วนเบอร์โทรกับ LINE ID"),
                                        ("en/", "Every field is needed.", "Every field is needed; for the phone number"),
                                        ("lo/", "ຕ້ອງໃສ່ທຸກຊ່ອງ", "ຕ້ອງໃສ່ທຸກຊ່ອງ ສ່ວນເບີໂທ")):
            self.assertIn(f'id="bk-required">{booking}', read(SITE / f"{lang}booking/index.html"), lang)
            page = read(SITE / f"{lang}contact/index.html")
            self.assertIn(f'id="lead-required">{contact}', page, lang)
            self.assertIn('id="lead-line" name="line_id" type="text" autocomplete="off" maxlength="21" spellcheck="false" autocapitalize="none" aria-describedby="lead-phone-hint lead-line-err"', page, lang)

    def test_radio_group_errors_are_tied_to_their_group(self):
        # round 35: a screen reader hears the error when it enters the group, not only in the summary
        for lang in ("", "en/", "lo/"):
            page = read(SITE / f"{lang}booking/index.html")
            for field, ids in (("service_id", "bk-service-err"), ("visit_mode", "mode-intro bk-mode-err"),
                               ("window", "bk-window-err")):
                tag = re.search(r'<fieldset[^>]*data-field="%s"[^>]*>' % field, page).group(0)
                self.assertIn(f'aria-describedby="{ids}"', tag, (lang, field))
                for one in ids.split():
                    self.assertEqual(page.count(f'id="{one}"'), 1, (lang, one))
            for name_box in (page, read(SITE / f"{lang}contact/index.html")):
                self.assertIn('autocomplete="name" maxlength="60"', name_box, lang)

    def test_no_claim_that_nothing_is_sent(self):
        en = read(SITE / "en/privacy/index.html")
        self.assertNotIn("Nothing is sent", en)
        self.assertNotIn("nothing is sent", en)
        # the text travels in the link: a browser (a computer, or a phone without the app) hands it to line.me / wa.me
        self.assertIn("Nothing reaches the clinic until you press Send. The filled-in text is part of the link: when the link "
                      "opens in a browser (for example on a computer, or on a device without the app), LINE's or WhatsApp's "
                      "website receives that text.", en)
        self.assertIn("วิธีพบแพทย์ (กรณีส่งต่อโรงพยาบาล)", read(SITE / "privacy/index.html"))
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
        for text in ("A Bangkok Hospital Khon Kaen network clinic with doctors on site and Lao-speaking staff. "
                     "Book ahead on LINE, WhatsApp or by phone.",
                     ">General medical care<", ">Health consultation<",
                     "Anti-aging medicine and preventive care.", ">Direct billing to insurers (fax claim)<",
                     "Fax claims at the clinic, with no upfront payment (subject to your policy terms).",
                     "average of 12 Google Maps reviews (as of <time datetime=\"2026-12-13\">December 13, 2026</time>)",
                     '<p><a href="booking/">Book an appointment</a> or <a href="contact/">ask the clinic to contact you</a>.</p>',
                     "by credit card, or by scanning a QR code.",
                     "<p>Good, quick service and friendly staff.</p>"):
            self.assertIn(text, en, msg=text)
        self.assertNotIn("by doctors", en)
        self.assertIn("| 1 | Good, quick service and friendly staff. |", read(ROOT / "docs/sources/reviews.md"))

    def test_one_name_for_direct_billing(self):
        for page in ("index.html", "booking/index.html", "contact/index.html", "savannakhet/index.html"):
            html = read(SITE / "en" / page)
            self.assertNotRegex(html, r"(?i)insurance fax claim|fax claim \(direct billing\)", msg=page)
            # "Fax claims" only in the source's own sentence (docs/sources/facts.md)
            self.assertEqual(len(re.findall(r"(?i)fax claims", html)),
                             html.count("Fax claims at the clinic, with no upfront payment (subject to your policy terms)."), msg=page)
            self.assertIn("Direct billing to insurers (fax claim)", html, msg=page)

    def test_no_backend_lines_on_the_forms(self):
        """T-219: the site has no backend, so the forms carry no "system down", "received" or "try again" lines."""
        strip = lambda h: re.sub(r"<[^>]+>", "", h)
        for lang in ("", "en/", "lo/"):
            for page in ("booking", "contact"):
                html = read(SITE / f"{lang}{page}/index.html")
                for gone in ('class="notice notice--warning fallback"', 'rate-limit', 'type="submit"', 'form-done',
                             'id="slot-list"', 'service-offline', 'bkn-api-base', 'assets/js/api.js'):
                    self.assertNotIn(gone, html, f"{lang}{page}: {gone}")
        self.assertNotIn("Request received", strip(read(SITE / "en/contact/index.html")))

    def test_savannakhet_wording(self):
        html = read(SITE / "en/savannakhet/index.html")
        self.assertIn("This follows the Thailand–Laos agreement on cross-border traffic, which covers Mukdahan and "
                      "Savannakhet as border areas.", html)
        self.assertIn("Fax claims at the clinic, with no upfront payment (subject to your policy terms).", html)
        self.assertIn("Tell our staff your insurer when you book.", html)   # an instruction, not a promise
        self.assertNotIn("check what your policy covers", html)
        self.assertNotIn("As per your policy terms.", html)

    def test_savannakhet_says_each_fact_once(self):
        """T-219 round 5: the passport rule once per row; the 20-minute trip once on the page (checklist row),
        apart from the sources list that records where it came from."""
        words = {"": ("หนังสือเดินทาง", "20 นาที"), "en/": ("passport", "20 min"), "lo/": ("ໜັງສືຜ່ານແດນ", "20 ນາທີ")}
        for lang, (passport, minutes) in words.items():
            html = read(SITE / f"{lang}savannakhet/index.html")
            row = re.search(r'<li class="info-row">(?:(?!</li>).)*?' + passport + r".*?</li>", html, re.S).group(0)
            self.assertEqual(row.lower().count(passport.lower()), 1, msg=f"{lang}: passport rule once in its row")
            body = html.split('id="sources"')[0]
            self.assertEqual(body.count(minutes), 1, msg=f"{lang}: '{minutes}' once outside the sources")
            self.assertIn(minutes, re.search(r'id="checklist".*?</section>', html, re.S).group(0), msg=lang)

    def test_round_4_english(self):
        """T-219 round 4: US dates, one spelling of callback, one name per service, guide rows as sentences."""
        months = "January|February|March|April|May|June|July|August|September|October|November|December"
        for path in sorted((SITE / "en").rglob("*.html")):
            html = read(path)
            self.assertNotRegex(html, rf"\b\d{{1,2}} ({months}) \d{{4}}", msg=f"{path}: US dates (December 13, 2026)")
            self.assertNotRegex(html, r"(?i)call-back|healthy-aging|QR code scan", msg=str(path))
            self.assertNotRegex(html, r">(Vaccines|Vaccinations|Health check-ups|Health checkups?)<", msg=str(path))
        for path in (HOMES["en"], SITE / "en/booking/index.html", SITE / "en/contact/index.html"):
            self.assertRegex(read(path), r">Vaccination<", msg=str(path))
            self.assertRegex(read(path), r">Health check-up<", msg=str(path))
        guide = read(SITE / "en/savannakhet/index.html")
        values = re.findall(r'class="info-row__value">(.*?)</span>', guide)
        self.assertTrue(values)
        for value in values:
            self.assertTrue(value.endswith("."), msg=value)
        self.assertIn("Lao ordinary passport holders don't need a visa (Thailand–Laos visa exemption agreement).", guide)
        self.assertIn('(subject to your policy terms).</span><span class="guide-row__more">Tell our staff your insurer when you book.</span>', guide)
        contact = read(SITE / "en/contact/index.html")
        self.assertIn("<h1>Ask the clinic to contact you</h1>", contact)
        self.assertIn("<span>Ask the clinic to contact you</span>", contact)   # menu label = heading
        for lang, h1 in (("", "ฝากให้คลินิกติดต่อกลับ"), ("lo/", "ຝາກໃຫ້ຄລີນິກຕິດຕໍ່ກັບ")):
            html = read(SITE / f"{lang}contact/index.html")
            self.assertIn(f"<h1>{h1}</h1>", html, msg=lang)
            self.assertIn(f"<span>{h1}</span>", html, msg=lang)
        for lang, path in HOMES.items():   # T-219 round 6: no claim that booking shortens the wait
            self.assertNotRegex(read(path), r"นัดก่อนมาช่วยให้รอน้อยลง|shorten your wait|ລໍຖ້າໜ້ອຍລົງ|นัดหมายออนไลน์|Book online|ນັດໝາຍອອນລາຍ", msg=lang)
        self.assertIn('<p><a href="booking/">นัดหมาย</a> หรือ <a href="contact/">ฝากให้คลินิกติดต่อกลับ</a></p>', read(HOMES["th"]))
        self.assertIn(">แฟกซ์เคลมประกัน</option>", read(SITE / "contact/index.html"))


class HomeFacts(unittest.TestCase):
    longMessage = False

    def test_no_unsourced_chest_xray_and_no_hours_count(self):
        for lang, path in HOMES.items():
            html = read(path)
            self.assertNotRegex(html, r"(?i)x-ray|เอกซเรย์|ເອັກສະເຣ", msg=lang)
            self.assertNotIn('data-count-to', html, msg=lang)     # round 4: no fact counts up (a wrong value mid-count)
            self.assertNotIn('m-count-up', html, msg=lang)

    def test_hero_has_one_contact_line_with_two_links(self):
        for lang, path in HOMES.items():
            html = read(path)
            line = re.search(r'<p class="hero__contact">.*?</p>', html).group(0)
            self.assertEqual(len(re.findall(r"<a ", line)), 2, msg=lang)
            self.assertRegex(line, r'href="tel:(0962932888|\+66962932888)"', msg=lang)
            self.assertIn('href="https://wa.me/66962932888"', line, msg=lang)
            hero = html[html.index('<section class="hero'):html.index("</section>", html.index('<section class="hero'))]
            self.assertEqual(hero.count('class="link-phone'), 2, msg=lang)
        self.assertIn('>Call<span class="visually-hidden"> +66 96 293 2888</span></a>', read(HOMES["en"]))   # round 7: name starts with "Call"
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


QUIZ = ROOT / "colorectal-risk-quiz"


def added_classes(base=SITE):
    """Stricter than used_classes(): a class counts only if some page carries it in a class attribute, or a script
    puts it on an element (classList.add / toggle / replace, className, setAttribute("class"), class="..." markup,
    MMotion replay(el, "cls")). A JS string that merely names a class, as in the old reveal.js helper that looked for
    `.reveal` and set `js` on <html> for a `.js .reveal` rule no page used, does not keep a selector alive.
    A className built as "prefix " + MAP[key] (the quiz's result box and badge) counts "prefix" + every value of the
    object literal MAP in the same script."""
    added = set()
    scripts = []
    for path in [p for p in base.rglob("*.html") if "tests" not in p.parts]:
        text = read(path)
        for value in re.findall(r'class="([^"]*)"', text):
            added.update(value.split())
        scripts += re.findall(r"<script\b[^>]*>(.*?)</script>", text, re.S)
    scripts += [read(p) for p in (base / "assets/js").glob("*.js")]
    for js in scripts:
        for args in re.findall(r"classList\.(?:add|toggle|replace)\(([^)]*)\)", js) + re.findall(r"replay\([^,()]+,([^)]*)\)", js):
            for lit in re.findall(r"[\"']([\w -]+)[\"']", args):
                added.update(lit.split())
        for rhs in re.findall(r"className\s*\+?=\s*([^;\n]*)", js) + re.findall(r"setAttribute\(\s*[\"']class[\"']\s*,\s*([^)]*)\)", js):
            for lit in re.findall(r"[\"']([^\"']*)[\"']", rhs):
                added.update(re.findall(r"[\w-]+", lit))
            for prefix, name in re.findall(r"[\"']([^\"']*)[\"']\s*\+\s*(\w+)\[", rhs):
                table = re.search(r"\b" + name + r"\s*=\s*\{([^}]*)\}", js)
                for value in re.findall(r":\s*[\"']([\w-]+)[\"']", table.group(1) if table else ""):
                    added.add(prefix.split()[-1] + value if prefix and not prefix.endswith(" ") else value)
        for value in re.findall(r'class=\\?"([^"\\]*)', js):
            added.update(value.split())
    return added


def css_selector_classes(base=SITE):
    for css in sorted((base / "assets/css").glob("*.css")):
        text = re.sub(r"/\*.*?\*/", "", read(css), flags=re.S)
        text = re.sub(r"url\([^)]*\)", "", text)
        for selector in re.findall(r"([^{}]+)\{", text):
            if selector.strip().startswith("@"):
                continue
            for cls in re.findall(r"\.([a-zA-Z][\w-]*)", selector):
                yield cls, css.name


class CleanUp(unittest.TestCase):
    longMessage = False

    def test_every_selector_class_is_put_on_some_element(self):
        """T-219 round 4: catches `.js .reveal`-style rules whose classes only live in a script's strings."""
        added = added_classes()
        dead = {cls: name for cls, name in css_selector_classes() if cls not in added}
        self.assertEqual(dead, {}, msg=f"CSS classes no page or script ever sets: {dead}")
        self.assertNotIn("--dur-reveal", read(SITE / "assets/css/tokens.css"))
        self.assertNotIn("--dur-reveal", read(QUIZ / "assets/css/tokens.css"))  # round 15: the quiz copy too
        self.assertNotRegex(read(SITE / "assets/js/reveal.js"), r"[\"']\.reveal[\"']|\.add\([\"']js[\"']\)")

    def test_quiz_selectors_are_put_on_some_element(self):
        """T-219 round 5: the same check for colorectal-risk-quiz/ (its own pages, scripts and CSS)."""
        added = added_classes(QUIZ)
        self.assertTrue({"badge--high", "high", "badge--low", "low"} <= added, "result box classes built in quiz.js")
        dead = {cls: name for cls, name in css_selector_classes(QUIZ) if cls not in added}
        self.assertEqual(dead, {}, msg=f"quiz CSS classes no page or script ever sets: {dead}")

    def test_quiz_motion_has_no_endless_loop_and_only_used_effects(self):
        motion = read(QUIZ / "assets/css/motion.css")
        self.assertNotIn("infinite", motion)
        defined = set(re.findall(r"\.(m-[a-z-]+)", re.sub(r"/\*.*?\*/", "", motion, flags=re.S)))
        pages = "".join(read(p) for p in QUIZ.rglob("*.html")) + read(QUIZ / "assets/js/motion.js")
        for cls in defined:
            self.assertIn(cls, pages, cls)
        self.assertRegex(read(QUIZ / "assets/css/tokens.css"), r"--fw-heavy: 700;")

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
        # round 9: the comment points at the one sources table, which names the clinic's page
        self.assertIn("docs/sources/facts.md", js)
        facts = read(SITE.parent / "docs/sources/facts.md")
        self.assertIn("1732869908-bkn", facts[facts.index("## Clinic services"):])

    def test_design_system_has_no_placeholders(self):
        html = read(SITE / "design-system/index.html")
        for gone in ('class="placeholder"', "doctor-card", "service-list"):
            self.assertNotIn(gone, html, msg=gone)


class RoundFour(unittest.TestCase):
    """T-219 round 4 of the strict review."""
    longMessage = False
    NAME, NAME_EN = "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร", "Bangkok Khon Kaen Clinic, Mukdahan Branch"

    def test_open_graph_favicon_and_theme_colour_on_every_page(self):
        import html as h
        locale = {"th": "th_TH", "en": "en_US", "lo": "lo_LA"}
        for path in all_pages():
            text = read(path)
            head = text[: text.index("</head>")]
            lang = re.search(r'<html lang="(\w+)"', text).group(1)
            meta = lambda prop: h.unescape(re.search(rf'<meta property="og:{prop}" content="([^"]*)">', head).group(1))
            self.assertEqual(meta("type"), "website", msg=path)
            self.assertEqual(meta("locale"), locale[lang], msg=path)
            self.assertEqual(meta("site_name"), self.NAME_EN if lang == "en" else self.NAME, msg=path)
            self.assertEqual(meta("title"), h.unescape(re.search(r"<title>(.*?)</title>", head, re.S).group(1).strip()), msg=path)
            self.assertEqual(meta("description"), h.unescape(re.search(r'<meta name="description" content="([^"]*)">', head).group(1)), msg=path)
            self.assertNotRegex(head, r"og:(url|image)", msg=path)   # both need the final domain
            self.assertIn('<meta name="theme-color" content="#002D73">', head, msg=path)
            icon = re.search(r'<link rel="icon" href="([^"]+)" type="image/svg\+xml">', head)
            self.assertTrue(icon, msg=path)
            base = path.parent if "404" not in path.name else (SITE / ("" if path.parent == SITE else path.parent.name))
            self.assertTrue((base / icon.group(1)).resolve().is_file(), msg=f"{path}: {icon.group(1)}")
        for quiz in sorted((ROOT / "colorectal-risk-quiz").rglob("*.html")):
            self.assertIn('hreflang="x-default"', read(quiz), msg=quiz)
        mark = read(SITE / "assets/img/favicon.svg")
        self.assertLess(len(mark), 2500)
        for d in re.findall(r' d="([^"]+)"', mark):
            self.assertIn(d, read(SITE / "assets/img/logo-bkn.svg"))   # the logo's own B+ mark, unchanged
        self.assertEqual(mark, read(ROOT / "colorectal-risk-quiz/assets/img/favicon.svg"))

    def test_no_open_now_dot_and_no_counting_facts(self):
        for path in all_pages():
            text = read(path)
            self.assertNotRegex(text, r"m-blink-dot|open-dot|m-count-up|data-count-to", msg=path)
        for name in ("motion.css", "home.css", "components.css"):
            css = re.sub(r"/\*.*?\*/", "", read(SITE / "assets/css" / name), flags=re.S)
            self.assertNotRegex(css, r"blink-dot|open-dot|count-up", msg=name)
        self.assertNotIn("data-count-to", read(SITE / "assets/js/motion.js"))

    def test_referral_band_promises_no_completeness(self):
        expect = {"th": "และช่วยประสานข้อมูลการรักษาและผลตรวจที่เกี่ยวข้องให้ทีมแพทย์ปลายทาง</p>",
                  "en": "and helps send your treatment records and relevant test results to the receiving medical team.</p>",
                  "lo": "ແລະ ຊ່ວຍປະສານຂໍ້ມູນການປິ່ນປົວ ແລະ ຜົນກວດທີ່ກ່ຽວຂ້ອງໃຫ້ທີມທ່ານໝໍປາຍທາງ.</p>"}
        for lang, path in HOMES.items():
            html = read(path)
            self.assertIn(expect[lang], html, msg=lang)
            self.assertNotRegex(html, r"ครบถ้วน|complete information|ຄົບຖ້ວນ", msg=lang)

    def test_less_clutter(self):
        footers = {}
        for lang, path in HOMES.items():
            html = read(path)
            lao = re.search(r'<div class="cluster lao__actions">.*?</div>', html, re.S).group(0)
            self.assertNotIn("btn--line", lao, msg=lang)          # the LINE band follows right after
            self.assertIn("btn--wa", lao, msg=lang)
        for path in all_pages():
            html = read(path)
            if '<footer class="site-footer">' not in html or "design-system" in path.parts:
                continue
            footer = re.search(r'<footer class="site-footer">.*?</footer>', html, re.S).group(0)
            lang = re.search(r'<html lang="(\w+)"', html).group(1)
            member = {"th": "ในเครือ <img", "en": "Member of <img", "lo": "ໃນເຄືອ <img"}[lang]   # round 7: TH / LO translated
            self.assertEqual(footer.count(member), 1, msg=path)
            self.assertNotIn("Member of", footer.replace("Member of <img", "") if lang == "en" else footer, msg=path)
            self.assertEqual(footer.count('href="https://www.facebook.com/profile.php?id=61561921286725"'), 1, msg=path)
            footers.setdefault(lang, set()).add(re.sub(r'(href|src)="(\.\./)+', r'\1="', footer))
        for lang, variants in footers.items():
            self.assertEqual(len(variants), 1, msg=f"{lang}: every page has the same footer")
        for path in (SITE / "savannakhet/index.html", SITE / "en/savannakhet/index.html", SITE / "lo/savannakhet/index.html"):
            cb = re.search(r'id="callback".*?</section>', read(path), re.S).group(0)
            self.assertNotIn('href="https://line.me/R/ti/p/@bknmuk"', cb, msg=path)   # the prefilled LINE button stays
            self.assertEqual(cb.count("oaMessage/%40bknmuk"), 1, msg=path)
            self.assertEqual(cb.count("https://wa.me/66962932888?text="), 1, msg=path)

    def test_new_window_links_say_so(self):
        words = {"th": "(เปิดหน้าต่างใหม่)", "en": "(opens in a new window)", "lo": "(ເປີດໜ້າຕ່າງໃໝ່)"}
        for path in all_pages():
            html = read(path)
            lang = re.search(r'<html lang="(\w+)"', html).group(1)
            for a in re.findall(r'<a [^>]*target="_blank"[^>]*>.*?</a>', html, re.S):
                self.assertIn(words[lang], a, msg=f"{path}: {a[:80]}")

    def test_link_arrows_use_the_icon(self):
        self.assertNotIn("::after { content: \"→\"", read(SITE / "assets/css/components.css"))
        for path in all_pages():
            for a in re.findall(r'<a class="link-arrow[^"]*"[^>]*>.*?</a>', read(path), re.S):
                self.assertIn("#i-arrow-right", a, msg=f"{path}: {a[:80]}")

    def test_phone_bar_emergency_label_fits_80px(self):
        css = read(SITE / "assets/css/components.css")
        self.assertIn(".mobile-bar .mobile-bar__item--emergency > span:last-child:lang(en) { font-size: min(1rem, calc((25vw - .25rem) / 5.7));", css)
        # Noto Sans Thai 700 "Emergency" is 5.55 px per px of font size (fontTools, see components.css): at 320 px the
        # column is 80 px, minus .125rem padding each side = 76 px; the label is 13.33 px * 5.55 = 74 px.
        self.assertLess((80 - 4) / 5.7 * 5.55, 80 - 4)
        self.assertIn('--fw-heavy: 700;', read(SITE / "assets/css/tokens.css"))

    def test_pages_workflow_pins_and_ships_no_markdown(self):
        wf = read(ROOT / ".github/workflows/pages.yml")
        pr = read(ROOT / ".github/workflows/pr-checks.yml")
        pin = re.search(r"actions/checkout@([0-9a-f]{40})", pr).group(1)
        self.assertIn(f"actions/checkout@{pin}", wf)
        self.assertIn("--exclude '*.md'", wf)
        self.assertIn("find _site -name '*.md' -delete", wf)
        self.assertIn("test -z \"$(find _site -name '*.md')\"", wf)

    def test_privacy_shows_its_date(self):
        for lang, date in (("", "14 ธ.ค. 2569"), ("en/", "December 14, 2026"), ("lo/", "14 ທັນວາ 2026")):
            html = read(SITE / f"{lang}privacy/index.html")
            self.assertIn(f'<time datetime="2026-12-14">{date}</time><br>', html, msg=lang)  # round 12: PDPC complaint right added
            self.assertIn(NOTICE_ID, html, msg=lang)

    def test_brand_lockup_reads_as_one_name(self):
        for path in all_pages():
            for name in re.findall(r'<span class="brand__name">(.*?)</span></span>', read(path)):
                if "brand__name-main" in name:
                    self.assertIn('<span class="visually-hidden">', name, msg=path)


class RoundFive(unittest.TestCase):
    """T-219 round 5 review findings."""
    longMessage = False

    def test_emergency_card_says_it_calls_1669(self):
        hidden = {"th": " (โทร 1669)", "en": " (call 1669)", "lo": " (ໂທ 1669)"}
        for code, path in HOMES.items():
            self.assertRegex(read(path), r'href="tel:1669">[^<]+<span class="visually-hidden">' + re.escape(hidden[code])
                             + r"</span></a></h3>", msg=code)

    def test_root_page_links_are_tap_sized(self):
        self.assertIn("li a{display:inline-block;min-height:44px;padding:.6rem 0;box-sizing:border-box}", read(ROOT / "index.html"))

    def test_structured_data_names_and_address(self):
        import json
        for code, path in HOMES.items():
            data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', read(path), re.S).group(1))
            self.assertEqual(data["name"], "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร", msg=code)
            self.assertEqual(data["alternateName"], "Bangkok Khon Kaen Clinic, Mukdahan Branch", msg=code)
            street = data["address"]["streetAddress"]
            self.assertEqual(street, "35 Phithak Phanom Khet Road" if code == "en" else "35 ถนนพิทักษ์พนมเขต", msg=code)
        self.assertIn("35 Phithak Phanom Khet Road", read(HOMES["en"]).split("</script>", 1)[1])

    def test_english_pages_use_straight_quotes(self):
        pages = [p for p in (SITE / "en").rglob("*.html")] + [QUIZ / "en" / "index.html"]
        en_js = read(SITE / "assets" / "js" / "i18n.js").split("    en: {", 1)[1].split("    lo: {", 1)[0]
        for mark in ("’", "‘", "“", "”"):
            self.assertNotIn(mark, en_js, msg=f"i18n.js en: {mark}")  # round 14: shown on en/booking in API mode
        for path in pages:
            for mark in ("&#8217;", "&#8216;", "&#8220;", "&#8221;", "&rsquo;", "&lsquo;", "&ldquo;", "&rdquo;", "’", "‘", "“", "”"):
                self.assertNotIn(mark, read(path), msg=f"{path.relative_to(ROOT)}: {mark}")
        self.assertIn("one person's own view", read(HOMES["en"]))

    def test_smaller_photos_for_small_screens(self):
        for code, path in HOMES.items():
            html = read(path)
            for name in ("team-clinic-front", "hospital-building-khonkaen"):
                m = re.search(r'srcset="([^"]*' + name + r'-640\.webp 640w[^"]*)" sizes="[^"]+"', html)
                self.assertTrue(m, msg=(code, name))
                for src in re.findall(r"(\S+\.webp) \d+w", m.group(1)):
                    self.assertTrue((path.parent / src).resolve().is_file(), msg=src)


if __name__ == "__main__":
    unittest.main()
