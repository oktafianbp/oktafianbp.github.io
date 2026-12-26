/* Oktafian Bayu Prakosa - 3D Studio Hover Reveal, Optical Scan, 3D Gauges, Exploded OT-IT Stack & Evidence Lightbox */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  var lang = function () { return (document.documentElement.lang === "id" || (window.OBP_GET_LANG && window.OBP_GET_LANG() === "id")) ? "id" : "en"; };
  var prefersReduced = function () {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  };
  var isCoarsePointer = function () {
    return window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
  };

  var MOCKUP_CATALOG = [
    {
      id: "motor",
      img: "assets/media/motor_rs485.webp",
      title_en: "15 kW Motor Protection Bench (PT INKA (Persero))",
      title_id: "Bench Proteksi Motor 15 kW (PT INKA (Persero))",
      spec_en: "PM2230 RS-485 · 3x 300/5 A CT · Trip 29.49 A · DOL Debounce 7.0 s · Core 0 HMI < 10 ms",
      spec_id: "PM2230 RS-485 · 3x CT 300/5 A · Trip 29,49 A · Debounce DOL 7,0 s · HMI Core 0 < 10 ms",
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
      img: "assets/diagrams/saidi_comparison_2024.svg?v=20261226",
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
      img: "assets/diagrams/milk_filling_timing_diagram.svg?v=20261226",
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
      img: "assets/diagrams/pinout_08_hydroponic_telemetry.svg?v=20261226",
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
      img: "assets/diagrams/pinout_09_smart_parking.svg?v=20261226",
      title_en: "Dual-Controller Smart Parking Occupancy & Thermal Monitor",
      title_id: "Monitor Okupansi & Keamanan Termal Parkir Cerdas Dual-MCU",
      spec_en: "Arduino Uno + ESP8266 9,600 bps UART · TCRT5000 100.00% Sep (Sim) · LDR + SW-420 + DHT22",
      spec_id: "Arduino Uno + ESP8266 UART 9.600 bps · Pemisahan TCRT5000 100,00% (Sim) · LDR + SW-420 + DHT22",
      href: "projects/smart-parking-telemetry/",
      cta_en: "Open Smart Parking Study ->",
      cta_id: "Buka Studi Parkir Cerdas ->",
    },
  ];

  var ISO3D_LAYERS = [
    {
      id: 0,
      tag: "L0 · FIELD OT",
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
      name_en: "Cloudflare Edge, WASM & Colab",
      name_id: "Cloudflare Edge, WASM & Google Colab",
      sub: "13 Edge APIs · 5 MCP Tools · 9 Labs",
      proto_en: "Stateless JSON-RPC 2.0 Remote MCP Server + 2 in-browser Pyodide WASM labs",
      proto_id: "Server Remote MCP JSON-RPC 2.0 stateless + 2 laboratorium Pyodide WASM di browser",
      proof_en: "32-package CycloneDX 1.6 SBOM (0 CVEs) & dual-origin GitHub Pages + CF mirror",
      proof_id: "SBOM CycloneDX 1.6 32 paket (0 CVE) + mirror dual-origin GitHub Pages & CF",
      dials: [
        { lbl_en: "Edge Endpoints", lbl_id: "API Edge", val: "13 Live", angle: 36 },
        { lbl_en: "MCP Tools", lbl_id: "Alat MCP", val: "5 Tools", angle: 18 },
        { lbl_en: "Known CVEs", lbl_id: "CVE Aktif", val: "0 CVEs", angle: -44 },
      ],
    },
  ];

  var _studioMode = "gallery";
  var activeIsoIdx = 1;
  var isoState = { spread: 62, yaw: -22, pitch: 58 };
  var lightboxIdx = 0;

  /* 1. Feathered Radial X-Ray Ink-on-Hover + GPU 3D Card Tilt (Single-Clock rAF) */
  function initSpecRevealAndTilt() {
    var mediaBoxes = Array.prototype.slice.call(document.querySelectorAll(".studio-3d-media"));
    var states = mediaBoxes.map(function (box) {
      var card = box.closest(".studio-3d-card, .project-3d-plate");
      return {
        box: box,
        card: card,
        isHovering: false,
        targetX: -260,
        targetY: -260,
        curX: -260,
        curY: -260,
        rx: 0,
        ry: 0,
        targetRx: 0,
        targetRy: 0,
      };
    });

    var hud = byId("scan-hud-readout");
    var rafRunning = false;

    function tick() {
      var keepGoing = false;
      states.forEach(function (s) {
        s.curX += (s.targetX - s.curX) * 0.2;
        s.curY += (s.targetY - s.curY) * 0.2;
        s.rx += (s.targetRx - s.rx) * 0.18;
        s.ry += (s.targetRy - s.ry) * 0.18;

        s.box.style.setProperty("--ink-x", s.curX.toFixed(1) + "px");
        s.box.style.setProperty("--ink-y", s.curY.toFixed(1) + "px");
        if (s.card && !prefersReduced() && !isCoarsePointer() && s.card.classList.contains("tilt-3d-card") && !s.card.classList.contains("studio-3d-card")) {
          s.card.style.setProperty("--rx", s.rx.toFixed(2) + "deg");
          s.card.style.setProperty("--ry", s.ry.toFixed(2) + "deg");
        }
        if (
          Math.abs(s.targetX - s.curX) > 0.4 ||
          Math.abs(s.targetY - s.curY) > 0.4 ||
          Math.abs(s.targetRx - s.rx) > 0.05 ||
          Math.abs(s.targetRy - s.ry) > 0.05
        ) {
          keepGoing = true;
        }
      });
      if (keepGoing) {
        window.requestAnimationFrame(tick);
      } else {
        rafRunning = false;
      }
    }

    function ensureTick() {
      if (!rafRunning) {
        rafRunning = true;
        window.requestAnimationFrame(tick);
      }
    }

    states.forEach(function (s) {
      s.box.addEventListener("pointermove", function (ev) {
        if (ev.pointerType === "touch") return;
        var rect = s.box.getBoundingClientRect();
        var x = ev.clientX - rect.left;
        var y = ev.clientY - rect.top;
        s.targetX = x;
        s.targetY = y;
        if (!s.isHovering) {
          s.curX = x;
          s.curY = y;
          s.isHovering = true;
          s.box.classList.add("is-ink-active");
        }
        if (!prefersReduced() && rect.width > 0 && rect.height > 0) {
          var nx = (x / rect.width) - 0.5;
          var ny = (y / rect.height) - 0.5;
          s.targetRy = nx * 9;
          s.targetRx = -ny * 7;
          if (hud) {
            hud.textContent =
              "X " + Math.round(x) + "px · Y " + Math.round(y) + "px · Tilt " +
              s.targetRx.toFixed(1) + "/" + s.targetRy.toFixed(1) + " deg";
          }
        }
        ensureTick();
      });

      s.box.addEventListener("pointerleave", function () {
        s.isHovering = false;
        s.box.classList.remove("is-ink-active");
        s.targetRx = 0;
        s.targetRy = 0;
        if (hud) {
          hud.textContent = lang() === "id"
            ? "Retikel Siaga · Gerakkan kursor ke kartu"
            : "Reticle Ready · Move pointer over plates";
        }
        ensureTick();
      });
    });

    // Keyboard & touch toggle buttons for X-Ray Blueprint overlay
    Array.prototype.slice.call(document.querySelectorAll("[data-toggle-xray]")).forEach(function (btn) {
      btn.addEventListener("click", function () {
        var card = btn.closest(".studio-3d-card, .project-3d-plate");
        var box = card && card.querySelector(".studio-3d-media");
        if (!box) return;
        var locked = box.classList.toggle("is-ink-locked");
        btn.setAttribute("aria-pressed", locked ? "true" : "false");
        btn.classList.toggle("is-active", locked);
      });
    });
  }

  /* 2. Single-Clock Optical UI Scan Sweep */
  function initOpticalScan() {
    var scanBtn = byId("studio-scan-btn");
    var hud = byId("scan-hud-readout");
    if (!scanBtn) return;

    scanBtn.addEventListener("click", function () {
      var grid = byId("studio-3d-gallery-panel");
      if (grid && grid.hidden && byId("studio-mode-gallery")) {
        byId("studio-mode-gallery").click();
      }
      var beams = Array.prototype.slice.call(document.querySelectorAll("#studio-3d-showcase .scan-beam"));
      var boxes = Array.prototype.slice.call(document.querySelectorAll("#studio-3d-showcase .studio-3d-media"));
      if (prefersReduced()) {
        var nextPressed = scanBtn.getAttribute("aria-pressed") !== "true";
        scanBtn.setAttribute("aria-pressed", nextPressed ? "true" : "false");
        scanBtn.classList.toggle("is-active", nextPressed);
        boxes.forEach(function (b) { b.classList.toggle("is-ink-locked", nextPressed); });
        if (hud) hud.textContent = lang() === "id" ? "X-Ray Terbuka (Reduced Motion)" : "X-Ray Toggled (Reduced Motion)";
        return;
      }
      var duration = 1280;
      var t0 = performance.now();
      scanBtn.setAttribute("aria-pressed", "true");
      scanBtn.classList.add("is-active");
      boxes.forEach(function (b) { b.classList.add("is-ink-locked"); });

      function step(now) {
        var progress = Math.min(1, (now - t0) / duration);
        var activeOpacity = progress >= 1 ? 0 : (1 - Math.abs(progress - 0.5) * 0.4);
        beams.forEach(function (beam) {
          var parentH = (beam.parentElement && beam.parentElement.clientHeight) || 240;
          beam.style.opacity = activeOpacity.toFixed(3);
          beam.style.transform = "translateY(" + (progress * parentH).toFixed(1) + "px)";
        });
        if (hud) {
          hud.textContent = (lang() === "id" ? "Pindai Optik " : "Optical Scan ") + Math.round(progress * 100) + "%";
        }
        if (progress < 1) {
          window.requestAnimationFrame(step);
        } else {
          beams.forEach(function (beam) {
            beam.style.opacity = "0";
            beam.style.transform = "translateY(0)";
          });
          setTimeout(function () {
            boxes.forEach(function (b) { b.classList.remove("is-ink-locked"); });
            scanBtn.setAttribute("aria-pressed", "false");
            scanBtn.classList.remove("is-active");
            if (hud) {
              var nPlates = boxes.length || 9;
              hud.textContent = lang() === "id"
                ? ("Scan Selesai · " + nPlates + "/" + nPlates + " Pelat 3D OK")
                : ("Scan Complete · " + nPlates + "/" + nPlates + " 3D Plates Verified");
            }
          }, 420);
        }
      }
      window.requestAnimationFrame(step);
    });
  }

  /* 3. Interactive GPU Exploded 3D OT-IT Stack + 3D Instrument Gauges */
  function renderIso3DInspector() {
    var ins = byId("iso3d-inspector");
    var gauges = byId("instrument-gauges");
    var layers = Array.prototype.slice.call(document.querySelectorAll(".iso3d-layer"));
    var data = ISO3D_LAYERS[activeIsoIdx] || ISO3D_LAYERS[1];
    var isId = lang() === "id";

    layers.forEach(function (el, idx) {
      el.classList.toggle("is-selected", idx === activeIsoIdx);
      el.setAttribute("aria-pressed", idx === activeIsoIdx ? "true" : "false");
    });

    if (ins) {
      ins.innerHTML = "";
      var k = document.createElement("span");
      k.className = "studio-3d-kicker";
      k.style.marginBottom = "0";
      k.textContent = data.tag;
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
      gauges.innerHTML = "";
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

  function initExploded3D() {
    var stackPanel = byId("studio-3d-stack-panel");
    var galPanel = byId("studio-3d-gallery-panel");
    var btnGal = byId("studio-mode-gallery");
    var btnStack = byId("studio-mode-stack");

    if (btnGal && btnStack && galPanel && stackPanel) {
      btnGal.addEventListener("click", function () {
        _studioMode = "gallery";
        galPanel.hidden = false;
        stackPanel.hidden = true;
        btnGal.classList.add("is-active");
        btnGal.setAttribute("aria-selected", "true");
        btnStack.classList.remove("is-active");
        btnStack.setAttribute("aria-selected", "false");
      });
      btnStack.addEventListener("click", function () {
        _studioMode = "stack";
        galPanel.hidden = true;
        stackPanel.hidden = false;
        btnStack.classList.add("is-active");
        btnStack.setAttribute("aria-selected", "true");
        btnGal.classList.remove("is-active");
        btnGal.setAttribute("aria-selected", "false");
        applyIsoTransform();
        renderIso3DInspector();
      });
    }

    Array.prototype.slice.call(document.querySelectorAll(".iso3d-layer")).forEach(function (layerEl, idx) {
      layerEl.addEventListener("click", function () {
        activeIsoIdx = idx;
        renderIso3DInspector();
      });
    });

    var slSpread = byId("iso3d-spread");
    var slYaw = byId("iso3d-yaw");
    var slPitch = byId("iso3d-pitch");
    var btnReset = byId("iso3d-reset");

    if (slSpread) slSpread.addEventListener("input", function () { isoState.spread = Number(slSpread.value); applyIsoTransform(); });
    if (slYaw) slYaw.addEventListener("input", function () { isoState.yaw = Number(slYaw.value); applyIsoTransform(); });
    if (slPitch) slPitch.addEventListener("input", function () { isoState.pitch = Number(slPitch.value); applyIsoTransform(); });
    if (btnReset) {
      btnReset.addEventListener("click", function () {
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
        if (ev.target && ev.target.closest && ev.target.closest(".iso3d-layer")) return;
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

  /* 4. Click-to-Zoom & Pan Evidence Lightbox */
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
      byId("mockup-lb-img").src = root + item.img;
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
      if (lbLastFocus && typeof lbLastFocus.focus === "function") lbLastFocus.focus();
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

  /* 5. /twin/ Interactive 3D Isometric Camera Tilt & Studio Diorama Switcher */
  function initTwin3DControls() {
    var slTilt = byId("twin-3d-tilt");
    var lblTilt = byId("twin-3d-tilt-lbl");
    var viewports = Array.prototype.slice.call(document.querySelectorAll(".twin-3d-viewport"));
    var btnDiorama = byId("twin-view-3d-mockup");
    var dioramaCard = byId("twin-studio-diorama-box");

    if (slTilt) {
      var updateTilt = function () {
        var val = slTilt.value + "deg";
        viewports.forEach(function (vp) { vp.style.setProperty("--twin-tilt", val); });
        if (lblTilt) lblTilt.textContent = slTilt.value + " deg";
      };
      slTilt.addEventListener("input", updateTilt);
      updateTilt();
    }
    if (btnDiorama && dioramaCard) {
      btnDiorama.addEventListener("click", function () {
        var show = dioramaCard.hidden;
        dioramaCard.hidden = !show;
        btnDiorama.setAttribute("aria-pressed", show ? "true" : "false");
        btnDiorama.classList.toggle("is-active", show);
      });
    }
  }

  function sync3DStudioLanguage() {
    renderIso3DInspector();
    var dlg = byId("mockup-lightbox");
    if (dlg && dlg.open) renderLightbox();
    var scanHud = byId("scan-hud-readout");
    if (scanHud && scanHud.textContent.indexOf("deg") === -1 && scanHud.textContent.indexOf("%") === -1) {
      scanHud.textContent = lang() === "id"
        ? "Retikel Siaga · Gerakkan kursor ke pelat 3D"
        : "Reticle Ready · Move pointer over 3D plates";
    }
  }

  window.addEventListener("obp:langchange", sync3DStudioLanguage);

  initSpecRevealAndTilt();
  initOpticalScan();
  initExploded3D();
  initLightbox();
  initTwin3DControls();
})();
