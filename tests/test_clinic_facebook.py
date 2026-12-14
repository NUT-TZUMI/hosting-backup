"""Offline link checks. Use --review PATH to check a built clinic site."""
import os
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

PAGE = "https://www.facebook.com/profile.php?id=61561921286725"
SHARE = "https://www.facebook.com/share/1KH8uB7WfH/"
ROUTES = ("index.html", "booking/index.html", "contact/index.html",
          "privacy/index.html", "savannakhet/index.html")


def pages(folder):
    # T-219 serves one shared 404. Older exports have translated copies too.
    for lang in ("", "en", "lo"):
        for route in ROUTES:
            yield folder / lang / route
        error_page = folder / lang / "404.html"
        if not lang or error_page.exists():
            yield error_page


class ClinicLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_footer = False
        self.link = None
        self.footer = []
        self.activity = self.caption = None
        self.content_links = []
        self.unsafe = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "footer":
            self.in_footer = True
        if tag == "a":
            self.link = attrs.get("href")
            if self.link in {PAGE, SHARE}:
                if self.in_footer:
                    self.footer.append(self.link)
                else:
                    self.content_links.append(self.link)
                if (attrs.get("target") == "_blank" and
                        not {"noopener", "noreferrer"} <= set(attrs.get("rel", "").split())):
                    self.unsafe = True
        if not self.in_footer and self.link == SHARE:
            if tag == "img" and attrs.get("src", "").endswith("/team-first-aid-event.webp"):
                self.activity = len(self.content_links)
            if "photo-band__caption" in attrs.get("class", "").split():
                self.caption = len(self.content_links)

    def handle_endtag(self, tag):
        if tag == "footer":
            self.in_footer = False
        if tag == "a":
            self.link = None


def audit(folder, require_activity):
    errors = []
    homes = {folder / lang / "index.html" for lang in ("", "en", "lo")}
    for path in pages(folder):
        if not path.is_file():
            errors.append(f"{path} missing required page")
            continue
        parsed = ClinicLinks()
        parsed.feed(path.read_text(encoding="utf-8"))
        parsed.close()
        if PAGE not in parsed.footer:
            errors.append(f"{path} missing direct clinic profile in footer")
        if require_activity:
            if SHARE not in parsed.footer:
                errors.append(f"{path} missing clinic share link in footer")
            if parsed.unsafe:
                errors.append(f"{path} check Facebook target and rel")
            if path in homes:
                if not parsed.activity or parsed.activity != parsed.caption:
                    errors.append(f"{path} activity photo and caption need one shared link")
                if parsed.content_links.count(SHARE) < 2:
                    errors.append(f"{path} missing separate gallery or activity link")
    return errors


def check_integration(folder, branch):
    # Check the incoming PR even when the feature is wholly absent. After it lands,
    # retain full checks on subsequent branches that contain the gallery links.
    return branch.startswith("claude/T-220-") or any(
        SHARE in path.read_text(encoding="utf-8") for path in pages(folder) if path.is_file()
    )


class FacebookTests(unittest.TestCase):
    def test_existing_clinic_footer_routes(self):
        root = Path(__file__).resolve().parents[1] / "site"
        strict = check_integration(root, os.environ.get("GITHUB_HEAD_REF", ""))
        errors = audit(root, strict)
        if errors:
            self.fail("\n".join(errors))

    def test_handoff_enforces_strict_review_even_before_first_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertFalse(check_integration(root, "codex/T-116-integration"))
            self.assertTrue(check_integration(root, "claude/T-220-gallery"))
            (root / "index.html").write_text(f'<a href="{SHARE}">Facebook</a>', encoding="utf-8")
            self.assertTrue(check_integration(root, "main"))

    def test_shared_404_and_legacy_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(len(list(pages(root))), 16)
            for path in pages(root):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f'<footer><a href="{PAGE}">Facebook</a></footer>', encoding="utf-8")
            self.assertEqual(audit(root, False), [])
            self.assertTrue(audit(root, True))
            (root / "404.html").unlink()
            (root / "lo/index.html").unlink()
            for lang in ("en", "lo"):
                (root / lang / "404.html").write_text(
                    f'<footer><a href="{SHARE}">Facebook</a></footer>', encoding="utf-8")
            errors = audit(root, False)
            self.assertEqual(len(errors), 4)
            self.assertIn(f"{root / '404.html'} missing required page", errors)
            self.assertIn(f"{root / 'lo/index.html'} missing required page", errors)
            self.assertEqual(sum("missing direct" in error for error in errors), 2)

    def test_strict_review_catches_a_split_link_and_missing_fallback(self):
        def anchor(href, text):
            return f'<a href="{href}" target="_blank" rel="noopener noreferrer">{text}</a>'

        photo = '<img src="img/team-first-aid-event.webp">'
        caption = '<span class="photo-band__caption">Facebook</span>'
        gallery = anchor(SHARE, "Gallery")
        footer = f'<footer>{anchor(SHARE, "Facebook")}{anchor(PAGE, "Profile")}</footer>'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in pages(root):
                path.parent.mkdir(parents=True, exist_ok=True)
                home = path.parent in (root, root / "en", root / "lo") and path.name == "index.html"
                body = gallery + anchor(SHARE, photo + caption) if home else ""
                path.write_text(body + footer, encoding="utf-8")
            self.assertEqual(audit(root, True), [])
            (root / "en/index.html").write_text(
                gallery + anchor(SHARE, photo) + anchor(SHARE, caption) + footer, encoding="utf-8")
            (root / "404.html").write_text(footer.replace(PAGE, SHARE), encoding="utf-8")
            (root / "lo/index.html").write_text(
                anchor(SHARE, photo + caption) + footer.replace("noreferrer", ""), encoding="utf-8")
            errors = audit(root, True)
            self.assertEqual(len(errors), 4)
            for reason in ("one shared link", "missing direct", "separate gallery", "target and rel"):
                self.assertTrue(any(reason in error for error in errors), errors)

    def test_text_or_an_unrelated_link_does_not_count(self):
        p = ClinicLinks()
        p.feed(f'<a href="{PAGE}">Facebook</a><span class="photo-band__caption">Facebook</span>'
               '<a href="https://www.facebook.com/other/"><img src="img/team-first-aid-event.webp"></a>')
        self.assertFalse(p.caption)
        self.assertFalse(p.activity)

    def test_both_visual_targets_share_the_verified_link(self):
        p = ClinicLinks()
        p.feed(f'<a href="{SHARE}"><img src="img/team-first-aid-event.webp">'
               '<span class="photo-band__caption">Facebook</span></a>')
        self.assertTrue(p.caption and p.activity)

    def test_unrelated_or_lookalike_domains_do_not_count(self):
        p = ClinicLinks()
        p.feed(f'<footer><a href="{PAGE}">Facebook</a>'
               '<a href="https://www.facebook.com.example.org/">Facebook</a></footer>')
        self.assertEqual(p.footer, [PAGE])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--review"] and len(sys.argv) == 3:
        failures = audit(Path(sys.argv[2]), True)
        if failures:
            raise SystemExit("\n".join(failures))
        print(f"Clinic Facebook links OK in all {len(list(pages(Path(sys.argv[2]))))} route files")
    else:
        unittest.main()
