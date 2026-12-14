/* validate.js — client-side checks for the booking and contact forms (th/en/lo messages via i18n.js).
   handoff(): the default LINE / phone request (no backend): service, route (referral only, T-214), day, time window,
   name, phone, consent.
   booking() / lead(): mirror docs/openapi.yaml v0.2 (BookingRequest, LeadRequest) for API mode; the backend validates again.
   No free-text field exists on the site any more (PDPA: no symptoms in forms), so none is checked or sent.
   Works in the browser (window.BKNValidate) and in Node tests (module.exports).
   Owner: Claude (frontend). Tasks: T-203, T-204. */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.BKNValidate = api;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var PHONE = /^\+?[0-9](?: ?[0-9]){8,14}$/;          // same pattern as components.schemas.Phone
  var LANGS = ["th", "en", "lo"];
  /* contact topics shown on the page; the API contract knows only booking / checkup-package / other */
  var TOPICS = ["booking", "service-info", "vaccine", "checkup-package", "insurance-claim", "referral", "other"];
  var API_TOPICS = ["booking", "checkup-package", "other"];
  var VISIT_MODES = ["hospital_in_person", "clinic_telemedicine"];
  var CONSENT_VERSION = "privacy-bkn-2026-12-13b";      // id of the privacy notice text on site/privacy/ (sent with consent)
  /* services the clinic itself offers. Sources (listed in site/DESIGN.md 5.4 and 12, and on the Savannakhet guide):
     the clinic's page on the Bangkok Hospital Khon Kaen website, bangkokhospital.com/th/khonkaen/content/1732869908-bkn,
     its fax-claim page .../content/1729064437-bkn, the clinic Facebook post of 5 May 2026 (consultation, anti-ageing)
     and its banner of 19 May 2026 (telemedicine). Emergencies are not booked: they call 1669 */
  var SERVICES = ["general", "checkup", "vaccine", "consult", "anti-ageing", "telemedicine", "insurance-claim", "referral", "other"];
  /* T-214: in the LINE hand-off, the referral path needs an explicit route (travel to Khon Kaen, or video at the clinic) */
  var ROUTED_SERVICES = ["referral"];
  /* time windows inside opening hours 08.00–20.00: [start hour, end hour] */
  var WINDOWS = { morning: [8, 12], afternoon: [12, 16], evening: [16, 20] };
  /* T-219 round 7: the date picker and the LINE hand-off accept days up to 90 days ahead (both modes) */
  var MAX_DAYS_AHEAD = 90;

  var MESSAGES = {
    name_required: "กรุณากรอกชื่อ",
    name_too_long: "ชื่อยาวเกิน 100 ตัวอักษร",
    phone_invalid: "เบอร์โทรต้องเป็นตัวเลข 9–15 หลัก เช่น 0812345678",
    contact_required: "กรุณากรอกเบอร์โทรหรือ LINE ID อย่างน้อยหนึ่งช่อง",
    line_too_long: "LINE ID ยาวเกิน 50 ตัวอักษร",
    topic_required: "กรุณาเลือกเรื่องที่ต้องการติดต่อ",
    date_required: "กรุณาเลือกวันที่",
    date_past: "วันที่ผ่านไปแล้ว กรุณาเลือกวันนี้หรือวันถัดไป",
    date_too_far: "กรุณาเลือกวันภายใน 90 วันนับจากวันนี้",
    window_required: "กรุณาเลือกช่วงเวลา",
    window_past: "ช่วงเวลานี้ของวันนี้ผ่านไปแล้ว กรุณาเลือกช่วงอื่นหรือวันอื่น",
    consent_required: "กรุณาติ๊กยินยอมก่อนส่ง",
    service_required: "กรุณาเลือกบริการ",
    visit_mode_required: "กรุณาเลือกวิธีพบแพทย์",
    slot_required: "กรุณาเลือกเวลา",
    language_invalid: "กรุณาเลือกภาษาที่ต้องการ"
  };

  function clean(value) {
    return typeof value === "string" ? value.trim() : "";
  }

  /* Accept what people really type (096-293-2888, 096 293 2888, (096) 2932888)
     and turn it into the contract's form: digits, optional leading +, no other marks. */
  function normalizePhone(value) {
    var v = clean(value).replace(/[\-().‐-―]/g, "").replace(/\s+/g, "");
    return v;
  }

  function checkName(name, errors) {
    var n = clean(name);
    if (!n) errors.name = "name_required";
    else if (n.length > 100) errors.name = "name_too_long";
    return n;
  }

  function checkConsent(consent, errors) {
    if (consent !== true) errors.consent_pdpa = "consent_required";
  }

  /* Returns { payload, errors }. payload is only safe to send when errors is empty.
     Empty optional fields are omitted, never sent as "" (contract v0.2). */
  function lead(input, sourcePath) {
    var errors = {};
    var payload = { name: checkName(input.name, errors) };
    var phone = normalizePhone(input.phone);
    var line = clean(input.line_id);
    if (!phone && !line) {
      errors.phone = "contact_required";
    }
    if (phone) {
      if (!PHONE.test(phone)) errors.phone = "phone_invalid";
      payload.phone = phone;
    }
    if (line) {
      if (line.length > 50) errors.line_id = "line_too_long";
      payload.line_id = line;
    }
    var topic = clean(input.topic);
    if (TOPICS.indexOf(topic) < 0) errors.topic = "topic_required";
    payload.topic = API_TOPICS.indexOf(topic) >= 0 ? topic : "other";
    if (sourcePath) payload.source_page = String(sourcePath).split(/[?#]/)[0];
    /* T-219 round 7: language for the clinic's reply (optional in POST /leads, api/app.py REPLY_LANGS) */
    var reply = clean(input.reply_language);
    if (reply) {
      if (LANGS.indexOf(reply) < 0) errors.reply_language = "language_invalid";
      else payload.reply_language = reply;
    }
    checkConsent(input.consent_pdpa, errors);
    payload.consent_pdpa = true;
    payload.consent_version = CONSENT_VERSION;
    return { payload: payload, errors: errors };
  }

  /* service: the Service object the visitor picked (needs visit_modes to decide if a mode is required). */
  function booking(input, service) {
    var errors = {};
    var payload = {};
    if (!service || !clean(service.id)) errors.service_id = "service_required";
    else payload.service_id = service.id;
    var modes = service && Array.isArray(service.visit_modes) ? service.visit_modes : [];
    if (modes.length) {
      if (modes.indexOf(input.visit_mode) < 0 || VISIT_MODES.indexOf(input.visit_mode) < 0) errors.visit_mode = "visit_mode_required";
      else payload.visit_mode = input.visit_mode;
    }
    if (!clean(input.slot_start)) errors.slot_start = "slot_required";
    else payload.slot_start = input.slot_start;
    payload.name = checkName(input.name, errors);
    var phone = normalizePhone(input.phone);
    if (!PHONE.test(phone)) errors.phone = "phone_invalid";
    payload.phone = phone;
    var lang = clean(input.preferred_language) || "th";
    if (LANGS.indexOf(lang) < 0) errors.preferred_language = "language_invalid";
    payload.preferred_language = lang;
    checkConsent(input.consent_pdpa, errors);
    payload.consent_pdpa = true;
    payload.consent_version = CONSENT_VERSION;
    return { payload: payload, errors: errors };
  }

  function ymd(d) {
    var m = d.getMonth() + 1, day = d.getDate();
    return d.getFullYear() + "-" + (m < 10 ? "0" : "") + m + "-" + (day < 10 ? "0" : "") + day;
  }

  /* Default mode: the request the visitor sends themselves in LINE (or reads out on the phone).
     input: { service, visit_mode (referral only), date (YYYY-MM-DD), window, name, phone, consent_pdpa }; now: Date (for tests).
     Returns { payload, errors }; payload never holds free text. */
  function handoff(input, now) {
    var errors = {};
    var payload = {};
    var base = now || new Date();
    var today = ymd(base);
    var last = ymd(new Date(base.getFullYear(), base.getMonth(), base.getDate() + MAX_DAYS_AHEAD));
    var hour = base.getHours();
    var service = clean(input.service);
    if (SERVICES.indexOf(service) < 0) errors.service_id = "service_required";   // same box as API mode
    else payload.service = service;
    if (ROUTED_SERVICES.indexOf(service) >= 0) {
      var mode = clean(input.visit_mode);
      if (VISIT_MODES.indexOf(mode) < 0) errors.visit_mode = "visit_mode_required";
      else payload.visit_mode = mode;
    }
    var date = clean(input.date);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) errors.date = "date_required";
    else if (date < today) errors.date = "date_past";
    else if (date > last) errors.date = "date_too_far";
    else payload.date = date;
    var win = clean(input.window);
    if (!WINDOWS[win]) errors.window = "window_required";
    else if (payload.date === today && hour >= WINDOWS[win][1]) errors.window = "window_past";
    else payload.window = win;
    payload.name = checkName(input.name, errors);
    var phone = normalizePhone(input.phone);
    if (!PHONE.test(phone)) errors.phone = "phone_invalid";
    payload.phone = phone;
    checkConsent(input.consent_pdpa, errors);
    return { payload: payload, errors: errors };
  }

  /* T-214: ?service=<id> in the page address. Only an exact id from the given list (default SERVICES) is returned;
     anything else gives "". The value is never shown or sent as typed: callers use it only to find a known radio. */
  function serviceFromQuery(search, list) {
    var ids = list || SERVICES, value = null;
    try { value = new URLSearchParams(String(search || "")).get("service"); } catch (e) { value = null; }
    return typeof value === "string" && ids.indexOf(value) >= 0 ? value : "";
  }

  /* In the browser, i18n.js (window.BKNText) gives the message in the page language (T-207). */
  function message(code) {
    var T = typeof self !== "undefined" ? self.BKNText : null;
    if (T && T.has(code)) return T.t(code);
    return MESSAGES[code] || "ข้อมูลไม่ถูกต้อง";
  }

  return {
    PHONE: PHONE, LANGS: LANGS, TOPICS: TOPICS, API_TOPICS: API_TOPICS, VISIT_MODES: VISIT_MODES,
    SERVICES: SERVICES, ROUTED_SERVICES: ROUTED_SERVICES, WINDOWS: WINDOWS, MAX_DAYS_AHEAD: MAX_DAYS_AHEAD, CONSENT_VERSION: CONSENT_VERSION,
    serviceFromQuery: serviceFromQuery, normalizePhone: normalizePhone, ymd: ymd, handoff: handoff, lead: lead, booking: booking, message: message
  };
});
