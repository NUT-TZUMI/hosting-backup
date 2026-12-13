/* reviews.js — previous / next buttons for the patient reviews row on the home pages (T-217).
   Without this file the row is a plain sideways-scrolling list (the buttons stay hidden).
   No autoplay. Under prefers-reduced-motion the buttons jump without smooth scrolling. */
(function (w, d) {
  var mq = w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)");
  function calm() { return !!(mq && mq.matches); }

  function setup(section) {
    var view = section.querySelector(".reviews__viewport"),
      box = section.querySelector(".reviews__controls"),
      btns = section.querySelectorAll(".reviews__btn");
    if (!view || !box || btns.length !== 2) return;

    // one step = one card plus the gap; if layout gives nothing, most of the visible width
    function step() {
      var card = view.querySelector(".review-card"), gap = 0, wd = 0;
      if (card) {
        wd = card.getBoundingClientRect().width || card.offsetWidth || 0;
        gap = parseFloat(w.getComputedStyle(card.parentNode).columnGap) || 0;
      }
      return wd ? wd + gap : Math.max(1, view.clientWidth * 0.8);
    }
    function ends() {
      var max = view.scrollWidth - view.clientWidth;
      btns[0].setAttribute("aria-disabled", view.scrollLeft <= 1 ? "true" : "false");
      btns[1].setAttribute("aria-disabled", view.scrollLeft >= max - 1 ? "true" : "false");
    }
    function go(dir) {
      var left = view.scrollLeft + dir * step();
      if (typeof view.scrollTo === "function") view.scrollTo({ left: left, behavior: calm() ? "auto" : "smooth" });
      else view.scrollLeft = left;
      ends();
    }
    A(btns).forEach(function (b) {
      b.addEventListener("click", function () {
        if (b.getAttribute("aria-disabled") === "true") return;
        go(+b.getAttribute("data-dir"));
      });
    });
    view.addEventListener("scroll", function () { w.requestAnimationFrame(ends); }, { passive: true });
    w.addEventListener("resize", ends);
    box.hidden = false;
    ends();
  }
  function A(list) { return Array.prototype.slice.call(list); }
  function init() { A(d.querySelectorAll(".reviews")).forEach(setup); }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})(window, document);
