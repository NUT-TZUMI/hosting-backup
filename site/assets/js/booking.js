/* booking.js — the booking page (T-203, T-209).
   Default ("off" in api.js, no backend): service → day + time window (08.00–20.00) → name, phone, consent, then the
   visitor sends the request themselves in LINE @bknmuk (or calls). The page never says it was sent or booked.
   API mode (real API base set, or ?mock= in tests): service → route (if any) → slot from GET /slots → POST /bookings,
   always shown as pending ("รอยืนยัน").
   Owner: Claude (frontend). */
(function () {
  "use strict";
  var V = window.BKNValidate, API = window.BKNApi, F = window.BKNForms, L = window.BKNLine;
  var form = document.getElementById("booking-form");
  if (!form) return;

  var T = window.BKNText;                                  // i18n.js: page language th / en / lo (T-207)
  var apiMode = !!(API && API.enabled);
  var el = function (id) { return document.getElementById(id); };
  var stepMode = el("step-mode"), stepTime = el("step-time"), stepDetails = el("step-details");
  var serviceList = el("service-list"), dateInput = el("booking-date");
  var steps = el("booking-steps");

  /* keep only the parts of the page that belong to this mode */
  document.querySelectorAll("[data-mode]").forEach(function (node) {
    if (node.getAttribute("data-mode") !== (apiMode ? "api" : "line")) node.parentNode.removeChild(node);
  });
  form.hidden = false;

  var today = new Date();
  dateInput.min = V.ymd(today);
  dateInput.value = V.ymd(new Date(today.getFullYear(), today.getMonth(), today.getDate() + 1));

  /* ---------- step markers (m-progress-steps) and step numbers ---------- */
  function renumber() {
    var n = 0;
    Array.prototype.forEach.call(form.children, function (fs) {
      if (fs.tagName !== "FIELDSET") return;
      var num = fs.querySelector("legend .step-num");
      if (!fs.hidden && num) num.textContent = String(++n);
    });
  }
  function filled(name) {
    var f = form.elements[name];
    if (!f) return false;
    if (f.length && !f.tagName) { for (var i = 0; i < f.length; i++) if (f[i].checked) return true; return false; }
    return f.type === "checkbox" || f.type === "radio" ? f.checked : !!String(f.value || "").trim();
  }
  function progress() {
    if (!steps) return;
    var timeDone = apiMode ? filled("slot_start") : (filled("date") && filled("window"));
    var done = [filled("service_id"), timeDone, filled("name") && filled("phone") && filled("consent_pdpa")];
    var current = done.indexOf(false);
    if (current < 0) current = 3;
    var items = steps.querySelectorAll("li");
    Array.prototype.forEach.call(items, function (li, i) {
      li.classList.toggle("is-done", i < current);
      if (i === current) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
    });
    steps.style.setProperty("--m-progress", String(current / (items.length - 1)));
    if (window.MMotion && typeof window.MMotion.steps === "function") window.MMotion.steps(steps);
  }
  form.addEventListener("change", progress);
  form.addEventListener("input", progress);

  if (apiMode) onlineMode(); else lineMode();
  renumber();
  progress();

  /* =================== default: LINE + phone hand-off =================== */
  function lineMode() {
    var note = el("line-note");
    function checked() {
      return V.handoff({
        service: (form.querySelector('input[name="service_id"]:checked') || {}).value || "",
        date: dateInput.value,
        window: (form.querySelector('input[name="window"]:checked') || {}).value || "",
        name: form.elements.name.value,
        phone: form.elements.phone.value,
        consent_pdpa: form.elements.consent_pdpa.checked
      });
    }
    L.register("booking-form", {
      check: function () {
        note.hidden = true;
        progress();
        if (F.showErrors(form, checked().errors)) return false;
        F.clearErrors(form);
        return true;
      },
      after: function () { note.hidden = false; }      // honest: nothing is sent until they press Send in LINE
    });
    /* Enter in a field = press the LINE button (same checks) */
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      el("line-main").click();
    });
  }

  /* =================== API mode (real backend, or ?mock= in tests) =================== */
  function onlineMode() {
    var MODES = {};
    ["clinic_telemedicine", "hospital_in_person"].forEach(function (m) {
      MODES[m] = { title: T.t("mode_" + m), desc: T.t("mode_" + m + "_desc") };
    });
    var button = form.querySelector('button[type="submit"]');
    var label = button.textContent;
    var modeList = el("mode-list"), slotList = el("slot-list"), slotNote = el("slot-note");
    var rate = form.querySelector(".rate-limit");
    var services = [], chosen = null, slotReq = 0;

    stepTime.hidden = true;
    stepDetails.hidden = true;
    serviceList.textContent = "";                          // the API's list replaces the static one

    function choice(name, value, title, desc, id) {
      var lab = document.createElement("label");
      lab.className = "choice m-ripple";
      var input = document.createElement("input");
      input.type = "radio"; input.name = name; input.value = value; input.id = id;
      var t = document.createElement("span"); t.className = "choice__title"; t.textContent = title;
      lab.appendChild(input); lab.appendChild(t);
      if (desc) { var s = document.createElement("span"); s.className = "choice__desc"; s.textContent = desc; lab.appendChild(s); }
      return lab;
    }
    function showFallback(on) { F.showFallback(form, on); }

    function collect() {
      var slot = form.querySelector('input[name="slot_start"]:checked');
      var mode = form.querySelector('input[name="visit_mode"]:checked');
      return V.booking({
        visit_mode: mode ? mode.value : "",
        slot_start: slot ? slot.value : "",
        name: form.elements.name.value,
        phone: form.elements.phone.value,
        preferred_language: form.elements.preferred_language.value,
        consent_pdpa: form.elements.consent_pdpa.checked
      }, chosen);
    }

    /* LINE stays available as a second way: same checks as the form, never free text */
    L.register("booking-form", {
      check: function () {
        if (F.showErrors(form, collect().errors)) return false;
        F.clearErrors(form);
        return true;
      }
    });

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
      renumber();
      loadSlots();
    });

    /* ---------- slots ---------- */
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
          lab.className = "slot m-ripple";
          var input = document.createElement("input");
          input.type = "radio"; input.name = "slot_start"; input.value = s.start; input.id = "slot-" + i;
          input.disabled = !s.available;
          var span = document.createElement("span");
          span.textContent = s.start.slice(11, 16) + (s.available ? "" : " " + T.t("full"));
          lab.appendChild(input); lab.appendChild(span); li.appendChild(lab); slotList.appendChild(li);
          if (s.available) any = true;
        });
        if (!any) slotNote.hidden = false;                 // contract: offer a staff callback, never invent a slot
        if (message) {
          var errs = {}; errs.slot_start = message;
          F.showErrors(form, errs, true);
        }
        progress();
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
      var checked = collect();
      if (F.showErrors(form, checked.errors)) return;
      F.clearErrors(form);
      F.busy(button, true, label);
      API.createBooking(checked.payload).then(function (b) {
        el("done-ref").textContent = b.reference;
        el("done-service").textContent = chosen.name;
        el("done-time").textContent = T.t("at_time", { date: T.date(b.slot_start.slice(0, 10)), time: b.slot_start.slice(11, 16) });
        if (b.visit_mode && MODES[b.visit_mode]) { el("done-mode").textContent = MODES[b.visit_mode].title; el("done-mode-row").hidden = false; }
        form.hidden = true;
        var done = el("booking-done");
        done.hidden = false;
        done.querySelector("h2").focus();
      }).catch(function (e) {
        F.busy(button, false, label);
        if (API.isFallback(e)) { showFallback(true); return; }
        if (e.status === 429) { if (rate) rate.hidden = false; F.pause(button, 60, label); return; }
        if (e.status === 409) { loadSlots(T.t("slot_taken")); return; }   // contract §3
        var errs = {};
        errs[e.field || "service_id"] = e.message || T.t("invalid");
        F.showErrors(form, errs, true);
      });
    });
  }
})();
