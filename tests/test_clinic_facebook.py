"""Offline link checks. Use --review PATH to check a built clinic site."""
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

PAGE = "https://www.facebook.com/profile.php?id=61561921286725"
SHARE = "https://www.facebook.com/share/1KH8uB7WfH/"
ROUTES = {"index.html", "booking/index.html", "contact/index.html",
          "privacy/index.html", "savannakhet/index.html", "404.html"}


class ClinicLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_footer = False
        self.link = None
        self.footer = []
        self.activity = False
        self.caption = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "footer":
            self.in_footer = True
        if tag == "a":
            self.link = attrs.get("href")
            if self.in_footer and self.link in {PAGE, SHARE}:
                self.footer.append(self.link)
        if self.link in {PAGE, SHARE}:
            if tag == "img" and attrs.get("src", "").endswith("/team-first-aid-event.webp"):
                self.activity = True
            if "photo-band__caption" in attrs.get("class", "").split():
                self.caption = True

    def handle_endtag(self, tag):
        if tag == "footer":
            self.in_footer = False
        if tag == "a":
            self.link = None


def audit(folder, require_activity):
    errors = []
    for lang in ("", "en", "lo"):
        for route in sorted(ROUTES):
            if lang and route == "404.html":
                continue  # one 404 page serves every language (T-219; it switches language by address)
            path = folder / lang / route
            parsed = ClinicLinks()
            parsed.feed(path.read_text(encoding="utf-8"))
            parsed.close()
            if len(parsed.footer) < 2:
                errors.append(f"{path} missing footer links")
            if require_activity and set(parsed.footer) != {PAGE, SHARE}:
                errors.append(f"{path} missing alternate route")
            if require_activity and route == "index.html" and not (parsed.activity and parsed.caption):
                errors.append(f"{path} missing activity image or caption link")
    return errors


class FacebookTests(unittest.TestCase):
    def test_existing_clinic_footer_routes(self):
        # T-220 landed: the site itself now passes the strict check (both footer links, linked activity photo and caption).
        self.assertEqual(audit(Path(__file__).resolve().parents[1] / "site", True), [])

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
        print("Clinic Facebook links OK in all 16 route files (one 404 page serves every language)")
    else:
        unittest.main()
