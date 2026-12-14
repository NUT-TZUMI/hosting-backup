/* motion.js, effects listed in site/DESIGN.md section 6. No library. Without it all content stays visible. */
(function (w, d) {
  var R = d.documentElement, A = Array.prototype, F = w.requestAnimationFrame.bind(w),
    mq = w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)"),
    on = !(mq && mq.matches) && "IntersectionObserver" in w, io;
  if (on) R.classList.add("m-js");
  function calm() { return !!(mq && mq.matches); }
  function each(s, c, f) { A.forEach.call((c || d).querySelectorAll(s), f); }
  function idx(e, i) { e.style.setProperty("--m-i", Math.min(i, 8)); }
  function near(t, s) { return t.closest ? t.closest(s) : null; }
  // The words a screen reader should hear: a <br> counts as a space (Thai and Lao lines too), spaces collapse.
  function words(n) {
    if (n.nodeType === 3) return n.nodeValue;
    if (n.nodeType !== 1) return "";
    if (n.tagName === "BR") return " ";
    return A.map.call(n.childNodes, words).join("");
  }
  // Split on spaces; a child element = one chunk. Thai runs stay whole.
  function split(h) {
    if (h.hasAttribute("data-m-split")) return;
    h.setAttribute("data-m-split", ""); h.classList.add("m-title-rise");
    var txt = words(h), box = d.createElement("span"), i = 0;
    A.slice.call(h.childNodes).forEach(function (n) {
      if (n.nodeType === 3) {
        n.nodeValue.split(/(\s+)/).forEach(function (t) {
          if (/^\s*$/.test(t)) return t && box.appendChild(d.createTextNode(t));
          var s = d.createElement("span"); s.className = "m-w"; s.textContent = t; idx(s, i++); box.appendChild(s);
        });
        return h.removeChild(n);   // the words now live in the box; leaving the text node showed the heading twice
      }
      if (n.nodeType === 1 && n.tagName !== "BR") { n.classList.add("m-w"); idx(n, i++); }
      box.appendChild(n);
    });
    h.appendChild(box);
    if (!box.querySelector("a,button,input,select,textarea")) {
      var sr = d.createElement("span"); sr.className = "m-sr"; sr.textContent = txt.replace(/\s+/g, " ").trim();
      box.setAttribute("aria-hidden", "true"); h.insertBefore(sr, box);
    }
  }
  // only to the number printed in the HTML
  function count(el) {
    var txt = el.textContent.trim(), n = +el.getAttribute("data-count-to"), t0 = 0;
    if (calm() || !/^\d+$/.test(txt) || +txt !== n) return;
    F(function step(t) {
      t0 = t0 || t;
      var p = Math.min(1, (t - t0) / 700), v = String(Math.round(n * (1 - Math.pow(1 - p, 3))));
      while (txt[0] === "0" && v.length < txt.length) v = "0" + v;
      el.textContent = p < 1 ? v : txt;
      if (p < 1) F(step); else el.classList.add("is-counted");
    });
  }
  function steps(ol) {
    var li = ol.children, n = li.length, cur = 0, i;
    for (i = 0; i < n; i++) if (li[i].getAttribute("aria-current") === "step") cur = i;
    for (i = 0; i < n; i++) li[i].classList.toggle("is-done", i < cur);
    ol.style.setProperty("--m-steps", n);
    ol.style.setProperty("--m-progress", n > 1 ? cur / (n - 1) : 1);
  }
  function replay(el, cls) {
    if (!el || calm()) return;
    if (cls) { el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); return; }
    var was = el.classList.contains("is-in");
    el.classList.remove("is-in", "m-done");
    el.style.animation = "none"; void el.offsetWidth; el.style.animation = "";
    if (was) { el.classList.add("is-in"); if (el.hasAttribute("data-count-to")) count(el); }
  }
  function scan(c) {
    each(".m-progress-steps", c, steps);
    if (!on || !io) return;
    each("[data-m=title],.m-title-rise", c, split);
    each(".m-stagger", c, function (p) { A.forEach.call(p.children, idx); });
    each('[class^="m-"],[class*=" m-"],[data-count-to]', c, function (e) { if (!e.classList.contains("is-in")) io.observe(e); });
  }
  d.addEventListener("pointerdown", function (e) {
    var j = near(e.target, ".m-jelly"), r = near(e.target, ".m-ripple"), b, s, c;
    if (calm()) return;
    if (j) replay(j, "m-play");
    if (!r) return;
    b = r.getBoundingClientRect(); s = Math.max(b.width, b.height) * 2; c = d.createElement("span");
    c.className = "m-ripple__wave"; c.setAttribute("aria-hidden", "true");
    c.style.cssText = "width:"+s+"px;height:"+s+"px;left:"+(e.clientX-b.left-s/2)+"px;top:"+(e.clientY-b.top-s/2)+"px";
    r.appendChild(c);
    setTimeout(function () { c.remove(); }, 700);
  }, { passive: true });
  d.addEventListener("animationend", function (e) {
    var t = e.target, h = near(t, ".is-in");
    if (!e.pseudoElement && t.classList && t.classList.contains("m-play")) t.classList.remove("m-play");
    if (h) h.classList.add("m-done");
  });
  function topButton() { // or <body data-m-top>
    var b = d.querySelector(".m-back-to-top-hop"), l = (R.lang || "th").slice(0, 2), busy = 0;
    if (!b && d.body.hasAttribute("data-m-top")) {
      b = d.createElement("button"); b.type = "button"; b.className = "m-back-to-top-hop"; b.textContent = "↑";
      b.setAttribute("aria-label", l === "en" ? "Back to top" : l === "lo" ? "ກັບຂຶ້ນເທິງ" : "กลับขึ้นด้านบน");
      d.body.appendChild(b);
    }
    if (!b) return;
    function show() { busy = 0; b.classList.toggle("is-shown", w.pageYOffset > w.innerHeight * .8); }
    w.addEventListener("scroll", function () { busy = busy || F(show); }, { passive: true });
    show();
    b.addEventListener("click", function (e) {
      var m = d.querySelector("main") || d.body;
      e.preventDefault();
      w.scrollTo({ top: 0, behavior: calm() ? "auto" : "smooth" });
      if (!m.hasAttribute("tabindex")) m.setAttribute("tabindex", "-1");
      m.focus({ preventScroll: true });
    });
  }
  function off() { if (calm()) { on = false; R.classList.remove("m-js"); if (io) io.disconnect(); } }
  if (mq) mq.addEventListener ? mq.addEventListener("change", off) : mq.addListener(off);
  function init() {
    try {
      if (on) io = new w.IntersectionObserver(function (list) {
        list.forEach(function (e) {
          var t = e.target;
          if (!e.isIntersecting) return;
          io.unobserve(t); t.classList.add("is-in");
          if (t.hasAttribute("data-count-to")) count(t);
        });
      }, { threshold: .1 });
      scan(d); topButton();
    } catch (err) { R.classList.remove("m-js"); }
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
  w.MMotion = { scan: scan, replay: replay, steps: steps };
})(window, document);
