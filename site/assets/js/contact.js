/* contact.js — contact page (T-204, T-209, T-219).
   Topic, name, phone or LINE ID, reply language, consent; then the visitor sends the message themselves in LINE @bknmuk
   or WhatsApp (line.js opens the app with the choices filled in), or calls. The site has no backend: it sends and stores
   nothing, and the page never says the message was sent. No free-text box (PDPA: no symptoms in forms).
   Owner: Claude (frontend). */
(function () {
  "use strict";
  var V = window.BKNValidate, F = window.BKNForms, L = window.BKNLine;
  var form = document.getElementById("lead-form");
  if (!form) return;
  form.hidden = false;

  /* ?topic=<one of V.TOPICS> in a link to this page preselects the topic (e.g. contact/?topic=booking) */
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
    });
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

  /* Enter in a field = press the LINE button (same checks); see booking.js. A submit never puts the details in the address. */
  form.addEventListener("keydown", function (ev) {
    if (F.enterInField(ev)) { ev.preventDefault(); document.getElementById("line-main").click(); }
  });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); });
})();
