/* validate.js — client-side checks for the booking and contact forms (th/en/lo messages via i18n.js).
   The site has no backend: these checks gate the LINE / WhatsApp hand-off (line.js), which opens the app with the
   choices filled in; nothing is sent or stored by the site.
   handoff(): booking request: service, route (referral only, T-214), day, time window, name, phone, consent.
   lead(): contact request: topic, name, phone or LINE ID, reply language, consent.
   No free-text field exists on the site (PDPA: no symptoms in forms), so none is checked or sent.
   Works in the browser (window.BKNValidate) and in Node tests (module.exports).
   Owner: Claude (frontend). Tasks: T-203, T-204. */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.BKNValidate = api;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var PHONE = /^\+?[0-9](?: ?[0-9]){8,14}$/;          // 9 to 15 digits, optional leading +
  var LANGS = ["th", "en", "lo"];
  /* contact topics shown on the page */
  var TOPICS = ["booking", "service-info", "vaccine", "checkup-package", "insurance-claim", "referral", "other"];
  var VISIT_MODES = ["hospital_in_person", "clinic_telemedicine"];
  /* services the clinic itself offers. Each one and its source page is listed in docs/sources/facts.md, section
     "Clinic services" (one source of truth; update that table before this list). Emergencies are not booked: they call 1669 */
  var SERVICES = ["general", "checkup", "vaccine", "consult", "anti-ageing", "telemedicine", "insurance-claim", "referral", "other"];
  /* T-214: in the LINE hand-off, the referral path needs an explicit route (travel to Khon Kaen, or video at the clinic) */
  var ROUTED_SERVICES = ["referral"];
  /* time windows inside opening hours 08.00–20.00: [start hour, end hour] */
  var WINDOWS = { morning: [8, 12], afternoon: [12, 16], evening: [16, 20] };
  /* T-219 round 7: the date picker and the LINE hand-off accept days up to 90 days ahead (both modes) */
  var MAX_DAYS_AHEAD = 90;
  var LINE_ID = /^@?[a-z0-9._-]{4,20}$/i;
  var NAME = /^[\p{L}\p{M}][\p{L}\p{M} .'’-]*$/u;

  var MESSAGES = {
    name_required: "กรุณากรอกชื่อ",
    name_too_long: "ชื่อยาวเกิน 60 ตัวอักษร",
    name_invalid: "ชื่อใช้ได้เฉพาะตัวอักษร เว้นวรรค และ . ' - ไม่เกิน 5 คำ",
    phone_invalid: "เบอร์โทรต้องเป็นตัวเลข 9–15 หลัก เช่น 0812345678",
    contact_required: "กรุณากรอกเบอร์โทรหรือ LINE ID อย่างน้อยหนึ่งช่อง",
    line_invalid: "LINE ID ใช้ได้เฉพาะตัวอักษรอังกฤษ ตัวเลข และ . - _ ยาว 4–20 ตัว (ขึ้นต้นด้วย @ ได้)",
    topic_required: "กรุณาเลือกเรื่องที่ต้องการติดต่อ",
    date_required: "กรุณาเลือกวันที่",
    date_past: "วันที่เลือกผ่านไปแล้ว กรุณาเลือกวันนี้หรือวันถัดไป",
    date_too_far: "กรุณาเลือกวันภายใน 90 วันนับจากวันนี้",
    window_required: "กรุณาเลือกช่วงเวลา",
    window_past: "ช่วงเวลานี้ของวันนี้ผ่านไปแล้ว กรุณาเลือกช่วงอื่นหรือวันอื่น",
    consent_required: "กรุณาติ๊กยินยอมก่อนส่ง",
    service_required: "กรุณาเลือกบริการ",
    visit_mode_required: "กรุณาเลือกวิธีพบแพทย์",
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
    /* a pasted name can hold a no-break space or a zero-width character: treat them as a space / nothing */
    var n = clean(typeof name === "string" ? name.replace(/[\u00a0\u2007\u202f]/g, " ").replace(/[\u200b\u200c\u200d\u2060\ufeff]/g, "") : name);
    if (!n) errors.name = "name_required";
    else if (n.length > 60) errors.name = "name_too_long";
    /* T-219 round 35: a name is letters (any script), spaces and . ' - only, at most 5 words, so the box cannot carry
       numbers or a long symptom sentence */
    else if (!NAME.test(n) || n.split(/\s+/).length > 5) errors.name = "name_invalid";
    return n;
  }

  function checkConsent(consent, errors) {
    if (consent !== true) errors.consent_pdpa = "consent_required";
  }

  /* Contact request (the visitor sends it themselves in LINE or WhatsApp). Returns { payload, errors }: payload holds
     only the checked fields, never free text; nothing is sent by the site. */
  function lead(input) {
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
      /* T-219 round 34: a LINE ID has a fixed format (4–20 of a-z 0-9 . - _, an @ in front allowed), so the box
         cannot carry a sentence such as a symptom */
      if (!LINE_ID.test(line)) errors.line_id = "line_invalid";
      payload.line_id = line;
    }
    var topic = clean(input.topic);
    if (TOPICS.indexOf(topic) < 0) errors.topic = "topic_required";
    else payload.topic = topic;
    /* T-219 round 7: language for the clinic's reply */
    var reply = clean(input.reply_language);
    if (reply) {
      if (LANGS.indexOf(reply) < 0) errors.reply_language = "language_invalid";
      else payload.reply_language = reply;
    }
    checkConsent(input.consent_pdpa, errors);
    return { payload: payload, errors: errors };
  }

  function ymd(d) {
    var m = d.getMonth() + 1, day = d.getDate();
    return d.getFullYear() + "-" + (m < 10 ? "0" : "") + m + "-" + (day < 10 ? "0" : "") + day;
  }

  /* Booking request: the visitor sends it themselves in LINE or WhatsApp (or reads it out on the phone).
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
    if (SERVICES.indexOf(service) < 0) errors.service_id = "service_required";   // shown in the service_id box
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
    PHONE: PHONE, LANGS: LANGS, TOPICS: TOPICS, VISIT_MODES: VISIT_MODES,
    SERVICES: SERVICES, ROUTED_SERVICES: ROUTED_SERVICES, WINDOWS: WINDOWS, MAX_DAYS_AHEAD: MAX_DAYS_AHEAD,
    serviceFromQuery: serviceFromQuery, normalizePhone: normalizePhone, ymd: ymd, handoff: handoff, lead: lead, message: message
  };
});
