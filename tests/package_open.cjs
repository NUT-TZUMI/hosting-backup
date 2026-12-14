// Open the offline copy from disk (file://) in jsdom, as a person double-clicking it would, and send a booking request
// to LINE and to WhatsApp. Prints JSON for tests/test_package.py. Synthetic data only; nothing leaves the machine.
"use strict";
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { JSDOM, VirtualConsole } = require(process.env.JSDOM_PATH);

const out = process.argv[2];
const page = path.join(out, "site", "booking", "index.html");

(async () => {
  const errors = [];
  const fetches = [];
  const virtualConsole = new VirtualConsole();
  virtualConsole.on("jsdomError", (err) => errors.push(String(err.message || err)));
  const dom = await JSDOM.fromFile(page, {
    url: pathToFileURL(page).href, runScripts: "dangerously", resources: "usable", pretendToBeVisual: true, virtualConsole,
    beforeParse(w) {
      w.fetch = (u) => { fetches.push(String(u)); return Promise.reject(new TypeError("blocked")); };
      w.XMLHttpRequest = function () { fetches.push("XMLHttpRequest"); };
      w.HTMLElement.prototype.scrollIntoView = () => {};
    }
  });
  const w = dom.window, d = w.document;
  await new Promise((r) => (d.readyState === "complete" ? r() : w.addEventListener("load", r)));
  const f = d.getElementById("booking-form");
  const pick = (input) => { input.checked = true; input.dispatchEvent(new w.Event("change", { bubbles: true })); };
  pick(d.querySelector('input[name="service_id"][value="checkup"]'));
  pick(d.querySelector('input[name="window"][value="afternoon"]'));
  f.elements.name.value = "SYNTHETIC";
  f.elements.phone.value = "081-234-5678";
  f.elements.consent_pdpa.checked = true;
  const press = (a) => {
    let href = "";
    const catcher = (ev) => { href = ev.target.closest("a").href; ev.preventDefault(); };
    w.addEventListener("click", catcher);
    a.dispatchEvent(new w.MouseEvent("click", { bubbles: true, cancelable: true }));
    w.removeEventListener("click", catcher);
    return href;
  };
  const result = {
    form_shown: f.hidden === false,
    line_href: press(d.getElementById("line-main")),
    wa_href: press(d.getElementById("wa-main")),
    fetches, errors
  };
  w.close();
  process.stdout.write(JSON.stringify(result));
})().catch((e) => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
