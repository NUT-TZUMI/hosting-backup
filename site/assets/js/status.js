/* status.js — the private appointment status page (T-215). Built against the PROPOSED contract v0.3 (Codex PR #20/#21):
   POST /bookings/status with exactly { reference, tracking_code } in the JSON body → BookingProgress
   { status, received_at, updated_at, slot_start, slot_end, visit_mode?, calendar_available }.
   Rules kept here:
   - The private code is typed or pasted into the form and sent only in the POST body. It never goes into the address,
     query string, fragment, page title, history, localStorage/sessionStorage, cookies or analytics. The inputs have no
     name attribute and the form is POST, so even a native submit cannot put it in a URL.
   - Default ("off" in api.js, no backend): the form is removed and the page offers the staff routes (phone, LINE, WhatsApp, 1669).
     No fake status. Mock answers only on file:/localhost with ?mock=<scenario> (see site/mock/README.md).
   - "Add to calendar" only for status confirmed with calendar_available true. Every press asks the API again first
     (current confirmation and a future start), then builds a generic .ics in the browser: clinic name, address and the
     time window only. No code, reference, service, route, name or medical detail.
   Owner: Claude (frontend). */
(function (root) {
  "use strict";
  var doc = root.document;
  var API = root.BKNApi, F = root.BKNForms, T = root.BKNText;
  var form = doc.getElementById("status-form");
  if (!form || !API) return;

  var LANG = T ? T.lang : "th";
  var apiMode = !!API.enabled;
  var el = function (id) { return doc.getElementById(id); };

  var TEXT = {
    th: {
      reference_invalid: "เลขอ้างอิงต้องเป็นแบบ BKN- ตามด้วยตัวอักษรหรือตัวเลข 5 ตัว เช่น BKN-7Q4K2",
      code_invalid: "รหัสส่วนตัวต้องมี 26 ตัว (A–Z และเลข 2–7) วางทั้งชุดได้ เว้นวรรคหรือขีดไม่เป็นไร",
      checking: "กำลังตรวจ…",
      calendar_busy: "กำลังเตรียมไฟล์…",
      window: "{date} เวลา {start}–{end} น.",
      stamp: "{date} เวลา {time} น.",
      calendar_title: "นัดหมาย คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร",
      calendar_location: "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร 35 ถนนพิทักษ์พนมเขต ต.เมืองมุกดาหาร อ.เมืองมุกดาหาร จ.มุกดาหาร 49000",
      calendar_note: "สอบถามหรือเลื่อนนัด โทร 096-293-2888 LINE @bknmuk หรือ WhatsApp (เปิดทุกวัน 08.00–20.00 น.) ฉุกเฉินโทร 1669"
    },
    en: {
      reference_invalid: "The reference number starts with BKN- followed by 5 letters or digits, for example BKN-7Q4K2.",
      code_invalid: "The private code has 26 characters (A–Z and digits 2–7). You can paste it whole; spaces and dashes are fine.",
      checking: "Checking…",
      calendar_busy: "Preparing the file…",
      window: "{date}, {start}–{end} (Thailand time)",
      stamp: "{date} at {time}",
      calendar_title: "Appointment at Bangkok Khon Kaen Clinic, Mukdahan Branch",
      calendar_location: "Bangkok Khon Kaen Clinic, Mukdahan Branch, 35 Phithak Phanom Khet Road, Mueang Mukdahan, Mukdahan 49000, Thailand",
      calendar_note: "To ask about or change the appointment, call +66 96 293 2888, message LINE @bknmuk or WhatsApp (open every day, 08:00–20:00). Emergency in Thailand: 1669."
    },
    lo: {
      reference_invalid: "ເລກອ້າງອີງເລີ່ມດ້ວຍ BKN- ຕາມດ້ວຍຕົວອັກສອນ ຫຼື ຕົວເລກ 5 ໂຕ ເຊັ່ນ BKN-7Q4K2",
      code_invalid: "ລະຫັດສ່ວນຕົວມີ 26 ໂຕ (A–Z ແລະ ເລກ 2–7) ວາງທັງຊຸດໄດ້ ມີຍະຫວ່າງ ຫຼື ຂີດກໍບໍ່ເປັນຫຍັງ",
      checking: "ກຳລັງກວດ…",
      calendar_busy: "ກຳລັງກຽມໄຟລ໌…",
      window: "{date} ເວລາ {start}–{end} ໂມງ (ເວລາດຽວກັບລາວ)",
      stamp: "{date} ເວລາ {time} ໂມງ",
      calendar_title: "ນັດໝາຍ คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร",
      calendar_location: "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร 35 ຖະໜົນພິທັກພະນົມເຂດ ເມືອງມຸກດາຫານ ແຂວງມຸກດາຫານ 49000 ປະເທດໄທ",
      calendar_note: "ສອບຖາມ ຫຼື ເລື່ອນນັດ ໂທ +66 96 293 2888 LINE @bknmuk ຫຼື WhatsApp (ເປີດທຸກມື້ 08:00–20:00 ໂມງ) ສຸກເສີນໃນປະເທດໄທ ໂທ 1669"
    }
  };
  var S = TEXT[LANG] || TEXT.th;
  function fill(s, vars) {
    Object.keys(vars).forEach(function (k) { s = s.split("{" + k + "}").join(vars[k]); });
    return s;
  }

  /* ---------- keep only the parts of the page for this mode ---------- */
  doc.querySelectorAll("[data-mode]").forEach(function (node) {
    if (node.getAttribute("data-mode") !== (apiMode ? "api" : "off")) node.parentNode.removeChild(node);
  });
  if (!apiMode) return;                       // static mode: the page shows phone, LINE, WhatsApp and 1669 only
  form.hidden = false;

  /* ---------- talking to the API (same rules as api.js: live only with a real https base, mock only locally) ---------- */
  function liveBase() {
    var meta = doc.querySelector('meta[name="bkn-api-base"]');
    var value = typeof root.BKN_API_BASE === "string" && root.BKN_API_BASE.trim() ? root.BKN_API_BASE
      : (meta && meta.getAttribute("content") || "");
    value = String(value).trim();
    return /^https:\/\/[^\s]+$/i.test(value) ? value.replace(/\/$/, "") : "";
  }
  var BASE = API.mode === "live" ? liveBase() : "";
  var scenario = API.isMock ? new URLSearchParams(root.location.search).get("mock") : null;
  var MOCK_BASE = (function () {
    var s = doc.querySelector('script[src$="assets/js/status.js"]');
    return new URL("../../mock/", s ? s.src : root.location.href).href;
  })();
  var MOCKS = {
    "1": [200, "status-confirmed.json"], confirmed: [200, "status-confirmed.json"],
    pending: [200, "status-pending.json"], cancelled: [200, "status-cancelled.json"],
    notfound: [404, "status-not-found.json"], "404": [404, "status-not-found.json"],
    "429": [429, "error-rate-limited.json"], "500": [500, "error-server.json"]
  };

  function fail(status, body) { return new API.ApiError(status, body); }

  function mockStatus() {
    if (scenario === "offline" || !(scenario in MOCKS)) return Promise.reject(fail(0, null));
    var m = MOCKS[scenario];
    /* the mock files are read with a plain GET; the private code is not part of that request */
    return fetch(MOCK_BASE + m[1], { headers: { Accept: "application/json" } }).then(function (r) {
      return r.json();
    }).then(function (body) {
      return new Promise(function (resolve, reject) {
        setTimeout(function () { if (m[0] === 200) resolve(body); else reject(fail(m[0], body)); }, 300);
      });
    }, function () { throw fail(0, null); });
  }

  function liveStatus(access) {
    if (!BASE) return Promise.reject(fail(0, null));
    var ctrl = typeof AbortController === "function" ? new AbortController() : null;
    var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, 15000) : null;
    return fetch(BASE + "/bookings/status", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json", "Accept-Language": LANG },
      body: JSON.stringify({ reference: access.reference, tracking_code: access.tracking_code }),
      credentials: "omit",
      cache: "no-store",
      referrerPolicy: "no-referrer",
      signal: ctrl ? ctrl.signal : undefined
    }).then(function (r) {
      return r.json().catch(function () { return null; }).then(function (data) {
        if (r.ok) return data;
        throw fail(r.status, data);
      });
    }, function () {
      throw fail(0, null);
    }).finally(function () { if (timer) clearTimeout(timer); });
  }

  function getStatus(access) { return API.isMock ? mockStatus() : liveStatus(access); }

  /* A reply is used only if it has exactly the documented shape; anything else counts as "system not working". */
  var STATES = ["pending", "confirmed", "cancelled"];
  function valid(p) {
    return !!p && typeof p === "object" && STATES.indexOf(p.status) >= 0 && typeof p.calendar_available === "boolean"
      && [p.slot_start, p.slot_end, p.received_at, p.updated_at].every(function (v) { return typeof v === "string" && !isNaN(Date.parse(v)); });
  }

  /* ---------- reading the form ---------- */
  var refInput = el("st-reference"), codeInput = el("st-code"), button = el("st-submit");
  var buttonLabel = button.textContent;
  function normalise() {
    return {
      reference: refInput.value.trim().toUpperCase().replace(/\s+/g, ""),
      tracking_code: codeInput.value.toUpperCase().replace(/[\s-]+/g, "")
    };
  }
  function check(access) {
    var errors = {};
    if (!/^BKN-[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{5}$/.test(access.reference)) errors.reference = S.reference_invalid;
    if (!/^[A-Z2-7]{26}$/.test(access.tracking_code)) errors.tracking_code = S.code_invalid;
    return errors;
  }

  /* ---------- showing a result ---------- */
  var result = el("status-result");
  var current = null;                          // last valid reply and the access it came from, kept in memory only

  /* Clinic time (Asia/Bangkok, +07:00, the same clock as Laos) from any ISO time with an offset */
  function clinic(iso) {
    var d = new Date(Date.parse(iso) + 7 * 3600 * 1000);
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    return { day: d.getUTCFullYear() + "-" + pad(d.getUTCMonth() + 1) + "-" + pad(d.getUTCDate()), time: pad(d.getUTCHours()) + ":" + pad(d.getUTCMinutes()) };
  }
  function dayText(day) { return T ? T.date(day) : day; }
  function windowText(p) {
    var a = clinic(p.slot_start), b = clinic(p.slot_end);
    return fill(S.window, { date: dayText(a.day), start: a.time, end: b.time });
  }
  function stampText(iso) {
    var a = clinic(iso);
    return fill(S.stamp, { date: dayText(a.day), time: a.time });
  }

  function hideResult() {
    result.hidden = true;
    result.querySelectorAll("[data-state]").forEach(function (b) { b.hidden = true; });
  }

  function show(state, p) {
    hideResult();
    var box = result.querySelector('[data-state="' + state + '"]');
    if (!box) return;
    if (p) {
      var put = function (key, text) {
        var dd = box.querySelector('[data-fill="' + key + '"]');
        if (!dd) return;
        dd.textContent = text || "";
        var dt = dd.previousElementSibling;
        dd.hidden = !text;
        if (dt && dt.tagName === "DT") dt.hidden = !text;
      };
      put("time", windowText(p));
      put("mode", p.visit_mode && T && T.has("mode_" + p.visit_mode) ? T.t("mode_" + p.visit_mode) : "");
      put("received", stampText(p.received_at));
      put("updated", stampText(p.updated_at));
    }
    var cal = box.querySelector(".calendar-add");
    if (cal) cal.hidden = !(p && p.status === "confirmed" && p.calendar_available === true);
    box.hidden = false;
    result.hidden = false;
    box.querySelectorAll(".m-check-draw").forEach(function (c) { c.classList.remove("is-in"); void c.offsetWidth; c.classList.add("is-in"); });
    var title = box.querySelector("h2");
    if (title) title.focus();
  }

  function handleError(e) {
    if (e && e.status === 404) { current = null; show("notfound"); return; }
    if (e && e.status === 429) {
      el("st-rate").hidden = false;
      F.pause(button, 60, buttonLabel);
      return;
    }
    if (e && e.status === 400) { F.showErrors(form, { tracking_code: S.code_invalid }, true); return; }
    F.showFallback(form, true);
  }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    F.clearErrors(form);
    F.showFallback(form, false);
    el("st-rate").hidden = true;
    var access = normalise();
    if (F.showErrors(form, check(access), true)) return;
    hideResult();
    current = null;
    F.busy(button, true, buttonLabel);
    button.textContent = S.checking;
    getStatus(access).then(function (p) {
      F.busy(button, false, buttonLabel);
      if (!valid(p)) return handleError(fail(0, null));
      current = { access: access, progress: p };
      show(p.status, p);
    }, function (e) {
      F.busy(button, false, buttonLabel);
      handleError(e);
    });
  });

  /* ---------- add to calendar: explicit press, fresh check, generic file ---------- */
  function utc(iso) {
    return new Date(Date.parse(iso)).toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
  }
  function esc(text) {
    return String(text).replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\r?\n/g, "\\n");
  }
  /* RFC 5545 §3.1: lines longer than 75 octets are folded (CRLF + space), never inside a UTF-8 character */
  function fold(line) {
    var out = [], cur = "", size = 0, limit = 75;
    Array.from(line).forEach(function (ch) {
      var cp = ch.codePointAt(0), n = cp < 0x80 ? 1 : cp < 0x800 ? 2 : cp < 0x10000 ? 3 : 4;
      if (size + n > limit) { out.push(cur); cur = " "; size = 1; }
      cur += ch; size += n;
    });
    out.push(cur);
    return out.join("\r\n");
  }
  function buildIcs(p) {
    var lines = [
      "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//BKN Mukdahan//Appointment status page//" + LANG.toUpperCase(),
      "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
      "BEGIN:VEVENT",
      "UID:appointment-" + utc(p.slot_start) + "@bkn-mukdahan.invalid",
      "DTSTAMP:" + utc(new Date().toISOString()),
      "DTSTART:" + utc(p.slot_start),
      "DTEND:" + utc(p.slot_end),
      "SUMMARY:" + esc(S.calendar_title),
      "LOCATION:" + esc(S.calendar_location),
      "DESCRIPTION:" + esc(S.calendar_note),
      "STATUS:CONFIRMED", "TRANSP:OPAQUE", "CLASS:PRIVATE",
      "END:VEVENT", "END:VCALENDAR"
    ];
    return lines.map(fold).join("\r\n") + "\r\n";
  }
  function download(text) {
    var blob = new Blob([text], { type: "text/calendar;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = doc.createElement("a");
    a.href = url;
    a.download = "appointment-bkn-mukdahan.ics";
    a.hidden = true;
    doc.body.appendChild(a);
    a.click();
    doc.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 10000);
  }

  result.addEventListener("click", function (ev) {
    var btn = ev.target.closest(".calendar-add");
    if (!btn || !current) return;
    var label = btn.getAttribute("data-label") || btn.textContent;
    btn.setAttribute("data-label", label);
    btn.disabled = true;
    btn.textContent = S.calendar_busy;
    var access = current.access;
    getStatus(access).then(function (p) {
      btn.disabled = false;
      btn.textContent = label;
      if (!valid(p)) return handleError(fail(0, null));
      current = { access: access, progress: p };
      if (p.status === "confirmed" && p.calendar_available === true && Date.parse(p.slot_start) > Date.now()) {
        download(buildIcs(p));
        var done = result.querySelector('[data-state="confirmed"] .calendar-done');
        if (done) done.hidden = false;
      } else {
        show(p.status, p);                   // changed since the last check: show the new decision, no file
      }
    }, function (e) {
      btn.disabled = false;
      btn.textContent = label;
      handleError(e);
    });
  });

  root.BKNStatus = { buildIcs: buildIcs };    // for tests: the file text has no code, reference or personal data
})(window);
