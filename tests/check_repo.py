"""Offline checks of the PR tree. Do not log content or fetch user-provided URLs."""
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import html5lib
import yaml
from openapi_spec_validator import validate

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "AGENTS.md", "ARCHITECTURE.md", "REQUIREMENTS.md", "STATUS.md", "README.md",
    "docs/API_CONTRACT.md", "docs/openapi.yaml", "index.html",
    "colorectal-risk-quiz/index.html", ".github/workflows/pages.yml",
    ".github/workflows/pr-checks.yml", "tests/ci-requirements.txt",
}
SENSITIVE = re.compile(
    rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"
    rb"|(?:gh[pousr]_|github_pat_|sk-(?:proj-)?)[a-zA-Z0-9_-]{24,}"
    rb"|(?:AKIA|ASIA)[A-Z0-9]{16}"
    # round 35: user:password inside any URL, Google / Stripe / Slack keys, JWTs and Basic auth
    rb"|\b[a-z][a-z0-9+.-]*://[^/\s:@\"'<>]+:[^@\s/\"'<>]+@"
    rb"|\bAIza[0-9A-Za-z_-]{35}"
    rb"|\b(?:sk|rk)_live_[0-9a-zA-Z]{16,}"
    rb"|\bxox[abprs]-[0-9A-Za-z-]{10,}"
    rb"|\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"
    rb"|(?i:\bbasic\s+[a-z0-9+/]{16,}={0,2})"
    # a key word anywhere in a name (BKN_LINE_CHANNEL_TOKEN, DB_PASSWORD, PGPASS, SECRET_KEY, auth_key), = or : with or without JSON quotes, then a value
    # of 16+ characters with any symbols (S3cure!Passw0rd#2026, django-insecure-$ab^cd(ef)) that ends there; a function
    # call such as `token = os.environ.get(...)` is not a value; := counts too (round 34)
    rb"|(?i:(?:api[_-]?key|auth[_-]?key|password|passwd|pass|pwd|credentials?|secret|token)(?:[_-]?key)?[\"']?\]?\s*(?::=|[:=])\s*[\"']?(?![a-z_][\w.]*\()[^\s\"'`,;{}&<>]{16,}(?=[\"'`\s,;}&]|$))"
    # setenv("LINE_TOKEN", "...") and an Authorization header (the API sends the LINE token as Bearer)
    rb"|(?i:(?:api[_-]?key|password|passwd|secret|token)[\"']\s*,\s*[\"'][^\s\"'`]{16,}[\"'])"
    rb"|(?i:\bbearer\s+[a-z0-9._~+/=-]{20,})",
    re.M,
)


def risky_file(name, data):
    p = Path(name)
    return (p.suffix.lower() in {".pem", ".key", ".sqlite", ".db"}
            or (p.name.startswith(".env") and p.name != ".env.example")
            or name.startswith(("secrets/", "data/private/", "exports/"))
            or bool(SENSITIVE.search(data)))


def valid_link(root, page, value, files, anchors):
    value = value.strip()
    try:
        url = urlsplit(value)
        if url.scheme in ("https", "http"):
            return bool(url.hostname) and not any(c.isspace() for c in value)
        if url.scheme in ("mailto", "tel"):
            return bool(url.path)
        if url.scheme == "data":
            return value.lower().startswith("data:image/")
        if url.scheme or url.netloc or not value:
            return False
        raw = unquote(url.path)
        target = root / page if not raw else (
            root / raw.lstrip("/") if raw.startswith("/") else root / page.parent / raw
        )
        if target.is_dir():
            target /= "index.html"
        rel = target.resolve().relative_to(root).as_posix()
        if rel not in files:
            return False
        return not url.fragment or rel not in anchors or unquote(url.fragment) in anchors[rel]
    except (ValueError, OSError, RuntimeError):
        return False


def inspect(root, files):
    errors = []
    anchors, refs = {}, []
    for name in sorted(REQUIRED - files):
        errors.append("missing " + name)
    for name in sorted(files):
        path = root / name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
            errors.append("unsupported path " + name)
            continue
        data = path.read_bytes()
        if name in REQUIRED and not data.strip():
            errors.append("empty " + name)
        if risky_file(name, data):
            errors.append("sensitive file or pattern in " + name)
        if name == "docs/openapi.yaml":
            try:
                validate(yaml.safe_load(data))
            except Exception:
                errors.append("invalid OpenAPI document")
        if path.suffix.lower() != ".html":
            continue
        parser = html5lib.HTMLParser(namespaceHTMLElements=False)
        tree = parser.parse(data.decode("utf-8"))
        for (line, col), code, _ in parser.errors:
            errors.append(f"HTML {name}:{line}:{col} {code}")
        ids = set()
        anchors[name] = ids
        for elem in tree.iter():
            if "id" in elem.attrib:
                key = elem.attrib["id"]
                if not key or key in ids:
                    errors.append("duplicate or empty id in " + name)
                ids.add(key)
            for attr in ("href", "src", "poster"):
                if attr in elem.attrib:
                    refs.append((Path(name), elem.attrib[attr]))
    for page, target in refs:
        if not valid_link(root, page, target, files, anchors):
            errors.append(f"invalid or missing link in {page}")
    return errors


if __name__ == "__main__":
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    files = {n.decode() for n in paths.split(b"\0") if n}
    findings = inspect(ROOT, files)
    for error in findings[:30]:
        print("FAIL", ascii(error))
    print(f"{len(files)} tracked files, {len(findings)} findings")
    sys.exit(bool(findings))
