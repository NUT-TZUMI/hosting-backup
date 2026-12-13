// Drive the actual page scripts against the loopback HTTPS listener. No mock API.
"use strict";
const assert = require("node:assert/strict");
const { JSDOM, ResourceLoader, VirtualConsole } = require(process.env.JSDOM_PATH);
const { until, submit } = require("../site/tests/harness.js");
const [origin, day] = process.argv.slice(2);

class LocalOnly extends ResourceLoader {
  fetch(url, options) {
    if (new URL(url).origin !== origin) return null;
    return super.fetch(url, { ...options, strictSSL: true });
  }
}

async function visit(path, act) {
  const response = await fetch(origin + path, { redirect: "error" });
  assert.equal(response.status, 200);
  const errors = [];
  const virtualConsole = new VirtualConsole();
  virtualConsole.on("jsdomError", (err) => errors.push(err.message));
  const dom = new JSDOM(await response.text(), {
    pretendToBeVisual: true, virtualConsole,
    url: response.url, runScripts: "dangerously", resources: new LocalOnly(),
    beforeParse(w) {
      w.HTMLElement.prototype.scrollIntoView = () => {};
      w.AbortController = AbortController;
      w.fetch = (url, options) => {
        assert.equal(new URL(url).origin, origin);
        return fetch(url, { ...options, redirect: "error" });
      };
    },
  });
  try {
    await until(() => dom.window.document.readyState === "complete", 8000);
    assert.equal(dom.window.BKNApi.mode, "live");
    const result = await act(dom.window.document);
    assert.deepEqual(errors, []);
    return result;
  } finally {
    dom.window.close();
  }
}

function fill(form) {
  form.elements.name.value = "SYNTHETIC";
  form.elements.phone.value = "+856 00 0000 0000";
  form.elements.consent_pdpa.checked = true;
  submit(form);
}

async function run() {
  const refs = [];
  for (const [prefix, mode] of [["/", "hospital_in_person"], ["/lo/", "clinic_telemedicine"]]) {
    const ref = await visit(prefix + "booking/", async (d) => {
      const service = '#service-list input[value="mock-specialist"]';
      await until(() => d.querySelector(service));
      d.getElementById("booking-date").value = day;
      d.querySelector(service).click();
      d.querySelector('#mode-list input[value="' + mode + '"]').click();
      const slot = '#slot-list input:not(:disabled)';
      await until(() => d.querySelector(slot));
      assert.equal(d.querySelector(slot).value.slice(0, 10), day);
      d.querySelector(slot).click();
      fill(d.getElementById("booking-form"));
      await until(() => !d.getElementById("booking-done").hidden);
      const ref = d.getElementById("done-ref").textContent;
      assert.match(ref, /^BKN-[A-Z0-9]{5}$/);
      return ref;
    });
    refs.push(ref);
  }
  await visit("/en/contact/?topic=booking", async (d) => {
    const form = d.getElementById("lead-form");
    assert.equal(form.elements.topic.value, "booking");
    fill(form);
    await until(() => !d.getElementById("lead-done").hidden);
    assert.equal(form.hidden, true);
  });
  process.stdout.write(JSON.stringify(refs));
}
run().catch((err) => { console.error(err); process.exitCode = 1; });
