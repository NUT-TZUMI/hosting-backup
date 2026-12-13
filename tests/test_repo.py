import tempfile
import unittest
from pathlib import Path
from check_repo import inspect, risky_file, valid_link


class Checks(unittest.TestCase):
    def test_patterns_without_credentials(self):
        self.assertTrue(risky_file(".env", b""))
        self.assertTrue(risky_file("source", b"gh" + b"p_" + 36 * b"x"))
        self.assertTrue(risky_file("settings", b"password=" + b"x" * 16))
        self.assertFalse(risky_file("doc.md", b"Never commit credentials"))

    def test_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            page = Path("nested/index.html")
            files = {"index.html", str(page)}
            ids = {"index.html": {"section"}}
            for url in ("../index.html#section", "https://example.org/", "tel:000"):
                self.assertTrue(valid_link(root, page, url, files, ids))
            for url in ("../index.html#absent", "missing.png", "../../outside", "https://"):
                self.assertFalse(valid_link(root, page, url, files, ids))

    def test_bad_document(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "index.html").write_text('<html><body><a href="gone">')
            errors = inspect(root, {"index.html"})
            self.assertIn("missing STATUS.md", errors)
            self.assertTrue(any(e.startswith("HTML ") for e in errors))
            self.assertIn("invalid or missing link in index.html", errors)
