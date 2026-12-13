/* Page tests for site/booking/ (T-203, T-209) in jsdom. Run: node --test site/tests/*.test.js
   Default mode (no API base): a LINE @bknmuk + phone hand-off, nothing sent by the site, no mock data.
   API mode: ?mock=1 (site/mock/ answers) or a real base in <meta name="bkn-api-base">. */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const H = require("./harness.js");
const skip = !H.available && "jsdom not installed";

const FALSE_CLAIMS = /ส่งแล้ว|ส่งคำขอนัดแล้ว|จองแล้ว|นัดสำเร็จ|ยืนยันแล้ว|MOCK-|โหมดทดลอง|ข้อมูลตัวอย่าง|\[ตัวอย่าง\]/;

function pick(window, input) {
  input.checked = true;
  input.dispatchEvent(new window.Event("change", { bubbles: true }));
}

function details(d, consent) {
  const f = d.getElementById("booking-form");
  f.elements.name.value = "ทดสอบ";
  f.elements.phone.value = "081-234-5678";
  f.elements.consent_pdpa.checked = consent !== false;
  return f;
}

/* Press a LINE link: returns { href, prevented } and stops jsdom from trying to leave the page. */
function pressLine(window, a) {
  let out = null;
  const catcher = (ev) => {
    const link = ev.target.closest("a");
    out = { href: link.href, prevented: ev.defaultPrevented };
    ev.preventDefault();
  };
  window.addEventListener("click", catcher);
  a.dispatchEvent(new window.MouseEvent("click", { bubbles: true, cancelable: true }));
  window.removeEventListener("click", catcher);
  return out;
}

function lineText(href) {
  assert.match(href, /^https:\/\/line\.me\/R\/oaMessage\/%40bknmuk\/\?/);
  return decodeURIComponent(href.split("?")[1]);
}

/* ---------------- default mode: LINE + phone hand-off ---------------- */

test("default: real services, LINE and call buttons, no mock data, no free text, nothing fetched", { skip }, async () => {
  const { document: d, window, calls } = await H.load("booking/index.html");
  const f = d.getElementById("booking-form");
  assert.strictEqual(f.hidden, false);
  assert.strictEqual(window.BKNApi.mode, "off");
  assert.strictEqual(calls.length, 0, "no API or mock file is read");
  const ids = [...d.querySelectorAll('#service-list input[name="service_id"]')].map((i) => i.value);
  assert.deepStrictEqual(ids, ["general", "checkup", "vaccine", "lab", "consult", "anti-ageing", "telemedicine", "insurance-claim", "referral", "other"]);
  assert.deepStrictEqual([...d.querySelectorAll('input[name="window"]')].map((i) => i.value), ["morning", "afternoon", "evening"]);
  assert.strictEqual(d.querySelectorAll("textarea").length, 0, "no free-text box");
  assert.strictEqual(f.querySelector('button[type="submit"]'), null, "no 'send' button that pretends to send");
  assert.strictEqual(d.getElementById("booking-done"), null);
  assert.strictEqual(d.getElementById("mock-banner"), null);
  assert.doesNotMatch(d.body.textContent, FALSE_CLAIMS);
  assert.ok(d.querySelector('a[href="tel:1669"]'), "emergencies go to 1669, not booking");
  const call = d.getElementById("call-main");
  assert.strictEqual(call.getAttribute("href"), "tel:0962932888");
  assert.match(call.textContent, /096-293-2888/);
  const main = d.getElementById("line-main");
  assert.match(main.textContent, /ส่งคำขอนัดทาง LINE @bknmuk/);
  assert.strictEqual(main.getAttribute("href"), "https://line.me/R/ti/p/@bknmuk", "without JS it opens the add-friend page");
  const date = d.getElementById("booking-date");
  assert.strictEqual(date.min, window.BKNValidate.ymd(new Date()), "today or later");
  assert.ok(!f.elements.consent_pdpa.checked, "consent never pre-ticked");
  assert.strictEqual(f.elements.consent_version.value, window.BKNValidate.CONSENT_VERSION);
  window.close();
});

test("default: LINE button opens @bknmuk with service, day, time window, name and phone (no free text)", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html");
  pick(window, d.querySelector('input[value="checkup"]'));
  pick(window, d.querySelector('input[value="afternoon"]'));
  details(d);
  const day = d.getElementById("booking-date").value;
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, false, "valid: LINE opens");
  const rows = lineText(out.href).split("\n");
  assert.deepStrictEqual(rows, [
    "ขอนัดพบแพทย์ (ส่งจากเว็บไซต์)",
    "บริการ: ตรวจสุขภาพ",
    "วันที่สะดวก: " + window.BKNText.date(day),
    "ช่วงเวลา: บ่าย 12.00–16.00 น.",
    "ชื่อ: ทดสอบ",
    "โทร: 081-234-5678",
    "ภาษาที่สะดวก: ไทย"
  ]);
  const note = d.getElementById("line-note");
  assert.strictEqual(note.hidden, false);
  assert.match(note.textContent, /กดส่งในแอป LINE เพื่อส่งคำขอ เจ้าหน้าที่จะตอบกลับเพื่อยืนยันเวลา/);
  assert.doesNotMatch(d.body.textContent, FALSE_CLAIMS, "never claims it was sent or booked");
  assert.strictEqual(d.getElementById("booking-form").hidden, false, "the form stays; nothing was sent by the site");
  const steps = [...d.querySelectorAll("#booking-steps li")];
  assert.strictEqual(steps[3].getAttribute("aria-current"), "step", "progress reaches the send step");
  window.close();
});

test("default: no consent, no LINE; errors in words", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html");
  pick(window, d.querySelector('input[value="general"]'));
  pick(window, d.querySelector('input[value="morning"]'));
  const f = details(d, false);
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, true, "LINE does not open");
  assert.strictEqual(out.href, "https://line.me/R/ti/p/@bknmuk", "nothing personal in the link");
  const box = f.querySelector('[data-field="consent_pdpa"]');
  assert.ok(box.classList.contains("field--invalid"));
  assert.match(box.querySelector(".field__error").textContent, /ยินยอม/);
  assert.strictEqual(d.getElementById("line-note").hidden, true);
  window.close();
});

test("default: empty form lists every missing piece; Enter runs the same checks", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html");
  const f = d.getElementById("booking-form");
  const caught = [];
  window.addEventListener("click", (ev) => { caught.push(ev.defaultPrevented); ev.preventDefault(); });
  H.submit(f);
  assert.deepStrictEqual(caught, [true], "Enter presses the LINE button, which stays closed");
  const summary = f.querySelector(".error-summary");
  assert.strictEqual(summary.hidden, false);
  assert.strictEqual(d.activeElement, summary);
  for (const name of ["service_id", "window", "name", "phone", "consent_pdpa"]) {
    const box = f.querySelector(`[data-field="${name}"]`);
    assert.ok(box.classList.contains("field--invalid"), name);
    assert.ok(box.querySelector(".field__error").textContent.length > 3, name);
  }
  assert.strictEqual(summary.querySelectorAll("li").length, 5);
  assert.strictEqual(d.getElementById("line-note").hidden, true);
  window.close();
});

test("default: a past day is refused", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html");
  pick(window, d.querySelector('input[value="vaccine"]'));
  pick(window, d.querySelector('input[value="evening"]'));
  details(d);
  d.getElementById("booking-date").value = "2020-01-01";
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, true);
  assert.match(d.querySelector('[data-field="date"] .field__error').textContent, /ผ่านไปแล้ว/);
  window.close();
});

test("default: every LINE link goes to @bknmuk only", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html");
  const links = [...d.querySelectorAll('a[href*="line.me"]')];
  assert.ok(links.length >= 1);
  for (const a of links) assert.match(a.href, /@bknmuk|%40bknmuk/);
  assert.doesNotMatch(d.documentElement.outerHTML, /Sssqv7DXV_/);
  window.close();
});

/* ---------------- API mode (?mock=1 test switch, or a real base) ---------------- */

async function openApi(query) {
  const ctx = await H.load("booking/index.html", query || "?mock=1");
  const d = ctx.document;
  await H.until(() => d.querySelectorAll('#service-list input[name="service_id"]').length > 0);
  return ctx;
}

async function chooseService(ctx, id) {
  const { document: d, window } = ctx;
  pick(window, d.querySelector(`#service-list input[value="${id}"]`));
  await H.until(() => d.querySelectorAll('#slot-list input[name="slot_start"]').length > 0 || !d.getElementById("slot-note").hidden);
}

test("API: only online-bookable services are offered; phone-only ones are named", { skip }, async () => {
  const { document: d, window } = await openApi();
  assert.strictEqual(window.BKNApi.mode, "mock");
  const ids = [...d.querySelectorAll('#service-list input')].map((i) => i.value);
  assert.deepStrictEqual(ids, ["mock-general", "mock-specialist"]);
  assert.strictEqual(d.getElementById("phone-only").hidden, false);
  assert.strictEqual(d.getElementById("step-time").hidden, true, "later steps wait for a service");
  assert.strictEqual(d.getElementById("window-field"), null, "time windows belong to the LINE mode");
  window.close();
});

test("API: plain service: no route step; full slots are disabled; booking ends pending (รอยืนยัน)", { skip }, async () => {
  const ctx = await openApi();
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
  assert.ok(!("note" in sent), "no free text");
  assert.strictEqual(sent.phone, "0812345678");
  assert.strictEqual(sent.consent_version, "privacy-bkn-2026-12-13");
  assert.match(d.getElementById("done-ref").textContent, /^MOCK-[A-Z0-9]{5}$/, "mock reference only under ?mock=");
  assert.match(d.getElementById("booking-done").textContent, /รอยืนยัน/);
  assert.doesNotMatch(d.getElementById("booking-done").textContent, /ยืนยันแล้ว/);
  window.close();
});

test("API: routed service: route must be chosen, then it is sent and shown", { skip }, async () => {
  const ctx = await openApi();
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

test("API: missing slot, name, phone and consent are reported in words", { skip }, async () => {
  const ctx = await openApi();
  const { document: d } = ctx;
  await chooseService(ctx, "mock-general");
  const f = d.getElementById("booking-form");
  H.submit(f);
  assert.strictEqual(f.querySelectorAll(".error-summary li").length, 4);
  for (const name of ["slot_start", "name", "phone", "consent_pdpa"]) {
    assert.ok(f.querySelector(`[data-field="${name}"]`).classList.contains("field--invalid"), name);
  }
  ctx.window.close();
});

test("API: no free time: callback offer, no invented slot", { skip }, async () => {
  const ctx = await openApi("?mock=empty");
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-general");
  const note = d.getElementById("slot-note");
  assert.strictEqual(note.hidden, false);
  assert.ok(note.querySelector('a[href*="contact/?topic=booking"]'));
  assert.strictEqual(d.querySelectorAll("#slot-list input").length, 0);
  window.close();
});

test("API: 409: slots reload and the visitor is asked to pick again", { skip }, async () => {
  const ctx = await openApi("?mock=409");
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

test("API: down: fallback with phone and LINE, details kept, LINE message has no free text", { skip }, async () => {
  const ctx = await openApi("?mock=500");
  const { document: d, window } = ctx;
  await chooseService(ctx, "mock-general");
  pick(window, d.querySelector('#slot-list input:not([disabled])'));
  const f = details(d);
  H.submit(f);
  const fb = f.querySelector(".fallback");
  await H.until(() => !fb.hidden);
  assert.strictEqual(f.elements.name.value, "ทดสอบ");
  assert.ok(fb.querySelector('a[href^="tel:"]'));
  const out = pressLine(window, fb.querySelector("a.line-send"));
  const rows = lineText(out.href).split("\n");
  assert.ok(rows.includes("ชื่อ: ทดสอบ") && rows.includes("โทร: 081-234-5678"), rows.join(" | "));
  assert.ok(rows.every((r, i) => i === 0 || /^(บริการ|วันเวลาที่สะดวก|ชื่อ|โทร|ภาษาที่สะดวก): /.test(r)), rows.join(" | "));
  window.close();
});

test("API: a real base in <meta name=\"bkn-api-base\"> switches to the server, never to mock files", { skip }, async () => {
  const base = "https://api.example.test/api/v1";
  const { document: d, window, calls } = await H.load("booking/index.html", "?mock=1", {
    html: (h) => h.replace('<meta name="bkn-api-base" content="">', `<meta name="bkn-api-base" content="${base}">`)
  });
  assert.strictEqual(window.BKNApi.mode, "live", "a real base wins over ?mock=");
  const fb = d.querySelector(".fallback");
  await H.until(() => !fb.hidden);                      // the test fetch refuses the network: phone + LINE fallback
  assert.ok(calls.length >= 1 && calls.every((c) => c.url.startsWith(base)), calls.map((c) => c.url).join(" "));
  assert.doesNotMatch(d.body.textContent, /MOCK-/);
  window.close();
});
