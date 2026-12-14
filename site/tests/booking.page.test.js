/* Page tests for site/booking/ (T-203, T-209) in jsdom. Run: node --test site/tests/*.test.js
   The only mode: a LINE @bknmuk / WhatsApp / phone hand-off; the site sends and stores nothing (T-219). */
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

/* ---------------- LINE / WhatsApp / phone hand-off ---------------- */

test("default: real services, LINE and call buttons, no mock data, no free text, nothing fetched", { skip }, async () => {
  const { document: d, window, calls } = await H.load("booking/index.html");
  const f = d.getElementById("booking-form");
  assert.strictEqual(f.hidden, false);
  assert.strictEqual(window.BKNApi, undefined, "no API client on the page");
  assert.strictEqual(calls.length, 0, "nothing is fetched");
  const ids = [...d.querySelectorAll('#service-list input[name="service_id"]')].map((i) => i.value);
  assert.deepStrictEqual(ids, ["general", "checkup", "vaccine", "consult", "anti-ageing", "telemedicine", "insurance-claim", "referral", "other"]);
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
  assert.ok(!f.elements.consent_version, "no hidden consent id: nothing is sent by the site");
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
  assert.match(note.textContent, /กดส่งในแอป LINE หรือ WhatsApp เพื่อส่งคำขอ เจ้าหน้าที่จะตอบกลับเพื่อยืนยันเวลา/);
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
  assert.strictEqual(f.querySelector('button[type="submit"], input[type="submit"]'), null, "no submit button: Enter never submits");
  assert.strictEqual(H.enter(d.getElementById("bk-name")), true, "Enter in the name field is caught");
  assert.deepStrictEqual(caught, [true], "Enter presses the LINE button, which stays closed");
  assert.strictEqual(H.submit(f), true, "a submit, if any, never sends the details in the address");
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

test("?service=vaccine: pre-selected, short note, focus moves to the day-and-time step", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html", "?service=vaccine");
  const radio = d.querySelector('#service-list input[value="vaccine"]');
  assert.strictEqual(radio.checked, true);
  const note = d.getElementById("service-picked");
  assert.strictEqual(note.hidden, false);
  assert.match(note.textContent, /^เลือกบริการ: วัคซีนภูมิคุ้มกันโรค/);
  assert.ok(note.querySelector('a[href="#service-list"]'), "a way back to change the service");
  assert.strictEqual(d.getElementById("step-mode").hidden, true, "no route step for vaccines");
  assert.strictEqual(d.activeElement, d.getElementById("step-time"), "focus is on the next step");
  const steps = [...d.querySelectorAll("#booking-steps li")];
  assert.ok(steps[0].classList.contains("is-done"));
  assert.strictEqual(steps[1].getAttribute("aria-current"), "step");
  window.close();
});

test("?service= that is not on the list is ignored and never shown or injected", { skip }, async () => {
  for (const q of ["?service=%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E", "?service=VACCINE", "?service=x-referral", "?service="]) {
    const { document: d, window } = await H.load("booking/index.html", q);
    assert.strictEqual(d.querySelector('input[name="service_id"]:checked'), null, q);
    assert.strictEqual(d.getElementById("service-picked").hidden, true, q);
    assert.strictEqual(d.getElementById("step-mode").hidden, true, q);
    assert.strictEqual(d.querySelector("main img"), null, q);
    assert.doesNotMatch(d.body.innerHTML, /onerror|VACCINE|x-referral/, q);
    assert.notStrictEqual(d.activeElement, d.getElementById("step-time"), "normal start: focus not moved");
    window.close();
  }
});

test("referral: both routes side by side (where, travel, what happens), no prices, and a route is required", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html", "?service=referral");
  const mode = d.getElementById("step-mode");
  assert.strictEqual(mode.hidden, false);
  assert.strictEqual(d.activeElement, mode, "focus goes to the route step");
  const cards = [...d.querySelectorAll("#mode-list > label.choice")];
  assert.deepStrictEqual(cards.map((c) => c.querySelector("input").value), ["hospital_in_person", "clinic_telemedicine"]);
  assert.ok(cards.every((c) => c.classList.contains("span-6")), "two columns on wide screens");
  assert.ok(cards.every((c) => !c.querySelector("input").checked), "no route is pre-chosen");
  const hosp = cards[0].textContent.replace(/\s+/g, " "), tele = cards[1].textContent.replace(/\s+/g, " ");
  assert.match(hosp, /ไปพบแพทย์ที่โรงพยาบาลกรุงเทพขอนแก่น/);
  assert.match(hosp, /ที่ไหน: โรงพยาบาลกรุงเทพขอนแก่น ถนนมะลิวัลย์/);
  assert.match(hosp, /ต้องเดินทางไปขอนแก่น: ใช่/);
  assert.match(tele, /พบแพทย์ผ่านวิดีโอที่คลินิกมุกดาหาร \(Telemedicine\)/);
  assert.match(tele, /ต้องเดินทางไปขอนแก่น: ไม่ต้อง/);
  assert.doesNotMatch(hosp + tele, /บาท|฿|ราคา|ค่าใช้จ่าย|รับรอง|ทันที|Teams/, "no prices, promises or unsourced tools");
  pick(window, d.querySelector('input[value="morning"]'));
  details(d);
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, true, "LINE does not open without a route");
  assert.match(mode.querySelector(".field__error").textContent, /เลือกวิธีพบแพทย์/);
  assert.ok(mode.classList.contains("field--invalid"));
  const bar = [...d.querySelectorAll("#booking-steps li")];
  assert.strictEqual(bar.length, 5, "round 7: the route step is in the progress bar too");
  assert.ok(bar[0].classList.contains("is-done"), "service chosen");
  assert.strictEqual(bar[1].getAttribute("aria-current"), "step", "the route is the step still open");
  assert.match(bar[1].textContent, /^2วิธีพบแพทย์$/);
  window.close();
});

test("referral: the chosen route goes into the LINE message in words", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html", "?service=referral");
  pick(window, d.querySelector('#mode-list input[value="hospital_in_person"]'));
  pick(window, d.querySelector('input[value="morning"]'));
  details(d);
  const out = pressLine(window, d.getElementById("line-main"));
  assert.strictEqual(out.prevented, false);
  const rows = lineText(out.href).split("\n");
  assert.strictEqual(rows[1], "บริการ: ส่งต่อโรงพยาบาลกรุงเทพขอนแก่น");
  assert.strictEqual(rows[2], "วิธีพบแพทย์: ไปพบแพทย์ที่โรงพยาบาลกรุงเทพขอนแก่น");
  assert.ok(rows.every((r) => !/ที่ไหน|ต้องเดินทาง|สิ่งที่เกิดขึ้น/.test(r)), "only the route name, no extra text");
  pick(window, d.querySelector('#mode-list input[value="clinic_telemedicine"]'));
  const rows2 = lineText(pressLine(window, d.getElementById("line-main")).href).split("\n");
  assert.strictEqual(rows2[2], "วิธีพบแพทย์: พบแพทย์ผ่านวิดีโอที่คลินิกมุกดาหาร (Telemedicine)");
  window.close();
});

test("switching from referral to another service hides the route and drops it from the LINE message", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html", "?service=referral");
  pick(window, d.querySelector('#mode-list input[value="clinic_telemedicine"]'));
  pick(window, d.querySelector('#service-list input[value="checkup"]'));
  assert.strictEqual(d.getElementById("step-mode").hidden, true);
  assert.strictEqual(d.querySelector('input[name="visit_mode"]:checked'), null);
  pick(window, d.querySelector('input[value="evening"]'));
  details(d);
  const rows = lineText(pressLine(window, d.getElementById("line-main")).href).split("\n");
  assert.ok(!rows.some((r) => r.startsWith("วิธีพบแพทย์")), rows.join(" | "));
  window.close();
});

test("emergency line 1669 stays on the booking page in every state", { skip }, async () => {
  for (const q of ["", "?service=referral", "?service=vaccine"]) {
    const { document: d, window } = await H.load("booking/index.html", q);
    const bar = d.querySelector(".emergency-bar");
    assert.ok(bar && !bar.hidden && !bar.closest("[hidden]"), q);
    assert.match(bar.textContent, /อาการฉุกเฉิน/, q);
    assert.ok(bar.querySelector('a[href="tel:1669"]'), q);
    assert.match(d.querySelector('[data-field="service_id"]').textContent, /โทร 1669/, q);
    window.close();
  }
});

test("round 7: progress bar numbers match the step headings, with and without the route step", { skip }, async () => {
  for (const [q, n] of [["?service=referral", 5], ["?service=vaccine", 4], ["", 4]]) {
    const { document: d, window } = await H.load("booking/index.html", q);
    const bar = [...d.querySelectorAll("#booking-steps li")].map((li) => li.querySelector("b").textContent + " " + li.textContent.slice(li.querySelector("b").textContent.length));
    assert.strictEqual(bar.length, n, q);
    const headings = [...d.querySelectorAll("#booking-form > fieldset")].filter((fs) => !fs.hidden).map((fs) => fs.querySelector("legend .step-num").textContent);
    assert.deepStrictEqual(headings, Array.from({ length: n - 1 }, (_, i) => String(i + 1)), q);
    assert.deepStrictEqual(bar.map((t) => t.split(" ")[0]), Array.from({ length: n }, (_, i) => String(i + 1)), q);
    if (n === 5) assert.strictEqual(bar[1], "2 วิธีพบแพทย์");
    window.close();
  }
  for (const [page, label] of [["en/booking/index.html", "How to see the doctor"], ["lo/booking/index.html", "ວິທີພົບທ່ານໝໍ"]]) {
    const { document: d, window } = await H.load(page, "?service=referral");
    const li = d.querySelectorAll("#booking-steps li")[1];
    assert.strictEqual(li.textContent, "2" + label, page);
    assert.strictEqual(d.querySelectorAll("#booking-steps li")[2].querySelector("b").textContent, "3");
    window.close();
  }
  const { document: d, window } = await H.load("booking/index.html", "?service=referral");
  d.querySelector('input[value="vaccine"]').click();            // the route step goes away again
  assert.strictEqual(d.querySelectorAll("#booking-steps li").length, 4);
  window.close();
});

test("round 7: date picker allows today to 90 days ahead; the LINE hand-off refuses a later day", { skip }, async () => {
  const { document: d, window } = await H.load("booking/index.html");
  const input = d.getElementById("booking-date");
  const now = new window.Date();
  const ymd = (x) => x.getFullYear() + "-" + String(x.getMonth() + 1).padStart(2, "0") + "-" + String(x.getDate()).padStart(2, "0");
  assert.strictEqual(input.min, ymd(now));
  assert.strictEqual(input.max, ymd(new window.Date(now.getFullYear(), now.getMonth(), now.getDate() + 90)));
  const V = window.BKNValidate;
  const base = { service: "general", window: "morning", name: "SYNTHETIC", phone: "0812345678", consent_pdpa: true };
  const fixed = new Date(2026, 11, 14, 9, 0);
  assert.strictEqual(V.handoff(Object.assign({ date: "2027-03-14" }, base), fixed).errors.date, undefined, "day 90 is fine");
  assert.strictEqual(V.handoff(Object.assign({ date: "2027-03-15" }, base), fixed).errors.date, "date_too_far", "day 91 is refused");
  window.close();
});
