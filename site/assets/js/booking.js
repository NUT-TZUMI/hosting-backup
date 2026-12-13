/* booking.js — booking flow (T-203): service → route (if any) → date and time → details + consent → reference.
   GET /services, GET /slots, POST /bookings via api.js (contract v0.2). A booking is always shown as pending.
   Owner: Claude (frontend). */
(function () {
  "use strict";
  var V = window.BKNValidate, API = window.BKNApi, F = window.BKNForms;
  var form = document.getElementById("booking-form");
  if (!form) return;

  var MODES = {
    clinic_telemedicine: { title: "พบแพทย์เฉพาะทางผ่านวิดีโอ ที่คลินิกมุกดาหาร", desc: "มาที่คลินิก แล้วคุยกับแพทย์ของโรงพยาบาลกรุงเทพขอนแก่นทาง Microsoft Teams" },
    hospital_in_person: { title: "ไปพบแพทย์ที่โรงพยาบาลกรุงเทพขอนแก่น", desc: "เดินทางไปจังหวัดขอนแก่นด้วยตนเอง" }
  };
  var button = form.querySelector('button[type="submit"]');
  var label = button.textContent;
  var el = function (id) { return document.getElementById(id); };
  var stepMode = el("step-mode"), stepTime = el("step-time"), stepDetails = el("step-details");
  var serviceList = el("service-list"), modeList = el("mode-list"), slotList = el("slot-list");
  var slotNote = el("slot-note"), dateInput = el("booking-date"), rate = form.querySelector(".rate-limit");
  var services = [], chosen = null, slotReq = 0;

  if (API.isMock) el("mock-banner").hidden = false;

  function ymd(d) {
    var m = d.getMonth() + 1, day = d.getDate();
    return d.getFullYear() + "-" + (m < 10 ? "0" : "") + m + "-" + (day < 10 ? "0" : "") + day;
  }
  var today = new Date();
  dateInput.min = ymd(today);
  dateInput.value = ymd(new Date(today.getFullYear(), today.getMonth(), today.getDate() + 1));

  function thaiDate(isoDay) {
    var p = isoDay.split("-");
    var d = new Date(+p[0], +p[1] - 1, +p[2]);
    try { return d.toLocaleDateString("th-TH", { weekday: "long", day: "numeric", month: "long", year: "numeric" }); }
    catch (e) { return isoDay; }
  }

  function choice(name, value, title, desc, id) {
    var lab = document.createElement("label");
    lab.className = "choice";
    var input = document.createElement("input");
    input.type = "radio"; input.name = name; input.value = value; input.id = id;
    var t = document.createElement("span"); t.className = "choice__title"; t.textContent = title;
    lab.appendChild(input); lab.appendChild(t);
    if (desc) { var s = document.createElement("span"); s.className = "choice__desc"; s.textContent = desc; lab.appendChild(s); }
    return lab;
  }

  function showFallback(on) { F.showFallback(form, on); }

  /* ---------- step 1: services ---------- */
  API.services().then(function (list) {
    services = list || [];
    serviceList.textContent = "";
    var bookable = services.filter(function (s) { return s.bookable_online; });
    bookable.forEach(function (s, i) {
      serviceList.appendChild(choice("service_id", s.id, s.name, s.description || "", "svc-" + i));
    });
    var phoneOnly = services.filter(function (s) { return !s.bookable_online; });
    if (phoneOnly.length) {
      var p = el("phone-only");
      p.hidden = false;
      p.querySelector("span").textContent = phoneOnly.map(function (s) { return s.name; }).join(", ");
    }
    if (!bookable.length) { el("no-online").hidden = false; }
  }).catch(function () {
    serviceList.textContent = "";
    showFallback(true);
  });

  serviceList.addEventListener("change", function (ev) {
    chosen = services.filter(function (s) { return s.id === ev.target.value; })[0] || null;
    modeList.textContent = "";
    var modes = chosen && Array.isArray(chosen.visit_modes) ? chosen.visit_modes.filter(function (m) { return MODES[m]; }) : [];
    modes.forEach(function (m, i) { modeList.appendChild(choice("visit_mode", m, MODES[m].title, MODES[m].desc, "mode-" + i)); });
    stepMode.hidden = !modes.length;
    stepTime.hidden = false;
    stepDetails.hidden = false;
    loadSlots();
  });

  /* ---------- step 3: slots ---------- */
  function loadSlots(message) {
    if (!chosen || !dateInput.value) return;
    var req = ++slotReq;
    slotList.textContent = "";
    slotNote.hidden = true;
    el("slot-loading").hidden = false;
    API.slots(chosen.id, dateInput.value).then(function (slots) {
      if (req !== slotReq) return;                       // a newer date was picked meanwhile
      el("slot-loading").hidden = true;
      var any = false;
      (slots || []).forEach(function (s, i) {
        var li = document.createElement("li");
        var lab = document.createElement("label");
        lab.className = "slot";
        var input = document.createElement("input");
        input.type = "radio"; input.name = "slot_start"; input.value = s.start; input.id = "slot-" + i;
        input.disabled = !s.available;
        var span = document.createElement("span");
        span.textContent = s.start.slice(11, 16) + (s.available ? "" : " เต็ม");
        lab.appendChild(input); lab.appendChild(span); li.appendChild(lab); slotList.appendChild(li);
        if (s.available) any = true;
      });
      if (!any) slotNote.hidden = false;                 // contract: offer a staff callback, never invent a slot
      if (message) {
        var errs = {}; errs.slot_start = message;
        F.showErrors(form, errs, true);
      }
    }).catch(function () {
      if (req !== slotReq) return;
      el("slot-loading").hidden = true;
      showFallback(true);
    });
  }
  dateInput.addEventListener("change", function () { loadSlots(); });

  /* ---------- submit ---------- */
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    showFallback(false);
    if (rate) rate.hidden = true;
    var slot = form.querySelector('input[name="slot_start"]:checked');
    var mode = form.querySelector('input[name="visit_mode"]:checked');
    var checked = V.booking({
      visit_mode: mode ? mode.value : "",
      slot_start: slot ? slot.value : "",
      name: form.elements.name.value,
      phone: form.elements.phone.value,
      preferred_language: form.elements.preferred_language.value,
      note: form.elements.note.value,
      consent_pdpa: form.elements.consent_pdpa.checked
    }, chosen);
    if (F.showErrors(form, checked.errors)) return;
    F.clearErrors(form);
    F.busy(button, true, label);
    API.createBooking(checked.payload).then(function (b) {
      el("done-ref").textContent = b.reference;
      el("done-service").textContent = chosen.name;
      el("done-time").textContent = thaiDate(b.slot_start.slice(0, 10)) + " เวลา " + b.slot_start.slice(11, 16) + " น.";
      if (b.visit_mode && MODES[b.visit_mode]) { el("done-mode").textContent = MODES[b.visit_mode].title; el("done-mode-row").hidden = false; }
      form.hidden = true;
      var done = el("booking-done");
      done.hidden = false;
      done.querySelector("h2").focus();
    }).catch(function (e) {
      F.busy(button, false, label);
      if (API.isFallback(e)) { showFallback(true); return; }
      if (e.status === 429) { if (rate) rate.hidden = false; F.pause(button, 60, label); return; }
      if (e.status === 409) { loadSlots("เวลานี้มีผู้จองแล้ว กรุณาเลือกเวลาใหม่"); return; }   // contract §3
      var errs = {};
      errs[e.field || "service_id"] = e.message || "ข้อมูลไม่ถูกต้อง กรุณาตรวจอีกครั้ง";
      F.showErrors(form, errs, true);
    });
  });
})();
