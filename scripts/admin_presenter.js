/* Runtime-only private presenter tools loaded strictly when ?admin=1 is active.
 * Contains non-sensitive presentation helpers only (zero PII, zero salary/CRM data). */
(function () {
  "use strict";

  if (window.__OBP_ADMIN_LOADED) return;
  window.__OBP_ADMIN_LOADED = true;

  var ROOT = (document.body && document.body.getAttribute("data-root")) || "";
  var byId = function (id) { return document.getElementById(id); };

  function isIdLang() {
    return (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
  }

  function toast(msg) {
    var el = byId("toast-announcer");
    if (!el) return;
    el.textContent = "";
    window.setTimeout(function () { el.textContent = msg; }, 20);
  }

  function copyStr(text, okMsg) {
    if (window.OBPCopyText) {
      window.OBPCopyText(text, okMsg);
    } else if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { toast(okMsg); }).catch(function () {});
    }
  }

  // 1. Floating non-sensitive Presenter Bar (#admin-presenter-bar)
  var bar = document.createElement("aside");
  bar.id = "admin-presenter-bar";
  bar.className = "admin-presenter-bar";
  bar.setAttribute("aria-label", "Private presentation tools");
  bar.innerHTML =
    '<span style="color:#5EEAD4;font-weight:700;">PRESENTER</span>' +
    '<button type="button" id="deck-open-btn">Deck [P]</button>' +
    '<button type="button" id="admin-link-btn">Company Link</button>' +
    '<button type="button" id="admin-tel-btn">Telemetry</button>' +
    '<button type="button" id="grid-toggle-btn" aria-pressed="false">Grid [G]</button>' +
    '<button type="button" id="trace-toggle-btn" aria-expanded="false">Trace [S]</button>' +
    '<button type="button" id="admin-hide-btn" aria-label="Hide presenter bar">x</button>';
  document.body.appendChild(bar);

  // 2. CAD Grid Overlay (#cad-grid-overlay)
  var gridOverlay = document.createElement("div");
  gridOverlay.id = "cad-grid-overlay";
  gridOverlay.className = "cad-grid-overlay";
  gridOverlay.setAttribute("aria-hidden", "true");
  gridOverlay.hidden = true;
  gridOverlay.innerHTML =
    '<div class="cad-grid-cols"><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div>' +
    '<div id="cad-grid-hud" class="cad-grid-hud">CAD GRID 12-COL</div>';
  document.body.appendChild(gridOverlay);

  // 3. Session Trace Drawer (#scada-trace-drawer)
  var traceDrawer = document.createElement("aside");
  traceDrawer.id = "scada-trace-drawer";
  traceDrawer.className = "scada-trace-drawer";
  traceDrawer.setAttribute("aria-label", "Session telemetry trace");
  traceDrawer.hidden = true;
  traceDrawer.innerHTML =
    '<div class="scada-trace-head"><span>SESSION TRACE (KEY: S)</span><button type="button" class="bus-btn" id="trace-close-btn">Close [Esc]</button></div>' +
    '<pre id="scada-trace-log" class="scada-trace-log">[READY] Presenter trace active (?admin=1)</pre>';
  document.body.appendChild(traceDrawer);

  // 4. Interview Screen-Share Deck Dialog (#deck-dialog)
  var DECK_SLIDES = [
    { k: "01 / POSITIONING", t: "Oktafian Bayu Prakosa, S.T. · Electrical, Power & Automation Engineer", b: "B.Eng. Electrical Engineering (UII - BAN-PT Unggul & IABEE Washington Accord, GPA 3.20/4.00) · ETS TOEFL ITP 590 (Listening 63/68 C1) · Immediate start & global relocation." },
    { k: "02 / 20 kV POWER & SOLAR", t: "20 kV PDKB Distribution (Window A) & JUPAMU Solar LED Study", b: "Window A (Jan + Mar-Jun, 5 complete months): -53.4% aggregate SAIDI, -68.4% aggregate SAIFI, 0 HSE/K3 incidents + JUPAMU 1(3) community solar LED study (6 points, ~11-12 h/night, DOI 10.66031/jupamu.v1i3.297)." },
    { k: "03 / MOTOR SCADA & EMC", t: "15 kW 3-Phase Motor Protection Panel & SCADA", b: "Schneider PM2230 RS-485 (500 ms Core 1), 10 ms Core 0 Web HMI, 300/5 A Class 0.5 CTs, custom 7.0 s debounce (as-built 25.64 A / 29.49 A; IE3 ref 29.14 A), Fuji SC-N2 40 A AC-3 (Ith 60 A, +37.3% IE3 / +56.0% as-built)." },
    { k: "04 / PLC & SAFETY", t: "Siemens S7-1200 (TIA Portal) & TwinCAT 3 Suite", b: "10 IEC 61131-3 LAD/FBD/SCL modules, hardwired NC E-Stop (%I0.1), mutual exclusion interlocks verified across 10,000 Python fuzzer scans (simulation, 0 overlaps)." },
    { k: "05 / ENTERPRISE SOFTWARE", t: "Enterprise Cost Governance & Pricing Automation Platform", b: "Laravel 11 / PHP 8.3, Role-Based Access Control (RBAC), SHA-256 append-only audit chain, -85% ETag 304 bandwidth cut, 394 automated tests (> 6,255 assertions), 0 CVEs." },
    { k: "06 / EMBEDDED IIOT & THESIS", t: "Solar 4G LTE Paddy Telemetry (UII Thesis)", b: "Defended UII DSpace thesis (Handle 123456789/58423, 2-person team): Arduino UNO + SIM7000E 4G LTE + 12 V 7 Ah SLA + XL4015, 93.34% FC-28 moisture accuracy (n=50, Table 5.1)." }
  ];
  var deckIdx = 0;
  var deckDialog = document.createElement("dialog");
  deckDialog.id = "deck-dialog";
  deckDialog.className = "modal-dialog deck-dialog";
  deckDialog.setAttribute("aria-labelledby", "deck-heading");
  deckDialog.innerHTML =
    '<div class="deck-bar"><div class="deck-title-wrap"><span class="ask-badge mono">PRESENTATION DECK · KEY [P]</span><h2 id="deck-heading">Executive Walkthrough</h2></div>' +
    '<div class="deck-controls"><span id="deck-counter" class="mono">1 / 6</span><button type="button" class="hdr-btn" id="deck-prev-btn">Prev</button><button type="button" class="hdr-btn" id="deck-next-btn">Next</button><button type="button" class="hdr-btn" id="deck-close-btn">Close (Esc)</button></div></div>' +
    '<div id="deck-stage" class="deck-stage" tabindex="0" aria-live="polite"></div>';
  document.body.appendChild(deckDialog);

  function renderSlide() {
    var s = DECK_SLIDES[deckIdx] || DECK_SLIDES[0];
    var cnt = byId("deck-counter");
    var st = byId("deck-stage");
    if (cnt) cnt.textContent = (deckIdx + 1) + " / " + DECK_SLIDES.length;
    if (st) {
      st.innerHTML = '<div style="padding:18px;"><span class="item-kicker">' + s.k + '</span><h3 style="margin:8px 0 12px;">' + s.t + '</h3><p style="line-height:1.6;">' + s.b + '</p></div>';
    }
  }

  function openDeck() {
    renderSlide();
    if (typeof deckDialog.showModal === "function" && !deckDialog.open) deckDialog.showModal();
  }

  // 5. Company Share-Link Generator Dialog (#personalize-popover)
  var linkDialog = document.createElement("dialog");
  linkDialog.id = "personalize-popover";
  linkDialog.className = "modal-dialog";
  linkDialog.setAttribute("aria-labelledby", "admin-link-heading");
  linkDialog.innerHTML =
    '<div class="modal-bar"><h2 id="admin-link-heading">Tailored Company Link Builder</h2><button type="button" class="hdr-btn" id="admin-link-close">Close (Esc)</button></div>' +
    '<div class="contact-form-grid" style="margin-top:10px;">' +
    '<div class="contact-field"><label for="personalize-company-input">Company Name</label><input id="personalize-company-input" class="ask-input" type="text" maxlength="60" placeholder="e.g. Siemens Energy, PT PLN"></div>' +
    '<div class="contact-field"><label for="personalize-role-select">Target Role</label><select id="personalize-role-select" class="ask-input"><option value="power">20 kV Power &amp; Grid</option><option value="automation">PLC / SCADA</option><option value="datacenter">Data Center Controls</option><option value="software">IIoT &amp; Fullstack</option><option value="risk">OT Governance &amp; Risk</option></select></div>' +
    '</div>' +
    '<p class="mono matcher-latency" id="personalize-preview-url" style="margin:10px 0;">https://oktafianbp.github.io/?role=power&amp;mode=hr</p>' +
    '<button type="button" class="btn btn-primary btn-sm" id="personalize-copy-btn">Copy Tailored Link</button>';
  document.body.appendChild(linkDialog);

  function refreshLinkPreview() {
    var c = (byId("personalize-company-input") && byId("personalize-company-input").value || "").trim();
    var r = (byId("personalize-role-select") && byId("personalize-role-select").value) || "power";
    var u = "https://oktafianbp.github.io/?role=" + encodeURIComponent(r) + "&mode=hr" + (c ? "&company=" + encodeURIComponent(c) : "");
    var out = byId("personalize-preview-url");
    if (out) out.textContent = u;
    return u;
  }

  // 6. System Telemetry Dialog (#admin-telemetry-dialog)
  var telDialog = document.createElement("dialog");
  telDialog.id = "admin-telemetry-dialog";
  telDialog.className = "modal-dialog";
  telDialog.setAttribute("aria-labelledby", "admin-tel-heading");
  telDialog.innerHTML =
    '<div class="modal-bar"><h2 id="admin-tel-heading">System Telemetry (Private View)</h2><button type="button" class="hdr-btn" id="admin-tel-close">Close (Esc)</button></div>' +
    '<div class="tools-telemetry" style="margin-top:10px;">' +
    '<div class="tel-row"><span>Origin</span><code id="tel-origin">--</code></div>' +
    '<div class="tel-row"><span>/api/health</span><code id="tel-health">Standby</code></div>' +
    '<div class="tel-row"><span>WebGL Slots</span><code id="tel-webgl">0/4</code></div>' +
    '<div class="tel-row"><span>3D Assets</span><code id="tel-glb">10 GLB · 669.6 KB</code></div>' +
    '<div class="tel-row"><span>SW Cache</span><code id="tel-sw">obp-workspace-v21-4-1</code></div>' +
    '</div>';
  document.body.appendChild(telDialog);

  function openTelemetry() {
    var host = (window.location && window.location.hostname) || "local";
    var isCf = host.indexOf(".pages.dev") !== -1;
    var isGh = host === "oktafianbp.github.io";
    if (byId("tel-origin")) byId("tel-origin").textContent = isCf ? "Cloudflare Pages" : (isGh ? "GitHub Pages" : "Local (" + host + ")");
    if (byId("tel-webgl")) {
      var gl = window.OBP3D && typeof window.OBP3D.getStats === "function" ? window.OBP3D.getStats() : null;
      byId("tel-webgl").textContent = gl ? (gl.activeContexts + "/4 GL") : "Standby";
    }
    if (byId("tel-health")) {
      if (isCf || isGh) {
        var t0 = performance.now();
        byId("tel-health").textContent = "Probing...";
        fetch((isCf ? "" : "https://oktafianbp-portfolio.pages.dev") + "/api/health", { cache: "no-store" })
          .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
          .then(function (d) { byId("tel-health").textContent = "HTTP 200 · " + Math.max(1, Math.round(performance.now() - t0)) + " ms" + (d && d.colo ? " (" + d.colo + ")" : ""); })
          .catch(function () { byId("tel-health").textContent = "Offline / Static"; });
      } else {
        byId("tel-health").textContent = "Local Preview";
      }
    }
    if (typeof telDialog.showModal === "function" && !telDialog.open) telDialog.showModal();
  }

  function toggleGrid() {
    var active = !document.documentElement.classList.contains("cad-grid-on");
    document.documentElement.classList.toggle("cad-grid-on", active);
    gridOverlay.hidden = !active;
    var gb = byId("grid-toggle-btn");
    if (gb) gb.setAttribute("aria-pressed", active ? "true" : "false");
    var hud = byId("cad-grid-hud");
    if (hud) hud.textContent = "CAD GRID 12-COL · " + window.innerWidth + "x" + window.innerHeight + "px";
  }

  function toggleTrace() {
    traceDrawer.hidden = !traceDrawer.hidden;
    var tb = byId("trace-toggle-btn");
    if (tb) tb.setAttribute("aria-expanded", traceDrawer.hidden ? "false" : "true");
  }

  byId("deck-open-btn").addEventListener("click", openDeck);
  byId("deck-prev-btn").addEventListener("click", function () { deckIdx = (deckIdx - 1 + DECK_SLIDES.length) % DECK_SLIDES.length; renderSlide(); });
  byId("deck-next-btn").addEventListener("click", function () { deckIdx = (deckIdx + 1) % DECK_SLIDES.length; renderSlide(); });
  byId("deck-close-btn").addEventListener("click", function () { deckDialog.close(); });
  byId("admin-link-btn").addEventListener("click", function () { refreshLinkPreview(); if (typeof linkDialog.showModal === "function") linkDialog.showModal(); });
  byId("admin-link-close").addEventListener("click", function () { linkDialog.close(); });
  byId("personalize-company-input").addEventListener("input", refreshLinkPreview);
  byId("personalize-role-select").addEventListener("change", refreshLinkPreview);
  byId("personalize-copy-btn").addEventListener("click", function () { copyStr(refreshLinkPreview(), isIdLang() ? "Tautan perusahaan disalin." : "Copied company link."); });
  byId("admin-tel-btn").addEventListener("click", openTelemetry);
  byId("admin-tel-close").addEventListener("click", function () { telDialog.close(); });
  byId("grid-toggle-btn").addEventListener("click", toggleGrid);
  byId("trace-toggle-btn").addEventListener("click", toggleTrace);
  byId("trace-close-btn").addEventListener("click", function () { traceDrawer.hidden = true; });
  byId("admin-hide-btn").addEventListener("click", function () { bar.hidden = true; });

  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    var tag = ((document.activeElement && document.activeElement.tagName) || "").toLowerCase();
    if (tag === "input" || tag === "textarea" || tag === "select") return;
    if (document.querySelector("dialog[open]")) return;
    var k = (e.key || "").toLowerCase();
    if (k === "p") { e.preventDefault(); openDeck(); }
    else if (k === "g") { e.preventDefault(); toggleGrid(); }
    else if (k === "s") { e.preventDefault(); toggleTrace(); }
  });
})();
