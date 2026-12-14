/* contact.js — contact page (T-204, T-209).
   Default (no backend): topic, name, phone or LINE ID, consent, then the visitor sends the message themselves in
   LINE @bknmuk or WhatsApp (T-218), or calls. The page never says it was sent. No free-text box (PDPA: no symptoms in forms).
   API mode (real API base set, or ?mock= in tests): POST /leads via api.js; topics outside the contract go as "other".
   Owner: Claude (frontend). */
(function () {
  "use strict";
  var V = window.BKNValidate, API = window.BKNApi, F = window.BKNForms, L = window.BKNLine;
  var form = document.getElementById("lead-form");
  if (!form) return;
  var apiMode = !!(API && API.enabled);

  document.querySelectorAll("[data-mode]").forEach(function (node) {
    if (node.getAttribute("data-mode") !== (apiMode ? "api" : "line")) node.parentNode.removeChild(node);
  });
  form.hidden = false;

  /* ?topic=booking (from the booking page when no time is free) preselects the topic */
  var wanted = new URLSearchParams(location.search).get("topic");
  if (wanted && V.TOPICS.indexOf(wanted) >= 0) form.elements.topic.value = wanted;

  function collect() {
    return V.lead({
      name: form.elements.name.value,
      phone: form.elements.phone.value,
      line_id: form.elements.line_id.value,
      topic: form.elements.topic.value,
      reply_language: form.elements.reply_language ? form.elements.reply_language.value : "",
      consent_pdpa: form.elements.consent_pdpa.checked
    }, location.pathname);
  }

  var note = document.getElementById("line-note");
  L.register("lead-form", {
    check: function () {
      note.hidden = true;
      if (F.showErrors(form, collect().errors)) return false;
      F.clearErrors(form);
      return true;
    },
    after: function () { note.hidden = false; }          // honest: nothing is sent until they press Send in LINE / WhatsApp
  });

  if (!apiMode) {
    form.addEventListener("submit", function (ev) {         // Enter in a field = press the LINE button
      ev.preventDefault();
      document.getElementById("line-main").click();
    });
    return;
  }

  /* ---------- API mode ---------- */
  var button = form.querySelector('button[type="submit"]');
  var label = button.textContent;
  var rate = form.querySelector(".rate-limit");
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    F.showFallback(form, false);
    if (rate) rate.hidden = true;
    var checked = collect();
    if (F.showErrors(form, checked.errors)) return;
    F.clearErrors(form);
    F.busy(button, true, label);
    API.createLead(checked.payload).then(function () {
      var done = document.getElementById("lead-done");
      form.hidden = true;
      done.hidden = false;
      done.querySelector("h2").focus();
    }).catch(function (e) {
      F.busy(button, false, label);
      if (API.isFallback(e)) { F.showFallback(form, true); return; }   // keeps what they typed
      if (e.status === 429) { if (rate) rate.hidden = false; F.pause(button, 60, label); return; }
      var errs = {};
      errs[e.field || "name"] = e.message || (window.BKNText ? window.BKNText.t("invalid") : "ข้อมูลไม่ถูกต้อง กรุณาตรวจอีกครั้ง");
      F.showErrors(form, errs, true);
    });
  });
})();
