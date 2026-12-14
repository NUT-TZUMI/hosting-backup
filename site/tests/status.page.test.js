/* Page tests for site/status/ (T-215) in jsdom. Run: node --test site/tests/*.test.js
   Default mode (no API base): staff contact only, no form, no status. Mock mode: ?mock=<scenario> on file: only.
   Live mode: a real https base in <meta name="bkn-api-base">, with fetch replaced by a stub here. */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const H = require("./harness.js");
const skip = !H.available && "jsdom not installed";

const REF = "BKN-7Q4K2";
const CODE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";            // 26 characters, A–Z only (valid Base32 alphabet)
const BASE = "https://api.example.invalid/api/v1";

function enter(d, ref, code) {
  d.getElementById("st-reference").value = ref;
  d.getElementById("st-code").value = code;
  H.submit(d.getElementById("status-form"));
}

function visible(d, state) {
  const box = d.querySelector(`#status-result [data-state="${state}"]`);
  return !!box && !box.hidden && !d.getElementById("status-result").hidden;
}

/* Capture the calendar file: stub createObjectURL and stop jsdom from following the blob: link */
function catchDownload(window) {
  const got = { blob: null, name: null };
  window.URL.createObjectURL = (b) => { got.blob = b; return "blob:test"; };
  window.URL.revokeObjectURL = () => {};
  window.addEventListener("click", (ev) => {
    const a = ev.target.closest && ev.target.closest("a[download]");
    if (a) { got.name = a.download; ev.preventDefault(); }
  });
  return got;
}

function readBlob(window, blob) {
  return new Promise((resolve, reject) => {
    const r = new window.FileReader();
    r.onload = () => resolve(String(r.result));
    r.onerror = reject;
    r.readAsText(blob);
  });
}

const unfold = (ics) => ics.replace(/\r\n[ \t]/g, "");

function assertNoCodeLeak(window, d, before) {
  for (const s of [CODE, "ABCD EFGH", REF]) {
    assert.ok(!window.location.href.includes(s), "address keeps no code or reference");
    assert.ok(!d.title.includes(s), "title keeps no code");
  }
  assert.strictEqual(window.location.href, before.href, "the page address did not change");
  assert.strictEqual(window.location.search, before.search);
  assert.strictEqual(window.location.hash, "");
  assert.strictEqual(window.history.length, before.history, "no history entry was added");
  for (const store of ["localStorage", "sessionStorage"]) {   // file: pages have no storage in jsdom; site/tests/test_status.py also checks the source
    let s = null;
    try { s = window[store]; } catch (e) { s = null; }
    if (s) assert.strictEqual(s.length, 0, "nothing in " + store);
  }
  assert.strictEqual(d.cookie, "", "no cookie");
  for (const input of d.querySelectorAll("#status-form input")) assert.ok(!input.hasAttribute("name"), "inputs have no name");
}

/* ---------------- static mode ---------------- */

for (const [page, tel] of [["status/index.html", "tel:0962932888"], ["en/status/index.html", "tel:+66962932888"], ["lo/status/index.html", "tel:+66962932888"]]) {
  test(`static ${page}: staff contact routes, no form, no status, nothing fetched`, { skip }, async () => {
    const { document: d, window, calls } = await H.load(page);
    assert.strictEqual(window.BKNApi.mode, "off");
    assert.strictEqual(calls.length, 0);
    assert.strictEqual(d.getElementById("status-form"), null, "no form without a backend");
    assert.strictEqual(d.getElementById("status-result"), null, "no result area, so no fake status");
    const off = d.getElementById("status-off");
    assert.ok(off);
    assert.strictEqual(d.getElementById("off-call").getAttribute("href"), tel);
    assert.strictEqual(d.getElementById("off-line").getAttribute("href"), "https://line.me/R/ti/p/@bknmuk");
    assert.ok(off.querySelector('a[href="tel:1669"]'), "emergency 1669");
    assert.doesNotMatch(d.body.textContent, /ยืนยันแล้ว|Confirmed|ຢືນຢັນແລ້ວ|MOCK-/);
    assert.match(d.querySelector('meta[name="robots"]').content, /noindex/);
    window.close();
  });
}

test("static: ?mock= on a published (https) address does nothing", { skip }, async () => {
  const { JSDOM, ResourceLoader } = require(process.env.JSDOM_PATH || "jsdom");
  const fs = require("node:fs"), path = require("node:path");
  const site = path.join(__dirname, "..");
  class Local extends ResourceLoader {      // serve https://example.org/<path> from site/ (no network)
    fetch(url) {
      const file = path.join(site, new URL(url).pathname);
      return fs.existsSync(file) ? Promise.resolve(fs.readFileSync(file)) : Promise.reject(new Error("missing"));
    }
  }
  const html = fs.readFileSync(path.join(site, "status/index.html"), "utf8");
  const dom = new JSDOM(html, { url: "https://example.org/status/?mock=confirmed", runScripts: "dangerously", resources: new Local(), pretendToBeVisual: true });
  await new Promise((resolve) => dom.window.addEventListener("load", resolve));
  assert.strictEqual(dom.window.BKNApi.mode, "off");
  assert.strictEqual(dom.window.document.getElementById("status-form"), null);
  assert.ok(dom.window.document.getElementById("status-off"));
  dom.window.close();
});

/* ---------------- mock mode ---------------- */

test("mock confirmed: status in words, calendar button, .ics has clinic name and address and no code", { skip }, async () => {
  const { document: d, window, calls } = await H.load("status/index.html", "?mock=confirmed");
  const before = { href: window.location.href, search: window.location.search, history: window.history.length };
  assert.strictEqual(d.getElementById("status-off"), null);
  assert.strictEqual(d.getElementById("status-form").hidden, false);
  enter(d, " bkn-7q4k2 ", "abcd efgh-ijkl mnop qrst uvwx yz");   // pasted in groups, lower case: still accepted
  await H.until(() => visible(d, "confirmed"));
  const box = d.querySelector('#status-result [data-state="confirmed"]');
  assert.match(box.querySelector("h2").textContent, /ยืนยันแล้ว/);
  assert.match(box.querySelector('[data-fill="time"]').textContent, /10:00–10:30/);
  assert.match(box.textContent, /35 ถนนพิทักษ์พนมเขต/);
  const cal = d.getElementById("calendar-add");
  assert.strictEqual(cal.hidden, false, "calendar offered only when confirmed");
  assert.match(cal.textContent, /เพิ่มลงปฏิทิน/);
  assertNoCodeLeak(window, d, before);
  for (const c of calls) assert.ok(!c.url.includes(CODE) && !c.url.includes(REF), "no code in any request address");

  const got = catchDownload(window);
  const n = calls.length;
  cal.click();
  await H.until(() => got.blob);
  assert.strictEqual(calls.length, n + 1, "the status is checked again before the file is made");
  assert.strictEqual(got.name, "appointment-bkn-mukdahan.ics");
  assert.match(got.blob.type, /^text\/calendar/);
  const ics = await readBlob(window, got.blob);
  assert.ok(ics.split("\r\n").every((l) => Buffer.byteLength(l, "utf8") <= 75), "lines folded at 75 octets");
  const text = unfold(ics);
  assert.match(text, /^BEGIN:VCALENDAR\r\n/);
  assert.match(text, /SUMMARY:นัดหมาย คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร\r\n/);
  assert.match(text, /LOCATION:คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร 35 ถนนพิทักษ์พนมเขต ต\.เมืองมุกดาหาร อ\.เมืองมุกดาหาร จ\.มุกดาหาร 49000\r\n/);
  assert.match(text, /DTSTART:20300107T030000Z\r\nDTEND:20300107T033000Z/);
  for (const s of [CODE, REF, "telemedicine", "Teams", "ABCD"]) assert.ok(!text.includes(s), "no code, reference or route in the file: " + s);
  assert.strictEqual(d.querySelector('[data-state="confirmed"] .calendar-done').hidden, false);
  assertNoCodeLeak(window, d, before);
  window.close();
});

test("mock confirmed (English): .ics uses the English clinic name, comma escaped", { skip }, async () => {
  const { document: d, window } = await H.load("en/status/index.html", "?mock=confirmed");
  enter(d, REF, CODE);
  await H.until(() => visible(d, "confirmed"));
  assert.match(d.querySelector('[data-state="confirmed"] [data-fill="time"]').textContent, /10:00–10:30 \(Thailand time\)/);
  const got = catchDownload(window);
  d.getElementById("calendar-add").click();
  await H.until(() => got.blob);
  const text = unfold(await readBlob(window, got.blob));
  assert.match(text, /SUMMARY:Appointment at Bangkok Khon Kaen Clinic\\, Mukdahan Branch\r\n/);
  assert.match(text, /LOCATION:Bangkok Khon Kaen Clinic\\, Mukdahan Branch\\, 35 Phithak Phanom Khet Road/);
  assert.ok(!text.includes(CODE));
  window.close();
});

test("mock pending: waiting in words, requested time and route, no calendar", { skip }, async () => {
  const { document: d, window } = await H.load("status/index.html", "?mock=pending");
  enter(d, REF, CODE);
  await H.until(() => visible(d, "pending"));
  const box = d.querySelector('#status-result [data-state="pending"]');
  assert.match(box.querySelector("h2").textContent, /รอยืนยัน/);
  assert.match(box.querySelector('[data-fill="mode"]').textContent, /วิดีโอ/);
  assert.strictEqual(d.getElementById("calendar-add").hidden, true, "pending cannot be added to a calendar");
  assert.strictEqual(d.querySelector('#status-result [data-state="confirmed"]').hidden, true);
  assert.strictEqual([...d.querySelectorAll("#status-result .calendar-add")].filter((b) => !b.hidden).length, 0);
  window.close();
});

test("mock cancelled and not found: plain words, no calendar", { skip }, async () => {
  for (const [scenario, state, words] of [["cancelled", "cancelled", /ยกเลิก/], ["notfound", "notfound", /ไม่พบ/]]) {
    const { document: d, window } = await H.load("status/index.html", "?mock=" + scenario);
    enter(d, REF, CODE);
    await H.until(() => visible(d, state));
    assert.match(d.querySelector(`[data-state="${state}"] h2`).textContent, words);
    assert.strictEqual(d.getElementById("calendar-add").hidden, true);
    assert.ok(d.querySelector('#status-result a[href="tel:0962932888"]'), "staff contact under every result");
    window.close();
  }
});

test("mock: wrong format shows errors in words and sends nothing", { skip }, async () => {
  const { document: d, window, calls } = await H.load("status/index.html", "?mock=confirmed");
  enter(d, "7Q4K2", "SHORT");
  const summary = d.querySelector(".error-summary");
  assert.strictEqual(summary.hidden, false);
  assert.match(summary.textContent, /BKN-/);
  assert.match(summary.textContent, /26 ตัว/);
  assert.strictEqual(d.getElementById("st-code").getAttribute("aria-invalid"), "true");
  assert.strictEqual(calls.length, 0);
  assert.strictEqual(d.getElementById("status-result").hidden, true);
  window.close();
});

test("mock 429 and offline: rate notice or phone/LINE fallback, typed values kept", { skip }, async () => {
  let { document: d, window } = await H.load("status/index.html", "?mock=429");
  enter(d, REF, CODE);
  await H.until(() => !d.getElementById("st-rate").hidden);
  assert.strictEqual(d.getElementById("st-submit").disabled, true);
  window.close();
  ({ document: d, window } = await H.load("status/index.html", "?mock=offline"));
  enter(d, REF, CODE);
  await H.until(() => !d.querySelector("#status-form .fallback").hidden);
  assert.strictEqual(d.getElementById("st-code").value, CODE);
  assert.strictEqual(d.getElementById("status-result").hidden, true, "no status shown when the system is down");
  window.close();
});

/* ---------------- live mode (real base, stubbed network) ---------------- */

test("live: POST /bookings/status with the code in the JSON body only; calendar re-checks first", { skip }, async () => {
  const { document: d, window } = await H.load("status/index.html", "", {
    html: (h) => h.replace('<meta name="bkn-api-base" content="">', `<meta name="bkn-api-base" content="${BASE}">`)
  });
  assert.strictEqual(window.BKNApi.mode, "live");
  const before = { href: window.location.href, search: window.location.search, history: window.history.length };
  const sent = [];
  let answer = { status: "confirmed", received_at: "2029-12-30T02:12:00Z", updated_at: "2029-12-31T03:05:00Z",
    slot_start: "2030-01-07T03:00:00Z", slot_end: "2030-01-07T03:30:00Z", calendar_available: true };
  window.fetch = (url, init) => {
    sent.push({ url: String(url), init });
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(answer) });
  };
  enter(d, REF, CODE);
  await H.until(() => visible(d, "confirmed"));
  assert.strictEqual(sent.length, 1);
  assert.strictEqual(sent[0].url, BASE + "/bookings/status", "no query string, no code in the address");
  assert.strictEqual(sent[0].init.method, "POST");
  assert.strictEqual(sent[0].init.credentials, "omit");
  assert.strictEqual(sent[0].init.cache, "no-store");
  assert.deepStrictEqual(JSON.parse(sent[0].init.body), { reference: REF, tracking_code: CODE }, "exactly the two fields");
  assert.strictEqual(sent[0].init.headers["Accept-Language"], "th");
  assert.match(d.querySelector('[data-state="confirmed"] [data-fill="time"]').textContent, /10:00–10:30/, "UTC shown in clinic time");
  assertNoCodeLeak(window, d, before);

  /* staff cancelled in between: the press shows the new decision and makes no file */
  answer = Object.assign({}, answer, { status: "cancelled", calendar_available: false });
  const got = catchDownload(window);
  d.getElementById("calendar-add").click();
  await H.until(() => visible(d, "cancelled"));
  assert.strictEqual(sent.length, 2);
  assert.strictEqual(sent[1].url, BASE + "/bookings/status");
  assert.strictEqual(got.blob, null, "no calendar file for a cancelled appointment");
  assertNoCodeLeak(window, d, before);
  window.close();
});

test("live: a reply outside the contract shape is not shown as a status", { skip }, async () => {
  const { document: d, window } = await H.load("status/index.html", "", {
    html: (h) => h.replace('<meta name="bkn-api-base" content="">', `<meta name="bkn-api-base" content="${BASE}">`)
  });
  window.fetch = () => Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve({ status: "booked" }) });
  enter(d, REF, CODE);
  await H.until(() => !d.querySelector("#status-form .fallback").hidden);
  assert.strictEqual(d.getElementById("status-result").hidden, true);
  window.close();
});
