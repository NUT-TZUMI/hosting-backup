/* Page tests for site/contact/ (T-204) in jsdom against site/mock/. Run: node --test site/tests/*.test.js */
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

test("empty form: errors in words, summary takes focus, nothing sent", { skip }, async () => {
  const { document: d, calls, window } = await H.load("contact/index.html");
  const f = d.getElementById("lead-form");
  H.submit(f);
  const summary = f.querySelector(".error-summary");
  assert.strictEqual(summary.hidden, false);
  assert.strictEqual(d.activeElement, summary);
  assert.strictEqual(summary.querySelectorAll("li").length, 4);
  for (const name of ["name", "phone", "topic", "consent_pdpa"]) {
    const box = f.querySelector(`[data-field="${name}"]`);
    assert.ok(box.classList.contains("field--invalid"), name);
    assert.ok(box.querySelector(".field__error").textContent.length > 3, name);
  }
  assert.strictEqual(calls.length, 0);
  assert.strictEqual(d.getElementById("mock-banner").hidden, false, "mock banner shows in mock mode");
  window.close();
});

test("valid form: sent, then the thank-you panel replaces the form", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html");
  const f = fill(d, { name: "ทดสอบ", phone: "096-293-2888", topic: "other", consent_pdpa: true });
  let sent = null;
  const orig = window.BKNApi.createLead;
  window.BKNApi.createLead = (p) => { sent = p; return orig(p); };
  H.submit(f);
  await H.until(() => !d.getElementById("lead-done").hidden);
  assert.strictEqual(f.hidden, true);
  assert.deepStrictEqual(Object.keys(sent).sort(), ["consent_pdpa", "consent_version", "name", "phone", "source_page", "topic"]);
  assert.strictEqual(sent.phone, "0962932888");
  assert.ok(!sent.source_page.includes("?"));
  window.close();
});

test("API down: fallback with phone and LINE, typed data kept", { skip }, async () => {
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

test("429: try-again notice and the button pauses", { skip }, async () => {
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

test("?topic=booking preselects the topic", { skip }, async () => {
  const { document: d, window } = await H.load("contact/index.html", "?topic=booking");
  assert.strictEqual(d.getElementById("lead-topic").value, "booking");
  window.close();
});
