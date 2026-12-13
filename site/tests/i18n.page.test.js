/* Page tests for the English and Lao form pages (T-207) in jsdom against site/mock/.
   Run: node --test site/tests/*.test.js */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const H = require("./harness.js");
const skip = !H.available && "jsdom not installed";
const THAI = /[\u0E00-\u0E7F]/;
const LAO = /[\u0E80-\u0EFF]/;

async function openBooking(lang) {
  const ctx = await H.load(lang + "/booking/index.html");
  await H.until(() => ctx.document.querySelectorAll('#service-list input[name="service_id"]').length > 0);
  return ctx;
}

function pick(window, input) {
  input.checked = true;
  input.dispatchEvent(new window.Event("change", { bubbles: true }));
}

test("English booking: services, routes, errors and the result are in English", { skip }, async () => {
  const ctx = await openBooking("en");
  const { document: d, window, calls } = ctx;
  assert.ok(calls.some((c) => c.url.endsWith("/mock/services.en.json")), "English sample services");
  pick(window, d.querySelector('#service-list input[value="mock-specialist"]'));
  await H.until(() => d.querySelectorAll('#slot-list input').length > 0);
  const modes = [...d.querySelectorAll("#mode-list .choice__title")].map((n) => n.textContent);
  assert.ok(modes.length === 2 && modes.every((t) => !THAI.test(t)), modes.join(" | "));
  const form = d.getElementById("booking-form");
  assert.strictEqual(form.elements.preferred_language.value, "en", "reply language defaults to the page language");
  H.submit(form);
  const errors = [...d.querySelectorAll(".error-summary li")].map((n) => n.textContent);
  assert.ok(errors.length >= 3 && errors.every((t) => !THAI.test(t)), errors.join(" | "));
  pick(window, d.querySelector('#mode-list input'));
  pick(window, d.querySelector('#slot-list input:not([disabled])'));
  form.elements.name.value = "Test Person";
  form.elements.phone.value = "+856 20 5555 0000";
  form.elements.consent_pdpa.checked = true;
  H.submit(form);
  await H.until(() => !d.getElementById("booking-done").hidden);
  assert.match(d.getElementById("done-time").textContent, / at \d\d:\d\d$/);
  assert.ok(!THAI.test(d.getElementById("done-mode").textContent));
  window.close();
});

test("Lao contact: validation messages are in Lao and the switcher links to the same page", { skip }, async () => {
  const { document: d, window } = await H.load("lo/contact/index.html");
  const form = d.getElementById("lead-form");
  H.submit(form);
  const errors = [...d.querySelectorAll(".error-summary li")].map((n) => n.textContent);
  assert.ok(errors.length >= 2 && errors.every((t) => LAO.test(t) && !THAI.test(t)), errors.join(" | "));
  const links = [...d.querySelectorAll(".lang-switch a")].map((a) => new URL(a.href).pathname.replace(/.*\/site\//, ""));
  assert.deepStrictEqual(links, ["contact/", "en/contact/", "lo/contact/"]);
  window.close();
});

test("Lao booking asks the API in Lao (Accept-Language) and Thai pages stay Thai", { skip }, async () => {
  const lo = await openBooking("lo");
  assert.strictEqual(lo.window.BKNApi.isMock, true);
  assert.strictEqual(lo.window.BKNText.lang, "lo");
  assert.ok(lo.calls.some((c) => c.url.endsWith("/mock/services.lo.json")));
  lo.window.close();
  const th = await openBooking("");
  assert.strictEqual(th.window.BKNText.lang, "th");
  assert.ok(th.calls.some((c) => c.url.endsWith("/mock/services.json")));
  th.window.close();
});
