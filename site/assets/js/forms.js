/* forms.js — shared form behaviour for the contact and booking pages.
   Field errors in words (never colour alone) and an error summary that takes focus.
   Needs validate.js. Owner: Claude (frontend). Tasks: T-203, T-204, T-209. */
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

  /* errors: { fieldName: code } from validate.js */
  function showErrors(form, errors) {
    clearErrors(form);
    void form.offsetWidth;                                 // restart the m-shake-error animation on every try
    var names = Object.keys(errors);
    if (!names.length) return false;
    var summary = form.querySelector(".error-summary");
    var list = summary ? summary.querySelector("ul") : null;
    names.forEach(function (name) {
      var msg = V.message(errors[name]);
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

  /* Enter pressed in a one-line field (not while an input method is composing Thai or Lao text). A form with several such
     fields and no submit button is never submitted by Enter, so the pages catch the key itself. */
  function enterInField(ev) {
    var t = ev.target;
    return ev.key === "Enter" && !ev.isComposing && !!t && t.tagName === "INPUT" && /^(text|tel|date|email|number)$/.test(t.type);
  }

  root.BKNForms = { clearErrors: clearErrors, showErrors: showErrors, enterInField: enterInField };
})(window);
