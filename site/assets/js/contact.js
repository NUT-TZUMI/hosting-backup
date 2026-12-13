/* contact.js — contact / call-back form (T-204). POST /leads via api.js.
   Owner: Claude (frontend). */
(function () {
  "use strict";
  var V = window.BKNValidate, API = window.BKNApi, F = window.BKNForms;
  var form = document.getElementById("lead-form");
  if (!form) return;
  var button = form.querySelector('button[type="submit"]');
  var label = button.textContent;
  var rate = form.querySelector(".rate-limit");

  if (API.isMock) document.getElementById("mock-banner").hidden = false;

  /* ?topic=booking (from the booking page when no time is free) preselects the topic */
  var wanted = new URLSearchParams(location.search).get("topic");
  if (wanted && V.TOPICS.indexOf(wanted) >= 0) form.elements.topic.value = wanted;

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    F.showFallback(form, false);
    if (rate) rate.hidden = true;
    var checked = V.lead({
      name: form.elements.name.value,
      phone: form.elements.phone.value,
      line_id: form.elements.line_id.value,
      topic: form.elements.topic.value,
      message: form.elements.message.value,
      consent_pdpa: form.elements.consent_pdpa.checked
    }, location.pathname);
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
