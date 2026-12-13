/* Loads a site page in jsdom with its own scripts, and a fetch that serves site/mock/ from disk.
   jsdom is a dev-only dependency: if it is not installed, page tests are skipped.
   Install once: npm install --no-save jsdom@25   (or set JSDOM_PATH to an installed copy) */
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL, fileURLToPath } = require("node:url");

let JSDOM = null;
try { ({ JSDOM } = require(process.env.JSDOM_PATH || "jsdom")); } catch (e) { JSDOM = null; }

const SITE = path.resolve(__dirname, "..");

function load(page, query) {
  const file = path.join(SITE, page);
  const url = pathToFileURL(file).href + (query || "");
  const html = fs.readFileSync(file, "utf8");
  const calls = [];
  const dom = new JSDOM(html, {
    url, runScripts: "dangerously", resources: "usable", pretendToBeVisual: true,
    beforeParse(window) {
      window.fetch = (input, init) => {
        const u = new URL(String(input), window.location.href);
        calls.push({ url: u.href, init });
        if (u.protocol !== "file:") return Promise.reject(new TypeError("network"));
        const p = fileURLToPath(u);
        if (!fs.existsSync(p)) return Promise.resolve({ ok: false, status: 404, json: () => Promise.resolve(null) });
        const body = JSON.parse(fs.readFileSync(p, "utf8"));
        return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(body) });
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

function submit(form) {
  form.dispatchEvent(new form.ownerDocument.defaultView.Event("submit", { bubbles: true, cancelable: true }));
}

module.exports = { available: !!JSDOM, load, until, submit };
