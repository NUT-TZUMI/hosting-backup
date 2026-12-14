"""WCAG 2.2.2 (Pause, Stop, Hide): no animation on the site or the quiz may run longer than 5 seconds (T-219 round 7).

Every `animation` (shorthand or longhands) in the site and quiz style sheets and in inline <style> blocks is read with
custom properties resolved from tokens.css. For each selector the total time is duration x iteration count + delay,
and it must be at most 5 s; `infinite` always fails. Longhands in a later file (for example home.css) override the
shorthand of the same selector, in the pages' load order. Hover and tap motions are checked too (they are all short).
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE_CSS = ["tokens.css", "base.css", "components.css", "motion.css", "home.css"]   # load order (site/DESIGN.md)
QUIZ_CSS = ["tokens.css", "quiz.css", "motion.css"]                                 # colorectal-risk-quiz/index.html
LIMIT_S = 5.0
TIME = re.compile(r"^(-?\d*\.?\d+)(ms|s)$")


def split_top(text: str, sep: str) -> list[str]:
    """Split on sep outside parentheses."""
    out, depth, cur = [], 0, []
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 and (ch == sep or (sep == " " and ch.isspace())):
            out.append("".join(cur)); cur = []
            continue
        cur.append(ch)
    out.append("".join(cur))
    return [p.strip() for p in out if p.strip()]


def strip_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def root_vars(css: str) -> dict[str, str]:
    """Custom properties of the first :root block (the default, motion-on values)."""
    m = re.search(r":root\s*\{([^{}]*)\}", strip_comments(css))
    return dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", m.group(1))) if m else {}


def stagger_cap() -> int:
    """motion.js caps the stagger index --m-i (Math.min(i, N)); the delay is computed with that cap."""
    js = (ROOT / "site/assets/js/motion.js").read_text(encoding="utf-8")
    return int(re.search(r'"--m-i",\s*Math\.min\(i,\s*(\d+)\)', js).group(1))


def resolve(value: str, env: dict[str, str]) -> str:
    pat = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^()]*))?\)")
    for _ in range(10):
        new = pat.sub(lambda m: env.get(m.group(1), (m.group(2) or "").strip()), value)
        if new == value:
            break
        value = new
    def calc(m: re.Match) -> str:
        expr = re.sub(r"(\d*\.?\d+)ms", lambda t: str(float(t.group(1)) / 1000), m.group(1))
        expr = re.sub(r"(\d*\.?\d+)s", r"\1", expr)
        if not re.fullmatch(r"[\d.\s+\-*/()]+", expr):
            raise ValueError("cannot evaluate calc(%s)" % m.group(1))
        return "%gs" % eval(expr, {"__builtins__": {}})   # digits and operators only (checked above)
    return re.sub(r"calc\(([^()]*)\)", calc, value)


def secs(token: str) -> float:
    m = TIME.match(token)
    return float(m.group(1)) / (1000 if m.group(2) == "ms" else 1)


def parse_shorthand(layer: str) -> dict:
    times, count, name = [], 1.0, None
    for tok in split_top(layer, " "):
        if TIME.match(tok):
            times.append(secs(tok))
        elif tok == "infinite":
            count = float("inf")
        elif re.fullmatch(r"\d*\.?\d+", tok):
            count = float(tok)
        elif re.fullmatch(r"[A-Za-z_-][\w-]*", tok) and tok not in {
                "ease", "ease-in", "ease-out", "ease-in-out", "linear", "step-start", "step-end", "normal", "reverse",
                "alternate", "alternate-reverse", "none", "forwards", "backwards", "both", "running", "paused"}:
            name = tok
        elif tok == "none":
            name = None
    return {"name": name, "dur": times[0] if times else 0.0, "delay": times[1] if len(times) > 1 else 0.0, "count": count}


def animations(css_files: list[tuple[str, str]], env: dict[str, str]) -> dict[str, list[dict]]:
    """selector -> list of animation layers after the cascade of the given files (in order)."""
    state: dict[str, list[dict]] = {}
    for label, css in css_files:
        for prelude, body in re.findall(r"([^{}]+)\{([^{}]*)\}", strip_comments(css)):
            decls = re.findall(r"(animation(?:-[\w-]+)?)\s*:\s*([^;]+);?", body)
            if not decls or prelude.strip().startswith("@"):
                continue
            for sel in split_top(prelude, ","):
                key = re.sub(r"\s+", " ", sel)
                for prop, value in decls:
                    value = resolve(value.strip(), env)
                    layers = split_top(value, ",")
                    if prop == "animation":
                        state[key] = [dict(parse_shorthand(l), where=label) for l in layers]
                        continue
                    cur = state.setdefault(key, [{"name": "?", "dur": 0.0, "delay": 0.0, "count": 1.0, "where": label}])
                    for i, l in enumerate(layers):
                        tgt = cur[min(i, len(cur) - 1)]
                        if prop == "animation-duration":
                            tgt["dur"] = secs(l)
                        elif prop == "animation-delay":
                            tgt["delay"] = secs(l)
                        elif prop == "animation-iteration-count":
                            tgt["count"] = float("inf") if l == "infinite" else float(l)
                        elif prop == "animation-name" and l == "none":
                            tgt["name"] = None
    return state


def too_long(state: dict[str, list[dict]]) -> list[str]:
    bad = []
    for sel, layers in state.items():
        for a in layers:
            if a["name"] is None:
                continue
            total = a["dur"] * a["count"] + a["delay"]
            if total > LIMIT_S + 1e-9:
                bad.append("%s: %s %.2fs x %s + %.2fs = %s (%s)" % (sel, a["name"], a["dur"], a["count"], a["delay"],
                                                                    "infinite" if total == float("inf") else "%.2fs" % total, a["where"]))
    return bad


class MotionTime(unittest.TestCase):
    def check(self, folder: Path, files: list[str]):
        env = root_vars((folder / "tokens.css").read_text(encoding="utf-8"))
        env["--m-i"] = str(stagger_cap())
        css = [(f, (folder / f).read_text(encoding="utf-8")) for f in files]
        state = animations(css, env)
        self.assertGreater(len(state), 10, "the parser found the animations")
        self.assertEqual(too_long(state), [], "every animation ends within 5 s (WCAG 2.2.2)")

    def test_site_css(self):
        folder = ROOT / "site/assets/css"
        self.assertEqual(sorted(p.name for p in folder.glob("*.css")), sorted(SITE_CSS), "a new style sheet is checked here too")
        self.check(folder, SITE_CSS)

    def test_quiz_css(self):
        folder = ROOT / "colorectal-risk-quiz/assets/css"
        self.assertEqual(sorted(p.name for p in folder.glob("*.css")), sorted(QUIZ_CSS))
        self.check(folder, QUIZ_CSS)

    def test_inline_styles_and_attributes(self):
        pages = [p for p in list((ROOT / "site").rglob("*.html")) + list((ROOT / "colorectal-risk-quiz").rglob("*.html"))
                 + [ROOT / "index.html"]]
        for page in pages:
            html = page.read_text(encoding="utf-8")
            blocks = [(str(page), b) for b in re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S)]
            self.assertEqual(too_long(animations(blocks, {})), [], page)
            self.assertNotRegex(html, r'style="[^"]*animation', "%s: no inline animation attributes" % page)

    def test_the_checker_catches_long_and_endless_motion(self):
        env = {"--d": "2s"}
        css = [("a.css", ".x { animation: spin 2s linear infinite; } .y { animation: m 3.2s ease-in-out 3; }"
                         ".z { animation: m var(--d) ease 2 1.5s; } .ok { animation: m 1.8s ease 2; }"),
               ("b.css", ".ok { animation-iteration-count: 3; } .w { animation: m 650ms ease calc(8 * 70ms); }")]
        bad = " ".join(too_long(animations(css, env)))
        for sel in (".x:", ".y:", ".z:", ".ok:"):
            self.assertIn(sel, bad)
        self.assertNotIn(".w:", bad)


if __name__ == "__main__":
    unittest.main()
