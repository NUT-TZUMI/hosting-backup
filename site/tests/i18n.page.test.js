/* Page tests for the English and Lao form pages (T-207, T-209) in jsdom.
   LINE / WhatsApp hand-off in each language. Run: node --test site/tests/*.test.js */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const H = require("./harness.js");
const skip = !H.available && "jsdom not installed";
const THAI = /[\u0E00-\u0E7F]/;
const LAO = /[\u0E80-\u0EFF]/;

function pick(window, input) {
  input.checked = true;
  input.dispatchEvent(new window.Event("change", { bubbles: true }));
}

function pressLine(window, a) {
  let out = null;
  const catcher = (ev) => { out = { href: ev.target.closest("a").href, prevented: ev.defaultPrevented }; ev.preventDefault(); };
  window.addEventListener("click", catcher);
  a.dispatchEvent(new window.MouseEvent("click", { bubbles: true, cancelable: true }));
  window.removeEventListener("click", catcher);
  return out;
}

test("English booking (default): LINE message and note are in English, no Thai, no mock", { skip }, async () => {
  const { document: d, window, calls } = await H.load("en/booking/index.html");
  assert.strictEqual(calls.length, 0);
  const titles = [...d.querySelectorAll("#service-list .choice__title")].map((n) => n.textContent);
  assert.strictEqual(titles.length, 9);   // T-219 round 5: no lab-test choice
  assert.ok(titles.every((t) => !THAI.test(t)), titles.join(" | "));
  const form = d.getElementById("booking-form");
  assert.strictEqual(form.elements.preferred_language.value, "en", "reply language defaults to the page language");
  pick(window, d.querySelector('input[value="telemedicine"]'));
  pick(window, d.querySelector('input[value="morning"]'));
  form.elements.name.value = "Test Person";
  form.elements.phone.value = "+856 20 5555 0000";
  form.elements.consent_pdpa.checked = true;
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, false);
  const text = decodeURIComponent(out.href.split("?")[1]);
  assert.ok(!THAI.test(text), text);
  assert.match(text, /^Appointment request \(from the website\)\nService: Telemedicine \(see a doctor by video at the clinic\)\nPreferred day: .+\nTime of day: Morning, 08:00–12:00\nName: Test Person\nPhone: \+856 20 5555 0000\nLanguage: English$/);
  assert.match(d.getElementById("line-note").textContent, /Press Send in LINE or WhatsApp/);
  assert.doesNotMatch(d.body.textContent, /MOCK-|Test mode|sample data/);
  window.close();
});

test("Lao booking (default): errors and LINE labels are in Lao", { skip }, async () => {
  const { document: d, window } = await H.load("lo/booking/index.html");
  const form = d.getElementById("booking-form");
  pressLine(window, d.getElementById("line-main"));
  const errors = [...d.querySelectorAll(".error-summary li")].map((n) => n.textContent);
  assert.ok(errors.length >= 4 && errors.every((t) => LAO.test(t) && !THAI.test(t)), errors.join(" | "));
  pick(window, d.querySelector('input[value="vaccine"]'));
  pick(window, d.querySelector('input[value="evening"]'));
  form.elements.name.value = "ທົດສອບ";
  form.elements.phone.value = "+856 20 5555 0000";
  form.elements.consent_pdpa.checked = true;
  const text = decodeURIComponent(pressLine(window, d.getElementById("line-main")).href.split("?")[1]);
  assert.ok(text.split("\n").every((r) => LAO.test(r) && !THAI.test(r)), text);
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

test("privacy pages: no draft text in any language", { skip }, async () => {
  for (const page of ["privacy/index.html", "en/privacy/index.html", "lo/privacy/index.html"]) {
    const { document: d, window } = await H.load(page);
    assert.doesNotMatch(d.body.textContent, /ร่าง|ห้ามใช้จริง|ฉบับร่าง|privacy-draft|Draft|ຮ່າງ|ສະບັບຮ່າງ/, page);
    assert.ok(d.querySelector('a[href="https://www.bangkokhospital.com/th/khonkaen/page/privacy-policy-bkn"]'), page);
    assert.match(d.body.textContent, /LINE/, page);
    window.close();
  }
});

/* ---------------- T-214: ?service= and the route comparison in English and Lao ---------------- */

test("English booking: ?service=vaccine is pre-selected with an English note", { skip }, async () => {
  const { document: d, window } = await H.load("en/booking/index.html", "?service=vaccine");
  assert.strictEqual(d.querySelector('#service-list input[value="vaccine"]').checked, true);
  const note = d.getElementById("service-picked");
  assert.strictEqual(note.hidden, false);
  assert.match(note.textContent, /^Service selected: Vaccination Change service$/);
  assert.strictEqual(d.activeElement, d.getElementById("step-time"));
  window.close();
});

test("English booking: referral routes compared in English and the route goes into the LINE message", { skip }, async () => {
  const { document: d, window } = await H.load("en/booking/index.html", "?service=referral");
  const mode = d.getElementById("step-mode");
  assert.strictEqual(mode.hidden, false);
  const text = mode.textContent.replace(/\s+/g, " ");
  assert.ok(!THAI.test(text), text);
  assert.match(text, /See a doctor at Bangkok Hospital Khon Kaen Where: Bangkok Hospital Khon Kaen, Maliwan Road, Khon Kaen Travel to Khon Kaen: Yes\./);
  assert.match(text, /See a doctor by video at the clinic in Mukdahan \(Telemedicine\) Where: Bangkok Khon Kaen Clinic, Mukdahan Branch/);
  assert.doesNotMatch(text, /\b(ageing|centre|organisation|free|guarantee)\b|Teams/i);
  const form = d.getElementById("booking-form");
  pick(window, d.querySelector('input[value="morning"]'));
  form.elements.name.value = "Test Person";
  form.elements.phone.value = "+856 20 5555 0000";
  form.elements.consent_pdpa.checked = true;
  assert.strictEqual(pressLine(window, d.getElementById("line-main")).prevented, true, "route required");
  assert.ok(!THAI.test(mode.querySelector(".field__error").textContent));
  pick(window, d.querySelector('#mode-list input[value="clinic_telemedicine"]'));
  const msg = decodeURIComponent(pressLine(window, d.getElementById("line-main")).href.split("?")[1]);
  assert.match(msg, /\nHow to see the doctor: See a doctor by video at the clinic in Mukdahan \(Telemedicine\)\n/);
  assert.ok(!THAI.test(msg), msg);
  window.close();
});

test("Lao booking: ?service=referral is pre-selected; note, routes and LINE message are in Lao", { skip }, async () => {
  const { document: d, window } = await H.load("lo/booking/index.html", "?service=referral");
  assert.strictEqual(d.querySelector('#service-list input[value="referral"]').checked, true);
  const note = d.getElementById("service-picked").textContent;
  assert.match(note, /^ເລືອກບໍລິການ: ສົ່ງຕໍ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ/);
  const mode = d.getElementById("step-mode");
  assert.strictEqual(d.activeElement, mode);
  const th = [...mode.querySelectorAll('[lang="th"]')].map((n) => n.textContent);
  assert.deepStrictEqual(th, ["คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร"], "round 7: the clinic's Thai name, marked lang=th, as on the LO pages");
  const copy = mode.cloneNode(true);
  copy.querySelectorAll('[lang="th"]').forEach((n) => n.remove());
  const text = copy.textContent.replace(/\s+/g, " ");
  assert.ok(LAO.test(text) && !THAI.test(text), text);
  const form = d.getElementById("booking-form");
  pick(window, d.querySelector('#mode-list input[value="hospital_in_person"]'));
  pick(window, d.querySelector('input[value="afternoon"]'));
  form.elements.name.value = "ທົດສອບ";
  form.elements.phone.value = "+856 20 5555 0000";
  form.elements.consent_pdpa.checked = true;
  const msg = decodeURIComponent(pressLine(window, d.getElementById("line-main")).href.split("?")[1]);
  assert.ok(msg.split("\n").includes("ວິທີພົບທ່ານໝໍ: ໄປພົບທ່ານໝໍທີ່ໂຮງໝໍກຸງເທບຂອນແກ່ນ"), msg);
  assert.ok(msg.split("\n").every((r) => LAO.test(r) && !THAI.test(r)), msg);
  window.close();
});

test("Booking: the ?service= note goes away once the person picks another service", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html", "?service=vaccine");
  const note = d.getElementById("service-picked");
  assert.equal(note.hidden, false);
  const other = d.querySelector('input[name="service_id"][value="referral"]');
  other.click();                                     // a real click (trusted), not the page's own preselect
  assert.equal(note.hidden, true, "the note must not keep naming the old service");
  window.close();
});

test("T-219 round 6: English dates use US English (weekday, month day, year)", () => {
  const T = require("../assets/js/i18n.js");
  assert.strictEqual(T.make("en").date("2026-12-14"), "Monday, December 14, 2026");
});
