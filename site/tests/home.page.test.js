/* Home page scripts (T-209): motion.js + reveal.js in jsdom with a fake IntersectionObserver.
   Run: JSDOM_PATH=/path/to/jsdom node --test site/tests/*.test.js   (skipped when jsdom is not installed) */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

let JSDOM = null;
try { ({ JSDOM } = require(process.env.JSDOM_PATH || "jsdom")); } catch (e) { JSDOM = null; }
const skip = !JSDOM && "jsdom not installed";
const SITE = path.resolve(__dirname, "..");

function open(page, { reduce = false } = {}) {
  const file = path.join(SITE, page);
  const observers = [];
  const errors = [];
  const dom = new JSDOM(fs.readFileSync(file, "utf8"), {
    url: pathToFileURL(file).href, runScripts: "dangerously", resources: "usable", pretendToBeVisual: true,
    beforeParse(window) {
      window.matchMedia = (q) => ({ matches: reduce && /reduce/.test(q), media: q, addEventListener() {}, removeEventListener() {} });
      window.IntersectionObserver = class {
        constructor(cb) { this.cb = cb; this.els = new Set(); observers.push(this); }
        observe(el) { this.els.add(el); }
        unobserve(el) { this.els.delete(el); }
        disconnect() { this.els.clear(); }
        fire(el, isIntersecting, top) {
          if (this.els.has(el)) this.cb([{ target: el, isIntersecting, boundingClientRect: { top: top || 0 } }], this);
        }
      };
      window.addEventListener("error", (e) => errors.push(e.message));
    }
  });
  const fireAll = (el, on, top) => observers.slice().forEach((o) => o.fire(el, on, top));
  return new Promise((resolve) => dom.window.addEventListener("load", () =>
    resolve({ window: dom.window, document: dom.window.document, fireAll, errors })));
}

const spoken = (n) => n.nodeType === 3 ? n.nodeValue : n.nodeType !== 1 ? "" : n.tagName === "BR" ? " " :
  [...n.childNodes].map(spoken).join("");

for (const page of ["index.html", "en/index.html", "lo/index.html", "404.html"]) {
  test(`${page}: animation scripts run, headings stay readable`, { skip }, async () => {
    const { window, document: d, fireAll, errors } = await open(page);
    assert.deepStrictEqual(errors, []);
    assert.ok(d.documentElement.classList.contains("m-js"), "motion switched on");
    const h1 = d.querySelector("h1");
    const words = h1.querySelectorAll(".m-w");
    assert.ok(words.length >= 2, "title split into chunks");
    const sr = h1.querySelector(".m-sr");
    assert.ok(sr && sr.textContent.trim().length > 3, "screen readers get the whole title once");
    // every split heading shows its words once: no loose text left beside the animated copy (T-210)
    for (const h of d.querySelectorAll("[data-m-split]")) {
      const loose = [...h.childNodes].filter((n) => n.nodeType === 3 && n.nodeValue.trim());
      assert.deepStrictEqual(loose.map((n) => n.nodeValue.trim()), [], h.id || h.textContent.slice(0, 20));
      const sr2 = h.querySelector(".m-sr"), box = h.querySelector("[aria-hidden=true]");
      if (sr2 && box) assert.strictEqual(spoken(box).replace(/\s+/g, " ").trim(), sr2.textContent);
    }
    // Thai and Lao chunks are whole words: no chunk is a lone combining mark
    words.forEach((w) => assert.ok(!/^[ัิ-ฺ็-๎ັິ-ຼ່-ໍ]/.test(w.textContent), w.textContent));
    const pop = d.querySelector(".m-pop-in");
    fireAll(pop, true);
    assert.ok(pop.classList.contains("is-in"), "entrance plays when it comes into view");
    window.close();
  });
}

// WCAG 1.3.1 (T-219 round 9): a <br> between title lines is a space for screen readers, never a glued word
for (const [page, title] of [
  ["en/index.html", "See a doctor in Mukdahan town"],
  ["index.html", "พบแพทย์ ในตัวเมือง มุกดาหาร"],
  ["lo/index.html", "ພົບທ່ານໝໍ ໃນຕົວເມືອງ ມຸກດາຫານ"],
  ["../colorectal-risk-quiz/en/index.html", "Colorectal cancer risk questionnaire"],
  ["../colorectal-risk-quiz/index.html", "แบบประเมินความเสี่ยง มะเร็งลำไส้ใหญ่และไส้ตรง"]
]) {
  test(`${page}: the screen-reader title reads "${title}" with motion on`, { skip }, async () => {
    const { window, document: d, errors } = await open(page);
    assert.deepStrictEqual(errors, []);
    assert.ok(d.documentElement.classList.contains("m-js"), "motion switched on");
    const h1 = d.querySelector("h1");
    assert.ok(h1.hasAttribute("data-m-split"), "title was split");
    assert.strictEqual(h1.querySelector(".m-sr").textContent, title);
    window.close();
  });
}

test("reduced motion: nothing is split or hidden", { skip }, async () => {
  const { window, document: d } = await open("index.html", { reduce: true });
  assert.ok(!d.documentElement.classList.contains("m-js"));
  assert.strictEqual(d.querySelector("h1 .m-w"), null);
  window.close();
});

test("facts never count up: the printed number is the only number shown (T-219 round 4)", { skip }, async () => {
  const { window, document: d } = await open("index.html");
  assert.strictEqual(d.querySelectorAll("[data-count-to], .m-count-up").length, 0);
  assert.match(d.body.textContent, /20 นาที/);
  window.close();
});

test("sticky header, menu and floating LINE button", { skip }, async () => {
  const { window, document: d, fireAll } = await open("index.html");
  const header = d.querySelector(".site-header");
  fireAll(header, false, -400);
  assert.ok(header.classList.contains("is-stuck"), "logo row comes back when the header has scrolled away");
  fireAll(header, true, 0);
  assert.ok(!header.classList.contains("is-stuck"));

  const drawer = d.querySelector(".nav-drawer");
  drawer.open = true;
  d.dispatchEvent(new window.KeyboardEvent("keydown", { key: "Escape" }));
  assert.strictEqual(drawer.open, false, "Escape closes the menu");
  drawer.open = true;
  drawer.querySelector(".nav-drawer__panel a").dispatchEvent(new window.MouseEvent("click", { bubbles: true }));
  assert.strictEqual(drawer.open, false, "a menu link closes the menu");

  const float = d.querySelector(".float-line");
  fireAll(d.getElementById("line"), true);
  assert.ok(float.classList.contains("is-hidden"), "hidden while the LINE band is on screen");
  fireAll(d.getElementById("line"), false);
  assert.ok(!float.classList.contains("is-hidden"));
  assert.strictEqual(float.querySelector("a").getAttribute("href"), "https://line.me/R/ti/p/@bknmuk");
  window.close();
});

test("back-to-top button is wired by motion.js", { skip }, async () => {
  const { window, document: d } = await open("en/index.html");
  const b = d.querySelector(".m-back-to-top-hop");
  assert.ok(b);
  assert.strictEqual(b.getAttribute("aria-label"), "Back to top");
  assert.strictEqual(d.querySelectorAll(".m-back-to-top-hop").length, 1, "no second button added");
  window.close();
});

test("menu drawer keeps keyboard focus inside while open (T-213)", { skip }, async () => {
  const { window, document: d } = await open("index.html");
  const drawer = d.querySelector(".nav-drawer");
  const summary = drawer.querySelector("summary");
  drawer.open = true;
  drawer.dispatchEvent(new window.Event("toggle"));
  assert.strictEqual(summary.getAttribute("aria-expanded"), "true");
  const links = drawer.querySelectorAll(".nav-drawer__panel a[href]");
  const last = links[links.length - 1];
  last.focus();
  const tab = new window.KeyboardEvent("keydown", { key: "Tab", bubbles: true, cancelable: true });
  last.dispatchEvent(tab);
  assert.ok(tab.defaultPrevented, "Tab on the last menu link wraps");
  assert.strictEqual(d.activeElement, summary, "focus goes back to the menu button");
  const back = new window.KeyboardEvent("keydown", { key: "Tab", shiftKey: true, bubbles: true, cancelable: true });
  summary.dispatchEvent(back);
  assert.strictEqual(d.activeElement, last, "Shift+Tab on the menu button goes to the last link");
  drawer.open = false;
  drawer.dispatchEvent(new window.Event("toggle"));
  const free = new window.KeyboardEvent("keydown", { key: "Tab", bubbles: true, cancelable: true });
  last.dispatchEvent(free);
  assert.ok(!free.defaultPrevented, "closed menu does not trap focus");
  window.close();
});

for (const [page, bookHref] of [["index.html", "booking/"], ["en/index.html", "booking/"], ["lo/index.html", "booking/"], ["booking/index.html", "../booking/"]]) {
  test(`${page}: phone action bar has booking, call, chat (LINE + WhatsApp) and 1669; floating LINE comes after it (T-213, T-218)`, { skip }, async () => {
    const { window, document: d } = await open(page);
    const bar = d.querySelector("footer .mobile-bar");
    assert.ok(bar && bar.getAttribute("aria-label"), "bar is a labelled nav");
    const hrefs = [...bar.querySelectorAll("a")].map((a) => a.getAttribute("href"));
    assert.strictEqual(hrefs[0], bookHref);
    assert.ok(/^tel:(0962932888|\+66962932888)$/.test(hrefs[1]), hrefs[1]);
    assert.strictEqual(hrefs[2], "https://line.me/R/ti/p/@bknmuk");
    assert.strictEqual(hrefs[3], "https://wa.me/66962932888");
    assert.strictEqual(hrefs[4], "tel:1669");
    assert.strictEqual(bar.querySelectorAll(".mobile-bar__list > li").length, 4, "4 columns: LINE and WhatsApp share the chat button");
    // every button has a readable name
    bar.querySelectorAll("a").forEach((a) => assert.ok(a.textContent.trim().length >= 3, a.outerHTML));
    // `.mobile-bar ~ .float-line` hides the floating button on phones: it must be a later sibling
    const float = d.querySelector(".float-line");
    assert.strictEqual(float.parentElement, bar.parentElement);
    assert.ok(bar.compareDocumentPosition(float) & window.Node.DOCUMENT_POSITION_FOLLOWING);
    const current = bar.querySelector('[aria-current="page"]');
    if (page.startsWith("booking/")) assert.strictEqual(current, bar.querySelector("a"), "booking page marks the booking button");
    else assert.strictEqual(current, null, "home page marks no bar button");
    window.close();
  });
}
