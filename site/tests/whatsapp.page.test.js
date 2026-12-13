/* T-218: WhatsApp beside LINE @bknmuk, in jsdom. Run: JSDOM_PATH=/path/to/jsdom node --test site/tests/*.test.js
   The clinic's WhatsApp is its phone 096-293-2888, i.e. https://wa.me/66962932888 (nothing else).
   Booking and contact: the WhatsApp button carries the same message as the LINE button, behind the same checks,
   and the page only says "press Send in LINE or WhatsApp" (never that anything was sent). */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const H = require("./harness.js");
const skip = !H.available && "jsdom not installed";

const WA = "https://wa.me/66962932888";
const FALSE_CLAIMS = /ส่งแล้ว|ส่งคำขอนัดแล้ว|จองแล้ว|นัดสำเร็จ|ยืนยันแล้ว|ได้รับข้อมูลแล้ว|Sent\b|has been sent|ສົ່ງແລ້ວ/;

function pick(window, input) {
  input.checked = true;
  input.dispatchEvent(new window.Event("change", { bubbles: true }));
}

/* Press a link: returns { href, prevented } and keeps jsdom on the page. */
function press(window, a) {
  let out = null;
  const catcher = (ev) => { out = { href: ev.target.closest("a").href, prevented: ev.defaultPrevented }; ev.preventDefault(); };
  window.addEventListener("click", catcher);
  a.dispatchEvent(new window.MouseEvent("click", { bubbles: true, cancelable: true }));
  window.removeEventListener("click", catcher);
  return out;
}

function lineText(href) {
  assert.match(href, /^https:\/\/line\.me\/R\/oaMessage\/%40bknmuk\/\?/);
  return decodeURIComponent(href.split("?")[1]);
}
function waText(href) {
  const u = new URL(href);
  assert.strictEqual(u.protocol, "https:");
  assert.strictEqual(u.host, "wa.me", "WhatsApp's own short link host only");
  assert.strictEqual(u.pathname, "/66962932888", "the clinic number, international form");
  assert.deepStrictEqual([...u.searchParams.keys()], ["text"]);
  assert.strictEqual(href.split("?text=")[1], encodeURIComponent(u.searchParams.get("text")), "encodeURIComponent, as LINE");
  return u.searchParams.get("text");
}

function fillBooking(window, d, consent) {
  pick(window, d.querySelector('input[name="service_id"][value="checkup"]'));
  pick(window, d.querySelector('input[name="window"][value="afternoon"]'));
  const f = d.getElementById("booking-form");
  f.elements.name.value = "Test";
  f.elements.phone.value = "081-234-5678";
  f.elements.consent_pdpa.checked = consent !== false;
  return f;
}
function fillContact(d, consent) {
  const f = d.getElementById("lead-form");
  f.elements.topic.value = "vaccine";
  f.elements.name.value = "Test";
  f.elements.phone.value = "081-234-5678";
  f.elements.line_id.value = "test-id";
  f.elements.consent_pdpa.checked = consent !== false;
  return f;
}
function errorState(f) {
  return [...f.querySelectorAll(".field--invalid")].map((n) => n.getAttribute("data-field")).sort().join(",");
}

const FORMS = [];
for (const lang of ["", "en/", "lo/"]) {
  FORMS.push({ page: lang + "booking/index.html", form: "booking-form", fill: (w, d, c) => fillBooking(w, d, c) });
  FORMS.push({ page: lang + "contact/index.html", form: "lead-form", fill: (w, d, c) => fillContact(d, c) });
}

for (const F of FORMS) {
  test(`${F.page}: WhatsApp button sits under the LINE button and opens wa.me/66962932888 without JS`, { skip }, async () => {
    const { document: d, window } = await H.load(F.page);
    const line = d.getElementById("line-main"), wa = d.getElementById("wa-main");
    assert.ok(wa, "WhatsApp button exists");
    assert.ok(wa.classList.contains("wa-send") && wa.classList.contains("btn--wa"));
    assert.strictEqual(wa.getAttribute("data-form"), F.form);
    assert.strictEqual(wa.getAttribute("href"), WA, "no message in the link before the checks pass");
    assert.match(wa.textContent, /WhatsApp/);
    assert.ok(wa.querySelector('use[href$="sprite.svg#i-whatsapp"]'), "WhatsApp glyph from the sprite");
    assert.strictEqual(line.nextElementSibling, wa, "beside the LINE button");
    assert.match(d.getElementById("line-note").textContent, /WhatsApp/, "the honest note names WhatsApp too");
    window.close();
  });

  test(`${F.page}: valid form: WhatsApp text is exactly the LINE message; same honest note; nothing claims it was sent`, { skip }, async () => {
    const { document: d, window } = await H.load(F.page);
    F.fill(window, d);
    const line = press(window, d.getElementById("line-main"));
    d.getElementById("line-note").hidden = true;
    const wa = press(window, d.getElementById("wa-main"));
    assert.strictEqual(line.prevented, false);
    assert.strictEqual(wa.prevented, false);
    assert.strictEqual(waText(wa.href), lineText(line.href));
    assert.ok(waText(wa.href).split("\n").length >= 4, "the message has its rows");
    assert.strictEqual(d.getElementById("line-note").hidden, false, "WhatsApp also shows the 'press Send' note");
    assert.strictEqual(d.getElementById(F.form).hidden, false, "the form stays: nothing was sent by the site");
    assert.doesNotMatch(d.body.textContent, FALSE_CLAIMS);
    window.close();
  });

  test(`${F.page}: no consent: WhatsApp is blocked exactly like LINE (same errors, nothing personal in either link)`, { skip }, async () => {
    const a = await H.load(F.page);
    const fa = F.fill(a.window, a.document, false);
    const line = press(a.window, a.document.getElementById("line-main"));
    const lineErrors = errorState(fa);
    a.window.close();

    const b = await H.load(F.page);
    const fb = F.fill(b.window, b.document, false);
    const wa = press(b.window, b.document.getElementById("wa-main"));
    assert.strictEqual(line.prevented, true);
    assert.strictEqual(wa.prevented, true, "WhatsApp does not open");
    assert.strictEqual(line.href, "https://line.me/R/ti/p/@bknmuk");
    assert.strictEqual(wa.href, WA, "nothing personal in the link");
    assert.strictEqual(errorState(fb), lineErrors);
    assert.ok(lineErrors.includes("consent_pdpa"));
    assert.strictEqual(b.document.getElementById("line-note").hidden, true);
    b.window.close();
  });

  test(`${F.page}: empty form: WhatsApp runs the same checks as LINE`, { skip }, async () => {
    const a = await H.load(F.page);
    press(a.window, a.document.getElementById("line-main"));
    const lineErrors = errorState(a.document.getElementById(F.form));
    a.window.close();
    const b = await H.load(F.page);
    const wa = press(b.window, b.document.getElementById("wa-main"));
    assert.strictEqual(wa.prevented, true);
    assert.ok(lineErrors.split(",").length >= 4, lineErrors);
    assert.strictEqual(errorState(b.document.getElementById(F.form)), lineErrors);
    assert.strictEqual(b.document.activeElement, b.document.querySelector(".error-summary"));
    b.window.close();
  });
}

test("booking, Lao page: the WhatsApp message is in Lao, like the LINE one", { skip }, async () => {
  const { document: d, window } = await H.load("lo/booking/index.html");
  fillBooking(window, d);
  const text = waText(press(window, d.getElementById("wa-main")).href);
  assert.match(text, /^ຂໍນັດພົບທ່ານໝໍ/);
  assert.doesNotMatch(text, /[฀-๿]/, "no Thai");
  window.close();
});

test("API mode down: the fallback offers WhatsApp beside LINE, with the same message and the same checks", { skip }, async () => {
  const ctx = await H.load("booking/index.html", "?mock=500");
  const { document: d, window } = ctx;
  await H.until(() => d.querySelectorAll('#service-list input[name="service_id"]').length > 0);
  pick(window, d.querySelector('#service-list input[value="mock-general"]'));
  await H.until(() => d.querySelectorAll('#slot-list input:not([disabled])').length > 0);
  pick(window, d.querySelector('#slot-list input:not([disabled])'));
  const f = d.getElementById("booking-form");
  f.elements.name.value = "Test";
  f.elements.phone.value = "081-234-5678";
  f.elements.consent_pdpa.checked = true;
  H.submit(f);
  const box = f.querySelector(".fallback");
  await H.until(() => !box.hidden);
  const wa = box.querySelector("a.wa-send");
  assert.ok(wa, "WhatsApp in the fallback");
  assert.strictEqual(wa.getAttribute("data-form"), "booking-form");
  const line = press(window, box.querySelector("a.line-send"));
  const out = press(window, wa);
  assert.strictEqual(out.prevented, false);
  assert.strictEqual(waText(out.href), lineText(line.href));
  f.elements.consent_pdpa.checked = false;
  const blocked = press(window, wa);
  assert.strictEqual(blocked.prevented, true, "no consent: stays closed, like LINE");
  assert.strictEqual(blocked.href, WA);
  ctx.window.close();
});

test("API mode: a route the API does not list offers LINE, WhatsApp and the call-back page", { skip }, async () => {
  const onlyVideo = '<script>(function () { var f = window.fetch; window.fetch = function (u, i) { return f(u, i).then(function (r) {' +
    ' if (String(u).indexOf("/mock/services") < 0) return r;' +
    ' return { ok: true, status: 200, json: function () { return r.json().then(function (l) {' +
    ' l.forEach(function (s) { if (s.visit_modes) s.visit_modes = ["clinic_telemedicine"]; }); return l; }); } }; }); }; })();</script>\n';
  const ctx = await H.load("booking/index.html", "?mock=1", { html: (h) => h.replace('  <script src="../assets/js/i18n.js">', onlyVideo + '  <script src="../assets/js/i18n.js">') });
  const d = ctx.document;
  await H.until(() => d.querySelectorAll('#service-list input').length > 0);
  pick(ctx.window, d.querySelector('#service-list input[value="mock-specialist"]'));
  await H.until(() => d.querySelector("#mode-list .route-off"));
  const off = d.querySelector("#mode-list .route-off");
  const hrefs = [...off.querySelectorAll("a")].map((a) => a.getAttribute("href"));
  assert.deepStrictEqual(hrefs, ["https://line.me/R/ti/p/@bknmuk", WA, "../contact/?topic=referral"]);
  ctx.window.close();
});

test("Savannakhet guides: the WhatsApp call-back carries the same prefilled text as the LINE one", { skip }, async () => {
  for (const page of ["savannakhet/index.html", "en/savannakhet/index.html", "lo/savannakhet/index.html"]) {
    const { document: d, window } = await H.load(page);
    const cb = d.getElementById("callback");
    const line = [...cb.querySelectorAll('a[href*="oaMessage"]')];
    const wa = [...cb.querySelectorAll('a[href^="https://wa.me/"]')];
    assert.strictEqual(line.length, 1, page);
    assert.strictEqual(wa.length, 1, page);
    assert.strictEqual(waText(wa[0].href), lineText(line[0].href), page);
    assert.match(waText(wa[0].href), /ລາວ|Lao|ลาว/, page);
    assert.match(cb.textContent, /WhatsApp/, page);
    window.close();
  }
});

for (const page of ["index.html", "en/index.html", "lo/booking/index.html", "contact/index.html", "lo/savannakhet/index.html"]) {
  test(`${page}: phone bar chat sheet (LINE + WhatsApp) opens without JS and closes with Escape or a tap outside`, { skip }, async () => {
    const { document: d, window } = await H.load(page);
    const chat = d.querySelector("footer .mobile-bar .mobile-bar__chat");
    assert.ok(chat && chat.tagName === "DETAILS", "a <details>: works without JS, keyboard reachable");
    const button = chat.querySelector("summary");
    assert.match(button.textContent, /WhatsApp/, "full name for screen readers");
    assert.match(button.textContent, /LINE/);
    const links = [...chat.querySelectorAll(".mobile-bar__sheet a")].map((a) => a.getAttribute("href"));
    assert.deepStrictEqual(links, ["https://line.me/R/ti/p/@bknmuk", WA]);
    assert.strictEqual(button.getAttribute("aria-expanded"), "false");
    chat.open = true;
    chat.dispatchEvent(new window.Event("toggle"));
    assert.strictEqual(button.getAttribute("aria-expanded"), "true");
    d.dispatchEvent(new window.KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    assert.strictEqual(chat.open, false, "Escape closes");
    assert.strictEqual(d.activeElement, button, "focus goes back to the chat button");
    chat.open = true;
    d.body.dispatchEvent(new window.MouseEvent("click", { bubbles: true }));
    assert.strictEqual(chat.open, false, "a tap outside closes");
    window.close();
  });
}

test("LINE/WhatsApp hand-off: the filled address is for one tap only", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html");
  fillBooking(window, d);
  for (const sel of ["a.wa-send", "a.line-send"]) {
    const a = d.querySelector(sel + '[data-form="booking-form"]');
    let seen = "";
    const grab = (ev) => { seen = a.href; ev.preventDefault(); };     // window: runs after the page's document listener
    window.addEventListener("click", grab);
    a.click();
    assert.match(seen, /(text=|oaMessage)/, "a valid tap fills the message in");
    await new Promise((r) => setTimeout(r, 5));
    assert.match(a.href, /^https:\/\/(wa\.me\/66962932888|line\.me\/R\/ti\/p\/@bknmuk)$/, "then the plain address is back");
    window.removeEventListener("click", grab);
  }
  window.close();
});
