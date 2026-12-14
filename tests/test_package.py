"""The offline handoff copy (tools/package.py): only the static site, every link relative and resolvable, icons and fonts
inside the files, nothing loaded from another site, nothing that sends data, and checksums that match (T-219)."""
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import package  # noqa: E402

EXTERNAL_LOAD = re.compile(r'<(?:script|img|iframe|link|source|video|audio|embed|object)\b[^>]*\b(?:src|href)="(?:https?:)?//', re.I)
SENDS = re.compile(r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|importScripts)\b|\.postMessage\(|"
                   r"\b(?:localStorage|sessionStorage|indexedDB)\b|document\.cookie|\beval\(|new Function\(")


class Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = package.build(Path(cls.tmp.name) / "site-copy")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def files(self, pattern="*"):
        return sorted(p for p in self.out.rglob(pattern) if p.is_file())

    def test_only_the_static_site_is_in_the_copy(self):
        names = [p.relative_to(self.out).as_posix() for p in self.files()]
        for name in names:
            self.assertRegex(name, r"^(index\.html|robots\.txt|SHA256SUMS\.txt|site/|colorectal-risk-quiz/)", name)
            self.assertNotRegex(name, r"(^|/)(tests|i18n|design-system|mock|api|db|docs)/|\.(md|py|sqlite|db|pem|key|env)$", name)
        self.assertIn("site/index.html", names)
        self.assertIn("site/booking/index.html", names)
        self.assertIn("colorectal-risk-quiz/index.html", names)
        self.assertNotIn("site/assets/js/api.js", names)
        for licence in ("site/assets/fonts/OFL.txt", "site/assets/icons/LICENSE-icons.txt"):
            self.assertIn(licence, names, "licence texts ship with the fonts and icons")

    def test_copy_holds_only_files_tracked_in_git(self):
        listed = set(subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n"))
        for f in self.out.rglob("*"):
            rel = f.relative_to(self.out).as_posix()
            if f.is_file() and rel != "SHA256SUMS.txt":
                self.assertIn(rel, listed)

    def test_build_refuses_folders_it_must_not_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            keep = Path(tmp) / "desktop"
            keep.mkdir()
            (keep / "notes.txt").write_text("keep me", encoding="utf-8")
            unzipped = Path(tmp) / "unzipped"      # the hand-off zip's folder: SHA256SUMS.txt beside PDFs and the site folder
            unzipped.mkdir()
            (unzipped / "SHA256SUMS.txt").write_text("0" * 64 + "  REPORT-TH.pdf\n", encoding="utf-8")
            (unzipped / "REPORT-TH.pdf").write_text("report", encoding="utf-8")
            for bad in (ROOT, ROOT.parent, ROOT / "docs", keep, unzipped):
                with self.assertRaises(SystemExit, msg=bad):
                    package.safe_target(bad)
            self.assertEqual((keep / "notes.txt").read_text(encoding="utf-8"), "keep me")
            self.assertTrue((unzipped / "REPORT-TH.pdf").is_file())
            self.assertTrue((ROOT / "docs").is_dir())
            package.safe_target(ROOT / "dist" / "x")          # dist/ and a new folder are fine
            package.safe_target(self.out)                      # so is an earlier copy

    def test_relative_out_dir_builds(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                out = package.build(Path("rel-copy"))
            finally:
                os.chdir(cwd)
            self.assertTrue(out.is_absolute())
            self.assertTrue((out / "SHA256SUMS.txt").is_file())

    def test_noindex_tag_is_alone_on_its_line(self):
        # README-TH tells IT to delete that tag at launch: deleting its line must take nothing else with it
        for page in self.out.rglob("*.html"):
            lines = [l.strip() for l in page.read_text(encoding="utf-8").splitlines() if "noindex" in l and "<meta" in l]
            self.assertEqual(lines, ['<meta name="robots" content="noindex, nofollow">'], page)

    def test_every_file_with_a_c2pa_record_is_named_in_sources(self):
        sources = (ROOT / "site/assets/img/SOURCES.md").read_text(encoding="utf-8")
        carriers = [f for f in self.out.rglob("*") if f.is_file() and b"c2pa" in f.read_bytes().lower()]
        self.assertTrue(carriers)
        for f in carriers:
            self.assertIn(f"`{f.name}`", sources, f.relative_to(self.out))

    def test_links_resolve_and_nothing_is_loaded_from_another_site(self):
        self.assertEqual(package.check(self.out), [])
        for page in self.files("*.html"):
            html = page.read_text(encoding="utf-8")
            self.assertIsNone(EXTERNAL_LOAD.search(html), page)
            for url in package.srcset_urls(html):
                self.assertNotRegex(url, r"^(?:https?:)?//", page)
            self.assertNotIn("<form action", html, page)
            self.assertNotIn('href="/', html, page)
            self.assertIn('<meta name="robots" content="noindex, nofollow">', html, page)
        for css in self.files("*.css"):
            self.assertNotRegex(css.read_text(encoding="utf-8"), r'url\("?(?:https?:)?//', css)

    def test_no_script_sends_or_stores_anything(self):
        for js in self.files("*.js"):
            self.assertIsNone(SENDS.search(js.read_text(encoding="utf-8")), js)
        for page in self.files("*.html"):
            for script in re.findall(r"<script>(.*?)</script>", page.read_text(encoding="utf-8"), re.S):
                self.assertIsNone(SENDS.search(script), page)

    def test_icons_and_fonts_are_inside_the_files(self):
        self.assertEqual(self.files("sprite.svg"), [])
        self.assertEqual(self.files("*.woff2"), [])
        for css in self.files("tokens.css"):
            self.assertEqual(css.read_text(encoding="utf-8").count("data:font/woff2;base64,"), 3, css)
        home = (self.out / "site/index.html").read_text(encoding="utf-8")
        used = set(re.findall(r'<use href="#([\w-]+)"', home))
        self.assertTrue(used)
        self.assertTrue(used <= set(re.findall(r'<symbol id="([\w-]+)"', home)))
        self.assertNotIn("c2pa", home)
        quiz = (self.out / "colorectal-risk-quiz/index.html").read_text(encoding="utf-8")
        self.assertIn('"sprite": ""', quiz)
        self.assertIn('<symbol id="i-check"', quiz, "quiz.js draws #i-check from the page")

    def test_folder_links_name_index_html(self):
        home = (self.out / "site/index.html").read_text(encoding="utf-8")
        self.assertIn('href="booking/index.html"', home)
        self.assertIn('href="booking/index.html?service=vaccine"', home)
        booking = (self.out / "site/booking/index.html").read_text(encoding="utf-8")
        self.assertIn('href="../index.html#services"', booking)
        self.assertNotRegex(booking, r'<a\b[^>]*href="(?:\.\./|\./)"')

    def test_checksums_cover_every_file(self):
        rows = dict(line.split("  ", 1)[::-1] for line in (self.out / "SHA256SUMS.txt").read_text().splitlines())
        names = {p.relative_to(self.out).as_posix() for p in self.files() if p.name != "SHA256SUMS.txt"}
        self.assertEqual(set(rows), names)
        for name, digest in rows.items():
            self.assertEqual(hashlib.sha256((self.out / name).read_bytes()).hexdigest(), digest, name)

    def test_repository_files_are_unchanged_by_the_build(self):
        self.assertIn("sprite.svg#", (ROOT / "site/index.html").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / "site/assets/fonts/NotoSansThai.woff2").is_file())

    def test_csp_allows_only_own_files_and_the_inline_scripts_by_hash(self):
        policy = dict(part.split(" ", 1) for part in package.csp(self.out).split("; "))
        self.assertEqual(policy["default-src"], "'none'")
        self.assertEqual(policy["connect-src"], "'none'")
        self.assertEqual(policy["form-action"], "'none'")
        self.assertNotIn("unsafe", policy["script-src"])
        scripts = [m.group(1) for page in self.out.rglob("*.html")
                   for m in re.finditer(r"<script>(.*?)</script>", page.read_text(encoding="utf-8"), re.S)]
        self.assertTrue(scripts)
        for body in scripts:
            digest = base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode("ascii")
            self.assertIn("'sha256-" + digest + "'", policy["script-src"])
        for page in self.out.rglob("*.html"):   # every other script is a file of the site itself
            for src in re.findall(r'<script\b[^>]*\bsrc="([^"]+)"', page.read_text(encoding="utf-8")):
                self.assertNotRegex(src, r"^(?:[a-z]+:|//)")

    @unittest.skipUnless(os.environ.get("JSDOM_PATH"), "set JSDOM_PATH to open the copy from disk in jsdom")
    def test_404_icons_point_at_the_page_itself(self):
        # under the 404 page's <base>, "#i-…" would resolve to the site folder: browsers then treat it as another document
        page = self.out / "site" / "404.html"
        self.assertIn('<use href="#i-', page.read_text(encoding="utf-8"))
        script = """
const {JSDOM} = require(process.env.JSDOM_PATH);
JSDOM.fromFile(process.argv[1], {runScripts: "dangerously", url: process.argv[2]}).then(dom => {
  const d = dom.window.document;
  dom.window.addEventListener("load", () => {
    const hrefs = [...d.querySelectorAll("use")].map(u => u.getAttribute("href"));
    console.log(JSON.stringify({hrefs, skip: d.querySelector(".skip-link").href, base: d.baseURI}));
  });
});"""
        url = "file:///srv/clinic/th/khonkaen/mukdahan/site/no-such-page"
        out = json.loads(subprocess.check_output(["node", "-e", script, str(page), url], timeout=60))
        self.assertTrue(out["hrefs"])
        for href in out["hrefs"]:
            self.assertTrue(href.startswith(url + "#i-"), href)
        self.assertEqual(out["skip"], url + "#main")
        self.assertEqual(out["base"], "file:///srv/clinic/th/khonkaen/mukdahan/site/")
        quiz = json.loads(subprocess.check_output(
            ["node", "-e", script, str(page), "file:///srv/clinic/colorectal-risk-quiz/x"], timeout=60))
        self.assertEqual(quiz["base"], "file:///srv/clinic/site/")

    @unittest.skipUnless(os.environ.get("JSDOM_PATH"), "set JSDOM_PATH to open the copy from disk in jsdom")
    def test_copy_works_when_opened_from_disk(self):
        out = subprocess.check_output(["node", str(ROOT / "tests/package_open.cjs"), str(self.out)], timeout=60)
        result = json.loads(out)
        self.assertEqual(result["fetches"], [], "nothing is fetched")
        self.assertTrue(result["form_shown"])
        self.assertRegex(result["line_href"], r"^https://line\.me/R/oaMessage/%40bknmuk/\?")
        self.assertRegex(result["wa_href"], r"^https://wa\.me/66962932888\?text=")
        self.assertEqual(result["errors"], [])


if __name__ == "__main__":
    unittest.main()
