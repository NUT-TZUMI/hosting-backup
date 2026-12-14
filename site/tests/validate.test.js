/* Unit tests for site/assets/js/validate.js. Run: node --test site/tests/ */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const V = require("../assets/js/validate.js");

const okLead = { name: " ทดสอบ ", phone: "096-293-2888", topic: "other", consent_pdpa: true };

test("phone: what people type becomes the contract form", () => {
  assert.strictEqual(V.normalizePhone("096-293-2888"), "0962932888");
  assert.strictEqual(V.normalizePhone(" (096) 293 2888 "), "0962932888");
  assert.strictEqual(V.normalizePhone("+856 20 5555 5555"), "+8562055555555");
  for (const p of ["0962932888", "+8562055555555", "000000000"]) assert.ok(V.PHONE.test(p), p);
  for (const p of ["12345678", "0".repeat(16), "+++++++++", "abc0962932888"]) assert.ok(!V.PHONE.test(V.normalizePhone(p)), p);
});

test("lead: valid input gives only the checked fields, empty optional fields omitted, never free text", () => {
  const r = V.lead(Object.assign({ message: "ปวดหัว" }, okLead));
  assert.deepStrictEqual(r.errors, {});
  assert.deepStrictEqual(r.payload, { name: "ทดสอบ", phone: "0962932888", topic: "other" });
  assert.ok(!("line_id" in r.payload) && !("message" in r.payload));
});

test("lead: every page topic is accepted as it is; anything else is refused", () => {
  for (const t of V.TOPICS) {
    const r = V.lead(Object.assign({}, okLead, { topic: t }));
    assert.deepStrictEqual(r.errors, {}, t);
    assert.strictEqual(r.payload.topic, t, t);
  }
  assert.strictEqual(V.lead(Object.assign({}, okLead, { topic: "symptoms" })).errors.topic, "topic_required");
});

test("lead: needs name, a contact method, topic and consent", () => {
  const r = V.lead({ name: "  ", phone: "", line_id: " ", topic: "", consent_pdpa: false });
  assert.deepStrictEqual(Object.keys(r.errors).sort(), ["consent_pdpa", "name", "phone", "topic"]);
  assert.strictEqual(r.errors.phone, "contact_required");
  const lineOnly = V.lead({ name: "ก", line_id: "abcd", topic: "booking", consent_pdpa: true });
  assert.deepStrictEqual(lineOnly.errors, {});
  assert.ok(!("phone" in lineOnly.payload));
});

test("lead: length limits", () => {
  const r = V.lead(Object.assign({}, okLead, { name: "ก".repeat(61), line_id: "y".repeat(51) }));
  assert.deepStrictEqual(Object.keys(r.errors).sort(), ["line_id", "name"]);
});

test("lead: LINE ID takes only the LINE ID format, so it cannot carry a sentence (round 34)", () => {
  for (const id of ["abcd", "@bknmuk", "Nut.Payakorn_01", "a-b-c-d", "x".repeat(20)]) {
    const r = V.lead(Object.assign({}, okLead, { line_id: id }));
    assert.ok(!("line_id" in r.errors), id);
    assert.strictEqual(r.payload.line_id, id);
  }
  for (const id of ["ปวดท้องมาก ถ่ายเป็นเลือด 3 วัน", "abc", "x".repeat(21), "my line id", "line@id", "ໄລນ໌ໄອດີ", "a/b/c/d"]) {
    assert.strictEqual(V.lead(Object.assign({}, okLead, { line_id: id })).errors.line_id, "line_invalid", id);
  }
});

/* ---------- LINE / WhatsApp hand-off (the only way a request leaves the page) ---------- */
const NOW = new Date(2030, 0, 7, 13, 30);                 // 7 Jan 2030, 13:30 local
const okHandoff = { service: "checkup", date: "2030-01-08", window: "morning", name: " ทดสอบ ", phone: "081-234-5678", consent_pdpa: true };

test("handoff: valid request gives only fixed choices, name and phone", () => {
  const r = V.handoff(Object.assign({ note: "ปวดท้อง" }, okHandoff), NOW);
  assert.deepStrictEqual(r.errors, {});
  assert.deepStrictEqual(r.payload, { service: "checkup", date: "2030-01-08", window: "morning", name: "ทดสอบ", phone: "0812345678" });
});

test("handoff: needs service, day, window, name, phone and consent", () => {
  const r = V.handoff({ service: "", date: "", window: "", name: "", phone: "", consent_pdpa: false }, NOW);
  assert.deepStrictEqual(Object.keys(r.errors).sort(), ["consent_pdpa", "date", "name", "phone", "service_id", "window"]);
  assert.strictEqual(V.handoff(Object.assign({}, okHandoff, { service: "emergency" }), NOW).errors.service_id, "service_required");
});

test("handoff: today or later, and today's window must not be over", () => {
  assert.strictEqual(V.handoff(Object.assign({}, okHandoff, { date: "2030-01-06" }), NOW).errors.date, "date_past");
  assert.strictEqual(V.handoff(Object.assign({}, okHandoff, { date: "2030-01-07", window: "morning" }), NOW).errors.window, "window_past");
  assert.deepStrictEqual(V.handoff(Object.assign({}, okHandoff, { date: "2030-01-07", window: "afternoon" }), NOW).errors, {});
  assert.deepStrictEqual(V.handoff(Object.assign({}, okHandoff, { date: "2030-01-07", window: "evening" }), NOW).errors, {});
});

test("handoff: windows stay inside opening hours 08.00–20.00", () => {
  for (const [start, end] of Object.values(V.WINDOWS)) assert.ok(start >= 8 && end <= 20 && start < end);
  assert.ok(V.SERVICES.includes("telemedicine") && !V.SERVICES.includes("emergency"));
});

test("every error code has a Thai message", () => {
  for (const code of ["name_required", "phone_invalid", "contact_required", "topic_required", "consent_required",
    "service_required", "visit_mode_required", "line_invalid", "name_invalid", "language_invalid", "name_too_long",
    "date_required", "date_past", "window_required", "window_past"]) {
    assert.notStrictEqual(V.message(code), "ข้อมูลไม่ถูกต้อง", code);
  }
});

/* ---------------- T-214: ?service= whitelist and the referral route ---------------- */

test("serviceFromQuery: only an exact known id comes back, anything else is ignored", () => {
  assert.strictEqual(V.serviceFromQuery("?service=vaccine"), "vaccine");
  assert.strictEqual(V.serviceFromQuery("service=referral&x=1"), "referral");
  for (const q of ["", "?", "?service=", "?service=VACCINE", "?service=vaccine%20", "?service=%3Cscript%3E",
                   "?service=__proto__", "?service=toString", "?srv=vaccine", null, undefined]) {
    assert.strictEqual(V.serviceFromQuery(q), "", String(q));
  }
  assert.strictEqual(V.serviceFromQuery("?service=x-test", ["x-test"]), "x-test", "a list can be given");
});

test("handoff: referral needs an explicit route; other services ignore it", () => {
  const now = new Date(2026, 11, 13, 9, 0);
  const base = { date: "2026-12-14", window: "morning", name: "ก", phone: "0812345678", consent_pdpa: true };
  assert.deepStrictEqual(V.ROUTED_SERVICES, ["referral"]);
  const none = V.handoff(Object.assign({ service: "referral" }, base), now);
  assert.deepStrictEqual(Object.keys(none.errors), ["visit_mode"]);
  assert.strictEqual(none.errors.visit_mode, "visit_mode_required");
  assert.strictEqual(V.handoff(Object.assign({ service: "referral", visit_mode: "teams" }, base), now).errors.visit_mode, "visit_mode_required");
  for (const m of V.VISIT_MODES) {
    const ok = V.handoff(Object.assign({ service: "referral", visit_mode: m }, base), now);
    assert.deepStrictEqual(ok.errors, {}, m);
    assert.strictEqual(ok.payload.visit_mode, m);
  }
  const plain = V.handoff(Object.assign({ service: "vaccine", visit_mode: "hospital_in_person" }, base), now);
  assert.deepStrictEqual(plain.errors, {});
  assert.ok(!("visit_mode" in plain.payload), "a route is only kept for the referral path");
});

test("name: letters, spaces and . ' - only, at most 5 words and 60 characters (round 35)", () => {
  for (const name of ["ทดสอบ ระบบ", "นางสาว สมใจ ใจดี", "ທ້າວ ສົມສັກ ພົມມະວົງ", "Mary-Jane O'Neil", "Dr. John Paul Smith Jr.", "ก".repeat(60)]) {
    assert.ok(!("name" in V.lead(Object.assign({}, okLead, { name })).errors), name);
    assert.ok(!("name" in V.handoff(Object.assign({}, okHandoff, { name }), NOW).errors), name);
  }
  const bad = ["ปวดท้องถ่ายเป็นเลือด 3 วัน ไข้ 39.5 องศา กินยา paracetamol แล้วไม่ดีขึ้น", "สมชาย 0812345678",
               "a b c d e f", "ปวดท้อง, ไข้สูง", "<b>x</b>", "- dash first", "ก".repeat(61)];
  for (const name of bad) {
    const code = V.lead(Object.assign({}, okLead, { name })).errors.name;
    assert.ok(code === "name_invalid" || code === "name_too_long", name);
    assert.ok("name" in V.handoff(Object.assign({}, okHandoff, { name }), NOW).errors, name);
  }
});

test("name: a pasted no-break or zero-width space does not make a real name fail", () => {
  for (const name of ["สมชาย\u00a0ใจดี", "สม\u200bชาย ใจดี", "\ufeffJohn Smith"]) {
    assert.ok(!("name" in V.lead(Object.assign({}, okLead, { name })).errors), name);
  }
});
