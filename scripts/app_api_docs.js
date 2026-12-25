/* Oktafian Bayu Prakosa API v2.5 - /api-docs/ OpenAPI 3.1, Edge Origin Switcher & Remote MCP Console */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  if (!byId("api-live-output")) return;
  var EDGE_BASE = "https://api.minutes.my.id";

  function clearOutputI18n(out) {
    if (out && out.hasAttribute("data-i18n")) out.removeAttribute("data-i18n");
  }

  function updateOriginLinks(origin) {
    EDGE_BASE = origin || "https://api.minutes.my.id";
    if (byId("mcp-config-snippet")) {
      byId("mcp-config-snippet").textContent = JSON.stringify({
        mcpServers: {
          "oktafianbp-dossier": {
            type: "http",
            url: EDGE_BASE + "/api/mcp",
          },
        },
      }, null, 2);
    }
    if (byId("api-raw-openapi-link")) {
      byId("api-raw-openapi-link").setAttribute("href", EDGE_BASE + "/api/openapi.json");
    }
    document.querySelectorAll("a[data-api-preview], a[data-api-download]").forEach(function (el) {
      var p = el.getAttribute("data-api-preview") || el.getAttribute("data-api-download");
      if (p) el.setAttribute("href", EDGE_BASE + p);
    });
    if (byId("api-active-curl")) {
      byId("api-active-curl").textContent = "curl -s \"" + EDGE_BASE + "/api/health\"";
    }
  }

  document.querySelectorAll("[data-edge-origin]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll("[data-edge-origin]").forEach(function (b) {
        var act = b === btn;
        b.classList.toggle("is-active", act);
        b.setAttribute("aria-pressed", act ? "true" : "false");
      });
      updateOriginLinks(btn.getAttribute("data-edge-origin"));
    });
  });

  if (byId("mcp-copy-cfg")) {
    byId("mcp-copy-cfg").addEventListener("click", function () {
      var txt = byId("mcp-config-snippet").textContent;
      if (typeof window.OBPCopyText === "function") window.OBPCopyText(txt, "MCP Client config copied.");
    });
  }

  async function runRequest(label, url, opts) {
    var pill = byId("api-status-pill");
    var out = byId("api-live-output");
    var hdrEl = byId("api-headers-meta");
    clearOutputI18n(out);
    if (pill) {
      pill.className = "alarm-badge alarm-normal mono";
      pill.textContent = "FETCHING...";
    }
    var t0 = performance.now();
    try {
      var res = await fetch(url, opts || {});
      var ms = Math.round(performance.now() - t0);
      var txt = await res.text();
      if (pill) {
        pill.className = "alarm-badge mono " + (res.ok || res.status === 304 ? "alarm-normal" : "alarm-unack-active");
        pill.textContent = "HTTP " + res.status + " · " + ms + " ms";
      }
      if (hdrEl) {
        var st = res.headers.get("Server-Timing") || "-";
        var rid = res.headers.get("X-Request-Id") || "-";
        var et = res.headers.get("ETag") || "-";
        var cc = res.headers.get("Cache-Control") || "-";
        hdrEl.textContent = "ETag: " + et + " | Server-Timing: " + st + " | X-Request-Id: " + rid + " | Cache-Control: " + cc;
      }
      out.textContent = label + "\n" + (res.status === 304 ? "(HTTP 304 Not Modified - Conditional ETag cache hit, 0 body bytes transferred)" : txt.slice(0, 6000));
      return res;
    } catch (e) {
      if (pill) {
        pill.className = "alarm-badge alarm-unack-active mono";
        pill.textContent = "NETWORK ERR";
      }
      out.textContent = "Request failed (offline or CORS blocked locally): " + String(e);
      return null;
    }
  }

  document.querySelectorAll("[data-api-get]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var path = btn.getAttribute("data-api-get");
      var url = EDGE_BASE + path;
      if (byId("api-active-curl")) byId("api-active-curl").textContent = "curl -s \"" + url + "\"";
      runRequest("GET " + url, url, { method: "GET" });
    });
  });

  if (byId("api-run-calc-motor")) {
    byId("api-run-calc-motor").addEventListener("click", function () {
      var kw = encodeURIComponent((byId("api-cm-kw") && byId("api-cm-kw").value) || "15");
      var v = encodeURIComponent((byId("api-cm-v") && byId("api-cm-v").value) || "380");
      var pf = encodeURIComponent((byId("api-cm-pf") && byId("api-cm-pf").value) || "0.85");
      var eff = encodeURIComponent((byId("api-cm-eff") && byId("api-cm-eff").value) || "0.92");
      var url = EDGE_BASE + "/api/calc-motor?kw=" + kw + "&v=" + v + "&pf=" + pf + "&eff=" + eff + "&tx_kva=630&tx_z=4.5";
      if (byId("api-active-curl")) byId("api-active-curl").textContent = "curl -s \"" + url + "\"";
      runRequest("GET " + url, url, { method: "GET" });
    });
  }
  if (byId("api-run-ask")) {
    byId("api-run-ask").addEventListener("click", function () {
      var q = encodeURIComponent(((byId("api-ask-q") && byId("api-ask-q").value) || "motor").trim());
      var lg = encodeURIComponent((byId("api-ask-lang") && byId("api-ask-lang").value) || "en");
      var url = EDGE_BASE + "/api/ask?q=" + q + "&lang=" + lg;
      if (byId("api-active-curl")) byId("api-active-curl").textContent = "curl -s \"" + url + "\"";
      runRequest("GET " + url, url, { method: "GET" });
    });
  }
  if (byId("api-run-jd")) {
    byId("api-run-jd").addEventListener("click", function () {
      var preset = encodeURIComponent((byId("api-jd-preset") && byId("api-jd-preset").value) || "power");
      var jd = ((byId("api-jd-q") && byId("api-jd-q").value) || "").trim();
      var url = EDGE_BASE + "/api/jd-match?preset=" + preset + (jd ? "&q=" + encodeURIComponent(jd) : "");
      if (byId("api-active-curl")) byId("api-active-curl").textContent = "curl -s \"" + url + "\"";
      runRequest("GET " + url, url, { method: "GET" });
    });
  }

  if (byId("api-test-etag")) {
    byId("api-test-etag").addEventListener("click", async function () {
      var url = EDGE_BASE + "/api/openapi.json";
      var first = await runRequest("GET " + url + " (Pass 1: Acquire ETag)", url, { method: "GET" });
      if (!first) return;
      var etag = first.headers.get("ETag");
      if (!etag) return;
      if (byId("api-active-curl")) byId("api-active-curl").textContent = "curl -i -H 'If-None-Match: " + etag + "' \"" + url + "\"";
      await runRequest("GET " + url + " (Pass 2: If-None-Match: " + etag + ")", url, {
        method: "GET",
        headers: { "If-None-Match": etag },
      });
    });
  }

  document.querySelectorAll("[data-api-preview], [data-api-download]").forEach(function (el) {
    el.addEventListener("click", function () {
      var path = el.getAttribute("data-api-preview") || el.getAttribute("data-api-download");
      var url = EDGE_BASE + path;
      if (byId("api-active-curl")) byId("api-active-curl").textContent = "curl -s \"" + url + "\"";
    });
  });

  document.querySelectorAll("[data-api-curl]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var path = btn.getAttribute("data-api-curl");
      var cmd = "curl -s \"" + EDGE_BASE + path + "\"";
      if (byId("api-active-curl")) byId("api-active-curl").textContent = cmd;
      if (typeof window.OBPCopyText === "function") window.OBPCopyText(cmd, "curl command copied.");
    });
  });

  document.querySelectorAll("[data-api-curl-post]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var path = btn.getAttribute("data-api-curl-post");
      var url = EDGE_BASE + path;
      var schemaEl = byId("api-contact-payload-schema");
      var payload = schemaEl ? schemaEl.textContent.replace(/\s+/g, " ").trim() : "{\"name\":\"Hiring Manager\",\"email\":\"recruiter@company.com\",\"track\":\"hybrid\",\"message\":\"OT-IT inquiry\",\"turnstile_token\":\"<token>\"}";
      var cmd = "curl -s -X POST \"" + url + "\" -H \"Content-Type: application/json\" -d '" + payload + "'";
      if (byId("api-active-curl")) byId("api-active-curl").textContent = cmd;
      var out = byId("api-live-output");
      var pill = byId("api-status-pill");
      if (out) {
        clearOutputI18n(out);
        out.textContent = "POST " + url + " (Turnstile Protected / Fail-Closed)\nNo unauthenticated POST fired from /api-docs/. Submit via the Contact modal with a live Turnstile challenge, or copy the curl command above.\n\nExpected schema:\n" + (schemaEl ? schemaEl.textContent : payload);
      }
      if (pill) {
        pill.className = "alarm-badge alarm-latched mono";
        pill.textContent = "TURNSTILE GATED";
      }
      if (typeof window.OBPCopyText === "function") window.OBPCopyText(cmd, "POST curl template copied.");
    });
  });

  var MCP_PAYLOADS = {
    tools_list: { jsonrpc: "2.0", id: 1, method: "tools/list", params: {} },
    motor_calc: { jsonrpc: "2.0", id: 2, method: "tools/call", params: { name: "solve_iec60947_motor", arguments: { power_kw: 15, voltage_v: 380, pf: 0.85, efficiency: 0.92, tx_kva: 630, tx_z: 4.5, trip_class: "10A" } } },
    jd_fit: { jsonrpc: "2.0", id: 3, method: "tools/call", params: { name: "evaluate_jd_fit", arguments: { job_description: "Siemens S7-1200 PLC, Modbus RS-485 SCADA, 20 kV switchgear & IEC 60947 protection" } } },
    qa: { jsonrpc: "2.0", id: 4, method: "tools/call", params: { name: "query_verified_evidence", arguments: { query: "PT PLN 20 kV PDKB energy saved", lang: "en" } } },
  };
  document.querySelectorAll("[data-mcp-call]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var key = btn.getAttribute("data-mcp-call");
      var body = JSON.stringify(MCP_PAYLOADS[key] || MCP_PAYLOADS.tools_list);
      var url = EDGE_BASE + "/api/mcp";
      if (byId("api-active-curl")) {
        byId("api-active-curl").textContent = "curl -s -X POST " + url + " -H \"Content-Type: application/json\" -d '" + body + "'";
      }
      runRequest("POST " + url, url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: body,
      });
    });
  });

  if (byId("api-copy-curl")) {
    byId("api-copy-curl").addEventListener("click", function () {
      var txt = byId("api-active-curl").textContent;
      if (typeof window.OBPCopyText === "function") window.OBPCopyText(txt, "curl command copied.");
    });
  }
  if (byId("api-copy-response")) {
    byId("api-copy-response").addEventListener("click", function () {
      var txt = byId("api-live-output").textContent;
      if (typeof window.OBPCopyText === "function") window.OBPCopyText(txt, "API response copied.");
    });
  }
})();
