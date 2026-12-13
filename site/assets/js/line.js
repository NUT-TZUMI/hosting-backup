/* line.js — hand a booking or contact request to the clinic's LINE Official Account @bknmuk (T-208, T-209).
   Every link with class "line-send" opens LINE with a message built from the form's fixed choices; the visitor
   presses Send in LINE. Nothing is sent by the website itself. The message never holds free text: only the chosen
   service / topic, the route in words (T-214: e.g. "ไปพบแพทย์ที่โรงพยาบาลกรุงเทพขอนแก่น"), day, time window or slot,
   name, phone, LINE ID and reply language.
   A page registers its form with BKNLine.register(formId, { check, after }): check() validates (errors shown, consent
   ticked) and returns true to go on; after() runs once the link is opened (an honest "press Send in LINE" note).
   Without JavaScript the same links simply open the add-friend page. Owner: Claude (frontend). */
(function (root) {
  "use strict";
  var OA = "%40bknmuk";                                   // @bknmuk, URL-encoded as LINE's docs show
  var ADD = "https://line.me/R/ti/p/@bknmuk";
  var T = root.BKNText || { t: function (k) { return k; } };
  var hooks = {};

  function chosen(form, name) {
    var el = form.elements[name];
    if (!el) return "";
    if (el.length && !el.tagName) {                       // radio group
      for (var i = 0; i < el.length; i++) if (el[i].checked) return label(el[i]);
      return "";
    }
    if (el.type === "radio" || el.type === "checkbox") return el.checked ? label(el) : "";
    if (el.tagName === "SELECT") return el.value ? el.options[el.selectedIndex].text.trim() : "";
    return (el.value || "").trim();
  }
  function label(input) {
    var title = input.closest && input.closest("label") && input.closest("label").querySelector(".choice__title");
    if (title) return title.textContent.replace(/\s+/g, " ").trim();
    if (input.name === "slot_start" && input.value) return (T.date ? T.date(input.value.slice(0, 10)) : input.value.slice(0, 10)) + " " + input.value.slice(11, 16);
    return input.value;
  }

  function message(form) {
    var rows = [];
    var add = function (key, value) { if (value) rows.push(T.t(key) + ": " + value); };
    if (form.id === "booking-form") {
      rows.push(T.t("line_booking_title"));
      add("line_service", chosen(form, "service_id"));
      add("line_mode", chosen(form, "visit_mode"));        // route card title, only when a route was chosen
      var slot = chosen(form, "slot_start");
      if (slot) add("line_time", slot);
      else {
        var date = form.elements.date && form.elements.date.value;
        add("line_date", date && T.date ? T.date(date) : date);
        add("line_window", chosen(form, "window"));
      }
      add("line_name", chosen(form, "name"));
      add("line_phone", chosen(form, "phone"));
      add("line_lang", chosen(form, "preferred_language"));
    } else {
      rows.push(T.t("line_contact_title"));
      add("line_topic", chosen(form, "topic"));
      add("line_name", chosen(form, "name"));
      add("line_phone", chosen(form, "phone"));
      add("line_id", chosen(form, "line_id"));
    }
    return rows.join("\n");
  }

  function link(text) {
    return text ? "https://line.me/R/oaMessage/" + OA + "/?" + encodeURIComponent(text) : ADD;
  }

  function register(formId, hook) { hooks[formId] = hook || {}; }

  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest("a.line-send");
    if (!a) return;
    var id = a.getAttribute("data-form") || "";
    var form = document.getElementById(id);
    var hook = hooks[id] || {};
    if (form && hook.check && !hook.check()) {            // not valid or no consent: stay on the page
      ev.preventDefault();
      a.href = ADD;
      return;
    }
    a.href = link(form ? message(form) : "");
    if (hook.after) hook.after();
  });

  root.BKNLine = { message: message, link: link, register: register, ADD: ADD };
})(window);
