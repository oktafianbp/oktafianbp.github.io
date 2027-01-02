(function () {
  "use strict";

  function byId(id) {
    return document.getElementById(id);
  }

  var ROOT = (document.body && document.body.dataset && document.body.dataset.root) || "";
  var LANG_ROOT = (document.body && document.body.dataset && document.body.dataset.langRoot !== undefined)
    ? document.body.dataset.langRoot
    : ROOT;

  function toast(msg) {
    if (typeof window.OBPToast === "function") window.OBPToast(msg);
  }

  function copyStr(text, msg) {
    if (typeof window.OBPCopyText === "function") window.OBPCopyText(text, msg);
    else if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { toast(msg); }).catch(function () {});
    }
  }

  function prefersReduced() {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  // Grounded Q&A Dossier Agent (#ask-dialog) backed 100% by data/dossier_qa.json.
  var askDialog = byId("ask-dialog");
  var askCloseBtn = byId("ask-close");
  var askThread = byId("ask-thread");
  var askForm = byId("ask-form");
  var askInput = byId("ask-input");
  var askKbPromise = null;
  var askLastFocus = null;

  function loadQaKb() {
    if (askKbPromise) return askKbPromise;
    askKbPromise = fetch(ROOT + "data/dossier_qa.json")
      .then(function (r) { return r.ok ? r.json() : { intents: [] }; })
      .catch(function () { return { intents: [] }; });
    return askKbPromise;
  }

  function detectIndonesian(q) {
    return /\b(apa|apakah|bagaimana|mengapa|kenapa|berapa|dimana|di mana|kapan|siapa|yang|untuk|dengan|dan|atau|skripsi|kelistrikan|perusahaan|siap|bisa|tidak|punya)\b/i.test(q || "");
  }

  function appendAskMessage(role, badgeText, bodyText, citations, followups) {
    if (!askThread) return;
    var item = document.createElement("article");
    item.className = "ask-msg ask-msg-" + role;
    if (badgeText) {
      var hd = document.createElement("div");
      hd.className = "ask-msg-badge mono";
      hd.textContent = badgeText;
      item.appendChild(hd);
    }
    var p = document.createElement("p");
    p.className = "ask-msg-text";
    p.textContent = bodyText;
    item.appendChild(p);
    if (citations && citations.length) {
      var row = document.createElement("div");
      row.className = "ask-citations";
      citations.forEach(function (c) {
        var a = document.createElement("a");
        a.className = "ask-cite-link";
        var relHref = String(c.href || "").replace(/^\/+/, "");
        var isLocalized = relHref.indexOf("projects/") === 0 || relHref.indexOf("about/") === 0 || relHref.indexOf("skills/") === 0 || relHref.indexOf("3d-showcase/") === 0 || relHref.charAt(0) === "#";
        a.href = c.ext ? c.href : ((isLocalized ? LANG_ROOT : ROOT) + relHref);
        a.textContent = c.label + " ->";
        if (c.ext) {
          a.target = "_blank";
          a.rel = "noopener noreferrer";
        } else if (a.href.indexOf("#") !== -1) {
          a.addEventListener("click", function () { closeAskModal(); });
        }
        row.appendChild(a);
      });
      item.appendChild(row);
    }
    if (followups && followups.length) {
      var fwrap = document.createElement("div");
      fwrap.className = "ask-followups";
      var flbl = document.createElement("span");
      flbl.className = "ask-followup-lbl mono";
      flbl.textContent = "Next question:";
      fwrap.appendChild(flbl);
      followups.forEach(function (fq) {
        var fb = document.createElement("button");
        fb.type = "button";
        fb.className = "ask-followup-btn";
        fb.textContent = fq.label + " ->";
        fb.addEventListener("click", function () { runAskQuery(fq.query); });
        fwrap.appendChild(fb);
      });
      item.appendChild(fwrap);
    }
    askThread.appendChild(item);
    askThread.scrollTop = askThread.scrollHeight;
  }

  var STOP_ASK_RE = /^(?:what|when|where|which|who|whom|whose|why|how|does|have|has|had|with|from|this|that|they|their|about|could|would|should|into|only|more|oktafian|bayu|prakosa|apakah|bagaimana|mengapa|kenapa|berapa|kapan|dimana|siapa|bisa|dapat|untuk|dengan|yang|adalah|dari|pada|atau|tidak|saja|juga|dalam|tentang|punya|sudah)$/i;

  function scoreQaIntent(low, tokens, intent) {
    var sc = 0;
    (intent.keywords || []).forEach(function (kw) {
      if (low.indexOf(kw) !== -1) sc += kw.indexOf(" ") !== -1 ? 5 : 3;
    });
    var hay = (intent.q_en + " " + intent.q_id + " " + intent.a_en + " " + intent.a_id).toLowerCase();
    tokens.forEach(function (t) {
      if (t.length >= 4 && !STOP_ASK_RE.test(t) && hay.indexOf(t) !== -1) sc += 1;
    });
    return sc;
  }

  function runAskQuery(rawQ) {
    var q = String(rawQ || "").trim();
    if (!q || !askThread) return;
    appendAskMessage("user", "YOU ASKED", q, null);
    var isId = detectIndonesian(q);
    var t0 = typeof performance !== "undefined" ? performance.now() : 0;

    loadQaKb().then(function (kb) {
      var intents = Array.isArray(kb.intents) ? kb.intents : [];
      var low = q.toLowerCase();
      var tokens = low.split(/[^a-z0-9./-]+/).filter(Boolean);
      var best = null;
      var bestScore = 0;
      intents.forEach(function (it) {
        var s = scoreQaIntent(low, tokens, it);
        if (s > bestScore) { bestScore = s; best = it; }
      });
      var ms = t0 ? Math.max(0.2, performance.now() - t0).toFixed(1) : "1.0";

      if (!best || bestScore < 3) {
        var fallbackTxt = isId
          ? "Topik tersebut berada di luar data terverifikasi (CV, PT PLN, PT INKA (Persero), Skripsi UII, DOI JUPAMU). Agar tidak mengarang fakta, silakan hubungi ooktafian77@gmail.com langsung atau pilih pertanyaan teknis di atas."
          : "That topic is outside Oktafian's verified CV, PT PLN, PT INKA (Persero), UII Thesis, and JUPAMU DOI records. Rather than guessing, please email ooktafian77@gmail.com directly or click one of the verified starter questions above.";
        appendAskMessage(
          "agent",
          "GROUNDED GUARDRAIL · OUT OF RECORD · " + ms + " ms",
          fallbackTxt,
          [
            { label: "Download 2p ATS CVs", href: "#dossier" },
            { label: "All 9 Verified Projects", href: "projects/" }
          ]
        );
        return;
      }

      var useId = isId || document.documentElement.lang === "id";
      var ans = useId ? best.a_id : best.a_en;
      var byIdMap = {};
      intents.forEach(function (x) { byIdMap[x.id] = x; });
      var fups = (best.followups || []).map(function (fid) {
        var target = byIdMap[fid];
        if (!target) return null;
        var qTxt = useId ? target.q_id : target.q_en;
        var shortTxt = qTxt.length > 52 ? qTxt.slice(0, 49) + "..." : qTxt;
        return { label: shortTxt, query: qTxt };
      }).filter(Boolean).slice(0, 3);
      appendAskMessage(
        "agent",
        "VERIFIED DATA · " + ms + " ms",
        ans,
        best.citations || [],
        fups
      );
    });
  }

  function openAskModal() {
    if (!askDialog) return;
    askLastFocus = document.activeElement;
    if (askThread && askThread.children.length === 0) {
        appendAskMessage(
        "agent",
        document.documentElement.lang === "id"
          ? "DOSSIER TERVERIFIKASI SIAP · 45 TOPIK"
          : "VERIFIED DOSSIER READY · 45 TOPICS",
        document.documentElement.lang === "id"
          ? "Ajukan pertanyaan (EN atau ID) mengenai proyek PT PLN 20 kV PDKB, SCADA Motor 15 kW PT INKA, PLC Siemens S7-1200, API Laravel 11 / SHA-256, Skripsi Solar 4G LTE UII, TOEFL 590, atau kesiapan penempatan."
          : "Ask any question in English or Bahasa Indonesia about Oktafian's PT PLN 20 kV PDKB work, PT INKA 15 kW Motor SCADA, Siemens S7-1200 PLC, Laravel 11 / SHA-256 governance, UII Solar 4G LTE thesis, TOEFL 590, or availability.",
        [{ label: document.documentElement.lang === "id" ? "Lihat Semua 9 Proyek Terverifikasi" : "All 9 Verified Projects", href: "projects/" }]
      );
    }
    if (typeof askDialog.showModal === "function" && !askDialog.open) askDialog.showModal();
    if (askInput) askInput.focus();
  }

  function closeAskModal() {
    if (!askDialog) return;
    if (typeof askDialog.close === "function" && askDialog.open) askDialog.close();
    var f = askLastFocus;
    askLastFocus = null;
    if (f && typeof f.focus === "function") f.focus();
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-open-ask], #ask-dossier-btn, #mobile-ask-trigger")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (btn.hasAttribute("data-ask-q")) return;
      var drawer = byId("mobile-drawer");
      if (drawer && !drawer.hidden) {
        var mbtn = byId("mobile-nav-btn");
        if (mbtn) mbtn.click();
      }
      openAskModal();
    });
  });
  if (askCloseBtn) askCloseBtn.addEventListener("click", closeAskModal);
  if (askDialog) {
    askDialog.addEventListener("click", function (e) { if (e.target === askDialog) closeAskModal(); });
    askDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeAskModal(); });
    askDialog.addEventListener("close", function () {
      var f = askLastFocus;
      askLastFocus = null;
      if (f && typeof f.focus === "function") f.focus();
    });
  }
  if (askForm && askInput) {
    askForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var q = askInput.value.trim();
      if (!q) return;
      askInput.value = "";
      runAskQuery(q);
    });
  }
  Array.prototype.slice.call(document.querySelectorAll("[data-ask-q]")).forEach(function (chip) {
    chip.addEventListener("click", function () {
      openAskModal();
      runAskQuery(chip.getAttribute("data-ask-q") || chip.textContent);
    });
  });

  window.addEventListener("obp:langchange", function () {
    if (askThread && window.OBP_TRANSLATE_TREE) window.OBP_TRANSLATE_TREE(askThread);
  });

  // Interactive Before vs After Fault & Impact Split-Slider (#compare-lab).
  var SVG_NS = "http://www.w3.org/2000/svg";
  var COMPARE_SCENARIOS = {
    motor: {
      delta: "Core 1 Modbus 500 ms deterministic / Core 0 Web HMI 10 ms tick",
      before: {
        tag: "BEFORE · NAIVE SINGLE-LOOP + 50/5 A CT",
        title: "Blocking Network Stalls & CT Burden/ALF Saturation Risk at 180 A DOL (Sim)",
        stats: ["Blocking Wi-Fi/TCP stalls on single loop", "50/5 A CT burden/ALF saturation risk (Sim)", "220 VAC EMI garbles RS-485"],
        svgNodes: [
          ["rect", { x: 14, y: 20, width: 236, height: 44, rx: 6, fill: "#450A0A", stroke: "#F87171" }],
          ["text", { x: 132, y: 46, "text-anchor": "middle", fill: "#FECACA", "font-family": "monospace", "font-size": 12 }, "BLOCKING HTTP + MODBUS LOOP"],
          ["polyline", { fill: "none", stroke: "#FCA5A5", "stroke-width": 2, points: "16,96 72,96 86,74 102,112 120,76 142,108 184,96 246,96" }],
          ["text", { x: 16, y: 128, fill: "#FECACA", "font-family": "monospace", "font-size": 11 }, "180 A INRUSH -> SATURATION RISK (SIM)"]
        ]
      },
      after: {
        tag: "AFTER · DUAL-CORE ESP32 + 300/5 A CLASS 0.5 + 5 kV EL817",
        title: "Core 1 Modbus 500 ms Deterministic & Core 0 Web HMI 10 ms Tick",
        stats: ["10 ms Core 0 Web HMI / 500 ms Core 1", "300/5 A (1.67x vs 180 A; < 10% In caveat)", "7.0 s Bench Debounce + NVS Latch"],
        svgNodes: [
          ["rect", { x: 14, y: 20, width: 112, height: 44, rx: 6, fill: "#064E3B", stroke: "#34D399" }],
          ["text", { x: 70, y: 46, "text-anchor": "middle", fill: "#D1FAE5", "font-family": "monospace", "font-size": 11 }, "CORE 1: 500 ms"],
          ["rect", { x: 138, y: 20, width: 112, height: 44, rx: 6, fill: "#0B5D4E", stroke: "#5EEAD4" }],
          ["text", { x: 194, y: 46, "text-anchor": "middle", fill: "#FFFFFF", "font-family": "monospace", "font-size": 11 }, "CORE 0: 10 ms"],
          ["polyline", { fill: "none", stroke: "#34D399", "stroke-width": 2.2, points: "16,104 54,104 68,78 96,94 148,96 246,96" }],
          ["text", { x: 16, y: 128, fill: "#5EEAD4", "font-family": "monospace", "font-size": 11 }, "AS-BUILT 25.64 A · TRIP @ 29.49 A"]
        ]
      }
    },
    pln: {
      delta: "Reliability (Window A: Jan + Mar-Jun): SAIDI -53.4% & SAIFI -68.4% · 0 HSE/K3 incidents",
      before: {
        tag: "BEFORE · SCHEDULED 20 kV FEEDER SHUTDOWN",
        title: "Planned Blackouts Across Regional 20 kV Distribution Feeders",
        stats: ["SAIDI: 14.00-25.00 min/cust", "SAIFI: 1.38-1.47x interruptions", "Zero continuity on disconnected load"],
        svgNodes: [
          ["rect", { x: 18, y: 34, width: 210, height: 24, rx: 4, fill: "#7F1D1D", stroke: "#F87171" }],
          ["text", { x: 123, y: 50, "text-anchor": "middle", fill: "#FECACA", "font-family": "monospace", "font-size": 11 }, "SAIDI NO-PDKB: 98.75 min (5-mo)"],
          ["rect", { x: 18, y: 72, width: 196, height: 24, rx: 4, fill: "#7F1D1D", stroke: "#F87171" }],
          ["text", { x: 116, y: 88, "text-anchor": "middle", fill: "#FECACA", "font-family": "monospace", "font-size": 11 }, "SAIFI NO-PDKB: 7.15 (5-mo)"],
          ["text", { x: 18, y: 124, fill: "#FECACA", "font-family": "monospace", "font-size": 11 }, "PLANNED DE-ENERGIZED BLACKOUT"]
        ]
      },
      after: {
        tag: "AFTER · 20 kV PDKB LIVE-LINE (WINDOW A · 0 HSE/K3 INCIDENTS)",
        title: "Energized Maintenance Preserving 20 kV Feeder Continuity",
        stats: ["-53.4% SAIDI (Window A)", "-68.4% SAIFI (Window A)", "0 outages (utility & vendor standby)"],
        svgNodes: [
          ["rect", { x: 18, y: 34, width: 98, height: 24, rx: 4, fill: "#0B5D4E", stroke: "#34D399" }],
          ["text", { x: 124, y: 50, fill: "#5EEAD4", "font-family": "monospace", "font-size": 11 }, "PDKB: 45.97 min (-53.4%)"],
          ["rect", { x: 18, y: 72, width: 62, height: 24, rx: 4, fill: "#0B5D4E", stroke: "#34D399" }],
          ["text", { x: 88, y: 88, fill: "#5EEAD4", "font-family": "monospace", "font-size": 11 }, "SAIFI: 2.26 (-68.4%)"],
          ["text", { x: 18, y: 124, fill: "#5EEAD4", "font-family": "monospace", "font-size": 11 }, "WINDOW A (5 MO) · 0 HSE/K3"]
        ]
      }
    },
    audit: {
      delta: "Governance: Float drift -> 394 automated tests, SHA-256 chain & -85% ETag",
      before: {
        tag: "BEFORE · MANUAL SPREADSHEETS + IEEE-754 FLOAT",
        title: "Silent Overwrites, Rounding Drift & Unverified Approval State",
        stats: ["IEEE-754 multi-car rounding drift", "Mutable updated_at overwrites", "Full payload re-downloads"],
        svgNodes: [
          ["rect", { x: 16, y: 32, width: 224, height: 32, rx: 5, fill: "#450A0A", stroke: "#F87171" }],
          ["text", { x: 128, y: 52, "text-anchor": "middle", fill: "#FECACA", "font-family": "monospace", "font-size": 11 }, "UNHASHED ROW -> SILENT MUTATION"],
          ["text", { x: 16, y: 92, fill: "#FECACA", "font-family": "monospace", "font-size": 11 }, "NO RBAC SEGREGATION LOCK"],
          ["text", { x: 16, y: 120, fill: "#FECACA", "font-family": "monospace", "font-size": 11 }, "0.0001 FLOAT DRIFT X 2,000 UNITS"]
        ]
      },
      after: {
        tag: "AFTER · LARAVEL 11 ACID + SHA-256 CHAIN + HTTP 409/422",
        title: "Immutable Cryptographic Audit Trail & 394 Passing Tests",
        stats: ["O(1) SHA-256 tamper proof", "HTTP 409 OCC + HTTP 422 Lock", "-85% HTTP 304 ETag bandwidth"],
        svgNodes: [
          ["rect", { x: 16, y: 32, width: 66, height: 32, rx: 5, fill: "#0B5D4E", stroke: "#34D399" }],
          ["text", { x: 49, y: 52, "text-anchor": "middle", fill: "#D1FAE5", "font-family": "monospace", "font-size": 10 }, "GENESIS"],
          ["line", { x1: 82, y1: 48, x2: 100, y2: 48, stroke: "#34D399", "stroke-width": 2 }],
          ["rect", { x: 100, y: 32, width: 66, height: 32, rx: 5, fill: "#0B5D4E", stroke: "#34D399" }],
          ["text", { x: 133, y: 52, "text-anchor": "middle", fill: "#D1FAE5", "font-family": "monospace", "font-size": 10 }, "SHA-256"],
          ["line", { x1: 166, y1: 48, x2: 184, y2: 48, stroke: "#34D399", "stroke-width": 2 }],
          ["rect", { x: 184, y: 32, width: 66, height: 32, rx: 5, fill: "#064E3B", stroke: "#5EEAD4" }],
          ["text", { x: 217, y: 52, "text-anchor": "middle", fill: "#5EEAD4", "font-family": "monospace", "font-size": 10 }, "SEALED"],
          ["text", { x: 16, y: 120, fill: "#5EEAD4", "font-family": "monospace", "font-size": 11 }, "394 PHPUNIT TESTS (>6,255 ASSERTS)"]
        ]
      }
    }
  };

  var COMPARE_SCENARIOS_ID = {
    motor: {
      delta: "Modbus Core 1 deterministik 500 ms / Web HMI Core 0 tick 10 ms",
      before: {
        tag: "SEBELUM · LOOP TUNGGAL + CT 50/5 A",
        title: "Hambatan Jaringan Memblokir & Risiko Saturasi Burden/ALF CT pada Start DOL 180 A (Sim)",
        stats: ["Hambatan blokir Wi-Fi/TCP loop tunggal", "Risiko saturasi burden/ALF CT 50/5 A (Sim)", "EMI 220 VAC mengganggu RS-485"],
        svgNodes: COMPARE_SCENARIOS.motor.before.svgNodes
      },
      after: {
        tag: "SESUDAH · ESP32 DUAL-CORE + CT 300/5 A KELAS 0,5 + EL817 5 kV",
        title: "Modbus Core 1 Deterministik 500 ms & Web HMI Core 0 Tick 10 ms",
        stats: ["HMI Web Core 0 10 ms / Core 1 500 ms", "CT 300/5 A (1,67x vs 180 A; catatan < 10% In)", "Debounce Bangku 7,0 s + Latch NVS"],
        svgNodes: COMPARE_SCENARIOS.motor.after.svgNodes
      }
    },
    pln: {
      delta: "Keandalan (Jendela A: Jan + Mar-Jun): SAIDI -53,4% & SAIFI -68,4% · 0 insiden HSE/K3",
      before: {
        tag: "SEBELUM · PEMADAMAN PENYULANG 20 kV TERJADWAL",
        title: "Pemadaman Terencana pada Penyulang Distribusi 20 kV Regional",
        stats: ["SAIDI: 14,00-25,00 mnt/plg", "SAIFI: 1,38-1,47x gangguan", "Nol kontinuitas saat penyulang padam"],
        svgNodes: COMPARE_SCENARIOS.pln.before.svgNodes
      },
      after: {
        tag: "SESUDAH · PDKB 20 kV BERTEGANGAN (JENDELA A · 0 INSIDEN HSE/K3)",
        title: "Pemeliharaan Bertegangan Menjaga Kontinuitas Penyulang 20 kV",
        stats: ["-53,4% SAIDI (Jendela A)", "-68,4% SAIFI (Jendela A)", "0 padam (siaga utilitas & vendor)"],
        svgNodes: COMPARE_SCENARIOS.pln.after.svgNodes
      }
    },
    audit: {
      delta: "Tata Kelola: Drift float -> 394 tes otomatis, rantai SHA-256 & ETag -85%",
      before: {
        tag: "SEBELUM · SPREADSHEET MANUAL + FLOAT IEEE-754",
        title: "Timpa Senyap, Drift Pembulatan & Status Persetujuan Tanpa Bukti",
        stats: ["Drift pembulatan float multi-gerbong", "Timpa kolom updated_at tanpa jejak", "Unduh ulang payload penuh"],
        svgNodes: COMPARE_SCENARIOS.audit.before.svgNodes
      },
      after: {
        tag: "SESUDAH · LARAVEL 11 ACID + RANTAI SHA-256 + HTTP 409/422",
        title: "Jejak Audit Kriptografi & 394 Tes Otomatis Lulus",
        stats: ["Verifikasi rantai SHA-256 O(1)", "HTTP 409 OCC + Kunci HTTP 422", "Hemat bandwidth HTTP 304 ETag -85%"],
        svgNodes: COMPARE_SCENARIOS.audit.after.svgNodes
      }
    }
  };

  var cmpStage = byId("compare-stage");
  var cmpBefore = byId("compare-before-layer");
  var cmpAfter = byId("compare-after-layer");
  var cmpRange = byId("compare-range");
  var cmpPct = byId("compare-pct-val");
  var cmpDelta = byId("compare-delta-badge");
  var cmpBtns = Array.prototype.slice.call(document.querySelectorAll("[data-cmp-case]"));

  var activeCompareKey = "motor";
  function localizeCmpSvg(svgStr) {
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    if (!isId) return svgStr;
    return svgStr
      .replace("BLOCKING HTTP + MODBUS LOOP", "LOOP HTTP + MODBUS MEMBLOKIR")
      .replace("180 A INRUSH -> SATURATION RISK (SIM)", "INRUSH 180 A -> RISIKO SATURASI (SIM)")
      .replace("AS-BUILT 25.64 A · TRIP @ 29.49 A", "AS-BUILT 25,64 A · TRIP @ 29,49 A")
      .replace("SAIDI NO-PDKB: 98.75 min (5-mo)", "SAIDI TANPA PDKB: 98,75 mnt (5 bln)")
      .replace("SAIFI NO-PDKB: 7.15 (5-mo)", "SAIFI TANPA PDKB: 7,15 (5 bln)")
      .replace("PLANNED DE-ENERGIZED BLACKOUT", "PEMADAMAN TERJADWAL TANPA PDKB")
      .replace("PDKB: 45.97 min (-53.4%)", "PDKB: 45,97 mnt (-53,4%)")
      .replace("SAIFI: 2.26 (-68.4%)", "SAIFI: 2,26 (-68,4%)")
      .replace("WINDOW A (5 MO) · 0 HSE/K3", "JENDELA A (5 BLN) · 0 K3")
      .replace("UNHASHED ROW -> SILENT MUTATION", "BARIS TANPA HASH -> MUTASI SENYAP")
      .replace("NO RBAC SEGREGATION LOCK", "TANPA KUNCI PEMISAHAN RBAC")
      .replace("0.0001 FLOAT DRIFT X 2,000 UNITS", "DRIFT FLOAT 0,0001 X 2.000 UNIT")
      .replace("394 PHPUNIT TESTS (>6,255 ASSERTS)", "394 TES PHPUNIT (>6.255 ASERSI)");
  }

  function renderCompareCard(layerEl, data, sideClass) {
    if (!layerEl) return;
    var card = document.createElement("div");
    card.className = "cmp-card " + sideClass;
    var tag = document.createElement("span");
    tag.className = "cmp-tag mono";
    tag.textContent = data.tag;
    var h4 = document.createElement("h4");
    h4.textContent = data.title;
    var stats = document.createElement("div");
    stats.className = "cmp-stats mono";
    data.stats.forEach(function (s) {
      var sp = document.createElement("span");
      sp.textContent = s;
      stats.appendChild(sp);
    });
    var svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("class", "cmp-svg");
    svg.setAttribute("viewBox", "0 0 264 140");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", data.title);
    (data.svgNodes || []).forEach(function (spec) {
      var node = document.createElementNS(SVG_NS, spec[0]);
      var attrs = spec[1] || {};
      Object.keys(attrs).forEach(function (ak) { node.setAttribute(ak, String(attrs[ak])); });
      if (spec[2] !== undefined) node.textContent = localizeCmpSvg(spec[2]);
      svg.appendChild(node);
    });
    card.appendChild(tag);
    card.appendChild(h4);
    card.appendChild(stats);
    card.appendChild(svg);
    layerEl.replaceChildren(card);
  }

  function loadCompareCase(key) {
    activeCompareKey = key || "motor";
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    var pool = isId ? COMPARE_SCENARIOS_ID : COMPARE_SCENARIOS;
    var sc = pool[activeCompareKey] || pool.motor;
    renderCompareCard(cmpBefore, sc.before, "cmp-before");
    renderCompareCard(cmpAfter, sc.after, "cmp-after");
    if (cmpDelta) cmpDelta.textContent = sc.delta;
  }
  window.addEventListener("obp:langchange", function () {
    if (cmpStage) loadCompareCase(activeCompareKey);
  });

  function setCompareSplit(pct) {
    var v = Math.max(5, Math.min(95, Number(pct) || 52));
    if (cmpStage) cmpStage.style.setProperty("--split", v + "%");
    if (cmpRange && Number(cmpRange.value) !== v) cmpRange.value = String(v);
    if (cmpPct) cmpPct.textContent = v + "%";
  }

  if (cmpStage && cmpRange) {
    cmpBtns.forEach(function (b) {
      b.addEventListener("click", function () {
        var k = b.getAttribute("data-cmp-case") || "motor";
        cmpBtns.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        loadCompareCase(k);
      });
    });
    cmpRange.addEventListener("input", function () { setCompareSplit(cmpRange.value); });
    var dragging = false;
    function updateDrag(clientX) {
      var rect = cmpStage.getBoundingClientRect();
      if (!rect.width) return;
      var pct = Math.round(((clientX - rect.left) / rect.width) * 100);
      setCompareSplit(pct);
    }
    cmpStage.addEventListener("pointerdown", function (e) { dragging = true; updateDrag(e.clientX); });
    window.addEventListener("pointermove", function (e) { if (dragging) updateDrag(e.clientX); });
    window.addEventListener("pointerup", function () { dragging = false; });
    loadCompareCase("motor");
    setCompareSplit(52);
  }

  // Interactive Engineering Scenario Estimator (Workbench Tab 06 #sim-roi-estimator, Simulation).
  var roiBaseSaidi = byId("roi-pdkb-jobs");
  var roiCutPct = byId("roi-feeder-a");
  var roiPoles = byId("roi-solar-poles");
  var roiReqs = byId("roi-etag-reqs");

  function fmtCommaInt(n) {
    return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }

  function updateRoiEstimator() {
    if (!roiBaseSaidi || !roiCutPct || !roiPoles || !roiReqs) return;
    var baseSaidi = parseFloat(roiBaseSaidi.value);
    var cutPct = parseFloat(roiCutPct.value);
    var poles = parseInt(roiPoles.value, 10);
    var reqs = parseInt(roiReqs.value, 10);

    if (byId("roi-pdkb-jobs-val")) byId("roi-pdkb-jobs-val").textContent = baseSaidi.toFixed(0) + " min";
    if (byId("roi-feeder-a-val")) byId("roi-feeder-a-val").textContent = cutPct.toFixed(0) + "%";
    if (byId("roi-solar-poles-val")) byId("roi-solar-poles-val").textContent = poles + " points";
    if (byId("roi-etag-reqs-val")) byId("roi-etag-reqs-val").textContent = fmtCommaInt(reqs) + " reqs";

    // Exploratory SAIDI cut + 15 W x 11.5 h/night LED load (85% sys eff) + 85% HTTP 304 ETag bandwidth cut.
    var saidiSaved = baseSaidi * (cutPct / 100.0);
    var postSaidi = Math.max(0, baseSaidi - saidiSaved);
    var nightKwh = (poles * 15 * 11.5) / (1000.0 * 0.85);
    var bwSavedMb = Math.round((reqs * 10 * 0.85) / 1024);

    if (byId("roi-kwh-out")) byId("roi-kwh-out").textContent = saidiSaved.toFixed(1) + " min/cust";
    if (byId("roi-pln-rp-out")) byId("roi-pln-rp-out").textContent = postSaidi.toFixed(1) + " min/cust";
    if (byId("roi-solar-rp-out")) byId("roi-solar-rp-out").textContent = nightKwh.toFixed(2) + " kWh/night";
    if (byId("roi-bw-out")) byId("roi-bw-out").textContent = fmtCommaInt(bwSavedMb) + " MB / mo (-85%)";
  }

  if (roiBaseSaidi) {
    [roiBaseSaidi, roiCutPct, roiPoles, roiReqs].forEach(function (el) { el.addEventListener("input", updateRoiEstimator); });
    var roiReset = byId("roi-preset-pln");
    if (roiReset) {
      roiReset.addEventListener("click", function () {
        roiBaseSaidi.value = "100"; roiCutPct.value = "53"; roiPoles.value = "6"; roiReqs.value = "50000";
        updateRoiEstimator();
        toast("Reset Scenario Estimator to baseline simulation defaults.");
      });
    }
    var roiCopy = byId("roi-copy-summary");
    if (roiCopy) {
      roiCopy.addEventListener("click", function () {
        var txt =
          "Engineering Scenario Estimate (Exploratory Simulation):\n" +
          "- Est. SAIDI Saved: " + byId("roi-kwh-out").textContent + " (Post-PDKB: " + byId("roi-pln-rp-out").textContent + ")\n" +
          "- Simulated Night LED Demand: " + byId("roi-solar-rp-out").textContent + "\n" +
          "- Intranet Bandwidth Saved (HTTP 304 ETag): " + byId("roi-bw-out").textContent + "\n" +
          "Portfolio Workbench: https://oktafianbp.github.io/";
        copyStr(txt, "Copied Scenario Estimate summary to clipboard.");
      });
    }
    updateRoiEstimator();
  }

  // External Proof Authenticity Ledger Modal (#verify-dialog).
  var verifyDialog = byId("verify-dialog");
  var verifyClose = byId("verify-close-btn");
  var verifyLastFocus = null;

  function openVerifyModal() {
    if (!verifyDialog) return;
    verifyLastFocus = document.activeElement;
    if (typeof verifyDialog.showModal === "function" && !verifyDialog.open) verifyDialog.showModal();
    if (verifyClose) verifyClose.focus();
  }
  function closeVerifyModal() {
    if (!verifyDialog) return;
    if (typeof verifyDialog.close === "function" && verifyDialog.open) verifyDialog.close();
    var f = verifyLastFocus;
    verifyLastFocus = null;
    if (f && typeof f.focus === "function") f.focus();
  }
  Array.prototype.slice.call(document.querySelectorAll("[data-open-verify], #verify-open-btn")).forEach(function (b) {
    b.addEventListener("click", openVerifyModal);
  });
  if (verifyClose) verifyClose.addEventListener("click", closeVerifyModal);
  if (verifyDialog) {
    verifyDialog.addEventListener("click", function (e) { if (e.target === verifyDialog) closeVerifyModal(); });
    verifyDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeVerifyModal(); });
    verifyDialog.addEventListener("close", function () {
      var f = verifyLastFocus;
      verifyLastFocus = null;
      if (f && typeof f.focus === "function") f.focus();
    });
  }

  // Tactile 1px Pointer-Tracked Border Illumination on [data-spotlight] instrument panels.
  if (!prefersReduced() && window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    Array.prototype.slice.call(document.querySelectorAll("[data-spotlight]")).forEach(function (card) {
      card.addEventListener("pointermove", function (e) {
        var r = card.getBoundingClientRect();
        card.style.setProperty("--mx", Math.round(e.clientX - r.left) + "px");
        card.style.setProperty("--my", Math.round(e.clientY - r.top) + "px");
      }, { passive: true });
    });
  }

  // Global keyboard shortcut ('?' opens Ask Project Details modal).
  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    var tag = ((document.activeElement && document.activeElement.tagName) || "").toLowerCase();
    if (tag === "input" || tag === "textarea" || tag === "select") return;
    if (document.querySelector("dialog[open]")) return;
    if (e.key === "?") {
      e.preventDefault();
      openAskModal();
    }
  });
})();
