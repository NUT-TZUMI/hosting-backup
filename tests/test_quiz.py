"""Quiz page checks (T-206, T-209). Thai, English and Lao pages share one scoring file.
Run: python -m unittest discover -s tests -v"""
import hashlib
import json
import re
import shutil
import struct
import subprocess
import unittest
from pathlib import Path

QUIZ = Path(__file__).resolve().parents[1] / "colorectal-risk-quiz"
PAGES = {"th": QUIZ / "index.html", "en": QUIZ / "en" / "index.html", "lo": QUIZ / "lo" / "index.html"}
QUIZ_JS = QUIZ / "assets" / "js" / "quiz.js"
QUIZ_CSS = QUIZ / "assets" / "css" / "quiz.css"
TOKENS_CSS = QUIZ / "assets" / "css" / "tokens.css"
LINE_OA = "https://line.me/R/ti/p/@bknmuk"
# sha256 of the scoring block in quiz.js (between the "scoring: begin/end" markers). The rules are the
# same as the original page's for all 256 answer patterns (see test_scoring_matches_original_rules).
# Change only with the clinic doctor's sign-off on new scoring, and update this value in the same PR.
SCORING_SHA256 = "f2055900a8024d7ac8cef9a9da1ec9ca120842d6692059231d785897f9db92c9"
BANNED = "เพียง เท่านั้น พิเศษ ฟรี ล้ำสมัย ครบวงจร เหนือกว่า สูงกว่า เก่งที่สุด กูรู".split()
EMOJI = re.compile("[\U0001F300-\U0001FAFF]")
MIN_TEXT_PX = 18.0


def read(path):
    return path.read_text(encoding="utf-8")


def scoring_block():
    m = re.search(r"// --- scoring: begin ---\n(.*?)// --- scoring: end ---", read(QUIZ_JS), re.S)
    return m.group(1)


def original_rules(a):
    """The decision rules of the original Thai page, written out in Python."""
    blood, fit = a[6], a[7]
    alarm = a[2] or a[4] or a[5] or blood or fit
    if blood or fit:
        return "blood" if blood else "fit"
    if alarm or a[1] or sum(a) >= 2:
        return "medium"
    if a[0]:
        return "age"
    return "low"


def css_px(value, tokens):
    """Smallest size a font-size value can take, in px (16 px per rem). None if it cannot be read."""
    value = value.strip()
    var = re.fullmatch(r"var\((--[\w-]+)(?:,\s*([^)]+))?\)", value)
    if var:
        if var.group(1) in tokens:
            return css_px(tokens[var.group(1)], tokens)
        return css_px(var.group(2), tokens) if var.group(2) else None
    clamp = re.fullmatch(r"clamp\(\s*([^,]+),.*\)", value)
    if clamp:
        return css_px(clamp.group(1), tokens)
    num = re.fullmatch(r"([\d.]+)(px|rem)", value)
    if num:
        return float(num.group(1)) * (16 if num.group(2) == "rem" else 1)
    return None


class Quiz(unittest.TestCase):
    def test_scoring_block_pinned(self):
        self.assertEqual(hashlib.sha256(scoring_block().encode("utf-8")).hexdigest(), SCORING_SHA256)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_scoring_matches_original_rules(self):
        script = scoring_block() + (
            "const out=[];for(let m=0;m<256;m++){const a=[...Array(8)].map((_,i)=>!!(m>>i&1));"
            "out.push(riskLevel(a));}console.log(JSON.stringify(out));")
        got = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True,
                                        check=True, timeout=30).stdout)
        want = [original_rules([bool(m >> i & 1) for i in range(8)]) for m in range(256)]
        self.assertEqual(got, want)

    def test_pages_exist_with_language(self):
        for lang, path in PAGES.items():
            self.assertTrue(path.is_file(), path)
            self.assertIn(f'<html lang="{lang}">', read(path))
        lo = read(PAGES["lo"])
        self.assertRegex(lo, "[຀-໿]{20}", "Lao page is written in Lao script")
        for html in map(read, PAGES.values()):
            self.assertIn("คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร", html, "Thai clinic name on every version")

    def test_language_switch_links(self):
        expect = {"th": ("./", "en/", "lo/"), "en": ("../", "./", "../lo/"), "lo": ("../", "../en/", "./")}
        for lang, path in PAGES.items():
            html = read(path)
            for code, href in zip(("th", "en", "lo"), expect[lang]):
                self.assertRegex(html, rf'<a href="{re.escape(href)}" lang="{code}" hreflang="{code}"')

    def test_same_questions_everywhere(self):
        counts = {}
        for lang, path in PAGES.items():
            data = re.search(r"window\.QUIZ = (\{.*?\});\n</script>", read(path), re.S).group(1)
            quiz = json.loads(data)
            counts[lang] = len(quiz["questions"])
            self.assertEqual(set(quiz["levels"]), {"blood", "fit", "medium", "age", "low"})
            self.assertIn('assets/js/quiz.js"></script>', read(path))
        self.assertEqual(set(counts.values()), {8})

    def test_noindex(self):
        for path in PAGES.values():
            self.assertIn('<meta name="robots" content="noindex, nofollow">', read(path))

    def test_answers_stay_on_the_device(self):
        for text in [read(p) for p in PAGES.values()] + [read(QUIZ_JS)]:
            for word in ("fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "sendBeacon",
                         "<form", "<input", "<textarea", "navigator.share"):
                self.assertNotIn(word, text)

    def test_qr_is_a_small_file(self):
        png = (QUIZ / "line-oa-qr.png").read_bytes()
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", png[16:24]), (480, 480))
        self.assertLess(len(png), 40_000)
        self.assertIn('src="line-oa-qr.png"', read(PAGES["th"]))
        for lang in ("en", "lo"):
            self.assertIn('src="../line-oa-qr.png"', read(PAGES[lang]))
        for html in map(read, PAGES.values()):
            self.assertNotIn("base64,", html)

    def test_only_the_clinic_line_account(self):
        for path in PAGES.values():
            html = read(path)
            hrefs = re.findall(r'href\s*=\s*["\']([^"\']*)["\']', html)
            line = [h for h in hrefs if "line.me" in h.lower() or "lin.ee" in h.lower()]
            self.assertTrue(line, path)
            self.assertEqual(set(line), {LINE_OA}, path)
            self.assertEqual(re.findall(r"line\.me[^\s\"'<]*", html), ["line.me/R/ti/p/@bknmuk"] * len(line))

    def test_whatsapp_beside_line(self):
        # T-219: every quiz page has the clinic WhatsApp beside LINE @bknmuk, and no other WhatsApp address.
        labels = {"th": "แชท WhatsApp", "en": "Chat on WhatsApp", "lo": "ແຊັດ WhatsApp"}
        sprite = read(QUIZ / "assets" / "icons" / "sprite.svg")
        self.assertIn('<symbol id="i-whatsapp"', sprite)
        for lang, path in PAGES.items():
            html = read(path)
            hrefs = re.findall(r'href\s*=\s*["\']([^"\']*)["\']', html)
            line = [h for h in hrefs if "line.me" in h]
            wa = [h for h in hrefs if "wa.me" in h or h.lower().startswith(("whatsapp:", "https://api.whatsapp"))]
            self.assertEqual(len(wa), len(line), path)
            self.assertEqual(set(wa), {"https://wa.me/66962932888"}, path)
            self.assertIn(labels[lang] + '<span class="visually-hidden">', html)   # round 7: name starts with the visible text
            self.assertIn("#i-whatsapp", html)
            self.assertEqual(re.findall(r"wa\.me/[^\s\"'<]*", html), ["wa.me/66962932888"] * len(wa))

    def test_english_wording(self):
        html = read(PAGES["en"])
        self.assertIn("Your answers are scored on your own device and are not sent or stored anywhere.", html)
        self.assertIn("Call +66 96 293 2888", html)
        foot = html[html.index('<footer class="foot">'):html.index("</footer>")]
        self.assertIn("Bangkok Khon Kaen Clinic, Mukdahan Branch", foot)

    def test_call_and_home_links(self):
        homes = {"th": "../site/", "en": "../../site/en/", "lo": "../../site/lo/"}
        for lang, path in PAGES.items():
            html = read(path)
            # English and Lao use the international number like site/en/ and site/lo/ (T-219, round 11 for Lao);
            # Thai keeps the local format. One call link per page, no second "call from Laos" line.
            tel = "tel:0962932888" if lang == "th" else "tel:+66962932888"
            self.assertEqual(re.findall(r'href="(tel:[^"]*)"', html), [tel], path)
            self.assertIn(("โทร 096-293-2888", "Call +66 96 293 2888", "ໂທ +66 96 293 2888")[("th", "en", "lo").index(lang)], html)
            self.assertNotIn("alt-call", html)
            self.assertIn(f'href="{homes[lang]}"', html)
            self.assertTrue((path.parent / homes[lang] / "index.html").resolve().is_file())

    def test_no_unused_alt_call_css(self):
        """Round 11: the Lao quiz's second call line is gone, and so is its CSS."""
        self.assertNotIn(".alt-call", read(QUIZ_CSS))

    def test_no_emoji(self):
        for path in list(PAGES.values()) + [QUIZ_JS, QUIZ_CSS]:
            self.assertNotRegex(read(path), EMOJI, f"emoji in {path.name}")

    def test_text_is_at_least_18px(self):
        tokens = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", read(TOKENS_CSS)))
        self.assertEqual(css_px("var(--fs-body)", tokens), 18.0)
        sources = [read(QUIZ_CSS)]
        for path in PAGES.values():
            html = read(path)
            sources += re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)
            sources += re.findall(r'style="([^"]*)"', html)
        sizes = [v for src in sources for v in re.findall(r"font-size\s*:\s*([^;}]+)", src)]
        self.assertIn("var(--fs-body)", [s.strip() for s in sizes])
        for value in sizes:
            px = css_px(value, tokens)
            self.assertIsNotNone(px, f"unreadable font-size {value!r}")
            self.assertGreaterEqual(px, MIN_TEXT_PX, f"font-size {value!r} is {px}px")

    def test_wording_and_accessibility(self):
        css = read(QUIZ_CSS)
        self.assertIn(":focus-visible", css)
        self.assertIn("prefers-reduced-motion: reduce", css)
        self.assertNotIn("gradient(", css)
        self.assertIn("min-height: var(--tap)", css)
        for text in [read(p) for p in PAGES.values()] + [read(QUIZ_JS)]:
            for word in BANNED:
                self.assertNotIn(word, text, word)
        for path in PAGES.values():
            html = read(path)
            self.assertIn('aria-live="polite"', html)
            self.assertNotIn("gradient(", html)
            self.assertEqual(len(re.findall(r"<button(?![^>]*type=\"button\")", html)), 0,
                             "every button has type=button")
            self.assertNotRegex(html, r"\d\s*/\s*8\s*คะแนน", "no visible score out of 8")
            motion = set(re.findall(r'class="[^"]*\b(m-[a-z-]+)', html))
            if 'data-m="title"' in html:
                motion.add("m-title-rise")
            self.assertGreaterEqual(len(motion), 6, sorted(motion))
            self.assertLessEqual(len(motion), 10, sorted(motion))
