(function () {
  "use strict";

  function byId(id) {
    return document.getElementById(id);
  }

  function toast(msg) {
    if (typeof window.OBPToast === "function") window.OBPToast(msg);
  }

  function copyStr(text, msg) {
    if (typeof window.OBPCopyText === "function") window.OBPCopyText(text, msg);
    else if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { toast(msg); }).catch(function () {});
    }
  }

  function trace(code, detail) {
    if (typeof window.OBPTraceLog === "function") window.OBPTraceLog(code, detail);
  }

  // 1. Exit Recruiter 10s Executive Brief -> Full Workbench in 1 click.
  var hrExitBtn = byId("hr-exit-btn");
  if (hrExitBtn) {
    hrExitBtn.addEventListener("click", function () {
      var ovBtn = document.querySelector('[data-visitor-mode="overview"]');
      if (ovBtn) ovBtn.click();
    });
  }

  // 2. Stateless Personalized Company & Role Share-Link Engine (?role=&company=).
  var ROLE_LABELS = {
    power: "Power & 20 kV Grid",
    automation: "PLC / SCADA Automation",
    datacenter: "Data Center Controls",
    software: "IIoT & Enterprise Fullstack",
    risk: "Big 4 OT Cyber & Tech Risk"
  };
  var activeRoleKey = "power";
  var companyBanner = byId("company-brief-banner");
  var companyTitle = byId("company-brief-title");
  var companyBadge = byId("company-brief-badge");
  var companyClearBtn = byId("company-brief-clear");
  var personalizeBox = byId("personalize-popover");
  var pCompanyInput = byId("personalize-company-input");
  var pPreviewUrl = byId("personalize-preview-url");
  var pCopyBtn = byId("personalize-copy-btn");

  function buildShareUrl(roleKey, companyRaw) {
    var u = new URL("https://oktafianbp.github.io/");
    u.searchParams.set("role", ROLE_LABELS[roleKey] ? roleKey : "power");
    var clean = String(companyRaw || "").replace(/\s+/g, " ").trim().slice(0, 60);
    if (clean) u.searchParams.set("company", clean);
    u.searchParams.set("mode", "hr");
    return u.toString();
  }

  function refreshPersonalizePreview() {
    if (!pPreviewUrl || (personalizeBox && personalizeBox.hidden)) return;
    pPreviewUrl.textContent = buildShareUrl(activeRoleKey, pCompanyInput ? pCompanyInput.value : "");
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-jd-preset]")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeRoleKey = btn.getAttribute("data-jd-preset") || "power";
      refreshPersonalizePreview();
    });
  });

  if (pCompanyInput && personalizeBox && !personalizeBox.hidden) {
    pCompanyInput.addEventListener("input", refreshPersonalizePreview);
  }
  if (pCopyBtn && personalizeBox && !personalizeBox.hidden) {
    pCopyBtn.addEventListener("click", function () {
      var shareUrl = buildShareUrl(activeRoleKey, pCompanyInput ? pCompanyInput.value : "");
      copyStr(shareUrl, "Copied company-personalized portfolio URL.");
      trace("PERSONALIZE_URL", "role=" + activeRoleKey);
    });
  }

  try {
    var sp = new URLSearchParams(window.location.search);
    var qRole = (sp.get("role") || "").toLowerCase();
    if (qRole === "plc") qRole = "automation";
    var qCompany = String(sp.get("company") || "").replace(/[\u0000-\u001F\u007F<>]/g, "").replace(/\s+/g, " ").trim().slice(0, 60);
    if (ROLE_LABELS[qRole]) {
      activeRoleKey = qRole;
      var presetBtn = document.querySelector('[data-jd-preset="' + qRole + '"]');
      if (presetBtn) presetBtn.click();
    }
    if (qCompany && companyBanner && companyTitle) {
      if (companyBadge) companyBadge.textContent = "TAILORED FOR " + qCompany.toUpperCase();
      companyTitle.textContent = "Prepared for " + qCompany + " · " + (ROLE_LABELS[activeRoleKey] || "OT-IT Engineering") + " Lens";
      companyBanner.hidden = false;
      if (pCompanyInput && personalizeBox && !personalizeBox.hidden) pCompanyInput.value = qCompany;
      refreshPersonalizePreview();
      trace("COMPANY_LENS", "company=" + qCompany + " role=" + activeRoleKey);
    }
    if (companyClearBtn && companyBanner) {
      companyClearBtn.addEventListener("click", function () {
        companyBanner.hidden = true;
        var cleanUrl = new URL(window.location.href);
        cleanUrl.searchParams.delete("company");
        cleanUrl.searchParams.delete("role");
        window.history.replaceState({}, "", cleanUrl.toString());
        toast("Cleared personalized company filter.");
      });
    }
  } catch (_e) {}

  // 3. Interactive Field Fault-Diagnosis Drill (#troubleshoot-drill).
  var DRILL_CASES = [
    {
      id: "drill-ct",
      kicker: "CASE 01 · IEC 60947-4-1 POWER PROTECTION",
      prompt: "A 15 kW (25.64 A nominal) compressor draws ~180 A during DOL start and false-trips at t = 1.8 s. What fixes it?",
      options: [
        { k: "a", label: "Replace relay with higher software poll rate", ok: false },
        { k: "b", label: "Size 300/5 A Class 0.5 CT + 7.0 s DOL debounce", ok: true },
        { k: "c", label: "Remove thermal trip latch completely", ok: false }
      ],
      explanation: "A 50/5 A CT magnetically saturates at 6x-7x DOL inrush. METSECT5MA030 (300/5 A Class 0.5) keeps sensing linear while a 7.0 s startup window avoids nuisance trips without weakening >= 29.49 A sustained overload protection.",
      href: "projects/motor-scada/",
      hrefLabel: "Inspect Motor SCADA Study ->"
    },
    {
      id: "drill-rtos",
      kicker: "CASE 02 · ESP32 FREERTOS & 220 VAC EMC",
      prompt: "Single-loop Wi-Fi reconnects stall Schneider PM2230 RS-485 protection by 600 ms. How was isolation achieved?",
      options: [
        { k: "a", label: "Pin 500 ms Modbus + NVS to Core 1, HMI < 10 ms to Core 0", ok: true },
        { k: "b", label: "Increase Modbus baud rate to 921600 over same duct", ok: false },
        { k: "c", label: "Disable Watchdog timer during MQTT publish", ok: false }
      ],
      explanation: "Pinning deterministic 500 ms protection + NVS latching to Core 1 prevents Wi-Fi/HTTP stalls on Core 0 from delaying trips, paired with left/right 220 VAC vs 3.3 V/5 V duct separation and 5 kV EL817 optocouplers.",
      href: "labs/02-iec60947-motor-inrush-ct/wasm/",
      hrefLabel: "Run Motor WASM Twin ->"
    },
    {
      id: "drill-plc",
      kicker: "CASE 03 · IEC 61131-3 FAIL-SAFE INTERLOCK",
      prompt: "An Emergency Stop field cable snaps while %Q0.1 filling valve is energized. Which input logic fails safely?",
      options: [
        { k: "a", label: "Normally Open (NO) software latch bit", ok: false },
        { k: "b", label: "Timer TON debounce on HMI screen", ok: false },
        { k: "c", label: "Hardwired Normally Closed (NC) %I0.1 drops all coils", ok: true }
      ],
      explanation: "With a Normally Closed (NC) hardware E-Stop on %I0.1, any broken conductor interrupts loop current (0 state) and immediately de-energizes Conveyor (%Q0.0) and Fill Valve (%Q0.1) in one PLC scan cycle.",
      href: "labs/06-plc-s7-1200-scan-interlock/wasm/",
      hrefLabel: "Run PLC WASM Interlock ->"
    }
  ];

  var drillGrid = byId("drill-grid");
  var drillScoreBadge = byId("drill-score-badge");
  var solvedDrills = {};

  function updateDrillBadge() {
    if (drillScoreBadge) drillScoreBadge.textContent = Object.keys(solvedDrills).length + " / 3 SOLVED";
  }

  if (drillGrid) {
    DRILL_CASES.forEach(function (dc) {
      var card = document.createElement("article");
      card.className = "drill-card";
      var k = document.createElement("span"); k.className = "item-kicker"; k.textContent = dc.kicker;
      var q = document.createElement("h4"); q.textContent = dc.prompt;
      var opts = document.createElement("div"); opts.className = "drill-options";
      var verdict = document.createElement("div"); verdict.className = "drill-verdict"; verdict.hidden = true;

      dc.options.forEach(function (opt) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "drill-opt-btn";
        btn.setAttribute("data-drill-choice", dc.id + ":" + opt.k);
        btn.setAttribute("aria-pressed", "false");
        btn.textContent = opt.label;
        btn.addEventListener("click", function () {
          Array.prototype.slice.call(opts.querySelectorAll("button")).forEach(function (x) {
            x.setAttribute("aria-pressed", x === btn ? "true" : "false");
            x.classList.remove("is-correct", "is-wrong");
          });
          btn.classList.add(opt.ok ? "is-correct" : "is-wrong");
          verdict.hidden = false;
          verdict.className = "drill-verdict " + (opt.ok ? "is-pass" : "is-hint");
          verdict.innerHTML = "";
          var b = document.createElement("strong");
          b.textContent = opt.ok ? "VERIFIED ROOT CAUSE: " : "CHECK FIRST PRINCIPLES: ";
          var p = document.createElement("span");
          p.textContent = dc.explanation + " ";
          var a = document.createElement("a");
          a.className = "text-link";
          a.href = dc.href;
          a.textContent = dc.hrefLabel;
          verdict.appendChild(b);
          verdict.appendChild(p);
          verdict.appendChild(a);
          if (opt.ok) {
            solvedDrills[dc.id] = true;
            updateDrillBadge();
          }
          trace("DRILL_ANSWER", dc.id + "=" + (opt.ok ? "PASS" : "RETRY"));
        });
        opts.appendChild(btn);
      });

      card.appendChild(k);
      card.appendChild(q);
      card.appendChild(opts);
      card.appendChild(verdict);
      drillGrid.appendChild(card);
    });
    updateDrillBadge();
  }

  // 4. Neutral Recruiter Evaluation Checklist Modal (#scorecard-dialog) with Live 5-Line Preview & CV Match.
  var scDialog = byId("scorecard-dialog");
  var scCloseBtn = byId("scorecard-close-btn");
  var scCopyBtn = byId("scorecard-copy-btn");
  var scResetBtn = byId("scorecard-reset-btn");
  var scScorePill = byId("scorecard-score-pill");
  var scNotes = byId("scorecard-notes");
  var scPreviewText = byId("scorecard-preview-text");
  var scRecCv = byId("scorecard-rec-cv");
  var scChecks = Array.prototype.slice.call(document.querySelectorAll(".sc-check"));
  var scLastFocus = null;
  var SC_KEY = "obp-v19-checklist";
  var CV_TRACKS = {
    power: {
      url: "https://drive.google.com/file/d/1tiPmJgoyLAP9XfcEZM0nBLsyCc5D6bwI/view?usp=sharing",
      en: "Recommended CV: Track A Power & PLC (2p PDF) ->",
      id: "CV Paling Cocok: Jalur A Daya & PLC (PDF 2 Hal) ->"
    },
    systems: {
      url: "https://drive.google.com/file/d/1PtOSmcjJRThDcM6ObIvc1a5kSLR0LA5e/view?usp=sharing",
      en: "Recommended CV: Track B Software & IIoT (2p PDF) ->",
      id: "CV Paling Cocok: Jalur B Software & IIoT (PDF 2 Hal) ->"
    },
    hybrid: {
      url: "https://drive.google.com/file/d/1B1XJzpXz8K2oT6LGUUatet3S9i-Sa73w/view?usp=sharing",
      en: "Recommended CV: Master Hybrid OT-IT (2p PDF) ->",
      id: "CV Paling Cocok: Master Hybrid OT-IT (PDF 2 Hal) ->"
    }
  };

  function buildFiveLineBrief() {
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    var selected = [];
    var powerScore = 0;
    var sysScore = 0;
    scChecks.forEach(function (c) {
      if (c.checked) {
        selected.push(c.value);
        var tr = c.getAttribute("data-track") || "hybrid";
        if (tr === "power") powerScore += 1;
        else if (tr === "systems") sysScore += 1;
      }
    });
    var bestTrack = "hybrid";
    if (powerScore > 0 && sysScore === 0) bestTrack = "power";
    else if (sysScore > 0 && powerScore === 0) bestTrack = "systems";

    var cvInfo = CV_TRACKS[bestTrack];
    var noteStr = (scNotes && scNotes.value.trim()) ? scNotes.value.trim() : "";
    var matchedText = selected.length
      ? selected.slice(0, 3).join("; ") + (selected.length > 3 ? (isId ? " (+" + (selected.length - 3) + " lainnya)" : " (+" + (selected.length - 3) + " more)") : "")
      : (isId ? "Belum ada kriteria dipilih (centang syarat lowongan di atas)" : "No criteria selected yet (check role requirements above)");

    var lines = isId ? [
      "Kandidat: Oktafian Bayu Prakosa, S.T. (S1 Teknik Elektro UII IABEE, IPK 3,20/4,00, TOEFL ITP 590 Listening C1)",
      "Kesesuaian Lowongan (" + selected.length + "/" + scChecks.length + "): " + matchedText,
      "Bukti Utama: PT PLN 20 kV (347 proyek PDKB, 18.143,2 kWh, 0 insiden HSE/K3) | PT INKA 15 kW SCADA & API Biaya (394 tes) | JUPAMU DOI",
      "Ketersediaan: Siap bergabung segera, siap shift/relokasi Indonesia & global" + (noteStr ? " | Catatan: " + noteStr : ""),
      "Portofolio & CV: https://oktafianbp.github.io/ | CV PDF: " + cvInfo.url
    ] : [
      "Candidate: Oktafian Bayu Prakosa, S.T. (B.Eng. Electrical UII IABEE, GPA 3.20/4.00, ETS TOEFL ITP 590 Listening C1)",
      "Role Fit (" + selected.length + "/" + scChecks.length + "): " + matchedText,
      "Verified Proof: PT PLN 20 kV (347 PDKB jobs, 18,143.2 kWh, 0 HSE/K3 incidents) | PT INKA 15 kW SCADA & Cost API (394 tests) | JUPAMU DOI",
      "Availability: Immediate start, shift & nationwide/global relocation ready" + (noteStr ? " | Notes: " + noteStr : ""),
      "Portfolio & CV: https://oktafianbp.github.io/ | Matching CV PDF: " + cvInfo.url
    ];
    return { text: lines.join("\n"), count: selected.length, bestTrack: bestTrack, cvInfo: cvInfo, isId: isId };
  }

  function syncScorecardState(saveState) {
    var vals = [];
    scChecks.forEach(function (c, idx) { if (c.checked) vals.push(idx); });
    var brief = buildFiveLineBrief();
    if (scScorePill) {
      scScorePill.textContent = brief.count + " / " + scChecks.length + (brief.isId ? " DIPILIH" : " SELECTED");
    }
    if (scPreviewText) scPreviewText.textContent = brief.text;
    if (scRecCv) {
      scRecCv.href = brief.cvInfo.url;
      scRecCv.textContent = brief.isId ? brief.cvInfo.id : brief.cvInfo.en;
      scRecCv.classList.toggle("is-highlighted", brief.count > 0);
    }
    if (saveState) {
      try {
        sessionStorage.setItem(SC_KEY, JSON.stringify({
          checked: vals,
          notes: scNotes ? scNotes.value : ""
        }));
      } catch (_e) {}
    }
  }

  try {
    var savedRaw = sessionStorage.getItem(SC_KEY);
    if (savedRaw) {
      var saved = JSON.parse(savedRaw);
      if (Array.isArray(saved.checked)) {
        scChecks.forEach(function (c, idx) { c.checked = saved.checked.indexOf(idx) !== -1; });
      }
      if (scNotes && typeof saved.notes === "string") scNotes.value = saved.notes;
    }
  } catch (_e) {}
  syncScorecardState(false);

  scChecks.forEach(function (c) { c.addEventListener("change", function () { syncScorecardState(true); }); });
  if (scNotes) scNotes.addEventListener("input", function () { syncScorecardState(true); });
  window.addEventListener("obp:langchange", function () { syncScorecardState(false); });

  function openScorecardModal() {
    if (!scDialog) return;
    scLastFocus = document.activeElement;
    syncScorecardState(false);
    if (typeof scDialog.showModal === "function" && !scDialog.open) scDialog.showModal();
    if (scCopyBtn) scCopyBtn.focus();
    trace("CHECKLIST_OPEN", "Opened neutral recruiter checklist modal");
  }
  function closeScorecardModal() {
    if (!scDialog) return;
    if (typeof scDialog.close === "function" && scDialog.open) scDialog.close();
    if (scLastFocus && typeof scLastFocus.focus === "function") scLastFocus.focus();
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-open-scorecard], #scorecard-open-btn")).forEach(function (b) {
    b.addEventListener("click", openScorecardModal);
  });
  if (scCloseBtn) scCloseBtn.addEventListener("click", closeScorecardModal);
  if (scDialog) {
    scDialog.addEventListener("click", function (e) { if (e.target === scDialog) closeScorecardModal(); });
    scDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeScorecardModal(); });
  }
  if (scResetBtn) {
    scResetBtn.addEventListener("click", function () {
      scChecks.forEach(function (c) { c.checked = false; });
      if (scNotes) scNotes.value = "";
      syncScorecardState(true);
      var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
      toast(isId ? "Checklist dikosongkan." : "Cleared checklist criteria.");
    });
  }
  if (scCopyBtn) {
    scCopyBtn.addEventListener("click", function () {
      var brief = buildFiveLineBrief();
      copyStr(brief.text, brief.isId ? "Ringkasan 5 baris untuk Hiring Manager disalin." : "Copied 5-line summary for Hiring Manager.");
      trace("CHECKLIST_COPY", "Copied 5-line hiring manager brief");
    });
  }

  // 5. Live Browser Edge Self-Test & Latency Inspector (#btn-edge-selftest).
  var selfTestBtn = byId("btn-edge-selftest");
  var selfTestOut = byId("edge-selftest-out");
  var SELF_TEST_PROBES = [
    "/api/health",
    "/api/edge-telemetry",
    "/api/jd-match?preset=automation",
    "/api/ask?q=motor",
    "/api/dossier",
    "/api/openapi.json",
    "/api/card.svg?track=master",
    "/api/vcard",
    "/api/interview-ics?track=power",
    "/api/badge.svg?metric=edge"
  ];

  if (selfTestBtn && selfTestOut) {
    selfTestBtn.addEventListener("click", function () {
      selfTestBtn.disabled = true;
      selfTestOut.hidden = false;
      selfTestOut.textContent = "Running parallel RTT probes against oktafianbp-portfolio.pages.dev...";
      var base = "https://oktafianbp-portfolio.pages.dev";
      Promise.all(SELF_TEST_PROBES.map(function (ep) {
        var t0 = performance.now();
        return fetch(base + ep)
          .then(function (r) {
            var rtt = Math.max(1, Math.round(performance.now() - t0));
            return {
              ep: ep,
              status: r.status,
              ok: r.ok,
              rtt: rtt,
              reqId: (r.headers.get("x-request-id") || "").slice(0, 8) || "edge",
              ct: (r.headers.get("content-type") || "").split(";")[0]
            };
          })
          .catch(function (err) {
            return { ep: ep, status: 0, ok: false, rtt: 0, reqId: "ERR", ct: String(err) };
          });
      })).then(function (rows) {
        selfTestBtn.disabled = false;
        selfTestOut.innerHTML = "";
        var okCount = rows.filter(function (x) { return x.ok; }).length;
        var avgMs = Math.round(rows.reduce(function (a, b) { return a + b.rtt; }, 0) / Math.max(1, rows.length));
        var hd = document.createElement("div");
        hd.className = "selftest-summary mono";
        hd.textContent = "LIVE EDGE SELF-TEST: " + okCount + "/" + rows.length + " HTTP 200 OK · AVG RTT " + avgMs + " ms";
        selfTestOut.appendChild(hd);
        var grid = document.createElement("div");
        grid.className = "selftest-grid";
        rows.forEach(function (r) {
          var rowEl = document.createElement("div");
          rowEl.className = "selftest-row mono " + (r.ok ? "is-ok" : "is-err");
          rowEl.textContent = "[" + (r.ok ? r.status : "ERR") + "] " + r.ep + " | " + r.rtt + " ms | " + r.ct + " | id:" + r.reqId;
          grid.appendChild(rowEl);
        });
        selfTestOut.appendChild(grid);
        trace("EDGE_SELFTEST", okCount + "/" + rows.length + " OK avg=" + avgMs + "ms");
      });
    });
  }

  // 6. Universal Deep-Link Modal Router (?open=ask|deck|verify|scorecard).
  try {
    var openTarget = (new URLSearchParams(window.location.search).get("open") || "").toLowerCase();
    var mapBtn = {
      ask: document.querySelector("#ask-dossier-btn, [data-open-ask]"),
      deck: document.querySelector("#deck-open-btn, [data-open-deck]"),
      verify: document.querySelector("#verify-open-btn, [data-open-verify]"),
      scorecard: document.querySelector("#scorecard-open-btn, [data-open-scorecard]")
    };
    if (mapBtn[openTarget]) {
      window.setTimeout(function () { mapBtn[openTarget].click(); }, 180);
    }
  } catch (_e) {}
})();
