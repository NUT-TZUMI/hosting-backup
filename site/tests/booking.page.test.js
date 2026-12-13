/* Page tests for site/booking/ (T-203) in jsdom against site/mock/. Run: node --test site/tests/*.test.js */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const H = require("./harness.js");
const skip = !H.available && "jsdom not installed";

async function open(query) {
  const ctx = await H.load("booking/index.html", query);
  const d = ctx.document;
  await H.until(() => d.querySelectorAll('#service-list input[name="service_id"]').length > 0);
  return ctx;
}

function pick(window, input) {
  input.checked = true;
  input.dispatchEvent(new window.Event("change", { bubbles: true }));
}

async function chooseService(ctx, id) {
  const { document: d, window } = ctx;
  pick(window, d.querySelector(`#service-list input[value="${id}"]`));
  await H.until(() => d.querySelectorAll('#slot-list input[name="slot_start"]').length > 0 || !d.getElementById("slot-note").hidden);
}

function details(d, consent) {
  const f = d.getElementById("booking-form");
  f.elements.name.value = "ทดสอบ";
  f.elements.phone.value = "081-234-5678";
  f.elements.consent_pdpa.checked = consent !== false;
  return f;
}

test("only online-bookable services are offered; phone-only ones are named", { skip }, async () => {
  const { document: d, window } = await open();
  const ids = [...d.querySelectorAll('#service-list input')].map((i) => i.value);
  assert.deepStrictEqual(ids, ["mock-general", "mock-specialist"]);
  assert.strictEqual(d.getElementById("phone-only").hidden, false);
  assert.strictEqual(d.getElementById("step-time").hidden, true, "later steps wait for a service");
  window.close();
});

test("plain service: no route step; full slots are disabled; booking ends pending", { skip }, async () => {
  const ctx = await open();
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-general");
  assert.strictEqual(d.getElementById("step-mode").hidden, true);
  const slots = [...d.querySelectorAll('#slot-list input')];
  assert.ok(slots.some((s) => s.disabled) && slots.some((s) => !s.disabled));
  assert.strictEqual(slots[0].value.slice(0, 10), d.getElementById("booking-date").value, "slots moved to the chosen day");
  pick(window, slots.find((s) => !s.disabled));
  let sent = null;
  const orig = window.BKNApi.createBooking;
  window.BKNApi.createBooking = (p) => { sent = p; return orig(p); };
  H.submit(details(d));
  await H.until(() => !d.getElementById("booking-done").hidden);
  assert.ok(!("visit_mode" in sent));
  assert.strictEqual(sent.phone, "0812345678");
  assert.match(d.getElementById("done-ref").textContent, /^MOCK-[A-Z0-9]{5}$/);
  assert.match(d.getElementById("booking-done").textContent, /รอยืนยัน/);
  assert.doesNotMatch(d.getElementById("booking-done").textContent, /ยืนยันแล้ว/);
  window.close();
});

test("routed service: route must be chosen, then it is sent and shown", { skip }, async () => {
  const ctx = await open();
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-specialist");
  assert.strictEqual(d.getElementById("step-mode").hidden, false);
  pick(window, d.querySelector('#slot-list input:not([disabled])'));
  const f = details(d);
  H.submit(f);
  assert.ok(f.querySelector('[data-field="visit_mode"]').classList.contains("field--invalid"));
  pick(window, d.querySelector('#mode-list input[value="clinic_telemedicine"]'));
  H.submit(f);
  await H.until(() => !d.getElementById("booking-done").hidden);
  assert.strictEqual(d.getElementById("done-mode-row").hidden, false);
  assert.match(d.getElementById("done-mode").textContent, /วิดีโอ/);
  window.close();
});

test("missing slot, name, phone and consent are reported in words", { skip }, async () => {
  const ctx = await open();
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-general");
  const f = d.getElementById("booking-form");
  H.submit(f);
  const items = f.querySelectorAll(".error-summary li");
  assert.strictEqual(items.length, 4);
  for (const name of ["slot_start", "name", "phone", "consent_pdpa"]) {
    assert.ok(f.querySelector(`[data-field="${name}"]`).classList.contains("field--invalid"), name);
  }
  window.close();
});

test("no free time: callback offer, no invented slot", { skip }, async () => {
  const ctx = await open("?mock=empty");
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-general");
  const note = d.getElementById("slot-note");
  assert.strictEqual(note.hidden, false);
  assert.ok(note.querySelector('a[href*="contact/?topic=booking"]'));
  assert.strictEqual(d.querySelectorAll("#slot-list input").length, 0);
  window.close();
});

test("409: slots reload and the visitor is asked to pick again", { skip }, async () => {
  const ctx = await open("?mock=409");
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-general");
  pick(window, d.querySelector('#slot-list input:not([disabled])'));
  H.submit(details(d));
  const box = d.querySelector('[data-field="slot_start"]');
  await H.until(() => box.classList.contains("field--invalid"));
  assert.match(box.querySelector(".field__error").textContent, /เลือกเวลาใหม่/);
  assert.strictEqual(d.querySelector('#slot-list input:checked'), null, "old choice cleared");
  assert.strictEqual(d.getElementById("booking-form").hidden, false);
  window.close();
});

test("API down: fallback with phone and LINE, details kept", { skip }, async () => {
  const ctx = await open("?mock=500");
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-general");
  pick(window, d.querySelector('#slot-list input:not([disabled])'));
  const f = details(d);
  H.submit(f);
  const fb = f.querySelector(".fallback");
  await H.until(() => !fb.hidden);
  assert.strictEqual(f.elements.name.value, "ทดสอบ");
  assert.ok(fb.querySelector('a[href^="tel:"]'));
  window.close();
});

test("LINE button opens the clinic's LINE Official Account @bknmuk with the request typed in (T-208)", { skip }, async () => {
  const ctx = await open();
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-general");
  details(d);
  const links = [...d.querySelectorAll('a[href*="line.me"]')];
  assert.ok(links.length >= 1);
  for (const a of links) assert.match(a.href, /@bknmuk|%40bknmuk/, "every LINE link goes to @bknmuk");
  const btn = d.querySelector("a.line-send");
  btn.dispatchEvent(new window.MouseEvent("click", { bubbles: true, cancelable: true }));
  assert.match(btn.href, /^https:\/\/line\.me\/R\/oaMessage\/%40bknmuk\/\?/);
  const text = decodeURIComponent(btn.href.split("?")[1]);
  assert.match(text, /ทดสอบ/);
  assert.match(text, /081-234-5678/);
  window.close();
});
