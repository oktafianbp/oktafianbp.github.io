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
  var ROOT_DIR = (document.body && document.body.dataset && document.body.dataset.root) || "";
  var DRILL_CASES = [
    {
      id: "drill-ct",
      kicker: "CASE 01 · MOTOR PROTECTION & CT COORDINATION",
      prompt: "A 15 kW compressor (as-built setpoint 25.64 A; IE3 ref 29.14 A) draws ~180 A DOL startup inrush and false-trips at t = 1.8 s. What mitigates it?",
      options: [
        { k: "a", label: "Replace relay with higher software poll rate", ok: false },
        { k: "b", label: "Use 300/5 A Class 0.5 CT + custom 7.0 s DOL debounce (noting ~10% steady load)", ok: true },
        { k: "c", label: "Remove thermal trip latch completely", ok: false }
      ],
      explanation: "A 300/5 A Class 0.5 CT (METSECT5MA030) prevents saturation at 180 A DOL startup (trade-off: ~10% primary utilization at steady load) while a custom 7.0 s startup debounce rides through normal acceleration before sustained overload tripping.",
      href: "projects/motor-scada/",
      hrefLabel: "Inspect Motor SCADA Study"
    },
    {
      id: "drill-rtos",
      kicker: "CASE 02 · ESP32 FREERTOS & 220 VAC EMC",
      prompt: "Single-loop Wi-Fi reconnects stall Schneider PM2230 RS-485 protection by 600 ms. How was isolation achieved?",
      options: [
        { k: "a", label: "Pin 500 ms Modbus + NVS to Core 1, HMI 10 ms to Core 0", ok: true },
        { k: "b", label: "Increase Modbus baud rate to 921600 over same duct", ok: false },
        { k: "c", label: "Disable Watchdog timer during MQTT publish", ok: false }
      ],
      explanation: "Pinning deterministic 500 ms protection + NVS latching to Core 1 prevents Wi-Fi/HTTP stalls on Core 0 from delaying trips, paired with left/right 220 VAC vs 3.3 V/5 V duct separation and 5 kV EL817 optocouplers.",
      href: "labs/02-iec60947-motor-inrush-ct/wasm/",
      isLab: true,
      hrefLabel: "Run Motor WASM Twin"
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
      isLab: true,
      hrefLabel: "Run PLC WASM Interlock"
    }
  ];

  var DRILL_CASES_ID = [
    {
      id: "drill-ct",
      kicker: "KASUS 01 · PROTEKSI MOTOR & KOORDINASI CT",
      prompt: "Kompresor 15 kW (setelan as-built 25,64 A; acuan IE3 29,14 A) menarik lonjakan start DOL ~180 A dan memicu trip palsu pada t = 1,8 dtk. Apa mitigasinya?",
      options: [
        { k: "a", label: "Ganti relai dengan frekuensi polling perangkat lunak lebih tinggi", ok: false },
        { k: "b", label: "Gunakan CT 300/5 A Kelas 0,5 + debounce start DOL khusus 7,0 dtk (catatan ~10% beban tunak)", ok: true },
        { k: "c", label: "Hapus seluruh pengunci trip termal", ok: false }
      ],
      explanation: "CT 300/5 A Kelas 0,5 (METSECT5MA030) mencegah saturasi saat lonjakan start DOL 180 A (kompromi: pemanfaatan primer ~10% pada beban tunak), sedangkan debounce waktu tetap khusus 7,0 dtk menoleransi akselerasi normal sebelum trip beban lebih berlanjut.",
      href: "projects/motor-scada/",
      hrefLabel: "Buka Studi SCADA Motor"
    },
    {
      id: "drill-rtos",
      kicker: "KASUS 02 · ESP32 FREERTOS & EMC 220 VAC",
      prompt: "Koneksi ulang Wi-Fi pada loop tunggal menghambat proteksi RS-485 Schneider PM2230 selama 600 ms. Bagaimana isolasinya dicapai?",
      options: [
        { k: "a", label: "Pin Modbus 500 ms + NVS di Core 1, HMI 10 ms di Core 0", ok: true },
        { k: "b", label: "Naikkan baud rate Modbus ke 921600 di duct yang sama", ok: false },
        { k: "c", label: "Matikan timer Watchdog saat pengiriman MQTT", ok: false }
      ],
      explanation: "Mengunci proteksi deterministik 500 ms + pengunci NVS pada Core 1 mencegah jeda Wi-Fi/HTTP di Core 0 menunda trip, dipadukan pemisahan duct kiri/kanan 220 VAC vs 3,3 V/5 V dan optocoupler EL817 5 kV.",
      href: "labs/02-iec60947-motor-inrush-ct/wasm/",
      isLab: true,
      hrefLabel: "Jalankan WASM Motor"
    },
    {
      id: "drill-plc",
      kicker: "KASUS 03 · INTERLOCK FAIL-SAFE IEC 61131-3",
      prompt: "Kabel lapangan Emergency Stop terputus saat katup pengisi %Q0.1 aktif. Logika input mana yang berhenti secara fail-safe?",
      options: [
        { k: "a", label: "Bit latch perangkat lunak Normally Open (NO)", ok: false },
        { k: "b", label: "Timer debounce TON di layar HMI", ok: false },
        { k: "c", label: "Perangkat keras Normally Closed (NC) %I0.1 memutus semua koil", ok: true }
      ],
      explanation: "Dengan E-Stop perangkat keras Normally Closed (NC) pada %I0.1, kabel putus langsung memutus arus loop (status 0) dan mematikan Konveyor (%Q0.0) serta Katup Pengisi (%Q0.1) dalam satu siklus pindai PLC.",
      href: "labs/06-plc-s7-1200-scan-interlock/wasm/",
      isLab: true,
      hrefLabel: "Jalankan WASM Interlock PLC"
    }
  ];

  var drillGrid = byId("drill-grid");
  var drillScoreBadge = byId("drill-score-badge");
  var solvedDrills = {};

  function isIdLangDrill() {
    return (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
  }

  function updateDrillBadge() {
    if (!drillScoreBadge) return;
    var n = Object.keys(solvedDrills).length;
    drillScoreBadge.textContent = isIdLangDrill() ? (n + " / 3 TERJAWAB") : (n + " / 3 SOLVED");
  }

  function renderDrillCards() {
    if (!drillGrid) return;
    var isId = isIdLangDrill();
    var pool = isId ? DRILL_CASES_ID : DRILL_CASES;
    drillGrid.innerHTML = "";
    pool.forEach(function (dc) {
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
          b.textContent = opt.ok
            ? (isId ? "AKAR MASALAH TERVERIFIKASI: " : "VERIFIED ROOT CAUSE: ")
            : (isId ? "PERIKSA PRINSIP FISIKA: " : "CHECK FIRST PRINCIPLES: ");
          var p = document.createElement("span");
          p.textContent = dc.explanation + " ";
          var a = document.createElement("a");
          a.className = "text-link";
          a.href = dc.isLab ? (ROOT_DIR + dc.href) : dc.href;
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
  renderDrillCards();
  window.addEventListener("obp:langchange", renderDrillCards);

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
      relEn: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      relId: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
      urlEn: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      urlId: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
      en: "Recommended CV: Consolidated Master CV (EN, 2p PDF)",
      id: "Master CV Utama Utuh (ID, PDF 2 Hal)"
    },
    systems: {
      relEn: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      relId: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
      urlEn: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      urlId: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
      en: "Recommended CV: Consolidated Master CV (EN, 2p PDF)",
      id: "Master CV Utama Utuh (ID, PDF 2 Hal)"
    },
    hybrid: {
      relEn: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      relId: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
      urlEn: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      urlId: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
      en: "Recommended CV: Consolidated Master CV (EN, 2p PDF)",
      id: "Master CV Utama Utuh (ID, PDF 2 Hal)"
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
      "Bukti Utama: PT PLN 20 kV PDKB (Jendela A: SAIDI -53,4%, SAIFI -68,4%, 0 insiden HSE/K3) | PT INKA 15 kW SCADA & API Biaya (394 tes) | JUPAMU DOI",
      "Ketersediaan: Siap bergabung segera, siap shift/relokasi Indonesia & global" + (noteStr ? " | Catatan: " + noteStr : ""),
      "Portofolio & CV: https://oktafianbp.github.io/id/ | Master CV PDF: " + cvInfo.urlId
    ] : [
      "Candidate: Oktafian Bayu Prakosa, S.T. (B.Eng. Electrical UII IABEE, GPA 3.20/4.00, ETS TOEFL ITP 590 Listening C1)",
      "Role Fit (" + selected.length + "/" + scChecks.length + "): " + matchedText,
      "Verified Proof: PT PLN 20 kV PDKB (Window A: SAIDI -53.4%, SAIFI -68.4%, 0 HSE/K3 incidents) | PT INKA 15 kW SCADA & Cost API (394 tests) | JUPAMU DOI",
      "Availability: Immediate start, shift & nationwide/global relocation ready" + (noteStr ? " | Notes: " + noteStr : ""),
      "Portfolio & CV: https://oktafianbp.github.io/ | Master CV PDF: " + cvInfo.urlEn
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
      scRecCv.href = ROOT_DIR + (brief.isId ? brief.cvInfo.relId : brief.cvInfo.relEn);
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
