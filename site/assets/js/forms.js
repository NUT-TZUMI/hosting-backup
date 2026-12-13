/* forms.js — shared form behaviour for the contact and booking pages.
   Field errors in words (never colour alone), an error summary that takes focus,
   the phone + LINE fallback block when the API is down, and the 60 s pause after a 429.
   Needs validate.js. Owner: Claude (frontend). Tasks: T-203, T-204, T-209 (LINE hand-off pages use showErrors too). */
(function (root) {
  "use strict";
  var V = root.BKNValidate;

  function fieldBox(form, name) {
    return form.querySelector('[data-field="' + name + '"]');
  }

  function clearErrors(form) {
    form.querySelectorAll(".field--invalid").forEach(function (box) {
      box.classList.remove("field--invalid");
      box.querySelectorAll("[aria-invalid]").forEach(function (el) { el.removeAttribute("aria-invalid"); });
    });
    var summary = form.querySelector(".error-summary");
    if (summary) { summary.hidden = true; summary.querySelector("ul").textContent = ""; }
  }

  /* errors: { fieldName: code } from validate.js, or { field: textMessage } with text=true */
  function showErrors(form, errors, text) {
    clearErrors(form);
    void form.offsetWidth;                                 // restart the m-shake-error animation on every try
    var names = Object.keys(errors);
    if (!names.length) return false;
    var summary = form.querySelector(".error-summary");
    var list = summary ? summary.querySelector("ul") : null;
    names.forEach(function (name) {
      var msg = text ? errors[name] : V.message(errors[name]);
      var box = fieldBox(form, name);
      if (box) {
        box.classList.add("field--invalid");
        var err = box.querySelector(".field__error");
        if (err) err.textContent = msg;
        box.querySelectorAll("input, select, textarea").forEach(function (el) {
          if (el.type !== "radio" && el.type !== "checkbox" || name === "consent_pdpa") el.setAttribute("aria-invalid", "true");
        });
      }
      if (list) {
        var li = document.createElement("li");
        var target = box ? box.querySelector("input, select, textarea") : null;
        if (target && target.id) {
          var a = document.createElement("a");
          a.href = "#" + target.id;
          a.textContent = msg;
          li.appendChild(a);
        } else {
          li.textContent = msg;
        }
        list.appendChild(li);
      }
    });
    if (summary) { summary.hidden = false; summary.focus(); }
    return true;
  }

  function showFallback(form, on) {
    var block = form.querySelector(".fallback");
    if (block) { block.hidden = !on; if (on) block.focus(); }
  }

  /* Contract §3: 429 → "try again in a minute" and the button is disabled for 60 s */
  function pause(button, seconds, label) {
    var left = seconds;
    button.disabled = true;
    var tick = function () {
      if (left <= 0) { button.disabled = false; button.textContent = label; return; }
      var tx = T();
      button.textContent = tx.t(left === 1 && tx.has && tx.has("retry_in_one") ? "retry_in_one" : "retry_in", { n: left });   // T-219: "1 second"
      left -= 1;
      setTimeout(tick, 1000);
    };
    tick();
  }

  function busy(button, on, label) {
    button.disabled = on;
    button.setAttribute("aria-busy", on ? "true" : "false");
    button.textContent = on ? T().t("sending") : label;
  }

  function T() { return root.BKNText || { t: function (k, v) { return k === "sending" ? "กำลังส่ง…" : "ลองใหม่ได้ใน " + (v && v.n) + " วินาที"; } }; }

  root.BKNForms = { clearErrors: clearErrors, showErrors: showErrors, showFallback: showFallback, pause: pause, busy: busy };
})(window);
