/* validate.js — client-side checks that mirror docs/openapi.yaml v0.2 (BookingRequest, LeadRequest).
   The backend validates again; this only gives the visitor clear messages before sending (th/en/lo via i18n.js).
   Works in the browser (window.BKNValidate) and in Node tests (module.exports).
   Owner: Claude (frontend). Tasks: T-203, T-204. */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.BKNValidate = api;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var PHONE = /^\+?[0-9](?: ?[0-9]){8,14}$/;          // same pattern as components.schemas.Phone
  var LANGS = ["th", "en", "lo", "zh", "vi"];
  var TOPICS = ["booking", "checkup-package", "other"];
  var VISIT_MODES = ["hospital_in_person", "clinic_telemedicine"];
  var CONSENT_VERSION = "privacy-draft-v0";            // id of the privacy notice text on site/privacy/

  var MESSAGES = {
    name_required: "กรุณากรอกชื่อ",
    name_too_long: "ชื่อยาวเกิน 100 ตัวอักษร",
    phone_invalid: "เบอร์โทรต้องเป็นตัวเลข 9–15 หลัก เช่น 0812345678",
    contact_required: "กรุณากรอกเบอร์โทรหรือ LINE ID อย่างน้อยหนึ่งช่อง",
    line_too_long: "LINE ID ยาวเกิน 50 ตัวอักษร",
    topic_required: "กรุณาเลือกเรื่องที่ต้องการติดต่อ",
    message_too_long: "ข้อความยาวเกิน 1,000 ตัวอักษร",
    note_too_long: "หมายเหตุยาวเกิน 500 ตัวอักษร",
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
    payload.topic = topic;
    var message = clean(input.message);
    if (message) {
      if (message.length > 1000) errors.message = "message_too_long";
      payload.message = message;
    }
    if (sourcePath) payload.source_page = String(sourcePath).split(/[?#]/)[0];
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
    var note = clean(input.note);
    if (note) {
      if (note.length > 500) errors.note = "note_too_long";
      payload.note = note;
    }
    checkConsent(input.consent_pdpa, errors);
    payload.consent_pdpa = true;
    payload.consent_version = CONSENT_VERSION;
    return { payload: payload, errors: errors };
  }

  /* In the browser, i18n.js (window.BKNText) gives the message in the page language (T-207). */
  function message(code) {
    var T = typeof self !== "undefined" ? self.BKNText : null;
    if (T && T.has(code)) return T.t(code);
    return MESSAGES[code] || "ข้อมูลไม่ถูกต้อง";
  }

  return {
    PHONE: PHONE, LANGS: LANGS, TOPICS: TOPICS, VISIT_MODES: VISIT_MODES, CONSENT_VERSION: CONSENT_VERSION,
    normalizePhone: normalizePhone, lead: lead, booking: booking, message: message
  };
});
