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
        # round 32: names with the key word after "_", JSON quotes, and the words token / secret
        for line in (b"export BKN_LINE_CHANNEL_TOKEN=" + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b"LINE_CHANNEL_SECRET=" + b"0123456789abcdef" * 2,
                     b"DB_PASSWORD=" + b"hunter2hunter2xyz",
                     b'{"password": "' + b"hunter2hunter2xyz" + b'"}',
                     b"Authorization: Bearer " + b"Jx8kQ2mN7pR4sT9v" * 2,
                     b'curl -H "Authorization: Bearer ' + b"Jx8kQ2mN7pR4sT9v" * 2 + b'"',
                     b'os.environ["BKN_LINE_CHANNEL_TOKEN"] = "' + b"Jx8kQ2mN7pR4sT9v" * 2 + b'"',
                     b'setenv("LINE_TOKEN", "' + b"Jx8kQ2mN7pR4sT9v" * 2 + b'")',
                     b"token=" + b"Jx8kQ2mN7pR4sT9v" * 2 + b"&x=1"):
            self.assertTrue(risky_file("notes.md", line), line)
        for line in (b"token = os.environ.get('BKN_LINE_CHANNEL_TOKEN')", b"password: required", b"channel_secret=",
                     b"BKN_LINE_CHANNEL_TOKEN  | empty | the channel access token, from the host's secret store"):
            self.assertFalse(risky_file("notes.md", line), line)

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
