#!/usr/bin/env python3
"""Build the offline handoff copy of the website (T-219).

    python3 tools/package.py [OUT_DIR]          default OUT_DIR: dist/bkn-mukdahan-website

OUT_DIR is replaced. To keep anything else safe, the build refuses an OUT_DIR that is the repository, holds it, lies inside
it outside dist/, or already exists and is not an earlier copy (only the copy's own top-level names, and a SHA256SUMS.txt
that lists site/index.html).

The copy holds only what a visitor's browser needs: the root index.html, robots.txt, site/ and colorectal-risk-quiz/,
without tests, translation sources, the internal style guide, Markdown notes or the API. It works the same when
uploaded under any folder of a web server (every link is relative) and when opened from disk by double-clicking
index.html, because the build makes three mechanical changes to the copy (the repository files stay as they are):

1. Links to a folder ("booking/", "../", "../#services") get "index.html" added, since a browser opening files from
   disk shows a folder listing instead of the folder's index.html.
2. The icon sprite is copied into each page that uses it (only the icons that page uses), and <use> points inside the
   page, because browsers refuse <use> references to another file when the page is opened from disk.
3. The three web fonts are embedded in each tokens.css as data: URIs (and their preload links are dropped), because
   browsers refuse font files from disk. Nothing is fetched from another site either way.

The build then checks the copy (every relative link and #fragment resolves, no reference to a removed file) and writes
SHA256SUMS.txt over every file. It stops with an error if any check fails.
"""
from __future__ import annotations

import base64
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "dist" / "bkn-mukdahan-website"

TOP_FILES = ["index.html", "robots.txt"]
TREES = ["site", "colorectal-risk-quiz"]
# never in the copy: tests, translation sources, the internal style guide and its tools, notes for the team
SKIP_DIRS = {"tests", "i18n", "design-system", "__pycache__", "node_modules"}
SKIP_SUFFIXES = {".md", ".py", ".pyc"}

USE = re.compile(r'<use href="((?:\.\./)*(?:assets/icons/)sprite\.svg)#([A-Za-z0-9_-]+)"')
SYMBOL = re.compile(r'<symbol id="([A-Za-z0-9_-]+)"[^>]*>.*?</symbol>', re.S)
QUIZ_SPRITE = re.compile(r'"sprite": "((?:\.\./)*assets/icons/sprite\.svg)"')
BODY = re.compile(r"<body\b[^>]*>")
HREF = re.compile(r'(<(?:a|link)\b[^>]*?\bhref=")([^"]*)(")')
FONT_URL = re.compile(r'url\("(\.\./fonts/[A-Za-z0-9_-]+\.woff2)"\)')
PRELOAD_FONT = re.compile(r'\n[ \t]*<link rel="preload" href="[^"]+\.woff2" as="font" type="font/woff2" crossorigin>')
REF = re.compile(r'\b(?:href|src)="([^"]*)"')
SRCSET = re.compile(r'\bsrcset="([^"]*)"')


def srcset_urls(html: str) -> list[str]:
    """Each candidate address of every srcset ("a.webp 640w, b.webp 1280w")."""
    return [item.split()[0] for value in SRCSET.findall(html) for item in value.split(",") if item.strip()]


def refs(html: str) -> list[str]:
    """Every address a page names: href, src and srcset."""
    return REF.findall(html) + srcset_urls(html)
ID = re.compile(r'\bid="([^"]+)"')


def tracked(paths: list[str]) -> list[Path]:
    listed = subprocess.run(["git", "ls-files", "-z", "--", *paths], cwd=ROOT, capture_output=True, check=True).stdout
    return sorted(Path(p) for p in listed.decode("utf-8").split("\0") if p and (ROOT / p).is_file())


def copy_tree(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in TOP_FILES:
        shutil.copy2(ROOT / name, out / name)
    for rel in tracked(TREES):   # only files in git: nothing ignored or untracked can reach the copy
        src = ROOT / rel
        if SKIP_DIRS & set(rel.parts) or src.suffix in SKIP_SUFFIXES or src.name.startswith("."):
            continue
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def symbols_of(sprite: Path) -> dict[str, str]:
    return {m.group(1): m.group(0) for m in SYMBOL.finditer(sprite.read_text(encoding="utf-8"))}


def inline_sprite(page: Path, html: str) -> str:
    """Copy the icons a page uses into the page and point every <use> at them."""
    used: dict[Path, set[str]] = {}
    for rel, sym in USE.findall(html):
        used.setdefault((page.parent / rel).resolve(), set()).add(sym)
    quiz = QUIZ_SPRITE.search(html)
    if quiz:                                   # quiz.js draws "#i-check" from the page's own "sprite" setting
        used.setdefault((page.parent / quiz.group(1)).resolve(), set()).add("i-check")
        html = QUIZ_SPRITE.sub('"sprite": ""', html)
    if not used:
        return html
    parts = []
    for sprite, ids in sorted(used.items()):
        table = symbols_of(sprite)
        missing = ids - set(table)
        if missing:
            raise SystemExit(f"{page}: icons not in {sprite.name}: {sorted(missing)}")
        parts.extend(table[i] for i in sorted(ids))
    block = ('<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true" focusable="false">'
             "<!-- Icons: Font Awesome Free 6.7.2 by Fonticons, Inc., CC BY 4.0 https://fontawesome.com/license/free -->"
             + "".join(parts) + "</svg>")
    html = USE.sub(lambda m: f'<use href="#{m.group(2)}"', html)
    body = BODY.search(html)
    if not body:
        raise SystemExit(f"{page}: no <body>")
    return html[:body.end()] + "\n  " + block + html[body.end():]


def folder_links(page: Path, html: str, out: Path) -> str:
    """'booking/' -> 'booking/index.html', '../#services' -> '../index.html#services',
    'booking/?service=x' -> 'booking/index.html?service=x' (relative links only)."""
    def fix(m):
        value = m.group(2)
        parts = urlsplit(value)
        if parts.scheme or parts.netloc or value.startswith(("#", "/")):
            return m.group(0)
        path = parts.path
        if not (path == "" and value == "" or path.endswith("/") or path in (".", "..")):
            return m.group(0)
        if path in (".", ".."):
            path += "/"
        target = (page.parent / unquote(path) / "index.html").resolve()
        if not target.is_relative_to(out.resolve()) or not target.is_file():
            raise SystemExit(f"{page.relative_to(out)}: link to a folder without index.html: {value}")
        new = path + "index.html" + (("?" + parts.query) if parts.query else "") + (("#" + parts.fragment) if parts.fragment else "")
        return m.group(1) + new + m.group(3)
    return HREF.sub(fix, html)


def embed_fonts(css_file: Path) -> None:
    css = css_file.read_text(encoding="utf-8")

    def data(m):
        font = (css_file.parent / m.group(1)).resolve()
        return 'url("data:font/woff2;base64,' + base64.b64encode(font.read_bytes()).decode("ascii") + '")'
    css_file.write_text(FONT_URL.sub(data, css), encoding="utf-8")


def check(out: Path) -> list[str]:
    """Every relative href/src/srcset address resolves to a file in the copy, and every #fragment to an id on that page."""
    errors = []
    ids = {p: set(ID.findall(p.read_text(encoding="utf-8"))) for p in out.rglob("*.html")}
    for page, page_ids in ids.items():
        html = page.read_text(encoding="utf-8")
        if "sprite.svg" in html:
            errors.append(f"{page.relative_to(out)}: still points at sprite.svg")
        for value in refs(html):
            parts = urlsplit(value)
            if parts.scheme or parts.netloc:
                continue
            if value.startswith("/"):
                errors.append(f"{page.relative_to(out)}: root-relative link {value} breaks under a subfolder")
                continue
            target = page if not parts.path else (page.parent / unquote(parts.path)).resolve()
            if not target.is_relative_to(out.resolve()) or not target.is_file():
                errors.append(f"{page.relative_to(out)}: missing {value}")
            elif parts.fragment and target.suffix == ".html" and parts.fragment not in ids.get(target, set()):
                errors.append(f"{page.relative_to(out)}: missing #{parts.fragment} in {value}")
    for css in out.rglob("*.css"):
        if FONT_URL.search(css.read_text(encoding="utf-8")):
            errors.append(f"{css.relative_to(out)}: still loads a font file")
    return errors


def checksums(out: Path) -> None:
    lines = []
    for f in sorted(p for p in out.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt"):
        lines.append(hashlib.sha256(f.read_bytes()).hexdigest() + "  " + f.relative_to(out).as_posix())
    (out / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


INLINE_SCRIPT = re.compile(r"<script>(.*?)</script>", re.S)


def csp(out: Path) -> str:
    """The Content-Security-Policy header for the built copy: own files only, inline scripts allowed by their hashes.

    Styles keep 'unsafe-inline' because pages and scripts set style attributes; fonts and one CSS picture are data: URIs.
    """
    hashes = sorted({
        "'sha256-" + base64.b64encode(hashlib.sha256(m.group(1).encode("utf-8")).digest()).decode("ascii") + "'"
        for page in out.rglob("*.html") for m in INLINE_SCRIPT.finditer(page.read_text(encoding="utf-8"))})
    return "; ".join([
        "default-src 'none'",
        "script-src 'self' " + " ".join(hashes),
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data:",
        "font-src data:",
        "connect-src 'none'",
        "form-action 'none'",
        "base-uri 'self'",
        "frame-ancestors 'none'",
        "object-src 'none'",
    ])


def safe_target(out: Path) -> Path:
    """The resolved OUT_DIR, or an error if replacing it could delete anything but an earlier copy."""
    out, root = Path(out).resolve(), ROOT.resolve()
    if out == root or root.is_relative_to(out):
        raise SystemExit(f"refusing {out}: it is or holds the repository")
    if out.is_relative_to(root) and not out.is_relative_to(root / "dist"):
        raise SystemExit(f"refusing {out}: inside the repository, only dist/ is for builds")
    if out.exists() and not (out.is_dir() and (not any(out.iterdir()) or earlier_copy(out))):
        raise SystemExit(f"refusing {out}: it exists and is not an earlier copy of the site; choose a new folder")
    return out


def earlier_copy(folder: Path) -> bool:
    """Only what a build writes at the top, and a checksum list that names the site's home page."""
    names = {p.name for p in folder.iterdir()}
    sums = folder / "SHA256SUMS.txt"
    return (names <= {*TOP_FILES, *TREES, "SHA256SUMS.txt"} and sums.is_file()
            and any(line.endswith("  site/index.html") for line in sums.read_text(encoding="utf-8", errors="replace").splitlines()))


def build(out: Path = DEFAULT_OUT) -> Path:
    out = safe_target(out)   # absolute from here on: check() compares resolved paths
    copy_tree(out)
    for page in sorted(out.rglob("*.html")):
        html = page.read_text(encoding="utf-8")
        html = inline_sprite(page, html)
        html = folder_links(page, html, out)
        html = PRELOAD_FONT.sub("", html)
        page.write_text(html, encoding="utf-8")
    for css in sorted(out.rglob("tokens.css")):
        embed_fonts(css)
    for sprite in out.rglob("sprite.svg"):       # every page now carries its own icons
        sprite.unlink()
    for font in out.rglob("*.woff2"):            # embedded in tokens.css
        font.unlink()
    errors = check(out)
    if errors:
        raise SystemExit("package check failed:\n" + "\n".join(errors[:40]))
    checksums(out)
    return out


if __name__ == "__main__":
    target = build(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT)
    files = [p for p in target.rglob("*") if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    print(f"built {target} ({len(files)} files, {size / 1024:.0f} KB)")
