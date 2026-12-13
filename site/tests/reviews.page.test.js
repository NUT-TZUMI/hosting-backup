/* Reviews row on the home pages (T-217): reviews.js in jsdom.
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

function open(page, { reduce = false, js = true } = {}) {
  const file = path.join(SITE, page);
  let html = fs.readFileSync(file, "utf8");
  if (!js) html = html.replace(/<script src="[^"]*reviews\.js" defer><\/script>/, "");
  const errors = [];
  const dom = new JSDOM(html, {
    url: pathToFileURL(file).href, runScripts: "dangerously", resources: "usable", pretendToBeVisual: true,
    beforeParse(window) {
      window.matchMedia = (q) => ({ matches: reduce && /reduce/.test(q), media: q, addEventListener() {}, removeEventListener() {} });
      window.IntersectionObserver = class { observe() {} unobserve() {} disconnect() {} };
      window.addEventListener("error", (e) => errors.push(e.message));
    }
  });
  return new Promise((resolve) => dom.window.addEventListener("load", () =>
    resolve({ window: dom.window, document: dom.window.document, errors })));
}

/* jsdom has no layout: give the row a size (3 cards of 300 px + 16 px gaps in a 600 px window) and record scrolls */
function fakeLayout(window, view) {
  const calls = [];
  Object.defineProperty(view, "clientWidth", { configurable: true, get: () => 600 });
  Object.defineProperty(view, "scrollWidth", { configurable: true, get: () => 5 * 300 + 4 * 16 });
  view.querySelectorAll(".review-card").forEach((c) => {
    c.getBoundingClientRect = () => ({ width: 300, height: 200, top: 0, left: 0, right: 300, bottom: 200 });
  });
  window.getComputedStyle = ((orig) => (el) => {
    const s = orig(el);
    return el.classList && el.classList.contains("reviews__track") ? Object.assign({}, { columnGap: "16px" }) : s;
  })(window.getComputedStyle.bind(window));
  view.scrollTo = (o) => { calls.push(o); view.scrollLeft = o.left; };
  window.dispatchEvent(new window.Event("resize"));
  return calls;
}

for (const page of ["index.html", "en/index.html", "lo/index.html"]) {
  test(`${page}: buttons scroll the reviews row by one card`, { skip }, async () => {
    const { window, document: d, errors } = await open(page);
    assert.deepStrictEqual(errors, []);
    const box = d.querySelector(".reviews__controls");
    assert.strictEqual(box.hidden, false, "JS shows the buttons");
    const [prev, next] = d.querySelectorAll(".reviews__btn");
    const view = d.getElementById("reviews-viewport");
    assert.strictEqual(prev.getAttribute("aria-controls"), view.id);
    assert.strictEqual(d.querySelectorAll("#reviews .review-card").length, 5);
    const calls = fakeLayout(window, view);
    assert.strictEqual(prev.getAttribute("aria-disabled"), "true", "at the start there is nothing before");
    assert.strictEqual(next.getAttribute("aria-disabled"), "false");
    next.click();
    assert.deepStrictEqual([calls.at(-1).left, calls.at(-1).behavior], [316, "smooth"]);
    assert.strictEqual(prev.getAttribute("aria-disabled"), "false");
    next.click(); next.click(); next.click();
    assert.strictEqual(next.getAttribute("aria-disabled"), "true", "the end of the row disables next");
    const n = calls.length;
    next.click();
    assert.strictEqual(calls.length, n, "a disabled button does nothing");
    prev.click();
    assert.strictEqual(calls.at(-1).left, view.scrollLeft);
    assert.ok(view.scrollLeft < 4 * 316);
  });

  test(`${page}: reduced motion jumps without smooth scrolling`, { skip }, async () => {
    const { window, document: d } = await open(page, { reduce: true });
    const view = d.getElementById("reviews-viewport");
    const calls = fakeLayout(window, view);
    d.querySelectorAll(".reviews__btn")[1].click();
    assert.strictEqual(calls.at(-1).behavior, "auto");
    assert.ok(!d.documentElement.classList.contains("m-js"), "entrance animations stay off");
  });

  test(`${page}: without reviews.js the row is a plain scrollable list`, { skip }, async () => {
    const { document: d } = await open(page, { js: false });
    assert.strictEqual(d.querySelector(".reviews__controls").hidden, true);
    const view = d.getElementById("reviews-viewport");
    assert.strictEqual(view.getAttribute("tabindex"), "0");
    assert.strictEqual(view.getAttribute("role"), "region");
    assert.ok(view.getAttribute("aria-label").length > 3);
    assert.strictEqual(d.querySelectorAll("#reviews img").length, 0);
  });
}
