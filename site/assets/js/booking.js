/* booking.js — the booking page (T-203, T-209, T-219).
   Service → route (referral only) → day + time window (08.00–20.00) → name, phone, consent. The visitor then sends the
   request themselves: LINE @bknmuk or WhatsApp opens with the choices filled in (line.js), or they call. The site has no
   backend: it sends and stores nothing, and the page never says the request was sent or booked.
   T-214: ?service=<id> (whitelist only) pre-selects a service and moves to the next step with a short note.
   The referral path needs an explicit route, shown side by side: travel to Bangkok Hospital Khon Kaen, or see a doctor
   by video (Telemedicine) at the Mukdahan clinic.
   Owner: Claude (frontend). */
(function () {
  "use strict";
  var V = window.BKNValidate, F = window.BKNForms, L = window.BKNLine;
  var form = document.getElementById("booking-form");
  if (!form) return;

  var T = window.BKNText;                                  // i18n.js: page language th / en / lo (T-207)
  var el = function (id) { return document.getElementById(id); };
  var stepMode = el("step-mode"), stepTime = el("step-time"), stepDetails = el("step-details");
  var serviceList = el("service-list"), dateInput = el("booking-date");
  var steps = el("booking-steps");
  var modeList = el("mode-list"), picked = el("service-picked");
  var ROUTES = ["hospital_in_person", "clinic_telemedicine"];
  var reduceMotion = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

  form.hidden = false;

  var today = new Date();
  dateInput.min = V.ymd(today);
  dateInput.max = V.ymd(new Date(today.getFullYear(), today.getMonth(), today.getDate() + V.MAX_DAYS_AHEAD));  // round 7: 90 days ahead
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
    var timeDone = filled("date") && filled("window");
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
  function showRoutes() {
    modeList.textContent = "";
    ROUTES.forEach(function (m, i) {
      var title = document.createElement("span");
      title.className = "choice__title";
      title.textContent = T.t("mode_" + m);
      var lab = document.createElement("label");
      lab.className = "choice m-ripple span-6";
      var input = document.createElement("input");
      input.type = "radio"; input.name = "visit_mode"; input.value = m; input.id = "mode-" + i;
      lab.appendChild(input); lab.appendChild(title); lab.appendChild(document.createTextNode(" ")); lab.appendChild(routeDetails(m));
      modeList.appendChild(lab);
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

  lineMode();
  renumber();
  progress();

  /* =================== LINE / WhatsApp / phone hand-off =================== */
  function lineMode() {
    var note = el("line-note");
    showRoutes();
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
    /* Enter in a field = press the LINE button (same checks). The form has no submit button and several fields, so the
       browser never submits it on Enter: the key itself is caught. A submit, if any, never puts the details in the address. */
    form.addEventListener("keydown", function (ev) { if (F.enterInField(ev)) { ev.preventDefault(); el("line-main").click(); } });
    form.addEventListener("submit", function (ev) { ev.preventDefault(); });
  }
})();
