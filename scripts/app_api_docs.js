/* Oktafian Bayu Prakosa REV 18.2 - /api-docs/ OpenAPI 3.1 & Remote MCP Server Live Playground */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  if (!byId("api-live-output")) return;
  var EDGE_BASE = "https://oktafianbp-portfolio.pages.dev";

  function clearOutputI18n(out) {
    if (out && out.hasAttribute("data-i18n")) out.removeAttribute("data-i18n");
  }

  if (byId("mcp-copy-cfg")) {
    byId("mcp-copy-cfg").addEventListener("click", function () {
      var txt = byId("mcp-config-snippet").textContent;
      if (typeof window.OBPCopyText === "function") window.OBPCopyText(txt, "MCP Client config copied.");
    });
  }

  async function runRequest(label, url, opts) {
    var pill = byId("api-status-pill");
    var out = byId("api-live-output");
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
        pill.className = "alarm-badge mono " + (res.ok ? "alarm-normal" : "alarm-unack-active");
        pill.textContent = "HTTP " + res.status + " · " + ms + " ms";
      }
      out.textContent = label + "\n" + txt.slice(0, 6000);
    } catch (e) {
      if (pill) {
        pill.className = "alarm-badge alarm-unack-active mono";
        pill.textContent = "NETWORK ERR";
      }
      out.textContent = "Request failed (offline or CORS blocked locally): " + String(e);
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
    motor_calc: { jsonrpc: "2.0", id: 2, method: "tools/call", params: { name: "solve_iec60947_motor", arguments: { power_kw: 15, voltage_v: 380, pf: 0.889 } } },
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
})();
