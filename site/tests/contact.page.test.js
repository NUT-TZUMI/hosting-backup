/* Page tests for site/contact/ (T-204, T-209) in jsdom. Run: node --test site/tests/*.test.js
   LINE @bknmuk / WhatsApp / phone hand-off; the site sends and stores nothing (T-219). */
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

test("Enter in a field presses the LINE button with the same checks; Enter while composing text does not", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html");
  const f = d.getElementById("lead-form");
  const caught = [];
  window.addEventListener("click", (ev) => { caught.push(ev.defaultPrevented); ev.preventDefault(); });
  const composing = new window.KeyboardEvent("keydown", { key: "Enter", isComposing: true, bubbles: true, cancelable: true });
  d.getElementById("lead-name").dispatchEvent(composing);
  assert.deepStrictEqual(caught, [], "an input method's Enter only ends composing");
  assert.strictEqual(H.enter(d.getElementById("lead-phone")), true);
  assert.deepStrictEqual(caught, [true], "LINE button pressed and kept closed: the form is empty");
  assert.strictEqual(f.querySelector(".error-summary").hidden, false);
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

test("round 7: reply language on the contact page: page language first, and in the LINE message", { skip }, async () => {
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
});
