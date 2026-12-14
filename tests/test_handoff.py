"""tools/handoff.py: the scan that gates the hand-off zip, and the report's summary lines."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import handoff  # noqa: E402
import package  # noqa: E402


class Scan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = package.build(Path(cls.tmp.name) / "copy")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_clean_copy_passes(self):
        facts = handoff.scan(self.out)
        self.assertEqual({k: v for k, v in facts["forbidden"].items() if v}, {})
        self.assertEqual(facts["external_loads"], [])
        self.assertEqual(facts["noindex"], facts["pages"])
        self.assertIn("https://line.me", facts["hosts"])
        self.assertIn("https://wa.me", facts["hosts"])

    def test_scan_counts_what_it_must_stop(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "copy"
            package.build(bad)
            js = bad / "site" / "assets" / "js" / "line.js"
            js.write_text(js.read_text(encoding="utf-8") + "\nfetch('/x'); localStorage.x = 1;\n", encoding="utf-8")
            page = bad / "site" / "index.html"
            html = page.read_text(encoding="utf-8")
            html = html.replace("</head>", '<script src="https://cdn.example/x.js"></script></head>', 1)
            html = html.replace('<meta name="robots" content="noindex, nofollow">', "", 1)
            page.write_text(html, encoding="utf-8")
            css = bad / "site" / "assets" / "css" / "base.css"
            css.write_text('@import url("https://fonts.example/x.css");\n' + css.read_text(encoding="utf-8"), encoding="utf-8")
            contact = bad / "site" / "contact" / "index.html"
            contact.write_text(contact.read_text(encoding="utf-8").replace(
                "<body", '<body style="background:url(https://cdn.example/x.png)"', 1), encoding="utf-8")
            facts = handoff.scan(bad)
        self.assertEqual(facts["forbidden"]["fetch("], 1)
        self.assertEqual(facts["forbidden"]["localStorage"], 1)
        self.assertEqual(sorted(facts["external_loads"]),
                         ["site/assets/css/base.css", "site/contact/index.html", "site/index.html"])
        self.assertEqual(facts["noindex"], facts["pages"] - 1)

    def test_scan_and_check_read_srcset(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "copy"
            package.build(bad)
            page = bad / "site" / "index.html"
            html = page.read_text(encoding="utf-8")
            self.assertIn('srcset="', html)
            html = html.replace('srcset="', 'srcset="https://cdn.example/x.webp 640w, missing-picture.webp 900w, ', 1)
            page.write_text(html, encoding="utf-8")
            facts = handoff.scan(bad)
            errors = package.check(bad)
        self.assertEqual(facts["external_loads"], ["site/index.html"])
        self.assertTrue(any("missing missing-picture.webp" in e for e in errors), errors)


class SummaryLine(unittest.TestCase):
    def test_reads_each_runner(self):
        self.assertEqual(handoff.summary_line("....\n\nRan 64 tests in 1.2s\n\nOK (skipped=2)"),
                         "Ran 64 tests in 1.2s — OK (skipped=2)")
        self.assertEqual(handoff.summary_line("ok 1 - a\n# tests 104\n# pass 104\n# fail 0\n# duration_ms 9"),
                         "# tests 104, # pass 104, # fail 0")
        self.assertEqual(handoff.summary_line("navy/white 12.1\n35/35 pairs pass\n"), "35/35 pairs pass")


if __name__ == "__main__":
    unittest.main()
