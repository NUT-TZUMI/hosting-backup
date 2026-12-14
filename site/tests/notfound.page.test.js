/* T-219 round 7: site/404.html is served by GitHub Pages at any missing address. Under /en/ or /lo/ it shows the
   English or Lao block; elsewhere the Thai block. Run: node --test site/tests/*.test.js */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const H = require("./harness.js");
const skip = !H.available && "jsdom not installed";
const SITE = path.resolve(__dirname, "..");
const at = (rel) => pathToFileURL(path.join(SITE, rel)).href;

function shown(d) {
  return [...d.querySelectorAll("[data-nf-lang]")].filter((n) => !n.hidden).map((n) => n.getAttribute("data-nf-lang"));
}

test("404 at a Thai, English or Lao address shows that language's block, with links into that language", { skip }, async () => {
  for (const [rel, lang, h1, home] of [
    ["no-such-page/", "th", "ไม่พบหน้านี้", "./"],
    ["booking/old/", "th", "ไม่พบหน้านี้", "./"],
    ["en/no-such-page/", "en", "Page not found", "en/"],
    ["lo/booking/old/", "lo", "ບໍ່ພົບໜ້ານີ້", "lo/"]
  ]) {
    const { document: d, window } = await H.load("404.html", "", { url: at(rel) });
    assert.deepStrictEqual(shown(d), [lang], rel);
    const block = d.querySelector(`[data-nf-lang="${lang}"]`);
    assert.strictEqual(block.querySelector("h1").textContent.replace(/\s+/g, ""), h1.replace(/\s+/g, ""), rel);
    assert.strictEqual(block.querySelector(".nf__actions .btn--primary").getAttribute("href"), home, rel);
    if (lang !== "th") {
      assert.strictEqual(block.getAttribute("lang"), lang);
      assert.match(d.title, lang === "en" ? /^Page not found/ : /^ບໍ່ພົບໜ້ານີ້/);
      assert.strictEqual(d.querySelector(`section[aria-labelledby="nf-h-${lang}"]`).closest("[data-nf-lang]"), block);
    }
    window.close();
  }
});

test("404 under a host path that holds /en/ or /site/ uses only the part after the last /site/ or /colorectal-risk-quiz/", { skip }, async () => {
  for (const [url, lang, base] of [
    ["https://hospital.example/en/khonkaen/site/no-such-page", "th", "https://hospital.example/en/khonkaen/site/"],
    ["https://hospital.example/site/clinics/site/lo/old/", "lo", "https://hospital.example/site/clinics/site/"],
    ["https://hospital.example/th/colorectal-risk-quiz/old", "th", "https://hospital.example/th/site/"],
    ["https://hospital.example/en/colorectal-risk-quiz/en/nope", "en", "https://hospital.example/en/site/"],
    ["https://hospital.example/x/colorectal-risk-quiz/lo/nope", "lo", "https://hospital.example/x/site/"]
  ]) {
    const { document: d, window } = await H.load("404.html", "", { url });
    assert.deepStrictEqual(shown(d), [lang], url);
    assert.strictEqual(d.baseURI, base, url);
    window.close();
  }
});

test("404 keeps noindex and adds no endless motion", { skip }, async () => {
  const { document: d, window } = await H.load("404.html", "", { url: at("en/x/") });
  assert.match(d.querySelector('meta[name="robots"]').content, /noindex/);
  assert.doesNotMatch(d.documentElement.outerHTML, /infinite|setInterval/);
  window.close();
});
