/* booking.js — the booking page (T-203, T-209).
   Default ("off" in api.js, no backend): service → day + time window (08.00–20.00) → name, phone, consent, then the
   visitor sends the request themselves in LINE @bknmuk or WhatsApp (T-218), or calls. The page never says it was sent or booked.
   API mode (real API base set, or ?mock= in tests): service → route (if any) → slot from GET /slots → POST /bookings,
   always shown as pending ("รอยืนยัน").
   T-214: ?service=<id> (whitelist only) pre-selects a service and moves to the next step with a short note.
   The referral path (and any API service that lists visit_modes) needs an explicit route, shown side by side:
   travel to Bangkok Hospital Khon Kaen, or see a doctor by video (Telemedicine) at the Mukdahan clinic.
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
  var modeList = el("mode-list"), picked = el("service-picked");
  var ROUTES = ["hospital_in_person", "clinic_telemedicine"];
  var reduceMotion = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

  /* keep only the parts of the page that belong to this mode */
  document.querySelectorAll("[data-mode]").forEach(function (node) {
    if (node.getAttribute("data-mode") !== (apiMode ? "api" : "line")) node.parentNode.removeChild(node);
  });
  form.hidden = false;

  var today = new Date();
  dateInput.min = V.ymd(today);
  dateInput.max = V.ymd(new Date(today.getFullYear(), today.getMonth(), today.getDate() + V.MAX_DAYS_AHEAD));  // round 7: 90 days, both modes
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
  /* round 7: when the route step is shown (referral), the progress bar shows it too, so its numbers match the headings */
  var routeLi = null;
  function syncRouteStep() {
    if (!routeLi) {
      routeLi = document.createElement("li");
      routeLi.appendChild(document.createElement("b"));
      routeLi.appendChild(document.createTextNode(T.t("line_mode")));
    }
    if (!stepMode.hidden && !routeLi.parentNode) steps.insertBefore(routeLi, steps.children[1] || null);
    if (stepMode.hidden && routeLi.parentNode) steps.removeChild(routeLi);
    Array.prototype.forEach.call(steps.children, function (li, i) {
      var b = li.querySelector("b");
      if (b) b.textContent = String(i + 1);
    });
  }
  function progress() {
    if (!steps) return;
    syncRouteStep();
    var timeDone = apiMode ? filled("slot_start") : (filled("date") && filled("window"));
    var done = [filled("service_id")];
    if (!stepMode.hidden) done.push(filled("visit_mode"));
    done.push(timeDone, filled("name") && filled("phone") && filled("consent_pdpa"));
    var current = done.indexOf(false);
    if (current < 0) current = done.length;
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

  /* ---------- T-214: route cards (side by side: where, travel to Khon Kaen, what happens; no prices) ---------- */
  function row(key, value) {
    var r = document.createElement("span");
    r.className = "route-row";
    var b = document.createElement("b");
    b.textContent = T.t(key) + ": ";
    r.appendChild(b);
    /* round 7: the clinic's Thai name inside a Lao or English line is marked lang="th", as on the pages */
    var NAME_TH = "คลินิกเวชกรรมกรุงเทพขอนแก่น สาขามุกดาหาร", at = value.indexOf(NAME_TH);
    if (at < 0 || document.documentElement.lang === "th") { r.appendChild(document.createTextNode(value)); return r; }
    r.appendChild(document.createTextNode(value.slice(0, at)));
    var th = document.createElement("span");
    th.lang = "th"; th.textContent = NAME_TH;
    r.appendChild(th);
    r.appendChild(document.createTextNode(value.slice(at + NAME_TH.length)));
    return r;
  }
  function routeDetails(m) {
    var d = document.createElement("span");
    d.className = "choice__desc";
    [["route_where", "where"], ["route_travel", "travel"], ["route_what", "what"]].forEach(function (pair, i) {
      if (i) { d.appendChild(document.createTextNode(" ")); d.appendChild(document.createElement("br")); }  // space: words stay apart for screen readers
      d.appendChild(row(pair[0], T.t("mode_" + m + "_" + pair[1])));
    });
    return d;
  }
  /* supported: route ids that can be chosen here; the others are shown with a LINE / call-back way (API mode) */
  function showRoutes(supported) {
    modeList.textContent = "";
    ROUTES.forEach(function (m, i) {
      var title = document.createElement("span");
      title.className = "choice__title";
      title.textContent = T.t("mode_" + m);
      if (supported.indexOf(m) >= 0) {
        var lab = document.createElement("label");
        lab.className = "choice m-ripple span-6";
        var input = document.createElement("input");
        input.type = "radio"; input.name = "visit_mode"; input.value = m; input.id = "mode-" + i;
        lab.appendChild(input); lab.appendChild(title); lab.appendChild(document.createTextNode(" ")); lab.appendChild(routeDetails(m));
        modeList.appendChild(lab);
      } else {
        var box = document.createElement("div");
        box.className = "notice notice--info span-6 route-off";
        var p = document.createElement("p");
        p.appendChild(title); p.appendChild(document.createTextNode(" ")); p.appendChild(document.createElement("br"));
        p.appendChild(routeDetails(m));
        p.appendChild(document.createTextNode(" ")); p.appendChild(document.createElement("br"));
        var off = document.createElement("span");
        off.textContent = T.t("route_not_online") + " ";
        p.appendChild(off);
        var line = document.createElement("a");
        line.href = L.ADD; line.rel = "noopener"; line.textContent = "LINE @bknmuk";
        p.appendChild(line);
        p.appendChild(document.createTextNode(T.t("word_or")));      // T-219: one sentence, no slashes
        var wa = document.createElement("a");                // T-218: WhatsApp beside LINE
        wa.href = L.WA; wa.rel = "noopener"; wa.textContent = "WhatsApp";
        p.appendChild(wa);
        p.appendChild(document.createTextNode(T.t("word_or_last")));
        var back = document.createElement("a");
        back.href = "../contact/?topic=referral"; back.textContent = T.t("contact_back");
        p.appendChild(back);
        p.appendChild(document.createTextNode(T.t("sentence_end")));
        box.appendChild(p);
        modeList.appendChild(box);
      }
    });
  }

  /* ---------- T-214: carry ?service=<id> from the home page ---------- */
  function scrollTo(node) {
    if (node && node.scrollIntoView) node.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
  }
  function nextStep() { return !stepMode.hidden ? stepMode : stepTime; }
  /* radio: a service radio already on the page (found by a whitelisted id), never the raw address value */
  function announce(radio) {
    var title = radio.closest("label") && radio.closest("label").querySelector(".choice__title");
    picked.querySelector("span").textContent = T.t("service_picked", { service: title ? title.textContent.trim() : radio.value });
    picked.hidden = false;
    var target = nextStep();
    target.setAttribute("tabindex", "-1");
    scrollTo(picked);
    target.focus({ preventScroll: true });
  }
  /* once the person picks a service themselves, the "service selected" note from the address no longer applies */
  serviceList.addEventListener("change", function (ev) { if (ev.isTrusted) picked.hidden = true; });
  function preselect(radio) {
    radio.checked = true;
    radio.dispatchEvent(new Event("change", { bubbles: true }));
    announce(radio);
  }

  if (apiMode) onlineMode(); else lineMode();
  renumber();
  progress();

  /* =================== default: LINE + phone hand-off =================== */
  function lineMode() {
    var note = el("line-note");
    showRoutes(ROUTES);
    /* referral needs a route; any other service hides the step and clears an old route choice */
    serviceList.addEventListener("change", function () {
      var svc = (form.querySelector('input[name="service_id"]:checked') || {}).value || "";
      var routed = V.ROUTED_SERVICES.indexOf(svc) >= 0;
      if (!routed) form.querySelectorAll('input[name="visit_mode"]').forEach(function (r) { r.checked = false; });
      stepMode.hidden = !routed;
      renumber();
      progress();
    });
    var wanted = V.serviceFromQuery(location.search);
    if (wanted) {
      var radio = el("svc-" + wanted);
      if (radio && radio.name === "service_id") preselect(radio);
    }
    function checked() {
      return V.handoff({
        service: (form.querySelector('input[name="service_id"]:checked') || {}).value || "",
        visit_mode: (form.querySelector('input[name="visit_mode"]:checked') || {}).value || "",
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
      after: function () { note.hidden = false; }      // honest: nothing is sent until they press Send in LINE / WhatsApp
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
    ROUTES.forEach(function (m) { MODES[m] = { title: T.t("mode_" + m) }; });
    var button = form.querySelector('button[type="submit"]');
    var label = button.textContent;
    var slotList = el("slot-list"), slotNote = el("slot-note");
    var rate = form.querySelector(".rate-limit");
    var services = [], chosen = null, slotReq = 0;

    /* T-214: the page's own service names (already in the page language), kept for the ?service= note */
    var siteNames = {};
    serviceList.querySelectorAll('input[name="service_id"]').forEach(function (r) {
      var t = r.closest("label").querySelector(".choice__title");
      siteNames[r.value] = t ? t.textContent.trim() : r.value;
    });
    var wanted = V.serviceFromQuery(location.search);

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
      /* ?service=<id>: only an id the API itself lists as bookable online is pre-selected; a known site service that
         the API does not book goes to LINE / the call-back page instead (contract: never guess a mapping) */
      if (wanted) {
        var match = null;
        serviceList.querySelectorAll('input[name="service_id"]').forEach(function (r) { if (r.value === wanted) match = r; });
        if (match) preselect(match);
        else {
          var off = el("service-offline");
          off.querySelector("span").textContent = T.t("service_not_online", { service: siteNames[wanted] || "" });
          var topic = wanted === "checkup" ? "checkup-package" : wanted;  // the service id and the contact topic differ only here
          el("service-offline-contact").href = "../contact/?topic=" + (V.TOPICS.indexOf(topic) >= 0 ? topic : "booking");
          off.hidden = false;
        }
      }
    }).catch(function () {
      serviceList.textContent = "";
      showFallback(true);
    });

    serviceList.addEventListener("change", function (ev) {
      if (ev.target.name !== "service_id") return;
      chosen = services.filter(function (s) { return s.id === ev.target.value; })[0] || null;
      var modes = chosen && Array.isArray(chosen.visit_modes) ? chosen.visit_modes.filter(function (m) { return MODES[m]; }) : [];
      if (modes.length) showRoutes(modes); else modeList.textContent = "";
      stepMode.hidden = !modes.length;
      el("service-offline").hidden = true;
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
        var hasMode = !!(b.visit_mode && MODES[b.visit_mode]);   // the term and its value show or hide together
        el("done-mode").textContent = hasMode ? MODES[b.visit_mode].title : "";
        el("done-mode-row").hidden = el("done-mode").hidden = !hasMode;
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
