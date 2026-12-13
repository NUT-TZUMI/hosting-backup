/* reveal.js — small page helpers for the shared header and footer (T-201, T-209). No library.
   Everything here is an extra: without this file the menu still opens (<details>), links work and content shows.
   1. .reveal elements fade in once (old helper, kept).
   2. Sticky header: when the header has scrolled away, its white logo row comes back fixed at the top.
   3. Mobile menu (<details class="nav-drawer">): Escape or a tap outside closes it, a tap on a link closes it.
   4. Floating LINE button hides while the LINE band (#line) or the footer is on screen, so the same action is not shown twice.
   Owner: Claude (frontend). */
(function (w, d) {
  var root = d.documentElement;
  var calm = !!(w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var hasIO = "IntersectionObserver" in w;

  function init() {
    // 1. reveal
    if (hasIO && !calm) {
      root.classList.add("js");
      var rio = new w.IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { e.target.classList.add("is-visible"); rio.unobserve(e.target); }
        });
      }, { rootMargin: "0px 0px -10% 0px" });
      d.querySelectorAll(".reveal").forEach(function (el) { rio.observe(el); });
    }

    // 2. sticky logo row
    var header = d.querySelector(".site-header");
    if (header && hasIO && header.querySelector(".site-header__main")) {
      new w.IntersectionObserver(function (entries) {
        var e = entries[0];
        header.classList.toggle("is-stuck", !e.isIntersecting && e.boundingClientRect.top < 0);
      }).observe(header);
    }

    // 3. menu drawer
    var drawer = d.querySelector(".nav-drawer");
    if (drawer) {
      var summary = drawer.querySelector("summary");
      d.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && drawer.open) { drawer.open = false; if (summary) summary.focus(); }
      });
      d.addEventListener("click", function (e) {
        if (!drawer.open) return;
        var t = e.target;
        if (!drawer.contains(t) || (t.closest && t.closest(".nav-drawer__panel a"))) drawer.open = false;
      });
      if (summary) {
        summary.setAttribute("aria-expanded", "false");
        drawer.addEventListener("toggle", function () {
          summary.setAttribute("aria-expanded", drawer.open ? "true" : "false");
        });
      }
    }

    // 4. floating LINE button
    var float = d.querySelector(".float-line");
    var targets = [d.getElementById("line"), d.querySelector(".site-footer__grid")].filter(Boolean);
    if (float && hasIO && targets.length) {
      var seen = [];
      var fio = new w.IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          var i = seen.indexOf(e.target);
          if (e.isIntersecting && i < 0) seen.push(e.target);
          if (!e.isIntersecting && i >= 0) seen.splice(i, 1);
        });
        float.classList.toggle("is-hidden", seen.length > 0);
      }, { threshold: 0.15 });
      targets.forEach(function (t) { fio.observe(t); });
    }
  }

  try {
    if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
  } catch (err) { root.classList.remove("js"); }
})(window, document);
