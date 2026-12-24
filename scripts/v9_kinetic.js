/* Oktafian Bayu Prakosa v9.0 "Atelier Automaton" - Kinetic Craft, Lazy Vendor Loader, Drawflow, cobe, driver.js, rough-notation, Contact Modal & G/S Easter Eggs */
(function () {
  "use strict";

  var ROOT = (document.body && document.body.getAttribute("data-root")) || "";
  var byId = function (id) { return document.getElementById(id); };
  var prefersReduced = function () {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  };
  var loadedAssets = {};

  function loadScript(rel) {
    var url = ROOT + rel;
    if (loadedAssets[url]) return loadedAssets[url];
    loadedAssets[url] = new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = url;
      s.defer = true;
      s.onload = resolve;
      s.onerror = function () { reject(new Error("Failed to load " + rel)); };
      document.head.appendChild(s);
    });
    return loadedAssets[url];
  }

  function loadStyle(rel) {
    var url = ROOT + rel;
    if (loadedAssets[url]) return loadedAssets[url];
    loadedAssets[url] = new Promise(function (resolve) {
      var l = document.createElement("link");
      l.rel = "stylesheet";
      l.href = url;
      l.onload = resolve;
      l.onerror = resolve;
      document.head.appendChild(l);
    });
    return loadedAssets[url];
  }

  function toast(msg) {
    var el = byId("toast-announcer");
    if (!el) return;
    el.textContent = "";
    window.setTimeout(function () { el.textContent = msg; }, 20);
  }

  // Read-Only SCADA Telemetry Trace Logger (Easter Egg: press 'S').
  var traceDrawer = byId("scada-trace-drawer");
  var traceLogEl = byId("scada-trace-log");
  var traceToggleBtn = byId("trace-toggle-btn");
  var traceCloseBtn = byId("trace-close-btn");
  var traceInput = byId("trace-cmd-input");
  var traceEntries = [];

  function logTrace(code, detail) {
    var now = new Date();
    var ts = now.toTimeString().slice(0, 8);
    traceEntries.push("[" + ts + "] " + code + (detail ? "  " + detail : ""));
    if (traceEntries.length > 48) traceEntries.shift();
    if (traceLogEl) {
      traceLogEl.textContent = traceEntries.join("\n");
      traceLogEl.scrollTop = traceLogEl.scrollHeight;
    }
  }
  window.OBPTraceLog = logTrace;
  logTrace("SYS_BOOT", "oktafianbp v18.2 Atelier Automaton ready");

  function setTraceOpen(open) {
    if (!traceDrawer) return;
    traceDrawer.hidden = !open;
    if (traceToggleBtn) traceToggleBtn.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) {
      logTrace("TRACE_OPEN", "type 'help' for quick commands");
      if (traceInput) traceInput.focus();
    }
  }
  if (traceToggleBtn) traceToggleBtn.addEventListener("click", function () { setTraceOpen(traceDrawer.hidden); });
  if (traceCloseBtn) traceCloseBtn.addEventListener("click", function () { setTraceOpen(false); });
  if (traceInput) {
    traceInput.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { e.preventDefault(); setTraceOpen(false); return; }
      if (e.key !== "Enter") return;
      var raw = traceInput.value.trim().toLowerCase();
      traceInput.value = "";
      if (!raw) return;
      logTrace("CLI>", raw);
      if (raw === "help") logTrace("OUT", "commands: status | stack | labs | pdf | contact | grid | resume | fat | plc | probe | clear");
      else if (raw === "status") logTrace("OUT", "AVAILABLE · Madiun ID (UTC+7) · Open to Global Relocation · 11/11 CI PASS · 13 Edge APIs");
      else if (raw === "stack") logTrace("OUT", "L0: 20kV/IEC60947 | L1: S7-1200/ESP32 | L2: Modbus/MQTT | L3: Laravel 11 | L4: Python/CF Edge");
      else if (raw === "labs") { logTrace("OUT", "navigating -> labs/ (9 public + 2 WASM)"); window.location.href = ROOT + "labs/"; }
      else if (raw === "resume") { logTrace("OUT", "opening -> resume.json (JSON Resume v1.0.0)"); window.open(ROOT + "resume.json", "_blank", "noopener,noreferrer"); }
      else if (raw === "pdf") { setTraceOpen(false); var d = byId("dossier"); if (d) d.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth" }); }
      else if (raw === "contact") { setTraceOpen(false); openContactModal("hybrid"); }
      else if (raw === "grid") { toggleBlueprintGrid(); }
      else if (raw === "fat") { var fb = byId("motor-btn-auto-fat"); if (fb) { fb.click(); logTrace("OUT", "Triggered Motor SCADA Auto-FAT"); } }
      else if (raw === "plc") { var pb = byId("plc-btn-autocycle"); if (pb) { pb.click(); logTrace("OUT", "Toggled S7-1200 PLC Auto-Cycle"); } }
      else if (raw === "probe") { var eb = byId("edge-probe-all-btn"); if (eb) { eb.click(); logTrace("OUT", "Probing safe read-only Cloudflare Edge APIs"); } }
      else if (raw === "clear") { traceEntries = []; if (traceLogEl) traceLogEl.textContent = ""; }
      else logTrace("ERR", "unknown command '" + raw + "' (try 'help')");
    });
  }

  // CAD X-Ray Blueprint Grid Overlay (Easter Egg: press 'G').
  var gridOverlay = byId("cad-grid-overlay");
  var gridHud = byId("cad-grid-hud");
  var gridBtn = byId("grid-toggle-btn");

  function updateGridHud() {
    if (!gridHud) return;
    var theme = document.documentElement.dataset.theme || "light";
    gridHud.textContent = "CAD GRID 12-COL · " + window.innerWidth + "x" + window.innerHeight + "px · THEME=" + theme.toUpperCase() + " · DTCG v9.0";
  }

  function toggleBlueprintGrid() {
    var active = !document.documentElement.classList.contains("cad-grid-on");
    document.documentElement.classList.toggle("cad-grid-on", active);
    if (gridOverlay) gridOverlay.hidden = !active;
    if (gridBtn) gridBtn.setAttribute("aria-pressed", active ? "true" : "false");
    if (active) updateGridHud();
    logTrace("CAD_GRID", active ? "ENABLED (12-col DTCG overlay)" : "DISABLED");
    toast(active ? "CAD blueprint grid overlay enabled (press G to hide)." : "CAD blueprint grid hidden.");
  }
  if (gridBtn) gridBtn.addEventListener("click", toggleBlueprintGrid);
  window.addEventListener("resize", function () {
    if (document.documentElement.classList.contains("cad-grid-on")) updateGridHud();
  }, { passive: true });

  // Hardware-Manual Live Edge Status Bar + WIB Clock.
  var wibClock = byId("status-wib-clock");
  var edgeLabel = byId("status-edge-origin");

  function tickWib() {
    if (!wibClock) return;
    try {
      var fmt = new Intl.DateTimeFormat("en-GB", {
        timeZone: "Asia/Jakarta",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
      });
      wibClock.textContent = fmt.format(new Date()) + " WIB";
    } catch (_e) {
      wibClock.textContent = "UTC+7 WIB";
    }
  }
  tickWib();
  window.setInterval(tickWib, 30000);

  if (edgeLabel) {
    edgeLabel.textContent = "";
  }

  // Dual-Mode Visitor Switch (Overview | Recruiter 10s | Engineer Spec + ?mode=hr) + 2-Layer Monograph Details Sync.
  var modeBtns = Array.prototype.slice.call(document.querySelectorAll("button[data-visitor-mode]"));
  var hrSummaryBand = byId("recruiter-brief-strip");
  var detailsToggleBtn = byId("toggle-all-details-btn");
  var detailsExpanded = false;

  function setMonographDetails(openState) {
    detailsExpanded = Boolean(openState);
    var list = document.querySelectorAll("details[data-monograph-detail]");
    list.forEach(function (dt) { dt.open = detailsExpanded; });
    if (detailsToggleBtn) {
      detailsToggleBtn.setAttribute("aria-pressed", detailsExpanded ? "true" : "false");
      var isId = (document.documentElement.lang || "en") === "id";
      detailsToggleBtn.textContent = detailsExpanded
        ? (isId ? "Tutup Semua Detail" : "Collapse All Details")
        : (isId ? "Buka Semua Detail" : "Expand All Details");
    }
  }

  function applyVisitorMode(mode, announceChange) {
    var valid = (mode === "hr" || mode === "eng") ? mode : "overview";
    document.documentElement.setAttribute("data-visitor-mode", valid);
    modeBtns.forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-visitor-mode") === valid ? "true" : "false");
    });
    if (hrSummaryBand) hrSummaryBand.hidden = (valid !== "hr");
    setMonographDetails(valid === "eng");
    window.dispatchEvent(new CustomEvent("obp:viewmode", { detail: { mode: valid } }));
    logTrace("VIEW_MODE", "mode=" + valid);
    if (announceChange) {
      var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
      var labels = isId
        ? { overview: "Mode ringkasan seimbang aktif.", hr: "Ringkasan eksekutif HR 10 detik aktif.", eng: "Mode spesifikasi Principal Engineer aktif (seluruh detail teknis terbuka)." }
        : { overview: "Balanced overview mode.", hr: "Recruiter 10-second executive brief active.", eng: "Principal engineer specification mode active (all technical details expanded)." };
      toast(labels[valid]);
    }
  }
  modeBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      applyVisitorMode(b.getAttribute("data-visitor-mode") || "overview", true);
    });
  });
  if (detailsToggleBtn) {
    detailsToggleBtn.addEventListener("click", function () {
      setMonographDetails(!detailsExpanded);
      window.dispatchEvent(new CustomEvent("obp:viewmode", { detail: { expanded: detailsExpanded } }));
    });
  }
  window.addEventListener("obp:langchange", function () {
    if (detailsToggleBtn) {
      var isId = (document.documentElement.lang || "en") === "id";
      detailsToggleBtn.textContent = detailsExpanded
        ? (isId ? "Tutup Semua Detail" : "Collapse All Details")
        : (isId ? "Buka Semua Detail" : "Expand All Details");
    }
  });
  var prePrintDetailState = [];
  window.addEventListener("beforeprint", function () {
    prePrintDetailState = Array.prototype.slice.call(document.querySelectorAll("details")).map(function (dt) {
      var wasOpen = dt.open;
      dt.open = true;
      return { el: dt, open: wasOpen };
    });
  });
  window.addEventListener("afterprint", function () {
    prePrintDetailState.forEach(function (item) { item.el.open = item.open; });
    prePrintDetailState = [];
  });
  try {
    var qMode = (new URLSearchParams(window.location.search).get("mode") || "").toLowerCase();
    if (qMode === "hr") applyVisitorMode("hr", false);
    else if (qMode === "eng" || qMode === "engineer") applyVisitorMode("eng", false);
  } catch (_e) {}

  // Compact HR 11-Project Quick-Scan Table Live Search Filter (Zero External Libraries).
  var hrSearch = byId("hr-proj-search");
  var hrCount = byId("hr-proj-count");
  var hrRows = Array.prototype.slice.call(document.querySelectorAll("#hr-proj-tbody tr"));
  if (hrSearch && hrRows.length) {
    hrSearch.addEventListener("input", function () {
      var q = hrSearch.value.trim().toLowerCase();
      var shown = 0;
      hrRows.forEach(function (tr) {
        var hit = !q || (tr.textContent || "").toLowerCase().indexOf(q) !== -1;
        tr.hidden = !hit;
        if (hit) shown += 1;
      });
      if (hrCount) {
        var isId = (document.documentElement.lang || "en") === "id";
        hrCount.textContent = isId
          ? (shown + " / " + hrRows.length + " proyek cocok")
          : (shown + " / " + hrRows.length + " projects shown");
      }
    });
  }

  // Hero Live OT-IT Sequence Bus (anime.js v4 lazy packet choreography + E-STOP).
  var busSvg = byId("hero-bus-svg");
  var busStateEl = byId("hero-bus-state");
  var busModeBtns = Array.prototype.slice.call(document.querySelectorAll("[data-bus-mode]"));
  var busPauseBtn = byId("hero-bus-pause");
  var busMode = "auto";
  var busPaused = prefersReduced();
  var animePulses = [];

  var HERO_STAGE_CAPTIONS = {
    auto: {
      en: "AUTO normal mode: 25.64 A nominal current, 500 ms Core 1 polling, < 10 ms Core 0 HMI.",
      id: "Mode AUTO normal: arus nominal 25,64 A, polling Core 1 500 ms, HMI Core 0 < 10 ms."
    },
    fault: {
      en: "31.5 A fault simulation: 7.0 s Core 1 DOL debounce runs before Fuji SC-N2 trips and latches to NVS.",
      id: "Simulasi gangguan 31,5 A: debounce DOL 7,0 detik Core 1 aktif sebelum kontaktor Fuji SC-N2 trip dan terkunci di NVS."
    },
    simtrip: {
      en: "Simulated trip latch: Core 1 opens Fuji SC-N2 coil via 5 kV EL817 optocoupler and commits NVS lockout.",
      id: "Simulasi trip latch: Core 1 memutus koil Fuji SC-N2 via optocoupler EL817 5 kV dan menyimpan kunci NVS."
    },
    estop: {
      en: "Simulated trip latch: Core 1 opens Fuji SC-N2 coil via 5 kV EL817 optocoupler and commits NVS lockout.",
      id: "Simulasi trip latch: Core 1 memutus koil Fuji SC-N2 via optocoupler EL817 5 kV dan menyimpan kunci NVS."
    },
    pause: {
      en: "Signal animation paused for manual inspection.",
      id: "Animasi sinyal dijeda untuk inspeksi manual."
    },
    arch: {
      en: "Dual-Core ESP32 system flow: Core 1 protection isolated from Core 0 Web SCADA via 5 kV optocouplers.",
      id: "Alur sistem Dual-Core ESP32: proteksi Core 1 terisolasi dari Web SCADA Core 0 melalui optocoupler 5 kV."
    },
    photo: {
      en: "Field hardware photos: 5 kV EL817 optocoupler relay stage, RTH Cingkrang solar lighting, and enterprise governance boundary.",
      id: "Foto perangkat keras lapangan: relay optocoupler 5 kV EL817, PJU surya RTH Cingkrang, dan batas tata kelola enterprise."
    },
    "3d": {
      en: "Interactive 3D Blender CAD active: drag to orbit the 15 kW motor panel and inspect components.",
      id: "Model 3D Blender CAD aktif: seret untuk memutar panel motor 15 kW dan inspeksi komponen."
    },
    "2d": {
      en: "2D schematic active: lightweight Dual-Core EMC isolation diagram.",
      id: "Skematik 2D aktif: diagram arsitektur isolasi EMC Dual-Core ringan."
    },
    scan: {
      en: "3D inspection scan active: highlighting contactor, 300/5 A CTs, and signal paths.",
      id: "Pemindaian inspeksi 3D aktif: menyoroti kontaktor, CT 300/5 A, dan jalur sinyal."
    },
    top: {
      en: "Top-down view active: comparing left 220 VAC power ducts against right 3.3 V/5 V signal routing.",
      id: "Sudut pandang atas aktif: membandingkan jalur daya 220 VAC kiri dengan sinyal 3,3 V/5 V kanan."
    },
    orbit: {
      en: "Default isometric orbit view restored on the 15 kW motor panel 3D model.",
      id: "Sudut pandang isometrik default dipulihkan pada model 3D panel motor 15 kW."
    },
    eco: {
      en: "Power-saving 3D Eco graphics mode active for lower GPU and battery usage.",
      id: "Mode grafis 3D hemat daya (Eco) aktif untuk efisiensi baterai dan GPU."
    },
    full3d: {
      en: "Full 3D graphics mode active with full PBR lighting.",
      id: "Mode grafis 3D penuh (Full) aktif dengan pencahayaan PBR penuh."
    }
  };
  var lastHeroCaptionKey = "auto";

  function updateHeroStageCaption(key) {
    if (key) lastHeroCaptionKey = key;
    var el = byId("hero-stage-caption");
    if (!el) return;
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    var entry = HERO_STAGE_CAPTIONS[lastHeroCaptionKey] || HERO_STAGE_CAPTIONS.auto;
    el.textContent = isId ? entry.id : entry.en;
  }
  window.OBP_SET_HERO_CAPTION = updateHeroStageCaption;

  function renderBusReadout() {
    if (!busStateEl) return;
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    var base = busMode === "auto"
      ? (isId ? "AUTO · KONTAKTOR K1: ON · 25,64 A · 10 ms HMI" : "AUTO RUN · K1=CLOSED · 25.64 A · 10 ms HMI")
      : (busMode === "fault"
        ? (isId ? "FAULT 31,5 A · DEBOUNCE 7,0 dtk (UJI BANGKU) · K1 TERBUKA" : "FAULT 31.5 A · 7.0 s DEBOUNCE (BENCH) · K1 OPEN")
        : (isId ? "SIM TRIP · PENGUNCI NVS 29,49 A · K1 TERBUKA" : "SIM TRIP · 29.49 A NVS LATCH · K1 OPEN"));
    busStateEl.textContent = busPaused ? base + (isId ? " · JEDA" : " · PAUSED") : base;
  }
  window.addEventListener("obp:langchange", function () {
    renderBusReadout();
    updateHeroStageCaption();
  });

  function setBusMode(mode) {
    busMode = mode;
    if (busSvg) busSvg.setAttribute("data-bus-state", mode);
    busModeBtns.forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-bus-mode") === mode ? "true" : "false");
    });
    renderBusReadout();
    updateHeroStageCaption(mode);
    animePulses.forEach(function (inst) {
      if (!inst) return;
      if (mode === "simtrip" || mode === "estop" || busPaused) { if (typeof inst.pause === "function") inst.pause(); }
      else { if (typeof inst.play === "function") inst.play(); }
    });
    logTrace("HERO_BUS", "state=" + mode.toUpperCase());
  }

  busModeBtns.forEach(function (b) {
    b.addEventListener("click", function () { setBusMode(b.getAttribute("data-bus-mode") || "auto"); });
  });

  if (busPauseBtn) {
    busPauseBtn.setAttribute("aria-pressed", busPaused ? "true" : "false");
    busPauseBtn.textContent = busPaused ? "Resume" : "Pause";
    busPauseBtn.addEventListener("click", function () {
      busPaused = !busPaused;
      document.documentElement.classList.toggle("bus-paused", busPaused);
      busPauseBtn.setAttribute("aria-pressed", busPaused ? "true" : "false");
      busPauseBtn.textContent = busPaused ? "Resume" : "Pause";
      renderBusReadout();
      updateHeroStageCaption(busPaused ? "pause" : busMode);
      animePulses.forEach(function (inst) {
        if (!inst) return;
        if (busPaused || busMode === "simtrip" || busMode === "estop") { if (typeof inst.pause === "function") inst.pause(); }
        else { if (typeof inst.play === "function") inst.play(); }
      });
      logTrace("HERO_BUS", busPaused ? "PAUSED" : "RESUMED");
    });
  }
  updateHeroStageCaption(busPaused ? "pause" : busMode);

  if (busSvg && busSvg.tagName && busSvg.tagName.toLowerCase() === "svg" && !prefersReduced()) {
    var bootHeroAnime = function () {
      loadScript("scripts/vendor/anime.iife.min.js").then(function () {
        var api = window.anime;
        if (!api || typeof api.animate !== "function") return;
        var pkts = [
          { id: "#pkt-01", x1: 110, x2: 152, delay: 0 },
          { id: "#pkt-02", x1: 258, x2: 300, delay: 320 },
          { id: "#pkt-03", x1: 406, x2: 448, delay: 640 },
          { id: "#pkt-04", x1: 560, x2: 602, delay: 960 },
        ];
        pkts.forEach(function (cfg) {
          var node = busSvg.querySelector(cfg.id);
          if (!node) return;
          var a = api.animate(node, {
            cx: [cfg.x1, cfg.x2],
            opacity: [0.2, 1, 0.2],
            duration: 1450,
            delay: cfg.delay,
            loop: true,
            ease: "inOutQuad",
          });
          if (busPaused || busMode === "simtrip" || busMode === "estop") a.pause();
          animePulses.push(a);
        });
      }).catch(function () {});
    };
    var scheduleHeroAnime = function () {
      window.setTimeout(bootHeroAnime, 3800);
    };
    if (document.readyState === "complete") scheduleHeroAnime();
    else window.addEventListener("load", scheduleHeroAnime, { once: true });
  }

  // Drafting Pen Highlights handled via pure CSS (.kpi-big[data-rough="underline"]) so underlines stay anchored on layout/mode transitions.

  // Playable Drawflow Purdue L0-L4 Sandbox (lazy-loaded + WCAG 2.5.7 buttons).
  var dfMount = byId("drawflow-canvas");
  var dfInspector = byId("drawflow-inspector");
  var dfEditor = null;
  var DF_META = {
    1: { code: "L0 · FIELD PROCESS", title: "20 kV Grid, CTs, PT100 & Sensors", proto: "Analog 4-20 mA / PT100 3-Wire / 300:5 A CT", std: "IEC 60947-4-1, IEC 60751, PUIL 2020", proof: "PT PLN 20 kV PDKB (Window A: -53.4% SAIDI, 0 K3) + 6-point RTH Cingkrang Solar LED study", href: "projects/pln-20kv-pdkb/", colab: "https://colab.research.google.com/github/oktafianbp/power-grid-pdkb-and-solar-pv-engineering/blob/main/notebooks/01_ieee1366_pdkb_and_pvlib_solar_lcoe.ipynb" },
    2: { code: "L1 · BASIC CONTROL", title: "Siemens S7-1200 & ESP32 Core 1", proto: "IEC 61131-3 LAD/FBD/SCL · 500 ms FreeRTOS Loop", std: "IEC 61131-3, Hardwired NC E-Stop", proof: "10 PLC modules + 7.0 s DOL debounce + Fuji SC-N2 contactor latch", href: "projects/s7-1200-plc-suite/", colab: "https://colab.research.google.com/github/oktafianbp/siemens-s7-1200-plc-automation-suite/blob/main/notebooks/06_iec61131_plc_scan_cycle_and_safety_interlocks.ipynb", wasm: "labs/06-plc-s7-1200-scan-interlock/wasm/" },
    3: { code: "L2 · AREA SUPERVISORY", title: "Modbus RS-485, Web SCADA & MQTT", proto: "EIA/TIA-485-A (FC 0x03) · WebSocket · Sparkplug B", std: "ANSI/ISA-101 (IEC 63303), ISA-18.2", proof: "< 10 ms Core 0 Web SCADA HMI + SIM7000E 4G LTE / NB-IoT uplink", href: "projects/motor-scada/", colab: "https://colab.research.google.com/github/oktafianbp/industrial-3phase-motor-protection-scada/blob/main/notebooks/02_iec60947_motor_inrush_and_ct_coordination.ipynb", wasm: "labs/02-iec60947-motor-inrush-ct/wasm/" },
    4: { code: "L3 · ENTERPRISE / MES", title: "Multi-Division Cost API & SHA-256 Chain", proto: "REST OpenAPI 3.1 · SSE · ETag · InnoDB", std: "OWASP Top 10:2025, ASVS 5.0, RBAC governance", proof: "394 tests (> 6,255 assertions), -85% ETag cut (Reference Architecture)", href: "projects/enterprise-cost-governance/", colab: "https://colab.research.google.com/github/oktafianbp/enterprise-manufacturing-cost-governance/blob/main/notebooks/04_big4_cost_risk_montecarlo_and_sha256_audit.ipynb" },
    5: { code: "L4 · CLOUD & AI ANALYTICS", title: "9 Colab Pro Labs + Cloudflare Edge", proto: "Python NumPy/SciPy/pandapower · Pyodide WASM · Workers", std: "ISO 24495-1, JSON Resume v1.0, CycloneDX 1.6", proof: "9 zero-login reports + 2 live WASM labs + /api/edge-telemetry", href: "labs/", colab: "https://drive.google.com/drive/folders/13OV6KaH694IMKn8PABqcTNGs_1F2qb9l" },
  };

  var activeDfId = 2;
  function renderDfInspect(id) {
    var numId = Number(id) || activeDfId || 2;
    activeDfId = numId;
    var m = DF_META[numId] || DF_META[2];
    var isId = document.documentElement.lang === "id";
    if (!dfInspector) return;
    dfInspector.innerHTML = "";
    var k = document.createElement("span"); k.className = "item-kicker"; k.textContent = m.code;
    var h = document.createElement("h3"); h.textContent = m.title;
    var p1 = document.createElement("p"); p1.innerHTML = "<strong>" + (isId ? "Protokol / Sinyal:" : "Protocol / Signal:") + "</strong> "; p1.appendChild(document.createTextNode(m.proto));
    var p2 = document.createElement("p"); p2.innerHTML = "<strong>" + (isId ? "Standar:" : "Standards:") + "</strong> "; p2.appendChild(document.createTextNode(m.std));
    var p3 = document.createElement("p"); p3.innerHTML = "<strong>" + (isId ? "Bukti Terverifikasi:" : "Verified Proof:") + "</strong> "; p3.appendChild(document.createTextNode(m.proof));
    var links = document.createElement("div"); links.className = "df-inspect-links";
    var a = document.createElement("a"); a.className = "text-link"; a.href = ROOT + m.href; a.textContent = isId ? "Lihat Bukti Lengkap ->" : "Inspect Full Evidence ->";
    links.appendChild(a);
    if (m.wasm) {
      var aw = document.createElement("a"); aw.className = "text-link"; aw.href = ROOT + m.wasm; aw.textContent = isId ? "Jalankan WASM Python ->" : "Run Python WASM ->";
      links.appendChild(aw);
    }
    if (m.colab) {
      var ac = document.createElement("a"); ac.className = "text-link"; ac.href = m.colab; ac.target = "_blank"; ac.rel = "noopener noreferrer"; ac.textContent = isId ? "Buka di Google Colab ->" : "Open in Google Colab ->";
      links.appendChild(ac);
    }
    dfInspector.appendChild(k); dfInspector.appendChild(h); dfInspector.appendChild(p1); dfInspector.appendChild(p2); dfInspector.appendChild(p3); dfInspector.appendChild(links);
    if (isId && window.OBP_TRANSLATE_TREE) window.OBP_TRANSLATE_TREE(dfInspector);
    Array.prototype.slice.call(document.querySelectorAll("[data-df-select]")).forEach(function (b) {
      b.setAttribute("aria-pressed", Number(b.getAttribute("data-df-select")) === numId ? "true" : "false");
    });
    if (dfMount) {
      Array.prototype.slice.call(dfMount.querySelectorAll(".drawflow-node")).forEach(function (nd) {
        nd.classList.toggle("df-node-active", nd.id === "node-" + numId);
      });
    }
    logTrace("PURDUE_NODE", m.code + " -> " + m.title);
  }

  function initDrawflow() {
    if (!dfMount || dfEditor) return;
    Promise.all([
      loadStyle("scripts/vendor/drawflow.min.css"),
      loadScript("scripts/vendor/drawflow.min.js"),
    ]).then(function () {
      if (typeof window.Drawflow !== "function") return;
      dfMount.innerHTML = "";
      var ed = new window.Drawflow(dfMount);
      ed.reroute = true;
      ed.zoom_min = 0.55;
      ed.zoom_max = 1.4;
      ed.editor_mode = "edit";
      ed.start();
      var box = function (tag, name, sub) {
        return '<div class="df-card"><span class="df-tag">' + tag + '</span><strong>' + name + '</strong><small>' + sub + '</small></div>';
      };
      ed.addNode("l0", 0, 1, 24, 96, "df-node-ot", {}, box("L0 · FIELD", "20 kV / Sensors", "CT · PT100 · PV"));
      ed.addNode("l1", 1, 1, 224, 34, "df-node-ot", {}, box("L1 · CONTROL", "S7-1200 & ESP32", "LAD/SCL · FreeRTOS"));
      ed.addNode("l2", 1, 1, 224, 170, "df-node-iiot", {}, box("L2 · SCADA", "Modbus & MQTT", "< 10 ms · LTE"));
      ed.addNode("l3", 1, 1, 444, 96, "df-node-it", {}, box("L3 · ENTERPRISE", "Laravel 11 API", "SHA-256 · 394 tests"));
      ed.addNode("l4", 1, 0, 646, 96, "df-node-cloud", {}, box("L4 · CLOUD/AI", "Colab + CF Edge", "9 Labs · 2 WASM"));
      ed.addConnection(1, 2, "output_1", "input_1");
      ed.addConnection(1, 3, "output_1", "input_1");
      ed.addConnection(2, 3, "output_1", "input_1");
      ed.addConnection(3, 4, "output_1", "input_1");
      ed.addConnection(4, 5, "output_1", "input_1");
      if (window.innerWidth < 760) {
        ed.zoom = 0.62;
        ed.zoom_refresh();
      }
      ed.on("nodeSelected", function (id) { renderDfInspect(Number(id)); });
      dfMount.addEventListener("click", function (ev) {
        var nd = ev.target && ev.target.closest ? ev.target.closest(".drawflow-node") : null;
        if (nd && nd.id && nd.id.indexOf("node-") === 0) {
          renderDfInspect(Number(nd.id.replace("node-", "")));
        }
      });
      dfEditor = ed;
      renderDfInspect(2);
      logTrace("DRAWFLOW_OK", "5 OT-IT Purdue nodes mounted");
    }).catch(function () {});
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-df-select]")).forEach(function (b) {
    b.addEventListener("click", function () {
      initDrawflow();
      renderDfInspect(Number(b.getAttribute("data-df-select")));
    });
  });
  var purdueLayerToDf = { l0: 1, l1: 2, l2: 3, l3: 4, l4: 5 };
  Array.prototype.slice.call(document.querySelectorAll("[data-purdue-layer]")).forEach(function (b) {
    b.addEventListener("click", function () {
      var lyr = b.getAttribute("data-purdue-layer");
      if (dfWrap && !dfWrap.hidden && purdueLayerToDf[lyr]) {
        initDrawflow();
        renderDfInspect(purdueLayerToDf[lyr]);
      }
    });
  });
  var dfZoomIn = byId("df-zoom-in");
  var dfZoomOut = byId("df-zoom-out");
  var dfZoomReset = byId("df-zoom-reset");
  if (dfZoomIn) dfZoomIn.addEventListener("click", function () { initDrawflow(); if (dfEditor) dfEditor.zoom_in(); });
  if (dfZoomOut) dfZoomOut.addEventListener("click", function () { initDrawflow(); if (dfEditor) dfEditor.zoom_out(); });
  if (dfZoomReset) dfZoomReset.addEventListener("click", function () { initDrawflow(); if (dfEditor) dfEditor.zoom_reset(); });

  var dfToggleBtn = byId("purdue-view-sandbox");
  var dfCardsBtn = byId("purdue-view-cards");
  var dfWrap = byId("purdue-sandbox-wrap");
  var dfCardsGrid = byId("purdue-cards-grid");

  if (dfToggleBtn && dfCardsBtn && dfWrap && dfCardsGrid) {
    dfToggleBtn.addEventListener("click", function () {
      dfWrap.hidden = false;
      dfCardsGrid.hidden = true;
      dfToggleBtn.setAttribute("aria-selected", "true");
      dfCardsBtn.setAttribute("aria-selected", "false");
      initDrawflow();
    });
    dfCardsBtn.addEventListener("click", function () {
      dfWrap.hidden = true;
      dfCardsGrid.hidden = false;
      dfCardsBtn.setAttribute("aria-selected", "true");
      dfToggleBtn.setAttribute("aria-selected", "false");
    });
  }

  // 2-Tier All-Skills & Specialization Matrix (HR Scan Table | Purdue L0-L4 + Strip Filter + Search).
  var skillViewBtns = Array.prototype.slice.call(document.querySelectorAll("[data-skill-view]"));
  var skillHrPanel = byId("skill-hr-panel");
  var skillPurduePanel = byId("skill-purdue-panel");
  var skillTableWrap = byId("skill-view-table");
  var skillLayerWrap = byId("skill-view-layers");
  var skillCatBtns = Array.prototype.slice.call(document.querySelectorAll("[data-skill-cat]"));
  var purdueStripBtns = Array.prototype.slice.call(document.querySelectorAll("[data-purdue-strip]"));
  var specPillarCards = Array.prototype.slice.call(document.querySelectorAll("[data-spec-slot]"));
  var skillSearch = byId("skill-search-input");
  var skillCountEl = byId("skill-match-count");
  var activeSkillCat = "all";
  var activeSkillLayer = "ALL";

  skillViewBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.getAttribute("data-skill-view");
      skillViewBtns.forEach(function (x) {
        var on = x === b;
        x.setAttribute("aria-selected", on ? "true" : "false");
        x.classList.toggle("is-active", on);
      });
      if (skillHrPanel) skillHrPanel.hidden = (v !== "table");
      if (skillPurduePanel) skillPurduePanel.hidden = (v === "table");
      if (skillTableWrap) skillTableWrap.hidden = (v !== "table");
      if (skillLayerWrap) skillLayerWrap.hidden = (v !== "layers");
      logTrace("SKILL_VIEW", v);
    });
  });

  function filterSkills() {
    var q = skillSearch ? skillSearch.value.trim().toLowerCase() : "";
    var rows = Array.prototype.slice.call(document.querySelectorAll("[data-skill-domain-cat]"));
    var chipMatches = 0;
    rows.forEach(function (row) {
      var rCat = row.getAttribute("data-skill-domain-cat") || "";
      var rLayer = (row.getAttribute("data-skill-layer") || "").toUpperCase();
      var catOk = activeSkillCat === "all" || rCat === activeSkillCat;
      var layerOk = activeSkillLayer === "ALL" || rLayer === activeSkillLayer;
      var rowOk = catOk && layerOk;
      var chips = Array.prototype.slice.call(row.querySelectorAll(".skill-chip"));
      var anyChip = false;
      chips.forEach(function (ch) {
        var txt = (ch.textContent || "").toLowerCase();
        var hit = rowOk && (!q || txt.indexOf(q) !== -1);
        ch.classList.toggle("skill-chip-dim", !hit && q.length > 0);
        if (hit) { anyChip = true; chipMatches += 1; }
      });
      row.hidden = !rowOk || (q.length > 0 && !anyChip);
    });
    if (skillCountEl) {
      var isId = document.documentElement.lang === "id";
      if (q || activeSkillCat !== "all" || activeSkillLayer !== "ALL") {
        var shownCount = skillTableWrap ? Math.ceil(chipMatches / 2) : chipMatches;
        skillCountEl.textContent = shownCount + (isId ? " keahlian terverifikasi cocok" : " verified skills matched") + (activeSkillLayer !== "ALL" ? " (" + activeSkillLayer + ")" : "");
      } else {
        skillCountEl.textContent = isId
          ? "100% keahlian terverifikasi · tertaut ke bukti proyek & lab"
          : "100% verified skills · linked to shipped project & lab evidence";
      }
    }
  }

  function applyPurdueStripLayer(layerKey) {
    var next = String(layerKey || "ALL").toUpperCase();
    activeSkillLayer = (next === activeSkillLayer && next !== "ALL") ? "ALL" : next;
    activeSkillCat = "all";
    skillCatBtns.forEach(function (x) {
      x.setAttribute("aria-pressed", (x.getAttribute("data-skill-cat") || "") === "all" ? "true" : "false");
    });
    var activePillars = [];
    purdueStripBtns.forEach(function (btn) {
      var k = (btn.getAttribute("data-purdue-strip") || "ALL").toUpperCase();
      var isOn = k === activeSkillLayer;
      btn.setAttribute("aria-pressed", isOn ? "true" : "false");
      btn.classList.toggle("is-active", isOn);
      if (isOn && btn.getAttribute("data-strip-pillars")) {
        activePillars = btn.getAttribute("data-strip-pillars").split(",");
      }
    });
    specPillarCards.forEach(function (card) {
      var slotNum = card.getAttribute("data-spec-slot") || "";
      card.classList.toggle("is-purdue-hl", activePillars.indexOf(slotNum) !== -1);
    });
    if (activeSkillLayer !== "ALL") {
      var fold = document.querySelector(".skill-details-fold");
      if (fold) fold.open = true;
    }
    filterSkills();
    logTrace("PURDUE_STRIP", activeSkillLayer);
  }

  purdueStripBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyPurdueStripLayer(btn.getAttribute("data-purdue-strip") || "ALL");
    });
  });

  skillCatBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      activeSkillLayer = "ALL";
      purdueStripBtns.forEach(function (p) {
        var isAll = (p.getAttribute("data-purdue-strip") || "").toUpperCase() === "ALL";
        p.setAttribute("aria-pressed", isAll ? "true" : "false");
        p.classList.toggle("is-active", isAll);
      });
      specPillarCards.forEach(function (c) { c.classList.remove("is-purdue-hl"); });
      activeSkillCat = b.getAttribute("data-skill-cat") || "all";
      skillCatBtns.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      filterSkills();
    });
  });
  Array.prototype.slice.call(document.querySelectorAll("[data-spec-filter]")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      var cat = btn.getAttribute("data-spec-filter") || "all";
      activeSkillLayer = "ALL";
      activeSkillCat = cat;
      skillCatBtns.forEach(function (x) {
        x.setAttribute("aria-pressed", (x.getAttribute("data-skill-cat") || "") === cat ? "true" : "false");
      });
      var fold = document.querySelector(".skill-details-fold");
      if (fold) fold.open = true;
      filterSkills();
      if (skillSearch) skillSearch.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth", block: "center" });
      toast("Filtered verified skill ledger: " + cat.toUpperCase());
      logTrace("SKILL_FILTER", "pillar=" + cat);
    });
  });
  if (skillSearch) skillSearch.addEventListener("input", filterSkills);

  // Interactive 9-Lab + 2-WASM Verification Pipeline Strip on /labs/
  var labsPipeBtns = Array.prototype.slice.call(document.querySelectorAll("[data-labs-pipe-filter]"));
  if (labsPipeBtns.length) {
    labsPipeBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var f = btn.getAttribute("data-labs-pipe-filter") || "all";
        labsPipeBtns.forEach(function (x) {
          var on = x === btn;
          x.setAttribute("aria-pressed", on ? "true" : "false");
          x.classList.toggle("is-active", on);
        });
        var targetPill = document.querySelector('[data-lab-filter="' + f + '"]');
        if (targetPill) targetPill.click();
      });
    });
  }

  // Monochrome WebGL Dot-Globe (cobe 5 KB, lazy-loaded via IntersectionObserver).
  var globeCanvas = byId("relocation-globe-canvas");
  var globeMeta = byId("globe-active-meta");
  var globeBtns = Array.prototype.slice.call(document.querySelectorAll("[data-globe-lat]"));
  var globeFocusPhi = (111.5239 - 90) * Math.PI / 180;
  var globeFocusTheta = -7.6298 * Math.PI / 180;
  var globeInstance = null;
  var globeInView = false;
  var globePaused = false;
  var globePauseBtn = byId("globe-pause-btn");
  function syncGlobePauseBtn() {
    if (!globePauseBtn) return;
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    globePauseBtn.setAttribute("aria-pressed", globePaused ? "true" : "false");
    globePauseBtn.textContent = globePaused
      ? (isId ? "Lanjutkan Rotasi" : "Resume Rotation")
      : (isId ? "Jeda Rotasi" : "Pause Rotation");
  }
  if (globePauseBtn) {
    globePauseBtn.addEventListener("click", function () {
      globePaused = !globePaused;
      syncGlobePauseBtn();
    });
    window.addEventListener("obp:langchange", syncGlobePauseBtn);
  }

  function selectGlobePin(btn) {
    var lat = parseFloat(btn.getAttribute("data-globe-lat") || "-7.63");
    var lng = parseFloat(btn.getAttribute("data-globe-lng") || "111.52");
    globeFocusPhi = Math.PI - ((lng * Math.PI) / 180 - Math.PI / 2);
    globeFocusTheta = (lat * Math.PI) / 180;
    globeBtns.forEach(function (x) { x.setAttribute("aria-pressed", x === btn ? "true" : "false"); });
    if (globeMeta) {
      globeMeta.textContent = (btn.getAttribute("data-globe-label") || "") + " - " + (btn.getAttribute("data-globe-role") || "");
    }
    logTrace("GLOBE_FOCUS", btn.getAttribute("data-globe-label") || "");
  }
  function isGlobeAdaptiveDeferred() {
    var root = document.documentElement;
    var narrow = (window.innerWidth || 1280) < 1024;
    var eco = root.getAttribute("data-3d-mode") === "eco";
    var hr = root.getAttribute("data-visitor-mode") === "hr" || root.getAttribute("data-view-mode") === "hr";
    var saveData = Boolean(navigator.connection && navigator.connection.saveData);
    var lowCore = typeof navigator.hardwareConcurrency === "number" && navigator.hardwareConcurrency > 0 && navigator.hardwareConcurrency <= 4;
    return narrow || eco || hr || saveData || lowCore || prefersReduced();
  }

  var globeUserOptIn = false;
  function ensureGlobeOptInBtn() {
    if (!globeCanvas || !globeCanvas.parentElement || globeInstance || globeUserOptIn) return;
    var host = globeCanvas.parentElement;
    var btn = host.querySelector(".obp-globe-optin-btn");
    if (!isGlobeAdaptiveDeferred()) {
      if (btn) btn.hidden = true;
      return;
    }
    if (!btn) {
      btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-outline btn-sm obp-globe-optin-btn";
      btn.style.cssText = "margin-top:8px;";
      btn.addEventListener("click", function () {
        globeUserOptIn = true;
        btn.hidden = true;
        mountCobeGlobe(true);
      });
      host.appendChild(btn);
    }
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    btn.hidden = false;
    btn.textContent = isId ? "Muat Globe Interaktif" : "Load Interactive Globe";
  }
  window.addEventListener("obp:langchange", ensureGlobeOptInBtn);

  globeBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      globeUserOptIn = true;
      selectGlobePin(b);
      mountCobeGlobe(true);
    });
  });

  function mountCobeGlobe(forceOptIn) {
    if (!globeCanvas || globeInstance) return;
    if (!forceOptIn && !globeUserOptIn && isGlobeAdaptiveDeferred()) {
      globeCanvas.setAttribute("data-fallback", "true");
      ensureGlobeOptInBtn();
      return;
    }
    // Detect WebGL gently before instantiating so headless browsers without GPU never throw
    var testGl = null;
    try {
      testGl = globeCanvas.getContext("webgl") || globeCanvas.getContext("experimental-webgl");
    } catch (_e) {}
    if (!testGl) {
      globeCanvas.setAttribute("data-fallback", "true");
      return;
    }
    var url = new URL(ROOT + "scripts/vendor/cobe.esm.js", window.location.href).href;
    import(url).then(function (mod) {
      var createGlobe = mod && mod.default;
      if (typeof createGlobe !== "function") return;
      var currentPhi = globeFocusPhi;
      var currentTheta = globeFocusTheta;
      var isDark = document.documentElement.dataset.theme === "dark";
      var markers = globeBtns.map(function (b) {
        return {
          location: [parseFloat(b.getAttribute("data-globe-lat") || "0"), parseFloat(b.getAttribute("data-globe-lng") || "0")],
          size: parseFloat(b.getAttribute("data-globe-size") || "0.06"),
        };
      });
      var sz = Math.min(340, globeCanvas.parentElement ? globeCanvas.parentElement.clientWidth || 300 : 300);
      globeInstance = createGlobe(globeCanvas, {
        devicePixelRatio: Math.min(window.devicePixelRatio || 1, 2),
        width: sz * 2,
        height: sz * 2,
        phi: currentPhi,
        theta: currentTheta,
        dark: isDark ? 1 : 0,
        diffuse: 1.2,
        mapSamples: 9000,
        mapBrightness: isDark ? 5.2 : 6.0,
        baseColor: isDark ? [0.14, 0.18, 0.22] : [0.94, 0.94, 0.92],
        markerColor: isDark ? [0.20, 0.83, 0.60] : [0.04, 0.36, 0.31],
        glowColor: isDark ? [0.09, 0.12, 0.15] : [0.89, 0.90, 0.88],
        markers: markers,
        onRender: function (state) {
          if (!globeInView || document.visibilityState === "hidden") return;
          if (!prefersReduced() && !globePaused && !document.documentElement.classList.contains("motion-paused")) {
            globeFocusPhi += 0.0022;
          }
          currentPhi += (globeFocusPhi - currentPhi) * 0.08;
          currentTheta += (globeFocusTheta - currentTheta) * 0.08;
          state.phi = currentPhi;
          state.theta = currentTheta;
        },
      });
      logTrace("COBE_OK", "WebGL dot-globe ready (" + markers.length + " pins)");
    }).catch(function () {});
  }

  if (globeCanvas && "IntersectionObserver" in window) {
    var gIo = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        globeInView = entry.isIntersecting;
        if (entry.isIntersecting) mountCobeGlobe(false);
      });
    }, { rootMargin: "0px" });
    gIo.observe(globeCanvas);
    window.addEventListener("obp:langchange", ensureGlobeOptInBtn);
  }

  // 60-Second Guided Recruiter Tour (driver.js, strictly opt-in on click).
  var tourBtn = byId("start-tour-btn");
  if (tourBtn) {
    tourBtn.addEventListener("click", function () {
      Promise.all([
        loadStyle("scripts/vendor/driver.css"),
        loadScript("scripts/vendor/driver.js.iife.js"),
      ]).then(function () {
        var drv = window.driver && window.driver.js && window.driver.js.driver;
        if (typeof drv !== "function") {
          toast("Tour ready: scroll through KPIs, Purdue L0-L4, Workbench, 9 Labs, and Dossier.");
          return;
        }
        var instance = drv({
          showProgress: true,
          animate: !prefersReduced(),
          popoverClass: "obp-driver-popover",
          steps: [
            { element: "#top", popover: { title: "1 / 5 · Live OT-IT Positioning", description: "Test the interactive AUTO / FAULT / E-STOP signal bus or switch Overview, Recruiter 10s, and Engineer Spec modes." } },
            { element: "#purdue-section", popover: { title: "2 / 5 · Playable Purdue L0-L4", description: "Switch to Interactive Node Sandbox (Drawflow) to inspect exact protocols, standards, and field proof across L0 to L4." } },
            { element: "#skills-matrix", popover: { title: "3 / 5 · Complete Verified Skills", description: "Browse 4 core Automation pillars plus 100% of verified skills linked directly to shipped evidence (zero fake % bars)." } },
            { element: "#simulators", popover: { title: "4 / 5 · Live SCADA Workbench & 9 Colab Labs", description: "Run 5 client-side deterministic twins (uPlot 60fps) and 9 zero-login computational reports (incl. 2 live Pyodide WASM labs)." } },
            { element: "#dossier", popover: { title: "5 / 5 · 1-Click ATS CVs & Contact Hub", description: "Download role-tailored 2-page PDFs or open the Inquiry Builder for Gmail Compose, LinkedIn InMail, and .ics calendar invites." } },
          ],
        });
        logTrace("TOUR_START", "driver.js 5-step guided tour");
        instance.drive();
      }).catch(function () {});
    });
  }

  // Multi-Channel Inquiry & Interview Packet Modal (Gmail + mailto + .ics + InMail).
  var contactDialog = byId("contact-dialog");
  var contactClose = byId("contact-close");
  var contactTrack = byId("contact-track");
  var contactCompany = byId("contact-company");
  var contactNote = byId("contact-note");
  var contactGmailBtn = byId("contact-open-gmail");
  var contactMailtoBtn = byId("contact-open-mailto");
  var contactCopyEmail = byId("contact-copy-email");
  var contactCopyInmail = byId("contact-copy-inmail");
  var contactIcsBtn = byId("contact-dl-ics");
  var contactPdfBtn = byId("contact-open-pdf");
  var lastContactFocus = null;

  function getLocalCvPdf() {
    var rootDir = (document.body && document.body.dataset && document.body.dataset.root) || "";
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    return rootDir + (isId ? "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf" : "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf");
  }

  var TRACK_INFO = {
    hybrid: { label: "Electrical, Automation & Industrial Software Engineer (OT-IT)", pdf: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf" },
    power: { label: "Power Distribution, Protection & PLC/SCADA Engineering", pdf: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf" },
    systems: { label: "IIoT, Embedded Firmware & Enterprise Software Engineering", pdf: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf" },
    risk: { label: "Technology Risk, OT Governance & Advisory", pdf: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf" },
  };

  function buildOutreachCopy() {
    var tk = (contactTrack && contactTrack.value) || "hybrid";
    var info = TRACK_INFO[tk] || TRACK_INFO.hybrid;
    var comp = (contactCompany && contactCompany.value.trim()) || "our engineering team";
    var extra = (contactNote && contactNote.value.trim()) || "";
    var subject = "Interview Invitation: " + info.label + " - " + comp;
    var body =
      "Hello Oktafian,\n\n" +
      "We reviewed your engineering portfolio (oktafianbp.github.io) and would like to discuss a " + info.label + " opportunity with " + comp + ".\n" +
      (extra ? "\nNotes: " + extra + "\n" : "") +
      "\nPlease share your available time slots (WIB / UTC+7) for an introductory call.\n\nBest regards,\n" + comp;
    return { tk: tk, info: info, subject: subject, body: body };
  }

  function syncContactLinks() {
    var c = buildOutreachCopy();
    if (contactGmailBtn) {
      contactGmailBtn.href =
        "https://mail.google.com/mail/?view=cm&fs=1&to=" + encodeURIComponent("ooktafian77@gmail.com") +
        "&su=" + encodeURIComponent(c.subject) +
        "&body=" + encodeURIComponent(c.body);
    }
    if (contactMailtoBtn) {
      contactMailtoBtn.href =
        "mailto:ooktafian77@gmail.com?subject=" + encodeURIComponent(c.subject) +
        "&body=" + encodeURIComponent(c.body);
    }
    if (contactPdfBtn) contactPdfBtn.href = getLocalCvPdf();
  }

  function openContactModal(track) {
    if (!contactDialog) return;
    lastContactFocus = document.activeElement;
    if (track && contactTrack && TRACK_INFO[track]) contactTrack.value = track;
    syncContactLinks();
    if (typeof contactDialog.showModal === "function" && !contactDialog.open) contactDialog.showModal();
    if (contactTrack && contactTrack.type !== "hidden") contactTrack.focus();
    else if (contactCompany) contactCompany.focus();
    logTrace("CONTACT_OPEN", "track=" + ((contactTrack && contactTrack.value) || "hybrid"));
  }

  function closeContactModal() {
    if (!contactDialog) return;
    if (typeof contactDialog.close === "function" && contactDialog.open) contactDialog.close();
    if (lastContactFocus && typeof lastContactFocus.focus === "function") lastContactFocus.focus();
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-open-contact]")).forEach(function (b) {
    b.addEventListener("click", function () { openContactModal(b.getAttribute("data-open-contact") || "hybrid"); });
  });
  if (contactClose) contactClose.addEventListener("click", closeContactModal);
  if (contactDialog) {
    contactDialog.addEventListener("click", function (e) { if (e.target === contactDialog) closeContactModal(); });
    contactDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeContactModal(); });
  }
  [contactTrack, contactCompany, contactNote].forEach(function (el) {
    if (el) el.addEventListener("input", syncContactLinks);
    if (el) el.addEventListener("change", syncContactLinks);
  });

  function copyStr(txt, msg) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(function () { toast(msg); }).catch(function () { toast(msg); });
    } else {
      toast(msg);
    }
  }

  if (contactCopyEmail) {
    contactCopyEmail.addEventListener("click", function () {
      copyStr("ooktafian77@gmail.com", "Copied ooktafian77@gmail.com to clipboard.");
      logTrace("COPY_EMAIL", "ooktafian77@gmail.com");
    });
  }
  if (contactCopyInmail) {
    contactCopyInmail.addEventListener("click", function () {
      var c = buildOutreachCopy();
      copyStr(c.body, "Copied LinkedIn InMail / WhatsApp message draft.");
      logTrace("COPY_INMAIL", "track=" + c.tk);
    });
  }
  if (contactIcsBtn) {
    contactIcsBtn.addEventListener("click", function () {
      var c = buildOutreachCopy();
      var dt = new Date(Date.now() + 2 * 24 * 3600 * 1000);
      dt.setUTCHours(3, 0, 0, 0); // 10:00 WIB
      var fmtStamp = function (d) { return d.toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z"; };
      var start = fmtStamp(dt);
      var end = fmtStamp(new Date(dt.getTime() + 45 * 60 * 1000));
      var now = fmtStamp(new Date());
      var safeSubj = c.subject.replace(/[\r\n]+/g, " ").replace(/([,;\\])/g, "\\$1");
      var ics = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Oktafian Bayu Prakosa//Portfolio v9.0//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "BEGIN:VEVENT",
        "UID:obp-" + start + "-" + c.tk + "@oktafianbp.github.io",
        "DTSTAMP:" + now,
        "DTSTART:" + start,
        "DTEND:" + end,
        "SUMMARY:" + safeSubj,
        "DESCRIPTION:Candidate: Oktafian Bayu Prakosa\\, S.T. (ooktafian77@gmail.com)\\nPortfolio: https://oktafianbp.github.io/\\nJSON Resume: https://oktafianbp.github.io/resume.json",
        "LOCATION:Online Video Call",
        "STATUS:TENTATIVE",
        "END:VEVENT",
        "END:VCALENDAR",
        "",
      ].join("\r\n");
      var blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
      var url = URL.createObjectURL(blob);
      var a = document.createElement("a");
      a.href = url;
      a.download = "interview-oktafian-" + c.tk + ".ics";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      toast("Downloaded RFC 5545 interview invite (.ics).");
      logTrace("ICS_EXPORT", "interview-oktafian-" + c.tk + ".ics");
    });
  }

  // Tier-1 Parameter Sweep Interpolation Slider on /labs/*/.
  var sweepDataEl = byId("lab-sweep-data");
  var sweepRange = byId("lab-sweep-range");
  if (sweepDataEl && sweepRange) {
    try {
      var sweep = JSON.parse(sweepDataEl.textContent || "{}");
      var pts = Array.isArray(sweep.points) ? sweep.points : [];
      var valOut = byId("lab-sweep-val");
      var k1Out = byId("lab-sweep-k1");
      var k2Out = byId("lab-sweep-k2");
      var noteOut = byId("lab-sweep-note");
      var stepDec = byId("lab-sweep-dec");
      var stepInc = byId("lab-sweep-inc");

      function updateSweep() {
        var v = parseFloat(sweepRange.value);
        if (valOut) valOut.textContent = v + " " + (sweep.unit || "");
        var best = pts[0];
        var bestDist = Infinity;
        pts.forEach(function (pt) {
          var d = Math.abs(pt.p - v);
          if (d < bestDist) { bestDist = d; best = pt; }
        });
        if (best) {
          if (k1Out) k1Out.textContent = best.k1;
          if (k2Out) k2Out.textContent = best.k2;
          if (noteOut) noteOut.textContent = best.note;
        }
      }
      sweepRange.addEventListener("input", updateSweep);
      if (stepDec) stepDec.addEventListener("click", function () { sweepRange.stepDown(); updateSweep(); });
      if (stepInc) stepInc.addEventListener("click", function () { sweepRange.stepUp(); updateSweep(); });
      updateSweep();
    } catch (_e) {}
  }

  // Instant deterministic Recruiter & JD Role-Fit Matcher (client-side, zero fabricated claims).
  var jdInput = byId("jd-matcher-input");
  var jdRunBtn = byId("jd-matcher-run");
  var jdClearBtn = byId("jd-matcher-clear");
  var jdTrackEl = byId("jd-out-track");
  var jdCountEl = byId("jd-out-count");
  var jdChipsEl = byId("jd-out-chips");
  var jdProofsEl = byId("jd-out-proofs");
  var jdCvLink = byId("jd-out-cv");
  var jdIcsLink = byId("jd-out-ics");
  var jdCopyIntroBtn = byId("jd-out-copy-intro");
  var jdIntroPreview = byId("jd-out-intro-preview");
  var jdVerdictEl = byId("jd-out-verdict");
  var valHeadlineEl = byId("val-headline");
  var valBulletsEl = byId("val-bullets");
  var jdContactBtn = byId("jd-out-contact");

  var ROLE_VALUE_PROPS = {
    power: {
      headline: "Field-tested on live 20 kV utility feeders at PT PLN and 15 kW motor protection panels at PT INKA (Persero).",
      bullets: [
        { lead: "PT PLN (Persero):", body: "Zero-incident 20 kV switchgear inspections (PMT/LBS/DS/relays) during PEPARNAS XVII standby; Window A (Jan + Mar-Jun) aggregate SAIDI fell 53.4% and SAIFI fell 68.4%." },
        { lead: "PT INKA (Persero):", body: "Wired & bench-tested 15 kW 380 VAC compressor protection panel (Schneider PM2230 RS-485 500 ms Core 1, 10 ms Core 0 Web HMI tick, 300/5 A Class 0.5 CTs, 7.0 s DOL debounce (Sim), Fuji SC-N2 40 A AC-3 / Ith 60 A)." },
        { lead: "Community-Service Solar Study (JUPAMU):", body: "Co-authored a community-service study on six solar-powered LED lighting points at RTH Cingkrang, Gunung Kidul (~11-12 h/night over ~1-week test, JUPAMU 1(3), DOI 10.66031/jupamu.v1i3.297)." }
      ]
    },
    automation: {
      headline: "Hands-on IEC 61131-3 PLC interlocks, Modbus RTU RS-485 fieldbus, and deterministic < 10 ms Web SCADA engineering.",
      bullets: [
        { lead: "Siemens S7-1200 & TwinCAT 3:", body: "Programmed an automated milk-bottling line (hardwired NC Emergency Stop, photoelectric bottle sensor, 5 s fill valve, conveyor mutual-exclusion interlock with 0 overlap states, tank heater < 63 \u00b0C & refill < 50 L) plus 10 TIA Portal modules." },
        { lead: "Dual-Core FreeRTOS SCADA:", body: "Pinned 500 ms Modbus RTU RS-485 + SPI PT100 protection & NVS fault latch to ESP32 Core 1 while serving a 10 ms Core 0 Web HMI tick across 5 kV EL817 optocouplers." },
        { lead: "Physical EMC & ISA-101 Discipline:", body: "Split 220 VAC left vs 3.3 V/5 V right panel ducts to eliminate contactor EMI garbling, plus ISA-18.2 alarm acknowledge & Select-Before-Operate (SBO) fault resets." }
      ]
    },
    datacenter: {
      headline: "Combines 20 kV critical-uptime standby discipline, 380 VAC thermal/current protection, and C1 English listening readiness.",
      bullets: [
        { lead: "Zero-Outage Standby & K3 Record:", body: "Supported live 20 kV distribution switchgear operations at PT PLN during PEPARNAS XVII national event standby with zero outages and zero HSE/K3 safety incidents." },
        { lead: "BMS / SCADA Thermal & Power Telemetry:", body: "Built Schneider PM2230 Modbus RS-485 metering (300/5 A Class 0.5 CTs) + 3-wire PT100 stator temperature monitoring (+/-0.5 \u00b0C) with Sparkplug B stale-quality NDEATH detection." },
        { lead: "Shift & Global Team Ready:", body: "Immediately available for 24/7 shift operations and nationwide/global relocation, backed by IABEE Washington Accord degree & ETS TOEFL ITP 590 (Listening 63/68 C1)." }
      ]
    },
    software: {
      headline: "Ships CI-verified enterprise backend APIs (394 tests), Dual-Core IIoT firmware, offline PWAs, and Cloudflare Edge services.",
      bullets: [
        { lead: "PT INKA Multi-Division Cost API:", body: "Co-architected Laravel 11 / PHP 8.3 / MySQL 8.0 manufacturing tender platform passing 394 automated tests (> 6,255 assertions, 100% pass) with -85% HTTP 304 ETag payload savings and SHA-256 audit chains." },
        { lead: "Edge IIoT & On-Device ML:", body: "Shipped 4G LTE solar paddy telemetry (93.34% Naive Bayes accuracy, 56 B SRAM, UII DSpace), 3 sensor ESP32 forest fire EWS (97.8% sensitivity), hydroponic PHP/MySQL, and dual-MCU smart parking." },
        { lead: "DevSecOps & Full-Stack Verification:", body: "Built 13 Cloudflare Pages Functions (OpenAPI 3.1 + Remote MCP), 9 Google Colab labs (+2 Pyodide WASM), and 10/10 SHA-pinned CI workflows with 0 CVEs." }
      ]
    },
    risk: {
      headline: "Rare OT-IT bridge uniting physical Purdue L0-L2 electrical safety with RBAC governance, OWASP Top 10:2025, and cryptographic auditability.",
      bullets: [
        { lead: "Cryptographic & SoD Governance:", body: "Enforced role-based Segregation of Duties (RBAC) across multi-divisions, fixed-precision integer ledgers, HTTP 409/422 concurrency locks, and O(1) append-only SHA-256 tamper-evident hash chains." },
        { lead: "OT-IT Segmentation & AppSec:", body: "Separated L1 physical protection (NVS latch, NC E-Stop, 5 kV galvanic optocouplers) from L4 network/UI layers, aligned with Purdue ISA-95, IEC 62443, and OWASP Top 10:2025." },
        { lead: "Supply-Chain & Reliability Verification:", body: "Zero-bot 40-char SHA-pinned CI, CycloneDX 1.6 SBOM (32 components, 0 OSV CVEs), Gitleaks hygiene, plus IEEE 1366 utility reliability (Window A: -53.4% SAIDI, -68.4% SAIFI)." }
      ]
    }
  };

  var activeRolePropKey = "power";
  var ROLE_VALUE_PROPS_ID = {
    power: {
      headline: "Teruji di penyulang 20 kV PT PLN dan panel proteksi motor 15 kW di PT INKA (Persero).",
      bullets: [
        { lead: "PT PLN (Persero):", body: "Mendampingi inspeksi switchgear 20 kV (PMT/LBS/DS/relai) selama siaga nasional PEPARNAS XVII tanpa insiden HSE/K3; analisis Jendela A (Jan + Mar-Jun) menunjukkan SAIDI agregat turun 53,4% & SAIFI turun 68,4%." },
        { lead: "PT INKA (Persero):", body: "Merakit dan menguji bangku panel proteksi kompresor 15 kW 380 VAC (Schneider PM2230 RS-485 500 ms Core 1, tick Web HMI Core 0 10 ms, CT 300/5 A Kelas 0,5, debounce DOL 7,0 dtk (Sim), kontaktor Fuji SC-N2 40 A AC-3 / Ith 60 A)." },
        { lead: "Rekan Penulis Kajian PJU Surya (JUPAMU):", body: "Rekan penulis kajian pengabdian masyarakat tentang enam titik penerangan LED tenaga surya di RTH Cingkrang, Gunung Kidul (~11-12 jam/malam selama uji ~1 pekan, JUPAMU 1(3), DOI 10.66031/jupamu.v1i3.297)." }
      ]
    },
    automation: {
      headline: "Berpengalaman membangun interlock PLC IEC 61131-3, bus RS-485 Modbus RTU, dan HMI Web SCADA < 10 ms.",
      bullets: [
        { lead: "Siemens S7-1200 & TwinCAT 3:", body: "Memprogram lini pengisian otomatis berbasis tombol E-Stop NC keras, sensor fotolistrik botol, jeda katup isi 5 dtk, interlock saling kunci konveyor/katup (0 kondisi tumpang-tindih), kontrol pemanas tangki < 63 \u00b0C & pengisian ulang < 50 L, plus 10 modul praktikum TIA Portal." },
        { lead: "SCADA FreeRTOS Dual-Core:", body: "Mengisolasi task proteksi Modbus RTU 500 ms + PT100 + latch NVS pada ESP32 Core 1 sementara Core 0 melayani HMI WebSocket < 10 ms melewati optocoupler 5 kV EL817." },
        { lead: "Disiplin EMC & ISA-101:", body: "Memisahkan jalur kabel 220 VAC kiri dari sinyal 3,3 V/5 V kanan agar bebas noise EMI kontaktor, lengkap dengan konfirmasi alarm ISA-18.2 dan reset fault Select-Before-Operate (SBO)." }
      ]
    },
    datacenter: {
      headline: "Memadukan disiplin operasi kritis 20 kV, proteksi termal/arus 380 VAC, serta kesiapan Bahasa Inggris Listening C1.",
      bullets: [
        { lead: "Rekam Jejak Siaga K3 Tanpa Padam:", body: "Mendukung operasional switchgear distribusi 20 kV bertegangan di PT PLN pada siaga PEPARNAS XVII dengan nol pemadaman dan 0 insiden HSE/K3." },
        { lead: "Telemetri Daya & Termal BMS/SCADA:", body: "Membangun metering Schneider PM2230 Modbus RS-485 (CT 300/5 A Kelas 0,5) + pemantauan suhu stator PT100 3 kawat (+/-0,5 \u00b0C) dengan deteksi komunikasi terputus Sparkplug B NDEATH." },
        { lead: "Siap Shift 24/7 & Penempatan Global:", body: "Siap bekerja segera dalam sistem shift 24/7 dan relokasi nasional/global, ditopang akreditasi IABEE Washington Accord & ETS TOEFL ITP 590 (Listening 63/68 C1)." }
      ]
    },
    software: {
      headline: "Mengirimkan API enterprise teruji CI (394 tes), firmware IIoT Dual-Core, PWA offline, dan fungsi Cloudflare Edge.",
      bullets: [
        { lead: "Platform Tata Kelola Biaya Multi-Divisi:", body: "Merancang arsitektur platform tender manufaktur Laravel 11 / PHP 8.3 / MySQL 8.0 yang lolos 394 tes otomatis (> 6.255 asersi, 100% lulus) dengan penghematan payload HTTP 304 ETag 85% serta rantai audit SHA-256." },
        { lead: "Edge IIoT & Machine Learning Lokal:", body: "Merilis telemetri sawah Solar 4G LTE (akurasi Naive Bayes 93,34%, 56 B SRAM, DSpace UII), deteksi dini kebakaran ESP32 3 sensor, hidroponik PHP/MySQL, serta monitor parkir dual-MCU." },
        { lead: "Verifikasi DevSecOps & Full-Stack:", body: "Membangun 13 Cloudflare Pages Functions (OpenAPI 3.1 + Remote MCP), 9 Lab Colab (+2 WASM), dan 10/10 workflow CI bertanda SHA dengan 0 CVE." }
      ]
    },
    risk: {
      headline: "Jembatan OT-IT yang menyatukan keselamatan listrik fisik Purdue L0-L2 dengan RBAC governance, OWASP Top 10:2025, dan audit kriptografi.",
      bullets: [
        { lead: "Tata Kelola SoD & Kriptografi:", body: "Menerapkan Segregation of Duties RBAC governance lintas multi-divisi (peran berjenjang), buku besar bilangan bulat presisi, kunci konkurensi HTTP 409/422, serta rantai hash anti-manipulasi SHA-256 O(1)." },
        { lead: "Segmentasi OT-IT & AppSec:", body: "Memisahkan proteksi fisik L1 (latch NVS, E-Stop NC, isolasi 5 kV) dari lapisan jaringan dan antarmuka L4 mengacu pada Purdue ISA-95, IEC 62443, dan OWASP Top 10:2025." },
        { lead: "Verifikasi Rantai Pasok & Keandalan:", body: "Workflow CI bebas bot dengan pinning SHA 40 karakter, SBOM CycloneDX 1.6 (32 komponen, 0 CVE OSV), pemindaian Gitleaks bersih, serta analisis keandalan kelistrikan IEEE 1366 (Jendela A: SAIDI -53,4%, SAIFI -68,4%)." }
      ]
    }
  };

  function renderValueProposition(roleKey) {
    activeRolePropKey = roleKey || activeRolePropKey || "power";
    var isId = document.documentElement.lang === "id";
    var vp = (isId ? ROLE_VALUE_PROPS_ID[activeRolePropKey] : ROLE_VALUE_PROPS[activeRolePropKey]) || ROLE_VALUE_PROPS[activeRolePropKey] || ROLE_VALUE_PROPS.power;
    if (valHeadlineEl) valHeadlineEl.textContent = vp.headline;
    if (valBulletsEl) {
      valBulletsEl.innerHTML = "";
      vp.bullets.forEach(function (item) {
        var li = document.createElement("li");
        var st = document.createElement("strong");
        st.textContent = item.lead + " ";
        li.appendChild(st);
        li.appendChild(document.createTextNode(item.body));
        valBulletsEl.appendChild(li);
      });
    }
  }
  var jdLatencyEl = byId("jd-matcher-latency");
  var jdPresetBtns = Array.prototype.slice.call(document.querySelectorAll("[data-jd-preset]"));

  var JD_PRESETS = {
    power: "Electrical Power Distribution Engineer - 20 kV switchgear, PDKB live-line maintenance, IEEE 1366 SAIDI SAIFI reliability, PUIL 2020, IEC 60947 motor protection, ETAP, Solar PV, TOEFL >= 550.",
    automation: "Industrial Automation & PLC/SCADA Engineer - Siemens S7-1200 TIA Portal (LAD FBD SCL), Beckhoff TwinCAT 3, Modbus RTU RS-485, ANSI/ISA-101 HMI, IEC 61131-3 interlocks, E-Stop NC safety.",
    datacenter: "Data Center Critical Infrastructure & Controls Engineer - 20 kV/400V electrical distribution, BMS/SCADA Modbus RS485, PT100 thermal telemetry, 300/5 A CT coordination, shift-ready, C1 English listening.",
    software: "Industrial IoT & Full-Stack Systems Engineer - ESP32 Dual-Core FreeRTOS, MQTT Sparkplug B, Laravel 11 PHP 8.3, MySQL 8.0, Python SciPy, Docker, GitLab CI/CD, OWASP Top 10:2025, Cloudflare Edge.",
    risk: "OT Governance & Technology Risk Consulting - Purdue ISA-95 segmentation, SHA-256 tamper-evident audit trails, role-based Segregation of Duties (RBAC), OWASP Top 10:2025, CycloneDX SBOM, IEEE 1366 utility reliability.",
  };

  var JD_RULES = [
    { kw: ["20 kv", "pdkb", "pln", "switchgear", "substation", "distribution", "grid", "etap", "puil", "jaringan", "gardu"], tag: "20 kV Distribution & PDKB Live-Line", track: "power", proofId: "pln" },
    { kw: ["ieee 1366", "saidi", "saifi", "reliability", "outage"], tag: "IEEE 1366 Utility Reliability (SAIDI/SAIFI)", track: "power", proofId: "pln" },
    { kw: ["solar", "pv", "plts", "renewable", "lcoe", "pvlib", "bess", "energy", "kkn", "cingkrang", "jupamu"], tag: "Off-Grid Solar LED & PV Telemetry Studies", track: "power", proofId: "kkn" },
    { kw: ["motor", "iec 60947", "inrush", "contactor", "ct ", "300/5", "pt100", "protection", "proteksi", "pm2230", "ac-3", "thermal"], tag: "15 kW IEC 60947 Motor Protection & CT Sizing", track: "power", proofId: "motor" },
    { kw: ["plc", "siemens", "s7-1200", "tia portal", "twincat", "beckhoff", "lad", "fbd", "scl", "iec 61131", "interlock", "e-stop", "automation", "otomasi"], tag: "Siemens S7-1200 & Beckhoff TwinCAT 3 PLC", track: "power", proofId: "plc" },
    { kw: ["scada", "hmi", "modbus", "rs485", "rs-485", "isa-101", "iec 63303", "isa-18.2", "bms", "controls", "data center", "telemetry"], tag: "Modbus RS-485 & 10 ms Core 0 Web HMI", track: "power", proofId: "motor" },
    { kw: ["purdue", "isa-95", "iec 62443", "nist", "ot security", "ot-it", "segmentation", "industrial security"], tag: "Purdue ISA-95 & IEC 62443 OT Segmentation", track: "risk", proofId: "motor" },
    { kw: ["segregation", "rbac", "governance", "compliance", "big 4", "technology risk", "tech risk", "advisory", "risk"], tag: "Role-Based Segregation of Duties (RBAC)", track: "risk", proofId: "cost" },
    { kw: ["sha-256", "sha256", "tamper", "audit", "immutable", "hash chain", "ledger"], tag: "SHA-256 Tamper-Evident Audit Chain", track: "risk", proofId: "cost" },
    { kw: ["owasp", "zero-trust", "security", "appsec", "csp", "turnstile"], tag: "OWASP Top 10:2025 & Zero-Trust AppSec", track: "risk", proofId: "cost" },
    { kw: ["sbom", "cyclonedx", "ci/cd", "devsecops", "github actions", "gitlab", "docker", "osv", "gitleaks"], tag: "CycloneDX 1.6 SBOM & DevSecOps CI/CD", track: "systems", proofId: "labs" },
    { kw: ["laravel", "php", "mysql", "fullstack", "full-stack", "backend", "api", "rest", "etag", "phpunit", "software", "web"], tag: "Laravel 11 / PHP 8.3 (394 Automated Tests)", track: "systems", proofId: "cost" },
    { kw: ["esp32", "freertos", "iiot", "iot", "embedded", "firmware", "emc", "opto", "mqtt", "sparkplug", "4g", "lte"], tag: "ESP32 Dual-Core FreeRTOS & 5 kV Isolation", track: "systems", proofId: "iiot" },
    { kw: ["tinyml", "naive bayes", "emlearn", "machine learning", "sensor fusion", "roc", "sensor"], tag: "Edge TinyML & Sensor Fusion (93.34% FC-28)", track: "systems", proofId: "iiot" },
    { kw: ["python", "scipy", "pandapower", "wasm", "colab", "simulation", "cloudflare"], tag: "Python SciPy / Colab (9 Labs) & Cloudflare Edge", track: "systems", proofId: "labs" },
    { kw: ["toefl", "english", "inggris", "iabee", "washington accord", "global", "relocation", "international", "c1"], tag: "IABEE Washington Accord & TOEFL 590 (Listening C1)", track: "hybrid", proofId: "pln" },
  ];

  var JD_PROOFS = {
    motor: {
      title: "15 kW 3-Phase Motor Protection & Dual-Core FreeRTOS Web SCADA",
      meta: "PT INKA (Persero) · Schneider PM2230 RS-485 · 300/5 A CT · 10 ms Core 0 Web HMI tick · 7.0 s DOL debounce (Sim)",
      links: [
        { text: "Case Study", href: "projects/motor-scada/" },
        { text: "Run Python WASM", href: "labs/02-iec60947-motor-inrush-ct/wasm/" },
        { text: "Open Colab NB #02", href: "https://colab.research.google.com/github/oktafianbp/industrial-3phase-motor-protection-scada/blob/main/notebooks/02_iec60947_motor_inrush_and_ct_coordination.ipynb", ext: true },
      ],
    },
    pln: {
      title: "PT PLN (Persero) 20 kV Live-Line (PDKB) Reliability Study",
      meta: "Kerja Praktik PT PLN · Window A (Jan + Mar-Jun): -53.4% SAIDI, -68.4% SAIFI · 0 HSE/K3 (PEPARNAS XVII)",
      links: [
        { text: "PLN 20 kV Study", href: "projects/pln-20kv-pdkb/" },
        { text: "Lab 01 Sweep", href: "labs/01-pln-20kv-pdkb-solar-lcoe/" },
        { text: "Open Colab NB #01", href: "https://colab.research.google.com/github/oktafianbp/power-grid-pdkb-and-solar-pv-engineering/blob/main/notebooks/01_ieee1366_pdkb_and_pvlib_solar_lcoe.ipynb", ext: true },
      ],
    },
    kkn: {
      title: "KKN UII RTH Cingkrang Solar LED Community Study (JUPAMU)",
      meta: "Separate community-service study · 6 solar LED points · ~11-12 h/night (~1-week test) · JUPAMU 1(3) DOI",
      links: [
        { text: "KKN RTH Cingkrang", href: "projects/kkn-rth-cingkrang-solar/" },
        { text: "Verify JUPAMU DOI", href: "https://doi.org/10.66031/jupamu.v1i3.297", ext: true },
      ],
    },
    plc: {
      title: "Siemens SIMATIC S7-1200 (TIA Portal) & Beckhoff TwinCAT 3 Suite",
      meta: "10 LAD/FBD/SCL modules · 0 overlap interlocks (Simulation) · hardwired NC E-Stop (%I0.1)",
      links: [
        { text: "Case Study", href: "projects/s7-1200-plc-suite/" },
        { text: "Run Python WASM", href: "labs/06-plc-s7-1200-scan-interlock/wasm/" },
        { text: "Open Colab NB #06", href: "https://colab.research.google.com/github/oktafianbp/siemens-s7-1200-plc-automation-suite/blob/main/notebooks/06_iec61131_plc_scan_cycle_and_safety_interlocks.ipynb", ext: true },
      ],
    },
    cost: {
      title: "Multi-Division Manufacturing Cost & Approval Governance (Enterprise)",
      meta: "Laravel 11 / PHP 8.3 · 394 automated tests (> 6,255 assertions) · SHA-256 chain · -85% ETag",
      links: [
        { text: "Case Study", href: "projects/enterprise-cost-governance/" },
        { text: "Lab 04 VaR Audit", href: "labs/04-cost-governance-var-sha256/" },
        { text: "Open Colab NB #04", href: "https://colab.research.google.com/github/oktafianbp/enterprise-manufacturing-cost-governance/blob/main/notebooks/04_big4_cost_risk_montecarlo_and_sha256_audit.ipynb", ext: true },
      ],
    },
    iiot: {
      title: "Solar 4G LTE Paddy Telemetry & Edge ML + Forest Fire / Hydroponic Nodes",
      meta: "93.34% Naive Bayes accuracy (n=50) · emlearn C99 · 5 kV EL817 opto · 3 sensor fusion",
      links: [
        { text: "Lab 03 TinyML", href: "labs/03-edge-tinyml-emlearn-quantization/" },
        { text: "Lab 08 Hydroponic", href: "labs/08-hydroponic-reservoir-telemetry/" },
        { text: "Open Colab NB #03", href: "https://colab.research.google.com/github/oktafianbp/solar-iot-paddy-field-telemetry/blob/main/notebooks/03_edge_ml_naive_bayes_vs_emlearn_tinyml.ipynb", ext: true },
      ],
    },
    labs: {
      title: "9 Verified Google Colab Labs + 2 Pyodide WASM Apps + Cloudflare Edge",
      meta: "11/11 GitHub CI green · CycloneDX 1.6 SBOM · RFC 7807 /api/edge-telemetry · JSON Resume v1.0",
      links: [
        { text: "All 9 Labs", href: "labs/" },
        { text: "resume.json", href: "resume.json" },
      ],
    },
  };

  var JD_TRACK_META = {
    power: {
      badge: "MASTER CV (OT-IT) · POWER, PROTECTION & PLC/SCADA",
      cv: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      cvLabel: "Open Consolidated Master CV (2p PDF)",
      intro: "I am Oktafian Bayu Prakosa, S.T. (IABEE Washington Accord, ETS TOEFL ITP 590, Listening 63/68 C1). I wired and bench-tested a 15 kW 3-phase motor protection and Dual-Core FreeRTOS Web SCADA panel at PT INKA (Persero), programmed Siemens S7-1200 and TwinCAT 3 PLC suites, and assisted 20 kV live-line (PDKB) reliability analysis at PT PLN (Window A: -53.4% SAIDI, -68.4% SAIFI, 0 HSE/K3 incidents). Live proofs and 9 Colab labs: https://oktafianbp.github.io/",
    },
    systems: {
      badge: "MASTER CV (OT-IT) · IIOT, EMBEDDED & ENTERPRISE SOFTWARE",
      cv: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      cvLabel: "Open Consolidated Master CV (2p PDF)",
      intro: "I am Oktafian Bayu Prakosa, S.T. (IABEE Washington Accord, ETS TOEFL ITP 590, Listening 63/68 C1). I co-architected a multi-division Laravel 11 / MySQL 8.0 manufacturing cost governance platform backed by 394 automated tests, SHA-256 audit chains, and -85% ETag caching, alongside Dual-Core ESP32 FreeRTOS Web SCADA (10 ms Core 0 HMI) and 4G LTE solar paddy telemetry (FC-28 93.34%, 12 V 7 Ah SLA). Portfolio and 9 Colab labs: https://oktafianbp.github.io/",
    },
    risk: {
      badge: "MASTER CV (OT-IT) · OT CYBER, RISK & GOVERNANCE",
      cv: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      cvLabel: "Open Consolidated Master CV (2p PDF)",
      intro: "I am Oktafian Bayu Prakosa, S.T. (IABEE Washington Accord, ETS TOEFL ITP 590, Listening 63/68 C1), bridging industrial OT protection (PT PLN 20 kV PDKB, PT INKA 15 kW SCADA, Purdue L0-L4 segmentation) with audited enterprise software (role-based Segregation of Duties (RBAC), OWASP Top 10:2025, SHA-256 tamper-evident ledger, 394 automated tests, CycloneDX 1.6 SBOM). Live dossier: https://oktafianbp.github.io/",
    },
    hybrid: {
      badge: "MASTER CV (OT-IT) · ELECTRICAL, AUTOMATION & INDUSTRIAL SOFTWARE",
      cv: "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      cvLabel: "Open Consolidated Master CV (2p PDF)",
      intro: "I am Oktafian Bayu Prakosa, S.T. (IABEE Washington Accord, ETS TOEFL ITP 590, Listening 63/68 C1). My work spans 20 kV utility reliability at PT PLN (Window A: -53.4% SAIDI, 0 HSE/K3), 15 kW motor protection Web SCADA at PT INKA (Persero), Siemens S7-1200 PLC automation, and audited Laravel 11 enterprise software (394 tests). Interactive portfolio and 9 Colab labs: https://oktafianbp.github.io/",
    },
  };

  var JD_TRACK_META_ID = {
    power: {
      badge: "MASTER CV UTUH (OT-IT) · DAYA LISTRIK, PROTEKSI & PLC/SCADA",
      cvLabel: "Buka Master CV Utuh (PDF 2 Hal)",
      intro: "Saya Oktafian Bayu Prakosa, S.T. (Lulusan Teknik Elektro UII terakreditasi IABEE Washington Accord, ETS TOEFL ITP 590 Listening C1). Saya merakit dan menguji bangku panel proteksi motor 3 fasa 15 kW + Web SCADA Dual-Core FreeRTOS di PT INKA (Persero), memprogram suite PLC Siemens S7-1200 & TwinCAT 3, dan mendampingi kajian keandalan PDKB 20 kV PT PLN (Jendela A: SAIDI -53,4%, SAIFI -68,4%, 0 insiden HSE/K3). Portofolio live & 9 lab Colab: https://oktafianbp.github.io/id/",
    },
    systems: {
      badge: "MASTER CV UTUH (OT-IT) · IIOT, EMBEDDED & PERANGKAT LUNAK ENTERPRISE",
      cvLabel: "Buka Master CV Utuh (PDF 2 Hal)",
      intro: "Saya Oktafian Bayu Prakosa, S.T. (IABEE Washington Accord, ETS TOEFL ITP 590 Listening C1). Saya merancang platform tata kelola biaya multi-divisi Laravel 11 / MySQL 8.0 dengan 394 tes otomatis, rantai audit SHA-256, dan hemat payload ETag 85%, serta Web SCADA Dual-Core ESP32 FreeRTOS (HMI Core 0 10 ms) dan telemetri sawah surya 4G LTE (FC-28 93,34%, SLA 12 V 7 Ah). Portofolio & 9 lab Colab: https://oktafianbp.github.io/id/",
    },
    risk: {
      badge: "MASTER CV UTUH (OT-IT) · OT CYBER, RISIKO TEKNOLOGI & TATA KELOLA",
      cvLabel: "Buka Master CV Utuh (PDF 2 Hal)",
      intro: "Saya Oktafian Bayu Prakosa, S.T. (IABEE Washington Accord, ETS TOEFL ITP 590 Listening C1), menjembatani proteksi OT industri (PDKB 20 kV PT PLN, SCADA 15 kW PT INKA, segmentasi Purdue L0-L4) dengan perangkat lunak enterprise teraudit (SoD RBAC governance, OWASP Top 10:2025, rantai SHA-256, 394 tes otomatis, SBOM CycloneDX 1.6). Dossier live: https://oktafianbp.github.io/id/",
    },
    hybrid: {
      badge: "MASTER CV UTUH (OT-IT) · ENGINEER ELEKTRO, OTOMASI & SOFTWARE INDUSTRI",
      cvLabel: "Buka Master CV Utuh (PDF 2 Hal)",
      intro: "Saya Oktafian Bayu Prakosa, S.T. (IABEE Washington Accord, ETS TOEFL ITP 590 Listening C1). Pengalaman mencakup keandalan jaringan 20 kV PT PLN (Jendela A: SAIDI -53,4%, 0 insiden HSE/K3), proteksi motor 15 kW & Web SCADA PT INKA (Persero), otomasi PLC Siemens S7-1200, serta platform Laravel 11 teraudit (394 tes otomatis). Portofolio interaktif: https://oktafianbp.github.io/id/",
    },
  };

  // Gate #personalize-popover strictly behind ?admin=1.
  var personalizePopover = byId("personalize-popover");
  if (personalizePopover) {
    var isAdminMode = false;
    try { isAdminMode = new URLSearchParams(window.location.search).get("admin") === "1"; } catch (_e) {}
    personalizePopover.hidden = !isAdminMode;
  }

  // Dynamic Lensa Peran: Relevance Badges + Dismissible Floating Pill (#role-lens-pill).
  var ROLE_LENS_LABELS = {
    power: { en: "20 kV Power & Grid", id: "Daya 20 kV & Jaringan" },
    automation: { en: "PLC / SCADA", id: "PLC / SCADA" },
    datacenter: { en: "Data Center Controls", id: "Kontrol Data Center" },
    software: { en: "IIoT & Fullstack", id: "IIoT & Fullstack" },
    risk: { en: "OT Governance & Risk", id: "Tata Kelola & Risiko OT" },
    hybrid: { en: "OT-IT Systems", id: "Sistem OT-IT" }
  };

  var ROLE_MATCH_RULES = {
    power: {
      workIds: ["work-pln-20kv-pdkb", "work-kkn-rth-cingkrang-solar", "work-motor-scada"],
      projCats: ["power"],
      projTitles: ["15 kW 3-Phase Motor"],
      labSlugs: ["01-pln-20kv-pdkb-solar-lcoe", "02-iec60947-motor-inrush-ct"],
      cvId: "cv-link-master"
    },
    automation: {
      workIds: ["work-motor-scada", "work-s7-1200-plc-suite"],
      projCats: ["plc"],
      projTitles: ["Dual-Controller Smart Parking"],
      labSlugs: ["02-iec60947-motor-inrush-ct", "06-plc-s7-1200-scan-interlock"],
      cvId: "cv-link-master"
    },
    datacenter: {
      workIds: ["work-motor-scada", "work-pln-20kv-pdkb"],
      projCats: ["power", "plc"],
      projTitles: [],
      labSlugs: ["01-pln-20kv-pdkb-solar-lcoe", "02-iec60947-motor-inrush-ct", "06-plc-s7-1200-scan-interlock"],
      cvId: "cv-link-master"
    },
    software: {
      workIds: ["work-enterprise-cost-governance", "work-motor-scada", "work-s7-1200-plc-suite"],
      projCats: ["software"],
      projTitles: ["Solar 4G LTE", "Hydroponic"],
      labSlugs: ["03-edge-tinyml-emlearn-quantization", "04-cost-governance-var-sha256", "07-design-system-oklch-apca", "08-hydroponic-reservoir-telemetry"],
      cvId: "cv-link-master"
    },
    risk: {
      workIds: ["work-enterprise-cost-governance", "work-pln-20kv-pdkb", "work-motor-scada"],
      projCats: [],
      projTitles: ["Multi-Division", "PT PLN 20 kV", "15 kW 3-Phase Motor"],
      labSlugs: ["04-cost-governance-var-sha256", "01-pln-20kv-pdkb-solar-lcoe", "06-plc-s7-1200-scan-interlock"],
      cvId: "cv-link-master"
    }
  };

  var roleLensActive = false;
  var roleLensDismissed = false;
  var roleLensCycleIdx = 0;
  var roleLensPill = null;
  var heroPastThreshold = false;

  function ensureRoleLensPill() {
    if (roleLensPill) return roleLensPill;
    var existing = byId("role-lens-pill");
    if (existing) {
      roleLensPill = existing;
      return roleLensPill;
    }
    var pill = document.createElement("aside");
    pill.id = "role-lens-pill";
    pill.className = "role-lens-pill";
    pill.setAttribute("aria-label", "Active role lens navigation");
    pill.hidden = true;

    var lbl = document.createElement("span");
    lbl.id = "role-lens-label";
    lbl.className = "role-lens-pill-label mono";

    var nextBtn = document.createElement("button");
    nextBtn.type = "button";
    nextBtn.id = "role-lens-next";
    nextBtn.className = "role-lens-pill-btn role-lens-pill-primary";

    var copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.id = "role-lens-copy";
    copyBtn.className = "role-lens-pill-btn";

    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.id = "role-lens-dismiss";
    closeBtn.className = "role-lens-pill-close";
    closeBtn.textContent = "x";
    closeBtn.setAttribute("aria-label", "Dismiss role lens bar");

    nextBtn.addEventListener("click", function () {
      var hits = Array.prototype.slice.call(document.querySelectorAll('[data-role-relevant="true"]'));
      if (!hits.length) return;
      var target = hits[roleLensCycleIdx % hits.length];
      roleLensCycleIdx = (roleLensCycleIdx + 1) % hits.length;
      if (target && typeof target.scrollIntoView === "function") {
        target.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth", block: "center" });
      }
    });

    copyBtn.addEventListener("click", function () {
      var isId = document.documentElement.lang === "id";
      var msg = isId ? "Ringkasan jalur aktif berhasil disalin." : "Copied active track brief to clipboard.";
      if (typeof window.OBPCopyText === "function") {
        window.OBPCopyText(lastJdIntro, msg);
      } else {
        copyStr(lastJdIntro, msg);
      }
    });

    closeBtn.addEventListener("click", function () {
      roleLensDismissed = true;
      pill.hidden = true;
    });

    pill.appendChild(lbl);
    pill.appendChild(nextBtn);
    pill.appendChild(copyBtn);
    pill.appendChild(closeBtn);
    document.body.appendChild(pill);
    roleLensPill = pill;
    return pill;
  }

  function syncRoleLensPill() {
    if (!jdPresetBtns.length) return;
    var pill = ensureRoleLensPill();
    var isId = document.documentElement.lang === "id";
    var roleMeta = ROLE_LENS_LABELS[lastExplicitRole] || ROLE_LENS_LABELS.power;
    var lbl = byId("role-lens-label");
    var nextBtn = byId("role-lens-next");
    var copyBtn = byId("role-lens-copy");
    var closeBtn = byId("role-lens-dismiss");
    if (lbl) lbl.textContent = (isId ? "Lensa: " : "Role: ") + (isId ? roleMeta.id : roleMeta.en);
    if (nextBtn) nextBtn.textContent = isId ? "Bukti Relevan Berikutnya" : "Next Relevant Proof";
    if (copyBtn) copyBtn.textContent = isId ? "Salin Ringkasan Jalur Aktif" : "Copy Active Track Brief";
    if (closeBtn) closeBtn.setAttribute("aria-label", isId ? "Tutup bilah lensa peran" : "Dismiss role lens bar");
    pill.hidden = !(roleLensActive && !roleLensDismissed && heroPastThreshold);
  }

  function markRelevantCard(el, badgeText) {
    if (!el) return;
    el.setAttribute("data-role-relevant", "true");
    var existing = el.querySelector("[data-role-badge]");
    if (existing) {
      existing.textContent = badgeText;
      return;
    }
    var badge = document.createElement("span");
    badge.className = "role-relevant-badge mono";
    badge.setAttribute("data-role-badge", "1");
    badge.textContent = badgeText;
    var targetContainer = el.querySelector(".flagship-body, .all-proj-top, .lab-card-actions") || el;
    if (el.classList.contains("cv-card")) {
      el.insertBefore(badge, el.firstChild);
    } else if (targetContainer.classList.contains("all-proj-top")) {
      targetContainer.appendChild(badge);
    } else if (targetContainer.classList.contains("lab-card-actions")) {
      el.insertBefore(badge, el.firstChild);
    } else {
      targetContainer.insertBefore(badge, targetContainer.firstChild);
    }
  }

  function applyRoleRelevance(roleKey) {
    var key = ROLE_MATCH_RULES[roleKey] ? roleKey : "power";
    var rules = ROLE_MATCH_RULES[key];
    var isId = document.documentElement.lang === "id";
    var badgeText = isId ? "\u2605 Relevan" : "\u2605 Relevant";

    Array.prototype.slice.call(document.querySelectorAll('[data-role-relevant="true"]')).forEach(function (el) {
      el.removeAttribute("data-role-relevant");
    });
    Array.prototype.slice.call(document.querySelectorAll("[data-role-badge]")).forEach(function (b) {
      if (b.parentNode) b.parentNode.removeChild(b);
    });

    if (!roleLensActive) {
      syncRoleLensPill();
      return;
    }

    (rules.workIds || []).forEach(function (id) {
      markRelevantCard(byId(id), badgeText);
    });

    Array.prototype.slice.call(document.querySelectorAll("#all-projects .all-proj-card")).forEach(function (card) {
      var cat = card.getAttribute("data-proj-item") || "";
      var h4 = card.querySelector("h4");
      var title = h4 ? h4.textContent : "";
      var hit = (rules.projCats || []).indexOf(cat) !== -1 ||
        (rules.projTitles || []).some(function (t) { return title.indexOf(t) !== -1; });
      if (hit) markRelevantCard(card, badgeText);
    });

    Array.prototype.slice.call(document.querySelectorAll("#labs-showcase .lab-card")).forEach(function (card) {
      var lnk = card.querySelector('a[href*="labs/"]');
      var href = lnk ? (lnk.getAttribute("href") || "") : "";
      var hit = (rules.labSlugs || []).some(function (slug) { return href.indexOf(slug) !== -1; });
      if (hit) markRelevantCard(card, badgeText);
    });

    if (rules.cvId) {
      markRelevantCard(byId(rules.cvId), badgeText);
    }
    roleLensCycleIdx = 0;
    syncRoleLensPill();
  }

  var heroSectionEl = byId("top");
  if (heroSectionEl && "IntersectionObserver" in window) {
    var heroLensIo = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        heroPastThreshold = !en.isIntersecting && en.boundingClientRect.bottom < 80;
        syncRoleLensPill();
      });
    }, { threshold: 0.05 });
    heroLensIo.observe(heroSectionEl);
  } else {
    window.addEventListener("scroll", function () {
      if (!heroSectionEl) return;
      heroPastThreshold = heroSectionEl.getBoundingClientRect().bottom < 80;
      syncRoleLensPill();
    }, { passive: true });
  }

  var lastJdIntro = JD_TRACK_META.power.intro;
  var lastExplicitRole = "power";

  function evaluateJdText(rawText, explicitRoleKey) {
    if (!jdChipsEl || !jdProofsEl) return;
    lastExplicitRole = explicitRoleKey || lastExplicitRole || "power";
    var isId = document.documentElement.lang === "id";
    var low = (" " + (rawText || "").toLowerCase() + " ");
    var matchedTags = [];
    var proofScores = { motor: 0, pln: 0, kkn: 0, plc: 0, cost: 0, iiot: 0, labs: 0 };
    var trackScores = { power: 0, systems: 0, risk: 0 };

    JD_RULES.forEach(function (rule) {
      var hits = 0;
      rule.kw.forEach(function (k) {
        if (low.indexOf(k) !== -1) hits += 1;
      });
      if (hits > 0) {
        matchedTags.push(rule.tag);
        proofScores[rule.proofId] = (proofScores[rule.proofId] || 0) + hits + 1;
        if (rule.track === "power") trackScores.power += hits;
        else if (rule.track === "systems") trackScores.systems += hits;
        else if (rule.track === "risk") trackScores.risk += hits + 1;
      }
    });

    if (!matchedTags.length) {
      matchedTags = ["15 kW IEC 60947 Motor Protection", "20 kV PDKB & IEEE 1366", "Laravel 11 / PHP 8.3 (394 Tests)", "IABEE Washington Accord · TOEFL 590 (Listening C1)"];
      proofScores.motor = 3; proofScores.pln = 2; proofScores.cost = 1;
    }

    var cappedTags = matchedTags.slice(0, 5);

    var winTrack = "hybrid";
    if (trackScores.risk >= 2 && trackScores.risk >= trackScores.power && trackScores.risk >= trackScores.systems) winTrack = "risk";
    else if (trackScores.power > trackScores.systems + 1) winTrack = "power";
    else if (trackScores.systems > trackScores.power + 1) winTrack = "systems";

    var meta = JD_TRACK_META[winTrack];
    var metaId = JD_TRACK_META_ID[winTrack] || meta;
    lastJdIntro = isId ? metaId.intro : meta.intro;
    var rolePropKey = explicitRoleKey || (winTrack === "risk" ? "risk" : (winTrack === "systems" ? "software" : "power"));
    renderValueProposition(rolePropKey);

    var topProofIds = Object.keys(proofScores)
      .sort(function (a, b) { return proofScores[b] - proofScores[a]; })
      .slice(0, 3);

    if (jdTrackEl) jdTrackEl.textContent = isId ? metaId.badge : meta.badge;
    if (jdCountEl) jdCountEl.textContent = cappedTags.length + (isId ? " kompetensi terverifikasi cocok" : " verified competencies matched");
    if (jdIntroPreview) jdIntroPreview.textContent = isId ? metaId.intro : meta.intro;
    if (jdVerdictEl) {
      var realHits = (rawText || "").trim() ? cappedTags.length : 0;
      if (isId) {
        jdVerdictEl.textContent = realHits >= 1
          ? "COCOK TERVERIFIKASI · " + realHits + " KOMPETENSI"
          : "RINGKASAN DASAR · 4 KOMPETENSI INTI";
      } else {
        jdVerdictEl.textContent = realHits >= 1
          ? "VERIFIED ROLE FIT · " + realHits + " COMPETENCIES"
          : "BASELINE OVERVIEW · 4 CORE COMPETENCIES";
      }
    }
    if (jdCvLink) {
      jdCvLink.href = getLocalCvPdf();
      jdCvLink.textContent = isId ? metaId.cvLabel : meta.cvLabel;
    }
    if (jdIcsLink) {
      var icsBase = window.location.hostname.indexOf("pages.dev") !== -1 ? "" : "https://oktafianbp-portfolio.pages.dev";
      jdIcsLink.href = icsBase + "/api/interview-ics?track=" + encodeURIComponent(winTrack);
    }
    if (jdContactBtn) jdContactBtn.setAttribute("data-open-contact", winTrack);

    jdChipsEl.innerHTML = "";
    cappedTags.forEach(function (tag) {
      var sp = document.createElement("span");
      sp.className = "matcher-hit-chip";
      sp.setAttribute("role", "listitem");
      sp.textContent = tag;
      jdChipsEl.appendChild(sp);
    });
    if (isId && window.OBP_TRANSLATE_TREE) window.OBP_TRANSLATE_TREE(jdChipsEl);

    jdProofsEl.innerHTML = "";
    topProofIds.forEach(function (pid) {
      var pr = JD_PROOFS[pid];
      if (!pr) return;
      var card = document.createElement("div");
      card.className = "matcher-proof-item";
      var st = document.createElement("strong"); st.textContent = pr.title;
      var sm = document.createElement("span"); sm.textContent = pr.meta;
      var lr = document.createElement("div"); lr.className = "matcher-proof-links";
      pr.links.forEach(function (lk) {
        var a = document.createElement("a");
        a.href = lk.ext ? lk.href : ROOT + lk.href;
        a.textContent = lk.text + " ->";
        if (lk.ext) { a.target = "_blank"; a.rel = "noopener noreferrer"; }
        lr.appendChild(a);
      });
      card.appendChild(st); card.appendChild(sm); card.appendChild(lr);
      jdProofsEl.appendChild(card);
    });
    if (isId && window.OBP_TRANSLATE_TREE) window.OBP_TRANSLATE_TREE(jdProofsEl);

    if (jdLatencyEl) {
      jdLatencyEl.textContent = isId
        ? "Pencocokan instan di browser (privat, tanpa kirim data ke server)"
        : "Instant browser-side matching (private, zero data sent to server)";
    }
    applyRoleRelevance(rolePropKey);
    logTrace("JD_MATCH", "track=" + winTrack + " hits=" + cappedTags.length);
  }

  window.addEventListener("obp:langchange", function () {
    renderDfInspect(activeDfId);
    if (jdChipsEl && jdProofsEl) {
      var activeSource = (jdInput && jdInput.value.trim()) ? jdInput.value : (JD_PRESETS[lastExplicitRole] || JD_PRESETS.power);
      evaluateJdText(activeSource, lastExplicitRole);
    }
  });

  var jdOpenCustomBtn = byId("jd-open-custom-btn");
  var jdCustomPanel = byId("jd-custom-panel");
  if (jdOpenCustomBtn && jdCustomPanel) {
    jdOpenCustomBtn.addEventListener("click", function () {
      var willOpen = jdCustomPanel.hidden;
      jdCustomPanel.hidden = !willOpen;
      jdOpenCustomBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
      jdOpenCustomBtn.classList.toggle("is-active", willOpen);
      if (willOpen) {
        jdCustomPanel.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth", block: "nearest" });
        if (jdInput) jdInput.focus();
      }
    });
  }

  function syncJdPresetButtons(activeKey) {
    var key = JD_PRESETS[activeKey] ? activeKey : "power";
    jdPresetBtns.forEach(function (btn) {
      var isMatch = btn.getAttribute("data-jd-preset") === key;
      btn.setAttribute("aria-pressed", isMatch ? "true" : "false");
      btn.classList.toggle("is-active", isMatch);
    });
  }

  if (jdChipsEl && jdProofsEl) {
    jdPresetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-jd-preset") || "power";
        var txt = JD_PRESETS[key] || JD_PRESETS.power;
        roleLensActive = true;
        roleLensDismissed = false;
        syncJdPresetButtons(key);
        evaluateJdText(txt, key);
        if (btn.classList.contains("hero-lens-pill")) {
          var sec = byId("role-matcher");
          if (sec) sec.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth", block: "start" });
        }
      });
    });
    if (jdRunBtn && jdInput) jdRunBtn.addEventListener("click", function () { evaluateJdText(jdInput.value); });
    if (jdClearBtn && jdInput) {
      jdClearBtn.addEventListener("click", function () {
        jdInput.value = "";
        evaluateJdText(JD_PRESETS[lastExplicitRole] || JD_PRESETS.power, lastExplicitRole);
        jdInput.focus();
      });
    }
    if (jdCopyIntroBtn) {
      jdCopyIntroBtn.addEventListener("click", function () {
        if (window.OBPCopyText) {
          window.OBPCopyText(lastJdIntro, "Copied tailored 60-second executive intro.");
        } else if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(lastJdIntro).then(function () {
            toast("Copied tailored 60-second executive intro.");
          }).catch(function () {});
        }
      });
    }
    try {
      var spLens = new URLSearchParams(window.location.search);
      var qTrack = (spLens.get("track") || "").toLowerCase();
      var qRoleParam = (spLens.get("role") || "").toLowerCase();
      if (qRoleParam === "plc") qRoleParam = "automation";
      var initRole = "power";
      if (JD_PRESETS[qRoleParam]) {
        initRole = qRoleParam;
        roleLensActive = true;
      } else if (qTrack === "power") {
        initRole = "power";
        roleLensActive = true;
      } else if (qTrack === "systems" || qTrack === "software") {
        initRole = "software";
        roleLensActive = true;
      }
      syncJdPresetButtons(initRole);
      if (jdInput) jdInput.value = "";
      evaluateJdText(JD_PRESETS[initRole] || JD_PRESETS.power, initRole);
    } catch (_e) {
      syncJdPresetButtons("power");
      if (jdInput) jdInput.value = "";
      evaluateJdText(JD_PRESETS.power, "power");
    }
  }

  // Interactive panel pin dissection controller supporting multiple instances and Escape reset.
  function initPanelDissection() {
    var roots = Array.prototype.slice.call(document.querySelectorAll(".panel-dissection, #panel-dissection"));
    var visited = [];
    roots.forEach(function (root) {
      if (visited.indexOf(root) !== -1) return;
      visited.push(root);
      var pins = Array.prototype.slice.call(root.querySelectorAll("[data-panel-pin]"));
      var panels = Array.prototype.slice.call(root.querySelectorAll("[data-pin-panel]"));
      if (!pins.length || !panels.length) return;

      function activatePin(targetKey) {
        pins.forEach(function (pin) {
          var active = pin.getAttribute("data-panel-pin") === targetKey;
          pin.setAttribute("aria-expanded", active ? "true" : "false");
          pin.classList.toggle("is-active", active);
        });
        panels.forEach(function (panel) {
          panel.hidden = panel.getAttribute("data-pin-panel") !== targetKey;
        });
      }

      pins.forEach(function (pin) {
        pin.addEventListener("click", function () {
          var host = pin.closest(".panel-dissection, #panel-dissection");
          if (host !== root) return;
          activatePin(pin.getAttribute("data-panel-pin") || "");
        });
        pin.addEventListener("keydown", function (ev) {
          if (ev.key !== "Escape") return;
          ev.preventDefault();
          activatePin(pins[0].getAttribute("data-panel-pin") || "");
          pin.blur();
        });
      });

      var initialPin = pins.filter(function (p) { return p.getAttribute("aria-expanded") === "true"; })[0] || pins[0];
      activatePin(initialPin.getAttribute("data-panel-pin") || "");
    });
  }
  initPanelDissection();

  var projCatBtns = Array.prototype.slice.call(document.querySelectorAll("[data-proj-cat]"));
  var projCards = Array.prototype.slice.call(document.querySelectorAll("[data-proj-item]"));
  var projStatus = byId("all-proj-status");
  var activeProjCat = "all";
  function renderProjFilterStatus(visible) {
    if (!projStatus) return;
    if (document.documentElement.lang === "id") {
      projStatus.textContent = "Menampilkan " + visible + " dari " + projCards.length + " proyek rekayasa & repositori GitHub terverifikasi.";
    } else {
      projStatus.textContent = "Showing " + visible + " of " + projCards.length + " verified shipped engineering projects & GitHub repositories.";
    }
  }
  if (projCatBtns.length && projCards.length) {
    projCatBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var cat = btn.getAttribute("data-proj-cat") || "all";
        activeProjCat = cat;
        var visible = 0;
        projCatBtns.forEach(function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
        projCards.forEach(function (card) {
          var hide = (cat !== "all" && card.getAttribute("data-proj-item") !== cat);
          card.hidden = hide;
          if (!hide) visible += 1;
        });
        renderProjFilterStatus(visible);
        logTrace("PROJ_FILTER", "cat=" + cat + " shown=" + visible);
      });
    });
    window.addEventListener("obp:langchange", function () {
      if (activeProjCat !== "all") {
        var vis = projCards.filter(function (c) { return !c.hidden; }).length;
        renderProjFilterStatus(vis);
      }
    });
  }

  // Filter fundamentals troubleshooting cards by engineering layer synchronously.
  var diagBtns = Array.prototype.slice.call(document.querySelectorAll("[data-diag-cat]"));
  var diagCards = Array.prototype.slice.call(document.querySelectorAll("[data-diag-item]"));
  if (diagBtns.length && diagCards.length) {
    diagBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var cat = btn.getAttribute("data-diag-cat") || "all";
        diagBtns.forEach(function (x) { x.setAttribute("aria-pressed", x === btn ? "true" : "false"); });
        diagCards.forEach(function (card) {
          card.hidden = (cat !== "all" && card.getAttribute("data-diag-item") !== cat);
        });
        logTrace("DIAG_FILTER", "layer=" + cat);
      });
    });
  }

  // Quiet desktop scroll-spy rail highlights active section cleanly via IntersectionObserver.
  var spyLinks = Array.prototype.slice.call(document.querySelectorAll("[data-spy-target]"));
  if (spyLinks.length && "IntersectionObserver" in window) {
    var spyMap = {};
    spyLinks.forEach(function (lnk) { spyMap[lnk.getAttribute("data-spy-target")] = lnk; });
    var spyIo = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var tid = en.target.id;
        if (!spyMap[tid]) return;
        spyLinks.forEach(function (l) { l.removeAttribute("aria-current"); });
        spyMap[tid].setAttribute("aria-current", "true");
      });
    }, { rootMargin: "-25% 0px -60% 0px", threshold: 0.01 });
    Object.keys(spyMap).forEach(function (id) {
      var el = byId(id);
      if (el) spyIo.observe(el);
    });
  }

  // Live Serverless Cloudflare Edge API Prober (#edge-probe-all-btn).
  var edgeProbeBtn = byId("edge-probe-all-btn");
  var edgeProbeSummary = byId("edge-probe-summary");
  var edgeCards = Array.prototype.slice.call(document.querySelectorAll("[data-edge-endpoint]"));
  if (edgeProbeBtn && edgeCards.length) {
    edgeProbeBtn.addEventListener("click", function () {
      var base = window.location.hostname.indexOf("pages.dev") !== -1 ? "" : "https://oktafianbp-portfolio.pages.dev";
      var safeCards = edgeCards.filter(function (card) {
        var ep = card.getAttribute("data-edge-endpoint") || "";
        var method = (card.getAttribute("data-edge-method") || "GET").toUpperCase();
        return ep && ep.indexOf("/api/contact") === -1 && method === "GET";
      });
      if (!safeCards.length) return;
      if (edgeProbeSummary) {
        edgeProbeSummary.setAttribute("data-state", "loading");
        edgeProbeSummary.textContent = "Probing " + safeCards.length + " safe read-only Cloudflare Edge APIs (of 13)...";
      }
      var passed = 0;
      var done = 0;
      safeCards.forEach(function (card) {
        var ep = card.getAttribute("data-edge-endpoint");
        var stEl = card.querySelector("[data-edge-status]");
        var t0 = typeof performance !== "undefined" ? performance.now() : Date.now();
        if (stEl) { stEl.textContent = "PROBING..."; stEl.setAttribute("data-ok", ""); }
        fetch(base + ep, { cache: "no-store" })
          .then(function (r) {
            var ms = Math.round((typeof performance !== "undefined" ? performance.now() : Date.now()) - t0);
            if (r.ok) passed += 1;
            if (stEl) {
              stEl.textContent = "HTTP " + r.status + " · " + ms + " ms";
              stEl.setAttribute("data-ok", r.ok ? "true" : "false");
            }
            logTrace("EDGE_PROBE", ep + " -> HTTP " + r.status + " (" + ms + " ms)");
          })
          .catch(function () {
            if (stEl) { stEl.textContent = "OFFLINE / CORS"; stEl.setAttribute("data-ok", "false"); }
          })
          .finally(function () {
            done += 1;
            if (done === safeCards.length && edgeProbeSummary) {
              edgeProbeSummary.setAttribute("data-state", passed === safeCards.length ? "ok" : "stale");
              edgeProbeSummary.textContent = passed + "/" + safeCards.length + " safe Edge APIs live (13 total incl. Turnstile POST /api/contact)";
            }
          });
      });
    });
  }

  // Progressive Opt-In Cloudflare Turnstile + D1 Direct Inquiry Inbox (#contact-d1-details).
  var d1Details = byId("contact-d1-details");
  var tsMount = byId("turnstile-widget-mount");
  var d1Submit = byId("d1-submit-btn");
  var d1Status = byId("d1-status");
  var tsToken = "";
  var tsWidgetId = null;
  var tsScriptLoaded = false;

  function renderTurnstileWidget() {
    if (!tsMount || tsWidgetId !== null || typeof window.turnstile === "undefined") return;
    var sk = tsMount.getAttribute("data-sitekey");
    if (!sk) return;
    try {
      tsWidgetId = window.turnstile.render(tsMount, {
        sitekey: sk,
        action: "contact",
        theme: document.documentElement.dataset.theme === "dark" ? "dark" : "light",
        callback: function (tok) {
          tsToken = tok || "";
          if (d1Status) d1Status.textContent = "Human check verified. Ready to send.";
        },
        "expired-callback": function () {
          tsToken = "";
          if (d1Status) d1Status.textContent = "Check expired. Please verify again.";
        },
        "error-callback": function () {
          tsToken = "";
          if (d1Status) d1Status.textContent = "Turnstile unavailable here; use Gmail Compose above.";
        }
      });
    } catch (_e) {}
  }

  if (d1Details && tsMount) {
    d1Details.addEventListener("toggle", function () {
      if (!d1Details.open) return;
      var noteVal = (byId("contact-note") && byId("contact-note").value || "").trim();
      var d1Msg = byId("d1-message");
      if (d1Msg && !d1Msg.value.trim() && noteVal) d1Msg.value = noteVal;
      if (tsScriptLoaded) {
        renderTurnstileWidget();
        return;
      }
      tsScriptLoaded = true;
      var sc = document.createElement("script");
      sc.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
      sc.async = true;
      sc.defer = true;
      sc.onload = renderTurnstileWidget;
      sc.onerror = function () {
        if (d1Status) d1Status.textContent = "Offline mode: use Gmail Compose or Default Mail App above.";
      };
      document.head.appendChild(sc);
    });
  }

  if (d1Submit) {
    d1Submit.addEventListener("click", function () {
      var name = (byId("d1-name") && byId("d1-name").value || "").trim();
      var email = (byId("d1-email") && byId("d1-email").value || "").trim();
      var message = (byId("d1-message") && byId("d1-message").value || "").trim();
      var track = (byId("contact-track") && byId("contact-track").value) || "hybrid";
      var hp = (byId("d1-website") && byId("d1-website").value) || "";
      if (!name || email.indexOf("@") === -1 || message.length < 10) {
        if (d1Status) d1Status.textContent = "Enter name, valid email, and message (>= 10 chars).";
        return;
      }
      if (!tsToken) {
        if (d1Status) d1Status.textContent = "Complete the verification check first.";
        return;
      }
      d1Submit.disabled = true;
      if (d1Status) d1Status.textContent = "Sending message...";
      var apiUrl = (window.location.hostname.indexOf("pages.dev") !== -1 ? "" : "https://oktafianbp-portfolio.pages.dev") + "/api/contact";
      fetch(apiUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: name, email: email, track: track, message: message, turnstile_token: tsToken, website: hp })
      })
        .then(function (r) { return r.json().then(function (j) { return { status: r.status, body: j }; }); })
        .then(function (res) {
          if (res.status === 201 && res.body && res.body.ok) {
            if (d1Status) d1Status.textContent = "Message sent (Ref " + String(res.body.inquiry_id || "").slice(0, 8) + ").";
            toast("Message delivered to Oktafian's inbox.");
            logTrace("CONTACT_SENT", "HTTP 201 stored track=" + track);
            tsToken = "";
            if (byId("d1-message")) byId("d1-message").value = "";
            if (window.turnstile && tsWidgetId !== null) { try { window.turnstile.reset(tsWidgetId); } catch (_e) {} }
          } else {
            if (d1Status) d1Status.textContent = (res.body && res.body.detail) || "Delivery blocked; please use Gmail Compose above.";
          }
        })
        .catch(function () {
          if (d1Status) d1Status.textContent = "Network error; use Open in Gmail Web above.";
        })
        .finally(function () {
          d1Submit.disabled = false;
        });
    });
  }
})();
