"""Quiz page checks (T-206). The scoring script must stay byte-for-byte the same as before the refresh.
Run: python -m unittest discover -s tests -v"""
import hashlib
import re
import struct
import unittest
from pathlib import Path

QUIZ = Path(__file__).resolve().parents[1] / "colorectal-risk-quiz"
HTML = (QUIZ / "index.html").read_text(encoding="utf-8")
# sha256 of the first inline <script> (questions + scoring) as it was before T-206. Change only with the
# clinic doctor's sign-off on new scoring, and update this value in the same PR.
SCORING_SHA256 = "7c4ad0f80a36817319a6dd15f8d857bc51c8f4a88df6fd964037614662d962c2"
BANNED = "เพียง เท่านั้น พิเศษ ฟรี ล้ำสมัย ครบวงจร เหนือกว่า สูงกว่า เก่งที่สุด กูรู".split()


class Quiz(unittest.TestCase):
    def test_scoring_script_unchanged(self):
        scripts = re.findall(r"<script>(.*?)</script>", HTML, re.S)
        self.assertEqual(hashlib.sha256(scripts[0].encode("utf-8")).hexdigest(), SCORING_SHA256)

    def test_answers_stay_on_the_device(self):
        for word in ("fetch(", "XMLHttpRequest", "localStorage", "sendBeacon", "<form"):
            self.assertNotIn(word, HTML)

    def test_qr_is_a_small_file(self):
        self.assertNotIn("base64,", HTML)
        self.assertIn('src="line-oa-qr.png"', HTML)
        png = (QUIZ / "line-oa-qr.png").read_bytes()
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", png[16:24]), (480, 480))
        self.assertLess(len(png), 40_000)
        self.assertNotIn("personal-line-removed", HTML, "personal LINE link must not appear")
        self.assertIn("https://line.me/R/ti/p/@bknmuk", HTML)

    def test_wording_and_accessibility(self):
        for word in BANNED:
            self.assertNotIn(word, HTML, word)
        self.assertIn('<html lang="th">', HTML)
        self.assertIn('aria-live="polite"', HTML)
        self.assertIn(":focus-visible", HTML)
        self.assertNotIn("<button class=", HTML, "every button has type=button")
        markup = re.sub(r"<script>.*?</script>", "", HTML, flags=re.S)  # result badges live in the scoring script
        self.assertNotRegex(markup, "[\U0001F300-\U0001FAFF]", "no emoji as icons in the page markup")
