/* Loads a site page in jsdom with its own scripts, and a fetch that records every call and answers none
   (the site fetches nothing: tests assert calls is empty).
   jsdom is a dev-only dependency: if it is not installed, page tests are skipped.
   Install once: npm install --no-save jsdom@25   (or set JSDOM_PATH to an installed copy) */
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

let JSDOM = null;
try { ({ JSDOM } = require(process.env.JSDOM_PATH || "jsdom")); } catch (e) { JSDOM = null; }

const SITE = path.resolve(__dirname, "..");

/* options.html: optional function(html) -> html, to change the page before it loads.
   options.url: the address the page is served at (the 404 page is served at any missing address, T-219 round 7). */
function load(page, query, options) {
  const file = path.join(SITE, page);
  const url = (options && options.url) || pathToFileURL(file).href + (query || "");   // options.url: serve the file at another address (404)
  let html = fs.readFileSync(file, "utf8");
  if (options && typeof options.html === "function") html = options.html(html);
  const calls = [];
  const dom = new JSDOM(html, {
    url, runScripts: "dangerously", resources: "usable", pretendToBeVisual: true,
    beforeParse(window) {
      window.fetch = (input, init) => {
        calls.push({ url: new URL(String(input), window.location.href).href, init });
        return Promise.reject(new TypeError("network"));
      };
      window.HTMLElement.prototype.scrollIntoView = function () {};
    }
  });
  return new Promise((resolve) => dom.window.addEventListener("load", () => resolve({ dom, window: dom.window, document: dom.window.document, calls })));
}

function until(check, ms) {
  const end = Date.now() + (ms || 3000);
  return new Promise((resolve, reject) => {
    (function poll() {
      let ok = false;
      try { ok = check(); } catch (e) { ok = false; }
      if (ok) return resolve();
      if (Date.now() > end) return reject(new Error("timed out waiting for page"));
      setTimeout(poll, 25);
    })();
  });
}

/* Enter in a field, as a browser sends it: a keydown on the field (a form with several fields and no submit button is
   never submitted by Enter, so a synthetic submit would test nothing real) */
function enter(input) {
  const ev = new input.ownerDocument.defaultView.KeyboardEvent("keydown", { key: "Enter", bubbles: true, cancelable: true });
  input.dispatchEvent(ev);
  return ev.defaultPrevented;
}

function submit(form) {
  const ev = new form.ownerDocument.defaultView.Event("submit", { bubbles: true, cancelable: true });
  form.dispatchEvent(ev);
  return ev.defaultPrevented;
}

module.exports = { available: !!JSDOM, load, until, submit, enter };
