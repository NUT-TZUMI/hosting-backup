#!/usr/bin/env python3
"""Build the offline hand-off zip for hospital IT.

    python3 tools/handoff.py OUT.zip

The zip holds:
  bkn-mukdahan-website/   the static site, built by tools/package.py (opens from disk, drops under any path)
  SECURITY-TH.pdf         one-page security summary (docs/handoff/SECURITY-TH.md)
  REPORT-TH.pdf           this run's checks and test results
  CSP-header.txt          the Content-Security-Policy header to set at launch
  README-TH.txt           what is inside and how to put it online
  SHA256SUMS.txt          checksums of every file in the zip (completeness only: it travels inside the zip)
and writes OUT.zip.sha256 beside the zip: send that value to IT by another channel, so they can check the zip itself.

Needs git, node with JSDOM_PATH pointing at an installed jsdom (npm install jsdom@25.0.1, as CI does), pandoc,
LibreOffice (soffice) and poppler-utils (pdfinfo, pdffonts), with the Sarabun font, for the PDFs, and the check
packages: python3 -m pip install -r tests/ci-requirements.txt. It stops early if any of these is missing,
and stops if a PDF comes out without Sarabun embedded. Runs every check first and stops if one fails.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import package  # noqa: E402

SITE = "bkn-mukdahan-website"
EXTERNAL = re.compile(r'\bhref="(https?://[^/"]+)')


def run(label: str, cmd: list[str], env: dict | None = None) -> tuple[str, str]:
    done = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})})
    out = (done.stdout + done.stderr).strip()
    if done.returncode:
        raise SystemExit(f"{label} failed:\n{out[-3000:]}")
    return label, out


def summary_line(out: str) -> str:
    """The line a test runner ends on (Ran N tests / # pass N / N files, 0 findings)."""
    lines = [l for l in out.splitlines() if l.strip()]
    ran = [l for l in lines if l.startswith("Ran ")]
    passed = [l for l in lines if re.match(r"# (tests|pass|fail) ", l)]
    if ran:
        return ran[-1] + " — " + lines[-1]
    if passed:
        return ", ".join(passed)
    return lines[-1] if lines else ""


def checks() -> list[tuple[str, str]]:
    if not os.environ.get("JSDOM_PATH"):
        raise SystemExit("set JSDOM_PATH to an installed jsdom (as CI does), so the browser tests run")
    env = {}
    js_tests = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "site" / "tests").glob("*.test.js"))
    return [
        run("สแกนรหัสผ่าน คีย์ โทเคน และไฟล์ฐานข้อมูลในไฟล์ทั้งหมด (tests/check_repo.py)",
            [sys.executable, "tests/check_repo.py"]),
        run("ทดสอบ Python ทั้งหมด รวมการตรวจชุดไฟล์ออฟไลน์ (tests/)",
            [sys.executable, "-m", "unittest", "discover", "-s", "tests"], env),
        run("ทดสอบหน้าเว็บ (site/tests, Python)",
            [sys.executable, "-m", "unittest", "discover", "-s", "site/tests", "-p", "test_*.py"]),
        run("ทดสอบ JavaScript ในเบราว์เซอร์จำลอง (site/tests, jsdom)", ["node", "--test", *js_tests], env),
        run("ตรวจความต่างของสีตัวอักษรกับพื้นหลัง (WCAG AA)",
            [sys.executable, "site/design-system/tools/check_contrast.py"]),
        pages_in_step(),
    ]


def pages_in_step() -> tuple[str, str]:
    """EN / LO booking, contact and privacy pages must be the ones generated from the Thai pages."""
    run("สร้างหน้าอังกฤษและลาวจากหน้าไทยใหม่", [sys.executable, "site/i18n/build_pages.py"])
    changed = subprocess.run(["git", "status", "--porcelain", "--", "site/en", "site/lo"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
    if changed:
        raise SystemExit("EN / LO pages are out of date with the Thai pages; run site/i18n/build_pages.py and commit:\n" + changed)
    return "หน้าอังกฤษและลาวตรงกับหน้าไทย (site/i18n/build_pages.py)", "regenerated, no difference"


def scan(site: Path) -> dict:
    """Facts about the built copy, read from its files."""
    files = [p for p in site.rglob("*") if p.is_file()]
    js = [p for p in files if p.suffix == ".js"]
    html = [p for p in files if p.suffix == ".html"]
    code = "\n".join(p.read_text(encoding="utf-8") for p in js + html)
    forbidden = {name: len(re.findall(pattern, code)) for name, pattern in {
        "fetch(": r"\bfetch\s*\(", "XMLHttpRequest": r"XMLHttpRequest", "WebSocket": r"WebSocket",
        "sendBeacon": r"sendBeacon", "EventSource": r"\bEventSource\b", "importScripts": r"\bimportScripts\b",
        "localStorage": r"localStorage", "sessionStorage": r"sessionStorage", "indexedDB": r"\bindexedDB\b",
        "document.cookie": r"document\.cookie", "eval(": r"\beval\s*\(", "new Function": r"new\s+Function",
        "<form action=": r"<form[^>]*\baction=", "<iframe": r"<iframe",
        "<a ping=": r"<a\b[^>]*\bping=", "meta refresh": r"http-equiv=[\"']?refresh",
    }.items()}
    hosts: dict[str, int] = {}
    for p in html:
        for host in EXTERNAL.findall(p.read_text(encoding="utf-8")):
            hosts[host] = hosts.get(host, 0) + 1
    load = re.compile(r'<(?:script|link|img|source|iframe|video|audio|embed|object)\b[^>]*\b(?:src|href)="(?:https?:)?//')
    css_load = re.compile(r"""url\(\s*["']?(?:https?:)?//|@import\b""")   # CSS files, <style> blocks and style="" attributes
    loads = [p for p in html if load.search(text := p.read_text(encoding="utf-8")) or css_load.search(text)
             or any(re.match(r"(?:https?:)?//", url) for url in package.srcset_urls(text))]
    loads += [p for p in files if p.suffix == ".css" and css_load.search(p.read_text(encoding="utf-8"))]
    noindex = sum('content="noindex, nofollow"' in p.read_text(encoding="utf-8") for p in html)
    return {"files": len(files), "kb": sum(p.stat().st_size for p in files) / 1024, "pages": len(html),
            "noindex": noindex, "forbidden": forbidden, "hosts": dict(sorted(hosts.items())),
            "external_loads": [str(p.relative_to(site)) for p in loads]}


def report(results: list[tuple[str, str]], facts: dict, commit: str, when: str) -> str:
    rows = "\n".join(f"| {label} | ผ่าน: {summary_line(out)} |" for label, out in results)
    forbidden = "\n".join(f"| `{name}` | {n} |" for name, n in facts["forbidden"].items())
    hosts = "\n".join(f"| {host} | {n} |" for host, n in facts["hosts"].items())
    return f"""---
title: "ผลการตรวจความปลอดภัยและผลทดสอบ"
---

**เว็บไซต์:** คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร\\
**รุ่นโค้ด:** `{commit}` · **ตรวจเมื่อ:** {when}\\
**ชุดไฟล์:** {facts['files']} ไฟล์ {facts['kb']:.0f} KB หน้าเว็บ {facts['pages']} หน้า

## 1. ชุดตรวจอัตโนมัติ (ทุกชุดต้องผ่านจึงจะออกชุดไฟล์นี้ได้)

| การตรวจ | ผล |
|---|---|
{rows}

## 2. สแกนโค้ดในชุดไฟล์ที่ส่งมอบ

คำสั่งที่ใช้ส่งหรือเก็บข้อมูล นับจากไฟล์ JavaScript และ HTML ทุกไฟล์ (ต้องเป็น 0 ทั้งหมด)

| สิ่งที่ค้นหา | จำนวนที่พบ |
|---|---|
{forbidden}

- ไฟล์ (หน้าเว็บและ CSS) ที่โหลดสคริปต์ รูป ฟอนต์ หรือ CSS จากเว็บอื่น: {len(facts['external_loads'])} ไฟล์
- หน้าที่มี noindex (ยังไม่ให้ค้นหาเจอ): {facts['noindex']} จาก {facts['pages']} หน้า

## 3. ลิงก์ไปเว็บภายนอก (ผู้ใช้กดเองเท่านั้น ไม่มีการโหลดเนื้อหา)

| เว็บไซต์ | จำนวนลิงก์ |
|---|---|
{hosts}

## 4. หมายเหตุ

- ชุดทดสอบเดียวกันนี้รันอัตโนมัติในทุก pull request ไปที่ main และทุกครั้งก่อนสร้างชุดไฟล์นี้
- การตรวจนี้ไม่แทนการทดสอบเจาะระบบ (penetration test) ของโรงพยาบาลบนเซิร์ฟเวอร์จริง
"""


README = """ชุดไฟล์เว็บไซต์ คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร
รุ่นโค้ด {commit} สร้างเมื่อ {when}

ในไฟล์ zip นี้
  {site}/        ไฟล์เว็บไซต์ทั้งหมด (HTML, CSS, JavaScript, รูป)
  SECURITY-TH.pdf             สรุปความปลอดภัย 1 หน้า
  REPORT-TH.pdf               ผลการตรวจความปลอดภัยและผลทดสอบ
  CSP-header.txt              ค่า Content-Security-Policy สำหรับตั้งบนเซิร์ฟเวอร์
  README-TH.txt               ไฟล์นี้
  SHA256SUMS.txt              ค่า SHA-256 ของทุกไฟล์ใน zip นี้ (ตรวจว่าไฟล์ครบ)
                              ในโฟลเดอร์ {site} มี SHA256SUMS.txt อีกไฟล์ สำหรับไฟล์เว็บอย่างเดียว

ดูตัวอย่างในเครื่อง (ไม่ต้องใช้อินเทอร์เน็ต)
  แตกไฟล์ zip แล้วดับเบิลคลิก {site}/site/index.html
  แบบประเมินความเสี่ยงมะเร็งลำไส้ใหญ่อยู่ที่ {site}/colorectal-risk-quiz/index.html

วางขึ้นเซิร์ฟเวอร์
  1. คัดลอกโฟลเดอร์ {site} ทั้งโฟลเดอร์ไปไว้ใต้ path ที่ต้องการ เช่น /th/khonkaen/mukdahan/
     หน้าแรกของเว็บคือ site/index.html (ไฟล์ index.html ชั้นนอกสุดเป็นหน้ารวมลิงก์)
     ลิงก์ภายในเป็นแบบ relative ทั้งหมด ไม่ต้องแก้ไฟล์
  2. ให้ชื่อโฟลเดอร์ site และ colorectal-risk-quiz คงเดิม เพราะหน้า 404 (site/404.html) ใช้สองชื่อนี้หาไฟล์ของตัวเอง
     ตั้งหน้า error 404 เฉพาะใต้โฟลเดอร์ site/ และ colorectal-risk-quiz/ ให้ชี้ไปที่ site/404.html
     (ที่อื่นของเว็บโรงพยาบาลใช้หน้า 404 เดิมของโรงพยาบาล)
  3. เปิดใช้ HTTPS และตั้ง header ตามไฟล์ CSP-header.txt
     แนะนำเพิ่ม: X-Content-Type-Options: nosniff, Referrer-Policy: strict-origin-when-cross-origin
  4. ไม่ต้องมีฐานข้อมูล PHP Python หรือโปรแกรมอื่นบนเซิร์ฟเวอร์

ก่อนเปิดให้คนทั่วไปเห็น (หลังได้อนุญาตโฆษณาตามมาตรา 38)
  - ลบแท็ก <meta name="robots" content="noindex, nofollow"> ในทุกหน้า (แท็กนี้อยู่บรรทัดของตัวเองทุกหน้า)
  - robots.txt (ไฟล์ชั้นนอกสุดของโฟลเดอร์ {site}) มีผลเฉพาะเมื่อโฟลเดอร์นี้เป็นรากของโดเมน (เช่นใช้โดเมนแยก) ถ้าเป็นเช่นนั้นให้แก้จาก Disallow: / เป็น Allow: /
    ถ้าวางใต้ path ของเว็บโรงพยาบาล ให้ใช้ robots.txt ของโรงพยาบาลตามเดิม ตัวกันการค้นหาคือ noindex ในแต่ละหน้า

ตรวจไฟล์
  ไฟล์ครบและไม่เสียหาย (ในโฟลเดอร์ที่แตก zip):
    Linux/macOS:        sha256sum -c SHA256SUMS.txt
    Windows PowerShell: $bad = 0; Get-Content SHA256SUMS.txt | % {{ $h,$f = $_ -split '  ',2; if ((Get-FileHash -Algorithm SHA256 $f).Hash -ne $h.ToUpper()) {{ "ไม่ตรง: $f"; $bad++ }} }}; "ตรวจแล้ว $((Get-Content SHA256SUMS.txt).Count) ไฟล์ ไม่ตรง $bad ไฟล์"
  ไม่ถูกแก้ระหว่างทาง: เทียบค่า SHA-256 ของไฟล์ zip ทั้งไฟล์ กับค่าที่ผู้ส่งแจ้งแยกทางอื่น (เช่น อีเมลหรือ LINE)
    Windows PowerShell: Get-FileHash -Algorithm SHA256 <ชื่อไฟล์ zip>
    Linux/macOS:        sha256sum <ชื่อไฟล์ zip>
  (SHA256SUMS.txt อยู่ใน zip เดียวกัน จึงยืนยันได้แค่ว่าไฟล์ครบ ไม่ใช่ว่าไม่มีใครแก้)
"""


FONTS = ('<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
         'w:eastAsia="Sarabun" w:cs="Sarabun" />')


def reference_docx(work: Path) -> Path:
    """pandoc's default Word template, set to A4 with narrow margins, Sarabun for Thai and Times New Roman for Latin."""
    ref = work / "reference.docx"
    ref.write_bytes(subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"],
                                   capture_output=True, check=True).stdout)
    with zipfile.ZipFile(ref) as zf:
        parts = {name: zf.read(name) for name in zf.namelist()}
    styles = parts["word/styles.xml"].decode("utf-8")
    styles = re.sub(r"<w:rFonts [^>]*/>", FONTS, styles)
    styles = styles.replace('<w:lang w:val="en-US" w:eastAsia="en-US" w:bidi="ar-SA" />',
                            '<w:lang w:val="en-US" w:eastAsia="th-TH" w:bidi="th-TH" />')
    styles = re.sub(r'<w:sz w:val="(\d+)" />\s*<w:szCs w:val="\d+" />',
                    lambda m: '<w:sz w:val="{0}" /><w:szCs w:val="{0}" />'.format(
                        {"24": 21, "32": 26, "28": 24, "36": 30}.get(m.group(1), int(m.group(1)))), styles)
    styles = styles.replace('<w:spacing w:before="480" w:after="0" />', '<w:spacing w:before="160" w:after="40" />')
    styles = styles.replace('<w:spacing w:before="200" w:after="0" />', '<w:spacing w:before="140" w:after="40" />')
    styles = styles.replace('<w:spacing w:before="480" w:after="240" />', '<w:spacing w:before="0" w:after="120" />')
    styles = styles.replace('<w:spacing w:before="180" w:after="180" />', '<w:spacing w:before="60" w:after="60" />')
    styles = styles.replace('<w:spacing w:after="200" />', '<w:spacing w:after="60" />')
    parts["word/styles.xml"] = styles.encode("utf-8")
    document = parts["word/document.xml"].decode("utf-8")
    page = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838" /><w:pgMar w:top="850" w:right="964" w:bottom="850" '
            'w:left="964" w:header="425" w:footer="425" w:gutter="0" /></w:sectPr>')
    assert document.count("<w:sectPr />") == 1, "pandoc's reference.docx changed: set the page another way"
    parts["word/document.xml"] = document.replace("<w:sectPr />", page, 1).encode("utf-8")
    with zipfile.ZipFile(ref, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in parts.items():
            zf.writestr(name, data)
    return ref


def to_pdf(md: Path, out_dir: Path) -> Path:
    docx = md.with_suffix(".docx")
    subprocess.run(["pandoc", str(md), "--reference-doc", str(reference_docx(out_dir)), "-o", str(docx)], check=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(docx)],
                   check=True, capture_output=True)
    return out_dir / (md.stem + ".pdf")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(target: Path) -> None:
    missing = [tool for tool in ("pandoc", "soffice", "pdfinfo", "pdffonts", "fc-list", "node", "git") if not shutil.which(tool)]
    if missing:
        raise SystemExit("install first: " + ", ".join(missing) + " (pdfinfo and pdffonts are in poppler-utils)")
    if "Sarabun" not in subprocess.run(["fc-list", ":family=Sarabun"], capture_output=True, text=True).stdout:
        raise SystemExit("install the Sarabun font (Google Fonts, OFL) so the Thai PDFs are set in it")
    for module in ("html5lib", "yaml", "openapi_spec_validator"):
        try:
            __import__(module)
        except ImportError:
            raise SystemExit("install the check packages first: python3 -m pip install -r tests/ci-requirements.txt")
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    if dirty.strip():
        raise SystemExit("commit first: the zip is labelled with the commit and must hold exactly its files\n" + dirty)
    results = checks()
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True, check=True).stdout.strip()
    when = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    with tempfile.TemporaryDirectory() as tmp:
        stage, work = Path(tmp) / "stage", Path(tmp) / "work"
        stage.mkdir(), work.mkdir()
        site = package.build(stage / SITE)
        facts = scan(site)
        if any(facts["forbidden"].values()) or facts["external_loads"] or facts["noindex"] != facts["pages"]:
            raise SystemExit(f"scan failed: {facts}")
        (stage / "CSP-header.txt").write_text("Content-Security-Policy: " + package.csp(site) + "\n", encoding="utf-8")
        (stage / "README-TH.txt").write_text(README.format(commit=commit, when=when, site=SITE), encoding="utf-8")
        shutil.copy(ROOT / "docs" / "handoff" / "SECURITY-TH.md", work / "SECURITY-TH.md")
        (work / "REPORT-TH.md").write_text(report(results, facts, commit, when), encoding="utf-8")
        for name in ("SECURITY-TH", "REPORT-TH"):
            shutil.copy(to_pdf(work / f"{name}.md", work), stage / f"{name}.pdf")
        pages = subprocess.run(["pdfinfo", str(stage / "SECURITY-TH.pdf")], capture_output=True, text=True, check=True).stdout
        if re.search(r"^Pages:\s+(\d+)", pages, re.M).group(1) != "1":
            raise SystemExit("SECURITY-TH.pdf must stay one page: shorten docs/handoff/SECURITY-TH.md")
        for name in ("SECURITY-TH", "REPORT-TH"):
            fonts = subprocess.run(["pdffonts", str(stage / f"{name}.pdf")], capture_output=True, text=True, check=True).stdout
            if "Sarabun" not in fonts:
                raise SystemExit(f"{name}.pdf has no Sarabun embedded (LibreOffice fell back to another font):\n{fonts}")
            info = subprocess.run(["pdfinfo", str(stage / f"{name}.pdf")], capture_output=True, text=True, check=True).stdout
            if not re.search(r"^Page size:\s+595\.\d+ x 841\.\d+ pts \(A4\)", info, re.M):
                raise SystemExit(f"{name}.pdf is not A4: " + re.search(r"^Page size:.*$", info, re.M).group(0))
        files = sorted(p for p in stage.rglob("*") if p.is_file())
        (stage / "SHA256SUMS.txt").write_text(
            "".join(f"{sha256(p)}  {p.relative_to(stage).as_posix()}\n" for p in files), encoding="utf-8")
        target.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for p in sorted(p for p in stage.rglob("*") if p.is_file()):
                zf.write(p, p.relative_to(stage).as_posix())
    digest = sha256(target)
    target.with_name(target.name + ".sha256").write_text(f"{digest}  {target.name}\n", encoding="utf-8")
    print(f"{target} {target.stat().st_size / 1024:.0f} KB sha256 {digest}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]).resolve())
