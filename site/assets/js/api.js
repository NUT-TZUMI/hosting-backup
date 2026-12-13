/* api.js — the only place the site talks to the backend (/api/v1, docs/openapi.yaml v0.2).
   Three modes (T-209):
     "off"  (default) no backend is configured: the booking and contact pages hand the request to LINE @bknmuk
            and the phone, and nothing here is called.
     "live" a real API base is set, either <meta name="bkn-api-base" content="https://<api host>/api/v1">
            or window.BKN_API_BASE before this script (deploy config).
     "mock" tests only: no real base and ?mock=<scenario> in the page address. Answers come from site/mock/*.json.
            Scenarios: 1 (normal) | offline | 409 | 429 | 500 | empty. Never active on a normal visit.
   Owner: Claude (frontend). Tasks: T-203, T-204, T-209. */
(function (root) {
  "use strict";
  var script = document.currentScript;
  var MOCK_BASE = new URL("../../mock/", script ? script.src : root.location.href).href;
  function configuredBase() {
    var meta = document.querySelector('meta[name="bkn-api-base"]');
    var value = typeof root.BKN_API_BASE === "string" && root.BKN_API_BASE.trim() ? root.BKN_API_BASE
      : (meta && meta.getAttribute("content") || "");
    value = String(value).trim();
    return /^https:\/\/[^\s]+$/i.test(value) ? value.replace(/\/$/, "") : "";
  }
  var BASE = configuredBase();
  /* Mock data only on a developer machine (file: or localhost), never on the published site (T-209 review). */
  var LOCAL = root.location.protocol === "file:" || /^(localhost|127\.0\.0\.1|\[::1\])$/.test(root.location.hostname);
  var scenario = BASE || !LOCAL ? null : new URLSearchParams(root.location.search).get("mock");
  var MOCK = !BASE && !!scenario;
  var MODE = BASE ? "live" : (MOCK ? "mock" : "off");
  var TIMEOUT_MS = 15000;
  var LANG = root.BKNText ? root.BKNText.lang : "th";   // i18n.js: page language, sent as Accept-Language (T-207)

  /* Every failure is an ApiError: status 0 = network / timeout (show phone + LINE fallback). */
  function ApiError(status, body) {
    var err = (body && body.error) || {};
    this.name = "ApiError";
    this.status = status;
    this.code = err.code || (status === 0 ? "network_error" : "server_error");
    this.field = err.field || null;
    this.message = err.message || "";
  }
  ApiError.prototype = Object.create(Error.prototype);

  function isFallback(e) {             // contract §3: network error or 5xx → contact fallback block
    return !(e instanceof ApiError) || e.status === 0 || e.status >= 500;
  }

  function getJSON(url) {
    return fetch(url, { headers: { Accept: "application/json", "Accept-Language": LANG } }).then(function (r) {
      if (!r.ok) throw new ApiError(r.status, null);
      return r.json();
    });
  }

  function call(method, path, body) {
    if (!BASE) return Promise.reject(new ApiError(0, null));   // "off" mode never talks to a server
    var ctrl = typeof AbortController === "function" ? new AbortController() : null;
    var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, TIMEOUT_MS) : null;
    return fetch(BASE + path, {
      method: method,
      headers: { "Content-Type": "application/json", "Accept": "application/json", "Accept-Language": LANG },
      body: body ? JSON.stringify(body) : undefined,
      signal: ctrl ? ctrl.signal : undefined,
      credentials: "omit"
    }).then(function (r) {
      return r.json().catch(function () { return null; }).then(function (data) {
        if (r.ok) return data;
        throw new ApiError(r.status, data);
      });
    }, function () {
      throw new ApiError(0, null);
    }).finally(function () { if (timer) clearTimeout(timer); });
  }

  /* ---------- mock answers (shapes from site/mock/, never echo personal data) ---------- */
  function mockFail() {
    var map = { offline: 0, "409": 409, "429": 429, "500": 500 };
    if (!(scenario in map)) return null;
    var status = map[scenario];
    if (status === 0) return Promise.reject(new ApiError(0, null));
    var file = { 409: "error-slot-unavailable.json", 429: "error-rate-limited.json", 500: "error-server.json" }[status];
    return getJSON(MOCK_BASE + file).then(function (body) { throw new ApiError(status, body); });
  }

  function delay(value) {
    return new Promise(function (resolve) { setTimeout(function () { resolve(value); }, 400); });
  }

  function mockReference() {
    var abc = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ", s = "";
    for (var i = 0; i < 5; i++) s += abc[Math.floor(Math.random() * abc.length)];
    return "MOCK-" + s;
  }

  var api = {
    mode: MODE,
    enabled: MODE !== "off",
    isMock: MOCK,
    ApiError: ApiError,
    isFallback: isFallback,

    services: function () {
      return MOCK ? getJSON(MOCK_BASE + (LANG === "th" ? "services.json" : "services." + LANG + ".json")) : call("GET", "/services");
    },

    slots: function (serviceId, date) {
      if (!MOCK) return call("GET", "/slots?service_id=" + encodeURIComponent(serviceId) + "&date=" + encodeURIComponent(date));
      if (scenario === "offline") return Promise.reject(new ApiError(0, null));
      if (scenario === "empty") return delay([]);
      return getJSON(MOCK_BASE + "slots.json").then(function (all) {
        /* mock slots are stored for one sample day; move them to the requested date */
        return delay(all.filter(function (s) { return s.service_id === serviceId; }).map(function (s) {
          return { start: date + s.start.slice(10), end: date + s.end.slice(10), service_id: s.service_id, available: s.available };
        }));
      });
    },

    createBooking: function (payload) {
      if (!MOCK) return call("POST", "/bookings", payload);
      /* same shape as mock/booking-created.json: documented fields only, always pending */
      var out = { reference: mockReference(), status: "pending", service_id: payload.service_id, slot_start: payload.slot_start };
      if (payload.visit_mode) out.visit_mode = payload.visit_mode;
      return mockFail() || delay(out);
    },

    createLead: function (payload) {
      if (!MOCK) return call("POST", "/leads", payload);
      return mockFail() || getJSON(MOCK_BASE + "lead-created.json").then(delay);
    }
  };

  root.BKNApi = api;
})(window);
