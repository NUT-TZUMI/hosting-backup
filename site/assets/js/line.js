/* line.js — send a booking or contact request to the clinic's LINE Official Account @bknmuk (T-208).
   Every link with class "line-send" opens LINE with a message filled in from the form; the visitor presses Send in LINE.
   Without JavaScript the same links simply open the add-friend page. Owner: Claude (frontend). */
(function (root) {
  "use strict";
  var OA = "%40bknmuk";                                   // @bknmuk, URL-encoded as LINE's docs show
  var ADD = "https://line.me/R/ti/p/@bknmuk";
  var T = root.BKNText || { t: function (k) { return k; } };

  function field(form, name) {
    var el = form.elements[name];
    if (!el) return "";
    if (el.length && !el.tagName) {                       // radio group
      for (var i = 0; i < el.length; i++) if (el[i].checked) return label(el[i]);
      return "";
    }
    if (el.tagName === "SELECT") return el.value ? el.options[el.selectedIndex].text : "";
    return (el.value || "").trim();
  }
  function label(input) {
    var title = input.closest && input.closest("label") && input.closest("label").querySelector(".choice__title");
    if (title) return title.textContent.trim();
    if (input.name === "slot_start" && input.value) return (T.date ? T.date(input.value.slice(0, 10)) : input.value.slice(0, 10)) + " " + input.value.slice(11, 16);
    return input.value;
  }

  function message(form) {
    var rows = [];
    var add = function (key, value) { if (value) rows.push(T.t(key) + ": " + value); };
    if (form.id === "booking-form") {
      rows.push(T.t("line_booking_title"));
      add("line_service", field(form, "service_id"));
      add("line_mode", field(form, "visit_mode"));
      var date = form.elements.date && form.elements.date.value;
      var slot = field(form, "slot_start");
      add("line_time", slot || (date && T.date ? T.date(date) : date));
      add("line_name", field(form, "name"));
      add("line_phone", field(form, "phone"));
      add("line_note", field(form, "note"));
    } else {
      rows.push(T.t("line_contact_title"));
      add("line_topic", field(form, "topic"));
      add("line_name", field(form, "name"));
      add("line_phone", field(form, "phone"));
      add("line_id", field(form, "line_id"));
      add("line_note", field(form, "message"));
    }
    return rows.join("\n");
  }

  function link(text) {
    return text ? "https://line.me/R/oaMessage/" + OA + "/?" + encodeURIComponent(text) : ADD;
  }

  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest("a.line-send");
    if (!a) return;
    var form = document.getElementById(a.getAttribute("data-form") || "");
    a.href = link(form ? message(form) : "");
  });

  root.BKNLine = { message: message, link: link, ADD: ADD };
})(window);
