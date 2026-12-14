/* Page tests for site/contact/ (T-204, T-209) in jsdom. Run: node --test site/tests/*.test.js
   Default mode: LINE @bknmuk + phone hand-off. API mode: ?mock=<scenario> (site/mock/ answers). */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const H = require("./harness.js");
const skip = !H.available && "jsdom not installed";

function fill(d, values) {
  const f = d.getElementById("lead-form");
  for (const [k, v] of Object.entries(values)) {
    if (k === "consent_pdpa") f.elements[k].checked = v; else f.elements[k].value = v;
  }
  return f;
}

function pressLine(window, a) {
  let out = null;
  const catcher = (ev) => { out = { href: ev.target.closest("a").href, prevented: ev.defaultPrevented }; ev.preventDefault(); };
  window.addEventListener("click", catcher);
  a.dispatchEvent(new window.MouseEvent("click", { bubbles: true, cancelable: true }));
  window.removeEventListener("click", catcher);
  return out;
}

/* ---------------- default mode ---------------- */

test("default: real topics, no message box, no mock banner, nothing fetched", { skip }, async () => {
  const { document: d, window, calls } = await H.load("contact/index.html");
  const f = d.getElementById("lead-form");
  assert.strictEqual(f.hidden, false);
  const topics = [...f.elements.topic.options].map((o) => o.value).filter(Boolean);
  assert.deepStrictEqual(topics, ["booking", "service-info", "vaccine", "checkup-package", "insurance-claim", "referral", "other"]);
  assert.strictEqual(d.querySelectorAll("textarea").length, 0);
  assert.strictEqual(f.elements.message, undefined);
  assert.strictEqual(d.getElementById("mock-banner"), null);
  assert.strictEqual(d.getElementById("lead-done"), null, "no 'received' panel without a backend");
  assert.strictEqual(f.querySelector('button[type="submit"]'), null);
  assert.doesNotMatch(d.body.textContent, /ส่งแล้ว|ได้รับข้อมูลแล้ว|MOCK-|โหมดทดลอง/);
  assert.strictEqual(d.getElementById("call-main").getAttribute("href"), "tel:0962932888");
  assert.strictEqual(calls.length, 0);
  window.close();
});

test("default: empty form: errors in words, summary takes focus, LINE stays closed", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html");
  const f = d.getElementById("lead-form");
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, true);
  const summary = f.querySelector(".error-summary");
  assert.strictEqual(summary.hidden, false);
  assert.strictEqual(d.activeElement, summary);
  assert.strictEqual(summary.querySelectorAll("li").length, 4);
  for (const name of ["name", "phone", "topic", "consent_pdpa"]) {
    const box = f.querySelector(`[data-field="${name}"]`);
    assert.ok(box.classList.contains("field--invalid"), name);
    assert.ok(box.querySelector(".field__error").textContent.length > 3, name);
  }
  window.close();
});

test("default: LINE message carries topic, name, phone and LINE ID only; honest note after", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html");
  fill(d, { topic: "insurance-claim", name: "ทดสอบ", phone: "096-293-2888", line_id: "test-line", consent_pdpa: true });
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, false);
  assert.match(out.href, /^https:\/\/line\.me\/R\/oaMessage\/%40bknmuk\/\?/);
  const rows = decodeURIComponent(out.href.split("?")[1]).split("\n");
  assert.deepStrictEqual(rows, [
    "ขอให้คลินิกติดต่อกลับ (ส่งจากเว็บไซต์)",
    "เรื่อง: แฟกซ์เคลมประกัน",
    "ชื่อ: ทดสอบ",
    "โทร: 096-293-2888",
    "LINE ID: test-line",
    "ภาษาที่สะดวก: ไทย"
  ]);
  const note = d.getElementById("line-note");
  assert.strictEqual(note.hidden, false);
  assert.match(note.textContent, /กดส่งในแอป LINE/);
  window.close();
});

test("default: no consent, no LINE", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html");
  fill(d, { topic: "vaccine", name: "ทดสอบ", phone: "0812345678", consent_pdpa: false });
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, true);
  assert.strictEqual(out.href, "https://line.me/R/ti/p/@bknmuk");
  assert.ok(d.querySelector('[data-field="consent_pdpa"]').classList.contains("field--invalid"));
  window.close();
});

test("?topic=booking preselects the topic", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html", "?topic=booking");
  assert.strictEqual(d.getElementById("lead-topic").value, "booking");
  window.close();
});

/* ---------------- API mode ---------------- */

test("API: valid form is sent; topics outside the contract go as 'other'", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html", "?mock=1");
  const f = fill(d, { name: "ทดสอบ", phone: "096-293-2888", topic: "vaccine", consent_pdpa: true });
  let sent = null;
  const orig = window.BKNApi.createLead;
  window.BKNApi.createLead = (p) => { sent = p; return orig(p); };
  H.submit(f);
  await H.until(() => !d.getElementById("lead-done").hidden);
  assert.strictEqual(f.hidden, true);
  assert.deepStrictEqual(Object.keys(sent).sort(), ["consent_pdpa", "consent_version", "name", "phone", "reply_language", "source_page", "topic"]);
  assert.strictEqual(sent.reply_language, "th");      // round 7: optional in api/app.py (REPLY_LANGS)
  assert.strictEqual(sent.topic, "other");
  assert.strictEqual(sent.phone, "0962932888");
  assert.ok(!sent.source_page.includes("?"));
  window.close();
});

test("API: down: fallback with phone and LINE, typed data kept", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html", "?mock=offline");
  const f = fill(d, { name: "ทดสอบ", line_id: "test-line", topic: "booking", consent_pdpa: true });
  H.submit(f);
  const fb = f.querySelector(".fallback");
  await H.until(() => !fb.hidden);
  assert.ok(fb.querySelector('a[href^="tel:"]') && fb.querySelector('a[href*="line.me"]'));
  assert.strictEqual(f.hidden, false);
  assert.strictEqual(f.elements.name.value, "ทดสอบ");
  assert.strictEqual(f.querySelector('button[type="submit"]').disabled, false);
  window.close();
});

test("API: 429: try-again notice and the button pauses", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html", "?mock=429");
  const f = fill(d, { name: "ทดสอบ", phone: "0812345678", topic: "other", consent_pdpa: true });
  H.submit(f);
  const rate = f.querySelector(".rate-limit");
  await H.until(() => !rate.hidden);
  const btn = f.querySelector('button[type="submit"]');
  assert.strictEqual(btn.disabled, true);
  assert.match(btn.textContent, /วินาที/);
  window.close();
});

test("round 7: reply language on the contact page: page language first, in the LINE message and the API payload", { skip }, async () => {
  for (const [page, lang, row] of [["en/contact/index.html", "en", "Language: English"], ["lo/contact/index.html", "lo", "ພາສາທີ່ສະດວກ: ລາວ"]]) {
    const { document: d, window } = await H.load(page);
    const f = d.getElementById("lead-form");
    assert.strictEqual(f.elements.reply_language.value, lang, page);
    assert.deepStrictEqual([...f.elements.reply_language.options].map((o) => o.value).sort(), ["en", "lo", "th"]);
    fill(d, { topic: "booking", name: "SYNTHETIC", phone: "0812345678", consent_pdpa: true });
    const out = pressLine(window, d.getElementById("line-main"));
    assert.ok(decodeURIComponent(out.href.split("?")[1]).split("\n").includes(row), out.href);
    window.close();
  }
  const { document: d, window } = await H.load("contact/index.html", "?mock=1");
  const f = fill(d, { name: "SYNTHETIC", phone: "0812345678", topic: "booking", consent_pdpa: true });
  f.elements.reply_language.value = "lo";
  let sent = null;
  const orig = window.BKNApi.createLead;
  window.BKNApi.createLead = (p) => { sent = p; return orig(p); };
  H.submit(f);
  await H.until(() => !d.getElementById("lead-done").hidden);
  assert.strictEqual(sent.reply_language, "lo");
  window.close();
});
