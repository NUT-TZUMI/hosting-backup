"""Check Facebook hit targets on an isolated copy. No request goes to Facebook."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
CHROME = shutil.which("google-chrome") or shutil.which("chromium")
# The normal PR runner includes Chrome. A source-only checkout can still run the HTML audit.
PROBE = """
<script>
window.addEventListener("load", async () => {
  await document.fonts.ready;
  const share = "https://www.facebook.com/share/1KH8uB7WfH/";
  const direct = "https://www.facebook.com/profile.php?id=61561921286725";
  const targets = [
    [".photo-band img", share], [".photo-band__caption", share],
    ['footer a[href="' + share + '"]', share], ['footer a[href="' + direct + '"]', direct]
  ];
  const report = document.createElement("output");
  report.id = "clinic-probe";
  window.parent.document.body.append(report);
  for (const [selector, url] of targets) {
    const element = document.querySelector(selector);
    if (!element) { report.textContent = "missing " + selector; return; }
    element.scrollIntoView({block: "center", behavior: "instant"});
    const r = element.getBoundingClientRect();
    const hit = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2);
    const link = element.closest("a");
    if (!r.width || !r.height || !link || hit?.closest("a") !== link || link.href !== url) {
      report.textContent = "covered or incorrect " + selector;
      return;
    }
    // Intercept before navigation and check that the page did not cancel the event.
    let activated = false;
    window.addEventListener("click", e => {
      activated = !e.defaultPrevented && e.target.closest("a") === link;
      e.preventDefault();
    }, {once: true});
    hit.dispatchEvent(new MouseEvent("click", {bubbles: true, cancelable: true, view: window}));
    if (!activated) { report.textContent = "blocked " + selector; return; }
  }
  report.textContent = "passed width " + window.innerWidth;
});
</script>
"""


class FacebookBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not CHROME or subprocess.run([CHROME, "--version"], capture_output=True).returncode:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                raise RuntimeError("Chrome is required on the Ubuntu PR runner")
            raise unittest.SkipTest("Chrome is unavailable on this machine")

    def test_photo_caption_icon_and_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = shutil.copytree(SITE, Path(tmp) / "site")
            for lang in ("", "en", "lo"):
                page = root / lang / "index.html"
                html = page.read_text(encoding="utf-8")
                source = escape(html.replace("</body>", PROBE + "</body>"))
                for width in (390, 1440):
                    with self.subTest(lang=lang or "th", width=width):
                        # An iframe keeps 390 CSS pixels even if the desktop window has a minimum width.
                        page.write_text(f'<!doctype html><iframe width="{width}" height="860" '
                                        f'srcdoc="{source}"></iframe>', encoding="utf-8")
                        run = subprocess.run([
                            CHROME, "--headless", "--disable-background-networking",
                            "--host-resolver-rules=MAP * ~NOTFOUND", "--hide-scrollbars",
                            "--force-prefers-reduced-motion", "--virtual-time-budget=3000",
                            f"--user-data-dir={tmp}/profile", "--window-size=1500,940",
                            "--dump-dom", page.as_uri(),
                        ], capture_output=True, text=True, timeout=30)
                        self.assertEqual(run.returncode, 0, run.stderr[-500:])
                        result = re.search(r'<output id="clinic-probe">([^<]*)</output>', run.stdout)
                        self.assertIsNotNone(result, "Chrome did not finish the probe")
                        self.assertEqual(result[1], f"passed width {width}")


if __name__ == "__main__":
    unittest.main()
