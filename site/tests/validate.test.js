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

test("lead: valid input gives a clean payload, empty optional fields omitted, never free text", () => {
  const r = V.lead(Object.assign({ message: "ปวดหัว" }, okLead), "/site/contact/?topic=booking#x");
  assert.deepStrictEqual(r.errors, {});
  assert.deepStrictEqual(r.payload, {
    name: "ทดสอบ", phone: "0962932888", topic: "other", source_page: "/site/contact/",
    consent_pdpa: true, consent_version: V.CONSENT_VERSION
  });
  assert.ok(!("line_id" in r.payload) && !("message" in r.payload));
});

test("lead: page topics are accepted; ones the API does not know go as 'other'", () => {
  for (const t of V.TOPICS) {
    const r = V.lead(Object.assign({}, okLead, { topic: t }));
    assert.deepStrictEqual(r.errors, {}, t);
    assert.strictEqual(r.payload.topic, V.API_TOPICS.includes(t) ? t : "other", t);
  }
  assert.strictEqual(V.lead(Object.assign({}, okLead, { topic: "symptoms" })).errors.topic, "topic_required");
});

test("lead: needs name, a contact method, topic and consent", () => {
  const r = V.lead({ name: "  ", phone: "", line_id: " ", topic: "", consent_pdpa: false });
  assert.deepStrictEqual(Object.keys(r.errors).sort(), ["consent_pdpa", "name", "phone", "topic"]);
  assert.strictEqual(r.errors.phone, "contact_required");
  const lineOnly = V.lead({ name: "ก", line_id: "abc", topic: "booking", consent_pdpa: true });
  assert.deepStrictEqual(lineOnly.errors, {});
  assert.ok(!("phone" in lineOnly.payload));
});

test("lead: length limits", () => {
  const r = V.lead(Object.assign({}, okLead, { name: "ก".repeat(101), line_id: "y".repeat(51) }));
  assert.deepStrictEqual(Object.keys(r.errors).sort(), ["line_id", "name"]);
});

const plain = { id: "mock-general", bookable_online: true };
const routed = { id: "mock-specialist", bookable_online: true, visit_modes: ["clinic_telemedicine", "hospital_in_person"] };
const okBooking = { slot_start: "2030-01-07T09:00:00+07:00", name: "ทดสอบ", phone: "0812345678", consent_pdpa: true };

test("booking: plain service needs no visit_mode and never sends one (nor a note)", () => {
  const r = V.booking(Object.assign({ visit_mode: "clinic_telemedicine", note: "ไอ" }, okBooking), plain);
  assert.deepStrictEqual(r.errors, {});
  assert.ok(!("visit_mode" in r.payload) && !("note" in r.payload));
  assert.strictEqual(r.payload.preferred_language, "th");
  assert.strictEqual(r.payload.consent_version, "privacy-bkn-2026-12-13b");
});

test("booking: routed service requires a supported visit_mode", () => {
  assert.strictEqual(V.booking(okBooking, routed).errors.visit_mode, "visit_mode_required");
  assert.strictEqual(V.booking(Object.assign({ visit_mode: "home_visit" }, okBooking), routed).errors.visit_mode, "visit_mode_required");
  const r = V.booking(Object.assign({ visit_mode: "hospital_in_person" }, okBooking), routed);
  assert.deepStrictEqual(r.errors, {});
  assert.strictEqual(r.payload.visit_mode, "hospital_in_person");
});

test("booking: missing pieces are reported field by field", () => {
  const r = V.booking({ name: "", phone: "12", preferred_language: "fr", consent_pdpa: false }, null);
  assert.deepStrictEqual(Object.keys(r.errors).sort(),
    ["consent_pdpa", "name", "phone", "preferred_language", "service_id", "slot_start"]);
});

/* ---------- default LINE hand-off ---------- */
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
    "service_required", "visit_mode_required", "slot_required", "line_too_long", "language_invalid", "name_too_long",
    "date_required", "date_past", "window_required", "window_past"]) {
    assert.notStrictEqual(V.message(code), "ข้อมูลไม่ถูกต้อง", code);
  }
});

/* ---------------- T-214: ?service= whitelist and the referral route ---------------- */

test("serviceFromQuery: only an exact known id comes back, anything else is ignored", () => {
  assert.strictEqual(V.serviceFromQuery("?service=vaccine"), "vaccine");
  assert.strictEqual(V.serviceFromQuery("service=referral&x=1"), "referral");
  for (const q of ["", "?", "?service=", "?service=VACCINE", "?service=vaccine%20", "?service=%3Cscript%3E",
                   "?service=mock-general", "?service=__proto__", "?service=toString", "?srv=vaccine", null, undefined]) {
    assert.strictEqual(V.serviceFromQuery(q), "", String(q));
  }
  assert.strictEqual(V.serviceFromQuery("?service=mock-general", ["mock-general"]), "mock-general", "API list can be given");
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
