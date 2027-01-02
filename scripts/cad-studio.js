/* Oktafian Bayu Prakosa - 3D Workbench Shell, 3-Tab Inspector, Survey Scan, Exploded OT-IT Stack & Evidence Lightbox */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  var lang = function () { return (document.documentElement.lang === "id" || (window.OBP_GET_LANG && window.OBP_GET_LANG() === "id")) ? "id" : "en"; };
  var prefersReduced = function () {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  };
  var getAssetVer = function () {
    var m = document.querySelector('meta[name="obp-asset-ver"]');
    return (m && m.getAttribute("content")) || "20270102b";
  };
  var withVer = function (relPath) {
    if (!relPath || relPath.indexOf("?") !== -1) return relPath;
    if (relPath.slice(-4).toLowerCase() === ".svg") return relPath + "?v=" + getAssetVer();
    return relPath;
  };

  var MOCKUP_CATALOG = [
    {
      id: "motor",
      img: "assets/media/motor_rs485.webp",
      title_en: "15 kW Motor Protection Bench (PT INKA (Persero))",
      title_id: "Bench Proteksi Motor 15 kW (PT INKA (Persero))",
      spec_en: "PM2230 RS-485 · 3x 300/5 A CT · Trip 29.49 A · DOL Debounce 7.0 s · Core 0 HMI 10 ms",
      spec_id: "PM2230 RS-485 · 3x CT 300/5 A · Trip 29,49 A · Debounce DOL 7,0 s · HMI Core 0 10 ms",
      href: "projects/motor-scada/",
      cta_en: "Open Case Study ->",
      cta_id: "Buka Studi Kasus ->",
    },
    {
      id: "kkn",
      img: "assets/media/solar_map.webp",
      title_en: "KKN UII Angkatan 70: RTH Cingkrang Solar LED Study",
      title_id: "KKN UII Angkatan 70: Kajian PJU LED Surya RTH Cingkrang",
      spec_en: "6 Solar LED Points · ~11-12 h/night (~1-week test) · Co-Author JUPAMU 1(3) DOI",
      spec_id: "6 Titik PJU LED Surya · ~11-12 jam/malam (uji ~1 pekan) · Rekan Penulis DOI JUPAMU 1(3)",
      href: "projects/kkn-rth-cingkrang-solar/",
      cta_en: "Open KKN Case Study ->",
      cta_id: "Buka Studi Kasus KKN ->",
    },
    {
      id: "pln",
      img: "assets/diagrams/saidi_comparison_2024.svg",
      title_en: "PT PLN (Persero) Internship: 2024 SAIDI With vs Without PDKB",
      title_id: "Kerja Praktik PT PLN (Persero): SAIDI 2024 Dengan vs Tanpa PDKB",
      spec_en: "Window A (Jan + Mar-Jun) · SAIDI -53.4% · SAIFI -68.4% · 0 HSE/K3 incidents",
      spec_id: "Jendela A (Jan + Mar-Jun) · SAIDI -53,4% · SAIFI -68,4% · 0 insiden HSE/K3",
      href: "projects/pln-20kv-pdkb/",
      cta_en: "Open Case Study ->",
      cta_id: "Buka Studi Kasus ->",
    },
    {
      id: "thesis",
      img: "assets/media/paddy_field.webp",
      title_en: "UII Thesis: Off-Grid Solar Paddy Telemetry Pole",
      title_id: "Skripsi UII: Tiang Telemetri Sawah Surya Off-Grid",
      spec_en: "2.2 m Pole · SIM7000E 4G LTE/NB-IoT · SLA 12 V 7 Ah + PWM SCC · FC-28 93.34% (n = 50)",
      spec_id: "Tiang 2,2 m · SIM7000E 4G LTE/NB-IoT · SLA 12 V 7 Ah + PWM SCC · FC-28 93,34% (n = 50)",
      href: "projects/solar-paddy-telemetry/",
      cta_en: "Open Case Study ->",
      cta_id: "Buka Studi Kasus ->",
    },
    {
      id: "enterprise",
      img: "assets/media/p2_portal_concept.webp",
      title_en: "Multi-Division Cost Governance (Enterprise Reference Architecture)",
      title_id: "Tata Kelola Biaya Multi-Divisi (Arsitektur Referensi)",
      spec_en: "Laravel 11 · 394 Tests · 6,255 Assertions · SHA-256 Chain · HTTP 304 ETag (-85% Payload)",
      spec_id: "Laravel 11 · 394 Tes · 6.255 Asersi · Rantai SHA-256 · HTTP 304 ETag (-85% Payload)",
      href: "projects/enterprise-cost-governance/",
      cta_en: "Open Case Study ->",
      cta_id: "Buka Studi Kasus ->",
    },
    {
      id: "plc",
      img: "assets/diagrams/milk_filling_timing_diagram.svg",
      title_en: "Siemens S7-1200 CPU 1214C Automated Filling PLC",
      title_id: "PLC Siemens S7-1200 CPU 1214C Lini Pengisian Otomatis",
      spec_en: "%I0.1 NC E-Stop · %I0.2 Photoelectric · %Q0.0/%Q0.1 Mutual Exclusion · 10,000-Scan Fuzzer (0 Overlaps, Sim)",
      spec_id: "%I0.1 E-Stop NC · %I0.2 Fotolistrik · Interlock %Q0.0/%Q0.1 · Fuzzer 10.000 Scan (0 Konflik, Sim)",
      href: "projects/s7-1200-plc-suite/",
      cta_en: "Open PLC Case Study ->",
      cta_id: "Buka Studi Kasus PLC ->",
    },
    {
      id: "fire",
      img: "assets/media/fire_hardware.webp",
      title_en: "ESP32 Multi-Sensor Forest Fire Early Warning Node",
      title_id: "Node Peringatan Dini Kebakaran Hutan Multi-Sensor ESP32",
      spec_en: "IR Flame + MQ-135 + DHT11 + OLED SSD1306 · ROC 97.8% TPR / -89% FP (Simulation) · Rev B ADC Divider",
      spec_id: "Api IR + MQ-135 + DHT11 + OLED SSD1306 · ROC 97,8% TPR / -89% FP (Simulasi) · Pembagi ADC Rev B",
      href: "projects/forest-fire-ews/",
      cta_en: "Open Fire EWS Study ->",
      cta_id: "Buka Studi EWS ->",
    },
    {
      id: "hydroponic",
      img: "assets/diagrams/pinout_08_hydroponic_telemetry.svg",
      title_en: "ESP32 Hydroponic Climate & Ultrasonic Reservoir Telemetry",
      title_id: "Telemetri Iklim & Tandon Ultrasonik Hidroponik ESP32",
      spec_en: "DHT22 + HC-SR04 >= 20.0 cm Interlock · Prepared-SQL PHP/MySQL · Rev B 1 kOhm / 2 kOhm ECHO Divider",
      spec_id: "DHT22 + Interlock HC-SR04 >= 20,0 cm · PHP/MySQL Prepared-SQL · Pembagi ECHO 1 kOhm / 2 kOhm Rev B",
      href: "projects/hydroponic-telemetry/",
      cta_en: "Open Hydroponic Study ->",
      cta_id: "Buka Studi Hidroponik ->",
    },
    {
      id: "parking",
      img: "assets/diagrams/pinout_09_smart_parking.svg",
      title_en: "Dual-Controller Smart Parking Occupancy & Thermal Monitor",
      title_id: "Monitor Okupansi & Keamanan Termal Parkir Cerdas Dual-MCU",
      spec_en: "Arduino Uno + ESP8266 9,600 bps UART · TCRT5000 100.00% Sep (Sim) · LDR + SW-420 + DHT22",
      spec_id: "Arduino Uno + ESP8266 UART 9.600 bps · Pemisahan TCRT5000 100,00% (Sim) · LDR + SW-420 + DHT22",
      href: "projects/smart-parking-telemetry/",
      cta_en: "Open Smart Parking Study ->",
      cta_id: "Buka Studi Parkir Cerdas ->",
    },
    {
      id: "java",
      img: "assets/models/posters/peta-jawa-3d.webp",
      title_en: "3D Java Engineering Career Trajectory Map (5 Verified Sites)",
      title_id: "Peta 3D Jejak Karier Rekayasa Pulau Jawa (5 Lokasi Terverifikasi)",
      spec_en: "2018 Malang -> 2021 UII -> Oct-Nov 2024 PT PLN -> Jan-Feb 2025 KKN -> Aug 2026 PT INKA",
      spec_id: "2018 Malang -> 2021 UII -> Okt-Nov 2024 PT PLN -> Jan-Feb 2025 KKN -> Agu 2026 PT INKA",
      href: "about/",
      cta_en: "Open Experience & Timeline ->",
      cta_id: "Buka Pengalaman & Linimasa ->",
    },
  ];

  var ISO3D_LAYERS = [
    {
      id: 0,
      tag: "L0 · FIELD OT",
      tag_id: "L0 · LAPANGAN OT",
      name_en: "20 kV Feeders, CTs & PT100",
      name_id: "Jaringan 20 kV, CT & Sensor PT100",
      sub: "300/5 A CT · +/-0.5 \u00b0C · 5 kV EL817",
      proto_en: "3-wire PT100 SPI, 300/5 A CT burden scaling, hardwired NC E-Stop",
      proto_id: "PT100 3 kawat SPI, rasio CT 300/5 A, rangkaian E-Stop NC keras",
      proof_en: "PT PLN 20 kV PDKB (Window A: -53.4% SAIDI, -68.4% SAIFI, 0 K3) + 6-point RTH Cingkrang Solar LED study",
      proof_id: "PDKB 20 kV PT PLN (Jendela A: SAIDI -53,4%, SAIFI -68,4%, 0 K3) + kajian 6 titik PJU LED Surya RTH Cingkrang",
      dials: [
        { lbl_en: "Feeder Voltage", lbl_id: "Tegangan", val: "20.0 kV", angle: 42 },
        { lbl_en: "CT Burden", lbl_id: "Rasio CT", val: "300/5 A", angle: 28 },
        { lbl_en: "RTD Error", lbl_id: "Akurasi RTD", val: "+/-0.5 \u00b0C", angle: -18 },
      ],
    },
    {
      id: 1,
      tag: "L1 · CONTROL CORE 1",
      tag_id: "L1 · KONTROL CORE 1",
      name_en: "Siemens S7-1200 & ESP32 Guard",
      name_id: "PLC Siemens S7-1200 & ESP32 Core 1",
      sub: "500 ms Loop · 7.0 s DOL · <=2 ms Scan",
      proto_en: "IEC 61131-3 LAD/FBD/SCL OB1 scan + FreeRTOS Core 1 pinned protection task",
      proto_id: "Siklus OB1 IEC 61131-3 LAD/FBD/SCL + task proteksi deterministik Core 1 FreeRTOS",
      proof_en: "29.49 A overcurrent trip latch in NVS + Fuji SC-N2 40 A AC-3 (Ith 60 A, +37.3% IE3 / +56.0% as-built)",
      proof_id: "Latch trip arus >= 29,49 A ke NVS + kontaktor Fuji SC-N2 40 A AC-3 (Ith 60 A, +37,3% IE3 / +56,0% as-built)",
      dials: [
        { lbl_en: "Nominal Current", lbl_id: "Arus Nominal", val: "25.64 A", angle: 16 },
        { lbl_en: "DOL Debounce", lbl_id: "Debounce DOL", val: "7.0 s", angle: 34 },
        { lbl_en: "Stator Temp", lbl_id: "Suhu Stator", val: "68.4 \u00b0C", angle: -10 },
      ],
    },
    {
      id: 2,
      tag: "L2 · WEB SCADA",
      tag_id: "L2 · WEB SCADA",
      name_en: "ESP32 Core 0 HMI & Modbus",
      name_id: "HMI Web SCADA Core 0 & Modbus",
      sub: "10 ms Core 0 Web HMI · ISA-101 · RS-485 9600",
      proto_en: "RS-485 Schneider PM2230 RTU, SoftAP 192.168.4.1, ThingsBoard MQTT",
      proto_id: "RS-485 Schneider PM2230 RTU, SoftAP 192.168.4.1, MQTT ThingsBoard",
      proof_en: "Non-blocking 10 ms Core 0 Web HMI telemetry isolated cleanly from trip logic",
      proof_id: "Telemetri Web HMI Core 0 10 ms terisolasi penuh tanpa mengganggu logika trip",
      dials: [
        { lbl_en: "Core 0 Web HMI", lbl_id: "Web HMI Core 0", val: "10 ms", angle: -32 },
        { lbl_en: "RS-485 Baud", lbl_id: "Baud RS-485", val: "9600 bps", angle: 22 },
        { lbl_en: "Line Freq", lbl_id: "Frekuensi", val: "50.00 Hz", angle: 0 },
      ],
    },
    {
      id: 3,
      tag: "L3 · ENTERPRISE",
      tag_id: "L3 · ENTERPRISE",
      name_en: "Laravel 11 & SHA-256 SoD API",
      name_id: "API Laravel 11 & Rantai Audit SHA-256",
      sub: "394 Tests · -85% ETag · Multi-Tier RBAC",
      proto_en: "MySQL 8.0, HTTP 304 ETag conditional caching, HTTP 409 OCC, OWASP Top 10",
      proto_id: "MySQL 8.0, cache ETag HTTP 304, kunci HTTP 409 OCC, pertahanan OWASP Top 10",
      proof_en: "394 automated tests (> 6,255 assertions, 100% pass) + SHA-256 sign-off seal",
      proof_id: "394 tes otomatis (> 6.255 asersi, 100% lulus) + segel persetujuan hash SHA-256",
      dials: [
        { lbl_en: "Payload Cut", lbl_id: "Hemat ETag", val: "-85%", angle: -40 },
        { lbl_en: "Test Pass", lbl_id: "Tes Lulus", val: "394 / 394", angle: 46 },
        { lbl_en: "Access Model", lbl_id: "Model Akses", val: "Multi-Tier RBAC", angle: 12 },
      ],
    },
    {
      id: 4,
      tag: "L4 · EDGE & MCP",
      tag_id: "L4 · EDGE & MCP",
      name_en: "Cloudflare Edge, WASM & Colab",
      name_id: "Cloudflare Edge, WASM & Google Colab",
      sub: "13 Edge APIs · 5 MCP Tools · 9 Labs",
      proto_en: "Stateless JSON-RPC 2.0 Remote MCP Server + 2 in-browser Pyodide WASM labs",
      proto_id: "Server Remote MCP JSON-RPC 2.0 stateless + 2 laboratorium Pyodide WASM di browser",
      proof_en: "CycloneDX 1.6 SBOM (0 fixable CVEs) & dual-origin GitHub Pages + CF mirror",
      proof_id: "SBOM CycloneDX 1.6 (0 CVE dapat diperbaiki) + mirror dual-origin GitHub Pages & CF",
      dials: [
        { lbl_en: "Edge Endpoints", lbl_id: "API Edge", val: "13 Live", angle: 36 },
        { lbl_en: "MCP Tools", lbl_id: "Alat MCP", val: "5 Tools", angle: 18 },
        { lbl_en: "Known CVEs", lbl_id: "CVE Aktif", val: "0 CVEs", angle: -44 },
      ],
    },
  ];

  var activeIsoIdx = 1;
  var isoState = { spread: 62, yaw: -22, pitch: 58 };
  var isoSurveyTimer = null;
  var lightboxIdx = 0;

  /* 1. Real WebGL Canvas Scan Sweep (replaces dead .scan-beam / fake tilt loop) */
  function initCanvasScanSweep() {
    var scanBtn = byId("studio-scan-btn");
    var statusEl = byId("studio-status-pill");
    if (!scanBtn) return;

    scanBtn.addEventListener("click", function () {
      var grid = byId("studio-3d-gallery-panel");
      if (grid && grid.hidden && byId("studio-mode-gallery")) {
        byId("studio-mode-gallery").click();
      }
      var triggered = 0;
      if (window.OBP3D_PBR && typeof window.OBP3D_PBR.triggerScanSweep === "function") {
        triggered = window.OBP3D_PBR.triggerScanSweep();
      }
      scanBtn.setAttribute("aria-pressed", "true");
      scanBtn.classList.add("is-active");
      if (statusEl) {
        statusEl.textContent = lang() === "id"
          ? ("Pindai Kanvas 3D Aktif (" + Math.max(1, triggered) + " viewport)")
          : ("3D Canvas Scan Active (" + Math.max(1, triggered) + " viewports)");
      }
      window.setTimeout(function () {
        scanBtn.setAttribute("aria-pressed", "false");
        scanBtn.classList.remove("is-active");
        if (statusEl) {
          statusEl.textContent = lang() === "id"
            ? "10/10 Model CAD · AgX · Klik Komponen / Seret Orbit"
            : "10/10 CAD Models · AgX · Click Part / Drag Orbit";
        }
      }, prefersReduced() ? 240 : 1450);
    });
  }

  /* 2. Option W1 Workbench Layout Toggle (Workbench Split vs 2-Col Grid) + 10-Model Jump & Category Filter Rail */
  var updateJumpRailHeight = function () {
    var rail = document.querySelector(".studio-jump-rail");
    var gridEl = byId("studio-3d-gallery-panel");
    if (!rail) return;
    var h = rail.hidden ? 0 : Math.ceil(rail.getBoundingClientRect().height || 0);
    if (h > 0 || rail.hidden) {
      var val = h + "px";
      document.documentElement.style.setProperty("--rail-h", val);
      if (gridEl) gridEl.style.setProperty("--rail-h", val);
    }
  };

  function initWorkbenchLayoutAndJumpRail() {
    var grid = byId("studio-3d-gallery-panel");
    var layoutBtn = byId("studio-layout-toggle");
    if (grid && layoutBtn) {
      layoutBtn.addEventListener("click", function () {
        var isGrid = grid.classList.toggle("is-grid-2col");
        layoutBtn.setAttribute("aria-pressed", isGrid ? "true" : "false");
        layoutBtn.classList.toggle("is-active", isGrid);
        layoutBtn.textContent = isGrid
          ? (lang() === "id" ? "Tata Letak: Grid 2-Kolom" : "Layout: 2-Col Grid")
          : (lang() === "id" ? "Tata Letak: Meja Kerja" : "Layout: Workbench");
        updateJumpRailHeight();
        if (window.OBP3D_PBR && typeof window.OBP3D_PBR.refreshScrollTriggers === "function") {
          window.OBP3D_PBR.refreshScrollTriggers();
        }
      });
    }

    var jumpRail = document.querySelector(".studio-jump-rail");
    if (jumpRail) {
      updateJumpRailHeight();
      if (typeof ResizeObserver === "function") {
        var ro = new ResizeObserver(function () { updateJumpRailHeight(); });
        ro.observe(jumpRail);
      }
      window.addEventListener("resize", updateJumpRailHeight, { passive: true });
    }

    var filterBtns = Array.prototype.slice.call(document.querySelectorAll("[data-studio-cat]"));
    var cards = Array.prototype.slice.call(document.querySelectorAll("#studio-3d-gallery-panel .studio-3d-card"));
    var jumpPills = Array.prototype.slice.call(document.querySelectorAll("[data-studio-jump]"));

    function resolveJumpId(pill) {
      var explicit = pill.getAttribute("data-studio-jump") || "";
      if (explicit) return explicit;
      var href = pill.getAttribute("href") || "";
      return href.charAt(0) === "#" ? href.slice(1) : "";
    }

    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var cat = btn.getAttribute("data-studio-cat") || "all";
        filterBtns.forEach(function (b) {
          var on = b === btn;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        cards.forEach(function (card) {
          var cCats = (card.getAttribute("data-cat") || card.getAttribute("data-studio-cats") || "").split(/\s+/);
          card.hidden = cat !== "all" && cCats.indexOf(cat) === -1;
        });
        jumpPills.forEach(function (pill) {
          var targetId = resolveJumpId(pill);
          var targetCard = byId(targetId);
          pill.hidden = Boolean(targetCard && targetCard.hidden);
        });
        updateJumpRailHeight();
      });
    });

    jumpPills.forEach(function (pill) {
      pill.addEventListener("click", function (ev) {
        var targetId = resolveJumpId(pill);
        var targetCard = byId(targetId);
        if (!targetCard) return;
        ev.preventDefault();
        if (targetCard.hidden) {
          var allBtn = document.querySelector('[data-studio-cat="all"]');
          if (allBtn) allBtn.click();
        }
        jumpPills.forEach(function (p) {
          p.classList.toggle("is-active", p === pill);
          p.setAttribute("aria-current", p === pill ? "true" : "false");
        });
        targetCard.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth", block: "start" });
        var cvs = targetCard.querySelector("canvas[data-pbr-scene]");
        if (cvs && cvs.id && window.OBP3D_PBR && typeof window.OBP3D_PBR.loadSlotById === "function") {
          window.OBP3D_PBR.loadSlotById(cvs.id);
        }
      });
    });
  }

  /* 3. WAI-ARIA APG 3-Tab Card Inspector (Simulate / CAD View / Parts & BOM) */
  function initWorkbenchInspectorTabs() {
    var tablists = Array.prototype.slice.call(document.querySelectorAll("[data-wb-tablist]"));
    tablists.forEach(function (tl) {
      var tabs = Array.prototype.slice.call(tl.querySelectorAll('[role="tab"]'));
      if (!tabs.length) return;
      var activateTab = function (tab, moveFocus) {
        var card = tl.closest(".studio-3d-card, .studio-3d-fs-inspector");
        if (!card) return;
        tabs.forEach(function (t) {
          var on = t === tab;
          t.classList.toggle("is-active", on);
          t.setAttribute("aria-selected", on ? "true" : "false");
          t.tabIndex = on ? 0 : -1;
          var panelId = t.getAttribute("aria-controls");
          var panel = panelId ? byId(panelId) : null;
          if (panel) panel.hidden = !on;
        });
        if (moveFocus && typeof tab.focus === "function") tab.focus();
      };
      tabs.forEach(function (tab, idx) {
        tab.addEventListener("click", function () { activateTab(tab, false); });
        tab.addEventListener("keydown", function (ev) {
          var nextIdx = -1;
          if (ev.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
          else if (ev.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
          else if (ev.key === "Home") nextIdx = 0;
          else if (ev.key === "End") nextIdx = tabs.length - 1;
          if (nextIdx !== -1) {
            ev.preventDefault();
            activateTab(tabs[nextIdx], true);
          }
        });
      });
    });
  }

  /* 4. Interactive GPU Exploded 3D OT-IT Stack + Live L0->L4 Survey Scan */
  function renderIso3DInspector() {
    var ins = byId("iso3d-inspector");
    var gauges = byId("instrument-gauges");
    var layers = Array.prototype.slice.call(document.querySelectorAll(".iso3d-layer"));
    var data = ISO3D_LAYERS[activeIsoIdx] || ISO3D_LAYERS[1];
    var isId = lang() === "id";

    layers.forEach(function (el, idx) {
      var on = idx === activeIsoIdx;
      el.classList.toggle("is-selected", on);
      el.classList.toggle("is-survey-active", Boolean(isoSurveyTimer && on));
      el.setAttribute("aria-pressed", on ? "true" : "false");
    });

    if (ins) {
      while (ins.firstChild) ins.removeChild(ins.firstChild);
      var k = document.createElement("span");
      k.className = "studio-3d-kicker";
      k.style.marginBottom = "0";
      k.textContent = isId && data.tag_id ? data.tag_id : data.tag;
      var h = document.createElement("h3");
      h.textContent = isId ? data.name_id : data.name_en;
      var p1 = document.createElement("p");
      p1.textContent = (isId ? "Protokol / Mekanisme: " : "Protocol / Mechanics: ") + (isId ? data.proto_id : data.proto_en);
      var p2 = document.createElement("p");
      p2.textContent = (isId ? "Bukti Terverifikasi: " : "Verified Proof: ") + (isId ? data.proof_id : data.proof_en);
      ins.appendChild(k);
      ins.appendChild(h);
      ins.appendChild(p1);
      ins.appendChild(p2);
    }

    if (gauges) {
      while (gauges.firstChild) gauges.removeChild(gauges.firstChild);
      data.dials.forEach(function (d) {
        var card = document.createElement("div");
        card.className = "instrument-dial";
        var ns = "http://www.w3.org/2000/svg";
        var svg = document.createElementNS(ns, "svg");
        svg.setAttribute("viewBox", "0 0 60 36");
        svg.setAttribute("aria-hidden", "true");
        var arc = document.createElementNS(ns, "path");
        arc.setAttribute("d", "M 8 30 A 22 22 0 0 1 52 30");
        arc.setAttribute("fill", "none");
        arc.setAttribute("stroke", "#2A3744");
        arc.setAttribute("stroke-width", "4");
        arc.setAttribute("stroke-linecap", "round");
        var activeArc = document.createElementNS(ns, "path");
        activeArc.setAttribute("d", "M 8 30 A 22 22 0 0 1 52 30");
        activeArc.setAttribute("fill", "none");
        activeArc.setAttribute("stroke", "#5EEAD4");
        activeArc.setAttribute("stroke-width", "4");
        activeArc.setAttribute("stroke-dasharray", "70");
        activeArc.setAttribute("stroke-dashoffset", String(Math.max(10, Math.min(58, 35 - Math.round(d.angle / 2)))));
        activeArc.setAttribute("stroke-linecap", "round");
        var rad = ((d.angle - 90) * Math.PI) / 180;
        var nx = 30 + Math.cos(rad) * 16;
        var ny = 30 + Math.sin(rad) * 16;
        var needle = document.createElementNS(ns, "line");
        needle.setAttribute("x1", "30");
        needle.setAttribute("y1", "30");
        needle.setAttribute("x2", nx.toFixed(1));
        needle.setAttribute("y2", ny.toFixed(1));
        needle.setAttribute("stroke", "#FDE68A");
        needle.setAttribute("stroke-width", "2.2");
        needle.setAttribute("stroke-linecap", "round");
        var hub = document.createElementNS(ns, "circle");
        hub.setAttribute("cx", "30");
        hub.setAttribute("cy", "30");
        hub.setAttribute("r", "3");
        hub.setAttribute("fill", "#F3F5F7");
        svg.appendChild(arc);
        svg.appendChild(activeArc);
        svg.appendChild(needle);
        svg.appendChild(hub);

        var valEl = document.createElement("span");
        valEl.className = "instrument-dial-val";
        valEl.textContent = d.val;
        var lblEl = document.createElement("span");
        lblEl.className = "instrument-dial-lbl";
        lblEl.textContent = isId ? d.lbl_id : d.lbl_en;
        card.appendChild(svg);
        card.appendChild(valEl);
        card.appendChild(lblEl);
        gauges.appendChild(card);
      });
    }
  }

  function applyIsoTransform() {
    var stack = byId("iso3d-stack");
    if (!stack) return;
    stack.style.setProperty("--iso-spread", isoState.spread + "px");
    stack.style.setProperty("--iso-yaw", isoState.yaw + "deg");
    stack.style.setProperty("--iso-pitch", isoState.pitch + "deg");
    if (byId("iso3d-spread-lbl")) byId("iso3d-spread-lbl").textContent = isoState.spread + " px";
    if (byId("iso3d-yaw-lbl")) byId("iso3d-yaw-lbl").textContent = isoState.yaw + " deg";
    if (byId("iso3d-pitch-lbl")) byId("iso3d-pitch-lbl").textContent = isoState.pitch + " deg";
  }

  function stopIsoSurvey() {
    if (isoSurveyTimer) {
      window.clearTimeout(isoSurveyTimer);
      isoSurveyTimer = null;
    }
    document.querySelectorAll(".iso3d-layer.is-survey-active").forEach(function (el) {
      el.classList.remove("is-survey-active");
    });
    var scanBtn = byId("iso3d-scan-btn");
    if (scanBtn) {
      scanBtn.classList.remove("is-active");
      scanBtn.setAttribute("aria-pressed", "false");
    }
  }

  function initExploded3D() {
    var stackPanel = byId("studio-3d-stack-panel");
    var galPanel = byId("studio-3d-gallery-panel");
    var jumpRail = document.querySelector(".studio-jump-rail");
    var btnGal = byId("studio-mode-gallery");
    var btnStack = byId("studio-mode-stack");

    if (btnGal && btnStack && galPanel && stackPanel) {
      btnGal.addEventListener("click", function () {
        stopIsoSurvey();
        galPanel.hidden = false;
        stackPanel.hidden = true;
        if (jumpRail) jumpRail.hidden = false;
        btnGal.classList.add("is-active");
        btnGal.setAttribute("aria-selected", "true");
        btnStack.classList.remove("is-active");
        btnStack.setAttribute("aria-selected", "false");
        updateJumpRailHeight();
      });
      btnStack.addEventListener("click", function () {
        galPanel.hidden = true;
        stackPanel.hidden = false;
        if (jumpRail) jumpRail.hidden = true;
        btnStack.classList.add("is-active");
        btnStack.setAttribute("aria-selected", "true");
        btnGal.classList.remove("is-active");
        btnGal.setAttribute("aria-selected", "false");
        updateJumpRailHeight();
        applyIsoTransform();
        renderIso3DInspector();
      });
    }

    Array.prototype.slice.call(document.querySelectorAll(".iso3d-layer")).forEach(function (layerEl, idx) {
      layerEl.addEventListener("click", function () {
        stopIsoSurvey();
        activeIsoIdx = idx;
        renderIso3DInspector();
      });
    });

    var isoScanBtn = byId("iso3d-scan-btn");
    if (isoScanBtn) {
      isoScanBtn.addEventListener("click", function () {
        if (isoSurveyTimer) {
          stopIsoSurvey();
          return;
        }
        isoScanBtn.classList.add("is-active");
        isoScanBtn.setAttribute("aria-pressed", "true");
        activeIsoIdx = 0;
        var stepIdx = 0;
        var intervalMs = prefersReduced() ? 220 : 620;
        var scheduleSurveyStep = function () {
          isoSurveyTimer = window.setTimeout(function () {
            stepIdx += 1;
            if (stepIdx >= ISO3D_LAYERS.length) {
              stopIsoSurvey();
              return;
            }
            activeIsoIdx = stepIdx;
            renderIso3DInspector();
            scheduleSurveyStep();
          }, intervalMs);
        };
        scheduleSurveyStep();
        renderIso3DInspector();
      });
    }

    var slSpread = byId("iso3d-spread");
    var slYaw = byId("iso3d-yaw");
    var slPitch = byId("iso3d-pitch");
    var btnReset = byId("iso3d-reset");

    if (slSpread) slSpread.addEventListener("input", function () { isoState.spread = Number(slSpread.value); applyIsoTransform(); });
    if (slYaw) slYaw.addEventListener("input", function () { isoState.yaw = Number(slYaw.value); applyIsoTransform(); });
    if (slPitch) slPitch.addEventListener("input", function () { isoState.pitch = Number(slPitch.value); applyIsoTransform(); });
    if (btnReset) {
      btnReset.addEventListener("click", function () {
        stopIsoSurvey();
        isoState = { spread: 62, yaw: -22, pitch: 58 };
        if (slSpread) slSpread.value = "62";
        if (slYaw) slYaw.value = "-22";
        if (slPitch) slPitch.value = "58";
        applyIsoTransform();
      });
    }

    var vp = byId("iso3d-viewport");
    if (vp) {
      var dragging = false;
      var lastX = 0;
      var lastY = 0;
      vp.addEventListener("pointerdown", function (ev) {
        if (ev.target && ev.target.closest && ev.target.closest(".iso3d-layer, button")) return;
        dragging = true;
        lastX = ev.clientX;
        lastY = ev.clientY;
      });
      window.addEventListener("pointermove", function (ev) {
        if (!dragging) return;
        isoState.yaw = Math.max(-75, Math.min(25, isoState.yaw + (ev.clientX - lastX) * 0.35));
        isoState.pitch = Math.max(28, Math.min(72, isoState.pitch - (ev.clientY - lastY) * 0.25));
        lastX = ev.clientX;
        lastY = ev.clientY;
        if (slYaw) slYaw.value = String(Math.round(isoState.yaw));
        if (slPitch) slPitch.value = String(Math.round(isoState.pitch));
        applyIsoTransform();
      });
      window.addEventListener("pointerup", function () { dragging = false; });
    }

    applyIsoTransform();
    renderIso3DInspector();
  }

  /* 5. Click-to-Zoom & Pan Evidence Lightbox */
  var lbZoom = 1, lbPanX = 0, lbPanY = 0, lbLastFocus = null;

  function syncLbView() {
    var img = byId("mockup-lb-img"), st = img && img.parentElement, z = byId("mockup-lb-zoom");
    if (img) {
      img.style.setProperty("--lb-scale", String(lbZoom));
      img.style.setProperty("--lb-x", lbPanX + "px");
      img.style.setProperty("--lb-y", lbPanY + "px");
    }
    if (st) st.classList.toggle("is-zoomed", lbZoom > 1);
    if (z) {
      z.setAttribute("aria-pressed", lbZoom > 1 ? "true" : "false");
      z.textContent = lbZoom > 1 ? "Reset 1x" : (lang() === "id" ? "Perbesar 2x" : "Zoom 2x");
    }
  }

  function resetLbView() { lbZoom = 1; lbPanX = 0; lbPanY = 0; syncLbView(); }

  function renderLightbox() {
    var root = (document.body && document.body.getAttribute("data-root")) || "";
    var item = MOCKUP_CATALOG[lightboxIdx] || MOCKUP_CATALOG[0], isId = lang() === "id";
    if (byId("mockup-lb-img")) {
      byId("mockup-lb-img").src = root + withVer(item.img);
      byId("mockup-lb-img").alt = isId ? item.title_id : item.title_en;
    }
    if (byId("mockup-lb-title")) byId("mockup-lb-title").textContent = isId ? item.title_id : item.title_en;
    if (byId("mockup-lb-spec")) byId("mockup-lb-spec").textContent = isId ? item.spec_id : item.spec_en;
    if (byId("mockup-lb-count")) byId("mockup-lb-count").textContent = (lightboxIdx + 1) + " / " + MOCKUP_CATALOG.length;
    if (byId("mockup-lb-cta")) {
      byId("mockup-lb-cta").href = root + item.href;
      byId("mockup-lb-cta").textContent = isId ? item.cta_id : item.cta_en;
    }
    resetLbView();
  }

  function initLightbox() {
    var dlg = byId("mockup-lightbox");
    if (!dlg) return;
    var lbImg = byId("mockup-lb-img"), lbStage = lbImg && lbImg.parentElement;
    var bar = dlg.querySelector(".deck-controls"), closeBtn = byId("mockup-lb-close");
    var toggleZoom = function () { lbZoom = lbZoom > 1 ? 1 : 2; if (lbZoom === 1) { lbPanX = 0; lbPanY = 0; } syncLbView(); };
    var closeLb = function () {
      resetLbView();
      if (typeof dlg.close === "function" && dlg.open) dlg.close(); else dlg.removeAttribute("open");
      var f = lbLastFocus;
      lbLastFocus = null;
      if (f && typeof f.focus === "function") f.focus();
    };
    var cycleLb = function (d) { lightboxIdx = (lightboxIdx + d + MOCKUP_CATALOG.length) % MOCKUP_CATALOG.length; renderLightbox(); };

    var zBtn = byId("mockup-lb-zoom");
    if (!zBtn && bar) {
      zBtn = document.createElement("button");
      zBtn.type = "button"; zBtn.id = "mockup-lb-zoom"; zBtn.className = "hdr-btn";
      zBtn.setAttribute("aria-pressed", "false");
      zBtn.textContent = lang() === "id" ? "Perbesar 2x" : "Zoom 2x";
      if (closeBtn && closeBtn.parentNode === bar) bar.insertBefore(zBtn, closeBtn); else bar.appendChild(zBtn);
    }
    if (zBtn) zBtn.addEventListener("click", toggleZoom);

    if (lbStage) {
      lbStage.setAttribute("tabindex", "0");
      lbStage.setAttribute("aria-label", "Evidence viewport: click to zoom 2x, drag or arrow keys to pan");
      var drag = false, moved = false, sx = 0, sy = 0;
      var pan = function (dx, dy) {
        lbPanX = Math.max(-220, Math.min(220, lbPanX + dx));
        lbPanY = Math.max(-180, Math.min(180, lbPanY + dy));
        syncLbView();
      };
      lbStage.addEventListener("pointerdown", function (ev) {
        if (lbZoom <= 1) return;
        drag = true; moved = false; sx = ev.clientX; sy = ev.clientY; lbStage.classList.add("is-panning");
      });
      window.addEventListener("pointermove", function (ev) {
        if (!drag) return;
        var dx = ev.clientX - sx, dy = ev.clientY - sy;
        if (Math.abs(dx) > 3 || Math.abs(dy) > 3) moved = true;
        sx = ev.clientX; sy = ev.clientY; pan(dx, dy);
      });
      window.addEventListener("pointerup", function () { if (drag) { drag = false; lbStage.classList.remove("is-panning"); } });
      if (lbImg) lbImg.addEventListener("click", function () { if (moved) { moved = false; return; } toggleZoom(); });
    }

    Array.prototype.slice.call(document.querySelectorAll("[data-open-lightbox]")).forEach(function (btn) {
      btn.addEventListener("click", function () {
        lbLastFocus = document.activeElement;
        var key = btn.getAttribute("data-open-lightbox");
        var found = MOCKUP_CATALOG.findIndex(function (m) { return m.id === key; });
        lightboxIdx = Math.max(found, 0);
        renderLightbox();
        if (typeof dlg.showModal === "function" && !dlg.open) dlg.showModal(); else dlg.setAttribute("open", "open");
        if (closeBtn) closeBtn.focus();
      });
    });

    if (byId("mockup-lb-prev")) byId("mockup-lb-prev").addEventListener("click", function () { cycleLb(-1); });
    if (byId("mockup-lb-next")) byId("mockup-lb-next").addEventListener("click", function () { cycleLb(1); });
    if (closeBtn) closeBtn.addEventListener("click", closeLb);
    dlg.addEventListener("click", function (ev) { if (ev.target === dlg) closeLb(); });
    dlg.addEventListener("close", function () {
      resetLbView();
      var f = lbLastFocus;
      lbLastFocus = null;
      if (f && typeof f.focus === "function") f.focus();
    });
    dlg.addEventListener("cancel", function (ev) { ev.preventDefault(); closeLb(); });
    dlg.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") { ev.preventDefault(); closeLb(); return; }
      var panMap = { ArrowLeft: [36, 0], ArrowRight: [-36, 0], ArrowUp: [0, 36], ArrowDown: [0, -36] };
      if (lbZoom > 1 && document.activeElement === lbStage && panMap[ev.key]) {
        ev.preventDefault();
        var d = panMap[ev.key];
        lbPanX = Math.max(-220, Math.min(220, lbPanX + d[0]));
        lbPanY = Math.max(-180, Math.min(180, lbPanY + d[1]));
        syncLbView();
        return;
      }
      if (ev.key === "ArrowLeft") { ev.preventDefault(); cycleLb(-1); }
      else if (ev.key === "ArrowRight") { ev.preventDefault(); cycleLb(1); }
    });
  }

  /* 6. /twin/ KKN Site Map Preview Toggle */
  function initTwin3DControls() {
    var btnDiorama = byId("twin-view-3d-mockup");
    var dioramaCard = byId("twin-studio-diorama-box");
    if (btnDiorama && dioramaCard) {
      btnDiorama.addEventListener("click", function () {
        var show = dioramaCard.hidden;
        dioramaCard.hidden = !show;
        btnDiorama.setAttribute("aria-pressed", show ? "true" : "false");
        btnDiorama.classList.toggle("is-active", show);
      });
    }
  }

  /* 7. Project Case Study Split 3D + Schematic Toggle & Photo-to-3D Dissection Focus Pins (5 Verified Projects) */
  function initProjectSplitAndDissection() {
    var splitBtn = byId("trimodal-split-btn");
    var stage = document.querySelector("[data-trimodal-stage]");
    if (splitBtn && stage) {
      var exitSplitMode = function () {
        if (!stage.classList.contains("is-split-3d-schematic")) return;
        stage.classList.remove("is-split-3d-schematic");
        splitBtn.classList.remove("is-active");
        splitBtn.setAttribute("aria-pressed", "false");
      };
      splitBtn.addEventListener("click", function () {
        var on = stage.classList.toggle("is-split-3d-schematic");
        splitBtn.classList.toggle("is-active", on);
        splitBtn.setAttribute("aria-pressed", on ? "true" : "false");
        var p3d = byId("panel-view-3d");
        var ppin = byId("panel-view-pinout");
        var pph = byId("panel-view-photo");
        if (on) {
          if (p3d) p3d.hidden = false;
          if (ppin) ppin.hidden = false;
          if (pph) pph.hidden = true;
          if (window.OBP3D_PBR && typeof window.OBP3D_PBR.loadSlotById === "function") {
            window.OBP3D_PBR.loadSlotById("project-pbr-canvas");
          }
          try { window.dispatchEvent(new CustomEvent("obp:hydrate-pinout")); } catch (_e) {}
        } else {
          var tab3d = byId("tab-view-3d");
          if (tab3d) tab3d.click();
        }
      });
      stage.querySelectorAll("[data-trimodal-tab]").forEach(function (tab) {
        tab.addEventListener("click", exitSplitMode);
      });
    }

    var pinPartMapsByProject = {
      "motor-scada": {
        pm2230: "scada_lv_bay",
        ct300: "ct_metsect5ma030_bank",
        contactor: "contactor_fuji_scn2",
        esp32: "esp32_core1_ot_led",
        opto: "el817_5kv_barrier",
      },
      "kkn-rth-cingkrang-solar": {
        pv_array: "lamps_all",
        ldr_ctrl: "ldr_twilight_sensors",
        zone_panggung: "zone_panggung",
        zone_parkir: "zone_parkir",
        zone_taman: "zone_taman",
        panggung: "zone_panggung",
        kkn_panggung: "zone_panggung",
        stage: "zone_panggung",
        taman: "zone_taman",
        kkn_taman: "zone_taman",
        garden: "zone_taman",
        parkir: "zone_parkir",
        kkn_parkir: "zone_parkir",
        parking: "zone_parkir",
        solar_pv: "lamps_all",
        kkn_lamps: "lamps_all",
        kkn_solar_pv: "lamps_all",
        led_luminaire: "led_lamps_all",
        kkn_led: "led_lamps_all",
        ldr: "ldr_twilight_sensors",
        kkn_ldr: "ldr_twilight_sensors",
        battery_ctrl: "ip65_battery_controllers",
        kkn_battery: "ip65_battery_controllers",
        kkn_ip65: "ip65_battery_controllers",
      },
      "solar-paddy-telemetry": {
        solar_sla: "solar_pv_array",
        uno_power: "uno_sim7000e_power_bay",
        fc28_tcs: "fc28_tcs3200_soil_pod",
        solar_array: "solar_pv_array",
        paddy_pv: "solar_pv_array",
        paddy_solar: "solar_pv_array",
        mast_22m: "galvanized_mast_22m",
        paddy_mast: "galvanized_mast_22m",
        uno_bay: "uno_sim7000e_power_bay",
        paddy_uno: "uno_sim7000e_power_bay",
        paddy_box: "uno_sim7000e_power_bay",
        sim7000e: "sim7000e_rf_uplink",
        paddy_lte: "sim7000e_rf_uplink",
        rf_antenna: "sim7000e_rf_uplink",
        microsd: "microsd_spi_logger",
        paddy_sd: "microsd_spi_logger",
        pwm_scc: "pwm_scc_xl4015_rail",
        paddy_scc: "pwm_scc_xl4015_rail",
        paddy_power: "pwm_scc_xl4015_rail",
        fc28_probe: "fc28_tcs3200_soil_pod",
        paddy_soil: "fc28_tcs3200_soil_pod",
        paddy_fc28: "fc28_tcs3200_soil_pod",
        tcs3200: "tcs3200_optical_emitter",
        paddy_tcs3200: "tcs3200_optical_emitter",
      },
      "forest-fire-ews": {
        sensors: "sensor_fusion_cluster",
        buzzer: "active_piezo_buzzer",
        ir_flame: "ir_flame_sensor_g34",
        fire_ir: "ir_flame_sensor_g34",
        flame_sensor: "ir_flame_sensor_g34",
        mq135: "mq135_gas_sensor_g32",
        fire_mq135: "mq135_gas_sensor_g32",
        gas_sensor: "mq135_gas_sensor_g32",
        dht11: "dht11_temp_sensor_g13",
        fire_dht11: "dht11_temp_sensor_g13",
        temp_sensor: "dht11_temp_sensor_g13",
        esp32_oled: "esp32_oled_revb_pcb",
        fire_esp32: "esp32_oled_revb_pcb",
        fire_oled: "esp32_oled_revb_pcb",
        ssd1306: "esp32_oled_revb_pcb",
        piezo_buzzer: "active_piezo_buzzer",
        fire_buzzer: "active_piezo_buzzer",
        stage_leds: "led_stage2_bahaya",
        fire_leds: "led_stage2_bahaya",
        adc_divider: "revb_adc_divider_10k18k",
        fire_divider: "revb_adc_divider_10k18k",
        ip65_shell: "enclosure_ip65_shell",
        fire_enclosure: "enclosure_ip65_shell",
      },
      "enterprise-cost-governance": {
        acid_cost: "acid_base_dais",
        occ_etag: "http_304_etag_ring",
        sha256_vault: "sha256_audit_vault",
        gov_vault: "sha256_audit_vault",
        gov_sha256: "sha256_audit_vault",
        sod_rbac: "sod_div_engineering",
        gov_eng: "sod_div_engineering",
        gov_sod: "sod_div_engineering",
        div_procurement: "sod_div_procurement",
        gov_proc: "sod_div_procurement",
        div_finance: "sod_div_finance",
        gov_fin: "sod_div_finance",
        occ_409: "occ_409_guard_gate",
        gov_occ: "occ_409_guard_gate",
        lock_422: "approved_422_lock_clamp",
        gov_lock: "approved_422_lock_clamp",
        etag_304: "http_304_etag_ring",
        gov_etag: "http_304_etag_ring",
        kms_hsm: "sha256_hash_core_revb",
        gov_kms: "sha256_hash_core_revb",
      },
    };
    var flatPinPartMap = {};
    Object.keys(pinPartMapsByProject).forEach(function (projKey) {
      var m = pinPartMapsByProject[projKey];
      Object.keys(m).forEach(function (k) { flatPinPartMap[k] = m[k]; });
    });

    var dissectionSections = Array.prototype.slice.call(
      document.querySelectorAll("#panel-dissection-case, .panel-dissection[data-dissection-project], .panel-dissection")
    );
    var seenSec = [];
    dissectionSections.forEach(function (sec) {
      if (!sec || seenSec.indexOf(sec) !== -1) return;
      seenSec.push(sec);
      var projSlug = sec.getAttribute("data-dissection-project") || "";
      var projMap = (projSlug && pinPartMapsByProject[projSlug]) || flatPinPartMap;
      var slotId = sec.getAttribute("data-dissection-slot") || "project-pbr-canvas";
      sec.querySelectorAll("[data-panel-pin]").forEach(function (btn) {
        if (btn.dataset.pbrDissectBound === "1") return;
        btn.dataset.pbrDissectBound = "1";
        btn.addEventListener("click", function () {
          // Avoid duplicate obp:3d-focus-node dispatch when digital-twin-sim.js [data-focus-node] delegate is active
          if (btn.hasAttribute("data-focus-node") && document.documentElement.dataset.obpFocusBound === "1") return;
          var key = btn.getAttribute("data-panel-pin") || "";
          var explicitPart = btn.getAttribute("data-focus-node") || btn.getAttribute("data-focus-part") || btn.getAttribute("data-panel-part") || "";
          var targetSlot = btn.getAttribute("data-focus-slot") || slotId;
          var pid = explicitPart || projMap[key] || flatPinPartMap[key] || key;
          if (!pid) return;
          try {
            window.dispatchEvent(new CustomEvent("obp:3d-focus-node", {
              detail: { slotId: targetSlot, partId: pid, source: "panel_dissection" },
            }));
          } catch (_e) {}
        });
      });
    });
  }

  /* 8. BOM Part Category Filter Pills on .pbr-part-chips (DCV-045, zero innerHTML) */
  var BOM_CATS = [
    { id: "all", en: "All", idLbl: "Semua" },
    { id: "power", en: "Power", idLbl: "Daya" },
    { id: "control", en: "Control", idLbl: "Kontrol" },
    { id: "sensor", en: "Sensor", idLbl: "Sensor" },
    { id: "enclosure", en: "Enclosure", idLbl: "Enklosur" }
  ];
  var bomFilterEntries = [];

  function classifyBomPart(btn) {
    if (!btn) return "control";
    var partId = String(btn.getAttribute("data-part-id") || "").toLowerCase();
    var text = String(btn.textContent || "").toLowerCase();
    var hay = partId + " " + text;

    var iec = /\[-([a-z]{1,2})\d*/i.exec(text);
    var code = iec ? iec[1].toLowerCase() : "";
    if (code === "b" || code === "bt") return "sensor";
    if (code === "m" || code === "t" || code === "g" || code === "q" || code === "f" || code === "w" || code === "r" || code === "e") return "power";
    if (code === "u" || code === "x") return "enclosure";
    if (code === "k" || code === "a" || code === "s" || code === "p" || code === "h") return "control";

    if (/enclos|housing|cabinet|shell|ip65|frame|base|mast|pole|dais|rack|box|door|deck|panel_door|polycarb|cover|gantry|tank|tray|pipe|site_base|zone_|vault/.test(hay)) return "enclosure";
    if (/sensor|probe|pt100|rtd|dht|mq135|flame|ldr|fc28|tcs3200|hcsr04|hc_sr04|sonar|ultrasonic|tcrt|sw420|ct_|photoelectric|i02|pm2230|meter/.test(hay)) return "sensor";
    if (/motor|stator|rotor|trafo|solar|pv|battery|sla|scc|xl4015|psu|power|mcb|fco|arrester|la_|wire|busbar|jumper|feeder|sutm|heater|pump|nozzle|solenoid|conveyor|q00|q01|q04|q06|led_|lamp|cone|buzzer|piezo|stack_light|24v|220v|380v|20kv|breaker|pmt|lbs|contactor|scn2|sc-n2/.test(hay)) return "power";
    return "control";
  }

  function renderBomFilterEntry(entry) {
    if (!entry || !entry.wrap || !entry.bar) return;
    var chips = Array.prototype.slice.call(entry.wrap.querySelectorAll(".pbr-part-chip"));
    if (chips.length < 4) {
      entry.bar.hidden = true;
      chips.forEach(function (ch) { ch.hidden = false; });
      return;
    }
    var counts = { all: chips.length, power: 0, control: 0, sensor: 0, enclosure: 0 };
    chips.forEach(function (ch) {
      var cat = classifyBomPart(ch);
      ch.setAttribute("data-bom-cat", cat);
      counts[cat] = (counts[cat] || 0) + 1;
    });
    if (entry.active !== "all" && !counts[entry.active]) {
      entry.active = "all";
    }
    chips.forEach(function (ch) {
      var match = entry.active === "all" || ch.getAttribute("data-bom-cat") === entry.active;
      ch.hidden = !match;
    });

    var isId = lang() === "id";
    entry.bar.setAttribute("aria-label", isId ? "Filter kategori komponen BOM" : "Filter BOM part categories");
    while (entry.bar.firstChild) entry.bar.removeChild(entry.bar.firstChild);
    BOM_CATS.forEach(function (catDef) {
      var n = counts[catDef.id] || 0;
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "webgl-ctrl-btn pbr-bom-filter-btn" + (entry.active === catDef.id ? " is-active" : "");
      btn.setAttribute("data-bom-filter", catDef.id);
      btn.setAttribute("aria-pressed", entry.active === catDef.id ? "true" : "false");
      if (catDef.id !== "all" && n === 0) btn.disabled = true;
      btn.textContent = (isId ? catDef.idLbl : catDef.en) + " (" + n + ")";
      btn.addEventListener("click", function () {
        if (btn.disabled) return;
        entry.active = catDef.id;
        renderBomFilterEntry(entry);
      });
      entry.bar.appendChild(btn);
    });
    entry.bar.hidden = false;
  }

  function initBomPartFilters() {
    var wraps = Array.prototype.slice.call(document.querySelectorAll(".pbr-part-chips"));
    wraps.forEach(function (wrap) {
      if (!wrap || wrap.dataset.bomFilterBound === "1") return;
      wrap.dataset.bomFilterBound = "1";
      var bar = document.createElement("div");
      bar.className = "pbr-bom-filter-bar";
      bar.setAttribute("role", "group");
      bar.hidden = true;
      if (wrap.parentNode) wrap.parentNode.insertBefore(bar, wrap);
      var entry = { wrap: wrap, bar: bar, active: "all" };
      bomFilterEntries.push(entry);
      renderBomFilterEntry(entry);
      if (typeof MutationObserver === "function") {
        new MutationObserver(function () {
          renderBomFilterEntry(entry);
        }).observe(wrap, { childList: true });
      }
    });
  }

  function sync3DStudioLanguage() {
    var isId = lang() === "id";
    renderIso3DInspector();
    bomFilterEntries.forEach(renderBomFilterEntry);
    var dlg = byId("mockup-lightbox");
    if (dlg && dlg.open) renderLightbox();
    var lightBtn = document.querySelector("[data-pbr-lighting]");
    var lightMode = (lightBtn && lightBtn.getAttribute("data-lighting-mode")) || "studio_pbr";
    if (lightMode !== "daylight_5600k" && lightMode !== "technical_cad") lightMode = "studio_pbr";
    var lightShort = lightMode === "daylight_5600k"
      ? (isId ? "Siang 5600 K" : "Daylight 5600 K")
      : (lightMode === "technical_cad" ? (isId ? "CAD Teknis" : "Technical CAD") : "Studio PBR");
    var lightBtnTxt = (isId ? "Cahaya: " : "Light: ") + lightShort;
    document.querySelectorAll("[data-pbr-lighting]").forEach(function (lb) {
      lb.setAttribute("data-lighting-mode", lightMode);
      lb.setAttribute("aria-pressed", lightMode !== "studio_pbr" ? "true" : "false");
      lb.classList.toggle("is-active", lightMode !== "studio_pbr");
      lb.textContent = lightBtnTxt;
    });
    var statusEl = byId("studio-status-pill");
    if (statusEl) {
      var isNeutral = Boolean(document.querySelector('[data-pbr-tone][aria-pressed="true"]'));
      var toneLbl = isNeutral ? (isId ? "PBR Netral" : "PBR Neutral") : "AgX";
      statusEl.textContent = isId
        ? ("10/10 Model CAD · " + toneLbl + " · " + lightShort + " · Klik Komponen / Seret Orbit")
        : ("10/10 CAD Models · " + toneLbl + " · " + lightShort + " · Click Part / Drag Orbit");
    }
    var grid = byId("studio-3d-gallery-panel");
    var layoutBtn = byId("studio-layout-toggle");
    if (grid && layoutBtn) {
      var isGrid = grid.classList.contains("is-grid-2col");
      layoutBtn.textContent = isGrid
        ? (isId ? "Tata Letak: Grid 2-Kolom" : "Layout: 2-Col Grid")
        : (isId ? "Tata Letak: Meja Kerja" : "Layout: Workbench");
    }
    document.querySelectorAll("#studio-tone-toggle, [data-pbr-tone]").forEach(function (tb) {
      var isNeutral = tb.getAttribute("aria-pressed") === "true";
      tb.textContent = isNeutral
        ? (isId ? "Tone: PBR Netral" : "Tone: PBR Neutral")
        : "Tone: AgX";
    });
    document.querySelectorAll("[data-pbr-export]").forEach(function (eb) {
      eb.textContent = isId ? "Ekspor PNG" : "Export PNG";
    });
    document.querySelectorAll('label[for$="-sec"]').forEach(function (lbl) {
      lbl.textContent = isId ? "Potongan" : "Section Cut";
    });
    document.querySelectorAll("[data-pbr-section-axis]").forEach(function (axBtn) {
      var curTxt = String(axBtn.textContent || "Axis X").trim();
      var axChar = curTxt.slice(-1).toUpperCase();
      if (axChar !== "X" && axChar !== "Y" && axChar !== "Z") axChar = "X";
      axBtn.textContent = (isId ? "Sumbu " : "Axis ") + axChar;
    });
    document.querySelectorAll("[data-pbr-ortho]").forEach(function (ob) {
      var isOrtho = ob.getAttribute("aria-pressed") === "true";
      ob.textContent = isOrtho ? (isId ? "Orto" : "Ortho") : "Persp";
    });
    document.querySelectorAll("[data-pbr-labels]").forEach(function (lb) {
      var curL = String(lb.textContent || "").toLowerCase();
      if (curL.indexOf("off") !== -1 || curL.indexOf("mati") !== -1) {
        lb.textContent = isId ? "Label: Mati" : "Labels: Off";
      } else if (curL.indexOf("select") !== -1 || curL.indexOf("terpilih") !== -1) {
        lb.textContent = isId ? "Label: Terpilih" : "Labels: Selected";
      } else {
        lb.textContent = isId ? "Label: Otomatis" : "Labels: Auto";
      }
    });
    var camLblMap = {
      front: isId ? "DEPAN" : "FRONT",
      top: isId ? "ATAS" : "TOP",
      side: isId ? "SAMPING" : "SIDE",
    };
    document.querySelectorAll("[data-pbr-cam]").forEach(function (cb) {
      var preset = cb.getAttribute("data-pbr-cam");
      if (camLblMap[preset]) cb.textContent = camLblMap[preset];
    });
    updateJumpRailHeight();
  }

  window.addEventListener("obp:langchange", sync3DStudioLanguage);
  window.addEventListener("pagehide", stopIsoSurvey);

  initCanvasScanSweep();
  initWorkbenchLayoutAndJumpRail();
  initWorkbenchInspectorTabs();
  initBomPartFilters();
  initExploded3D();
  initLightbox();
  initTwin3DControls();
  initProjectSplitAndDissection();
  sync3DStudioLanguage();
})();
