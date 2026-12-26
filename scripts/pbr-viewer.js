/* Industrial CAD Three.js PBR engine: lazy-loaded Three.js + CSP-safe MeshoptDecoder + adaptive FPS. */
(function () {
  "use strict";

  var slots = [];
  var manifestPromise = null;
  var threeLoading = null;
  var glbBufferCache = {};
  var scrollParallaxBound = false;
  var scrollParallaxRaf = 0;
  var sharedRenderer = null;
  var sharedEnvMap = null;
  var sharedShadowTex = null;
  var sharedWireframeMat = null;
  var sharedEdgeMat = null;
  var rafId = null;
  var lastIdleDrawMs = 0;
  var lastInteractMs = 0;
  var _globalPointerX = 0;
  var _globalPointerY = 0;
  var glErrorCount = 0;
  var renderedFrames = 0;
  var contextLost = false;
  var fullscreenDialog = null;
  var fullscreenSlot = null;
  var fullscreenOrigParent = null;
  var fullscreenOrigNext = null;
  var fullscreenOpener = null;

  if (!Array.isArray(window.OBP3D_TELEMETRY)) {
    window.OBP3D_TELEMETRY = [];
  }
  window.OBP3D_TELEMETRY.getReport = function () {
    var loadedCount = 0;
    var activeCount = 0;
    slots.forEach(function (s) {
      if (s.loaded) loadedCount += 1;
      if (s.visible && s.loaded && !s.paused) activeCount += 1;
    });
    return {
      version: getAssetVer(),
      toneMapping: "AgXToneMapping",
      slotCount: slots.length,
      loadedCount: loadedCount,
      activeCount: activeCount,
      renderedFrames: renderedFrames,
      glErrorCount: glErrorCount,
      contextLost: contextLost,
      eventCount: window.OBP3D_TELEMETRY.length,
      recentEvents: window.OBP3D_TELEMETRY.slice(-10),
    };
  };
  function logPbrEvent(type, slotId, detail) {
    var entry = {
      t: new Date().toISOString().slice(11, 23),
      type: String(type || "info"),
      slot: String(slotId || ""),
      detail: String(detail || ""),
    };
    window.OBP3D_TELEMETRY.push(entry);
    if (window.OBP3D_TELEMETRY.length > 40) window.OBP3D_TELEMETRY.shift();
    try {
      window.dispatchEvent(new CustomEvent("obp:3d-telemetry", { detail: entry }));
    } catch (_e) {}
  }

  function getAssetVer() {
    var m = document.querySelector('meta[name="obp-asset-ver"]');
    return (m && m.getAttribute("content")) || "20261226";
  }

  function getSriHash(fileName) {
    try {
      var m = document.querySelector('meta[name="obp-sri-map"]');
      if (!m || !m.getAttribute("content")) return "";
      var map = JSON.parse(m.getAttribute("content"));
      return (map && map[fileName]) || "";
    } catch (_e) {
      return "";
    }
  }

  var MODEL_FILES = {
    "pbr-hero-motor": "assets/models/motor-15kw-scada.glb",
    "pbr-motor-inka": "assets/models/motor-15kw-scada.glb",
    "pbr-pln-pdkb": "assets/models/pln-20kv-pdkb.glb",
    "pbr-kkn-cingkrang": "assets/models/kkn-rth-cingkrang.glb",
    "pbr-plc-s71200": "assets/models/plc-s71200-line.glb",
    "pbr-enterprise-sha256": "assets/models/cost-governance-vault.glb",
    "pbr-thesis-paddy": "assets/models/skripsi-sawah-4g.glb",
    "pbr-fire-ews": "assets/models/forest-fire-ews.glb",
    "pbr-hydroponic": "assets/models/hydroponic-telemetry.glb",
    "pbr-smart-parking": "assets/models/smart-parking-dual-mcu.glb",
    "pbr-java-career-map": "assets/models/peta-jawa-3d.glb",
  };

  var DEFAULT_CAMS = {
    "pbr-hero-motor": { yaw: -0.44, pitch: 0.34, dist: 5.55, tx: -0.05, ty: -0.18, tz: 0.0 },
    "pbr-motor-inka": { yaw: -0.42, pitch: 0.36, dist: 5.75, tx: -0.05, ty: -0.18, tz: 0.0 },
    "pbr-pln-pdkb": { yaw: -0.46, pitch: 0.34, dist: 6.35, tx: 0.0, ty: 0.20, tz: 0.0 },
    "pbr-kkn-cingkrang": { yaw: -0.56, pitch: 0.48, dist: 6.4, tx: 0, ty: -0.1, tz: 0 },
    "pbr-plc-s71200": { yaw: -0.42, pitch: 0.38, dist: 6.45, tx: -0.22, ty: 0.06, tz: 0.0 },
    "pbr-enterprise-sha256": { yaw: -0.44, pitch: 0.44, dist: 5.7, tx: 0, ty: 0.05, tz: 0 },
    "pbr-thesis-paddy": { yaw: -0.44, pitch: 0.32, dist: 6.15, tx: 0.06, ty: 0.34, tz: 0.0 },
    "pbr-fire-ews": { yaw: -0.42, pitch: 0.38, dist: 5.2, tx: 0.0, ty: 0.05, tz: 0.0 },
    "pbr-hydroponic": { yaw: -0.46, pitch: 0.34, dist: 5.8, tx: 0.05, ty: 0.15, tz: 0.0 },
    "pbr-smart-parking": { yaw: -0.48, pitch: 0.42, dist: 6.0, tx: 0.0, ty: 0.05, tz: 0.0 },
    "pbr-java-career-map": { yaw: -0.18, pitch: 0.56, dist: 5.7, tx: 0.1, ty: 0.05, tz: 0 },
    "pbr-app-preview": { yaw: -0.42, pitch: 0.34, dist: 3.1, tx: 0, ty: 0, tz: 0 },
  };

  var HERO_TOP_CAM = { yaw: 0.0, pitch: 1.24, dist: 6.15, tx: 0.0, ty: -0.22, tz: 0.0 };

  var JAVA_PINS = {
    malang: { name: "SMK Telkom Malang (TKJ)", x: 2.04, z: 0.46, col: "#FDA4AF", cam: { yaw: 0.62, pitch: 0.50, dist: 4.3, tx: 1.92, ty: 0.18, tz: 0.40 } },
    uii: { name: "UII Yogyakarta", x: -1.15, z: -0.15, col: "#60A5FA", cam: { yaw: -0.35, pitch: 0.54, dist: 4.3, tx: -1.05, ty: 0.1, tz: -0.15 } },
    kkn: { name: "KKN RTH Cingkrang", x: -0.55, z: 0.75, col: "#5EEAD4", cam: { yaw: 0.25, pitch: 0.52, dist: 4.3, tx: -0.5, ty: 0.1, tz: 0.68 } },
    pln: { name: "PT PLN (Persero) - Sukoharjo", x: -0.15, z: -0.42, col: "#FDE68A", cam: { yaw: -0.1, pitch: 0.52, dist: 4.2, tx: -0.15, ty: 0.1, tz: -0.38 } },
    inka: { name: "PT INKA (Persero) - Madiun", x: 1.45, z: -0.1, col: "#5EEAD4", cam: { yaw: 0.52, pitch: 0.48, dist: 4.3, tx: 1.35, ty: 0.15, tz: -0.1 } },
  };

  var DEMO_SCRIPTS = {
    "pbr-motor-inka": [
      { mode: "normal", exp: 0, en: "Step 1/5: Normal Run 25.64 A (Core 1 500 ms)", id: "Tahap 1/5: Normal 25,64 A (Core 1 500 ms)" },
      { mode: "dol_inrush", exp: 0.25, en: "Step 2/5: 6x DOL Inrush 180 A (7.0 s Debounce)", id: "Tahap 2/5: Arus Start DOL 180 A (Debounce 7,0 s)" },
      { mode: "overcurrent", exp: 0.55, en: "Step 3/5: Overcurrent >= 29.49 A (NVS Latch)", id: "Tahap 3/5: Arus Lebih >= 29,49 A (Pengunci NVS)" },
      { mode: "thermal", exp: 0.45, en: "Step 4/5: PT100 Stator >= 100.0 \u00b0C Thermal Trip", id: "Tahap 4/5: Trip Termal PT100 >= 100,0 \u00b0C" },
      { mode: "normal", exp: 0, en: "Step 5/5: Latch Reset -> Safe Standby", id: "Tahap 5/5: Reset Pengunci -> Siaga Aman" },
    ],
    "pbr-pln-pdkb": [
      { mode: "pdkb_live", exp: 0, en: "Step 1/4: 20 kV Energized PDKB Live-Line (0 Outage)", id: "Tahap 1/4: Penyulang 20 kV PDKB Aktif (0 Padam)" },
      { mode: "lbs_switch", exp: 0.30, en: "Step 2/4: LBS / Vacuum PMT Transfer & Bypass Jumper", id: "Tahap 2/4: Transfer LBS / PMT Vakum & Jumper Bypass" },
      { mode: "k3_trafo", exp: 0.40, en: "Step 3/4: K3 20 kV/400 V Trafo + LA/FCO Inspection (0 HSE/K3)", id: "Tahap 3/4: Inspeksi K3 Trafo 20 kV/400 V + LA/FCO (0 HSE/K3)" },
      { mode: "pdkb_live", exp: 0, en: "Step 4/4: Window A Verified (-53.4% SAIDI / -68.4% SAIFI)", id: "Tahap 4/4: Jendela A Terverifikasi (SAIDI -53,4% / SAIFI -68,4%)" },
    ],
    "pbr-kkn-cingkrang": [
      { mode: "day_charge", hour: 11, exp: 0, en: "Step 1/3: 11:00 WIB Daytime Standalone PV Charge", id: "Tahap 1/3: 11:00 WIB Pengisian Panel Surya Mandiri" },
      { mode: "overcast", hour: 15, exp: 0.22, en: "Step 2/3: 15:00 WIB Overcast Reserve (Shorter Night Runtime)", id: "Tahap 2/3: 15:00 WIB Cadangan Mendung (Durasi Malam Lebih Singkat)" },
      { mode: "night_ldr", hour: 21, exp: 0, en: "Step 3/3: 21:00 WIB 6 LED Points Active (~11-12 h/night)", id: "Tahap 3/3: 21:00 WIB 6 Titik LED Menyala (~11-12 jam/malam)" },
    ],
    "pbr-plc-s71200": [
      { mode: "auto_cycle", exp: 0, en: "Step 1/4: %Q0.0 Conveyor -> %I0.2 Photoelectric -> %Q0.1 5 s Fill", id: "Tahap 1/4: Konveyor %Q0.0 -> Sensor %I0.2 -> Isi 5 s %Q0.1" },
      { mode: "thermal_hold", exp: 0.28, en: "Step 2/4: %Q0.4 Tank Heater Active (< 63.0 \u00b0C)", id: "Tahap 2/4: Pemanas Tangki %Q0.4 Aktif (< 63,0 \u00b0C)" },
      { mode: "low_level", exp: 0.36, en: "Step 3/4: %IW66 < 50 L -> %Q0.6 Refill & %Q0.5 Alarm", id: "Tahap 3/4: %IW66 < 50 L -> Katup Isi %Q0.6 & Alarm %Q0.5" },
      { mode: "estop", exp: 0.45, en: "Step 4/4: %I0.1 NC E-Stop Fail-Safe Halt (0 Overlaps)", id: "Tahap 4/4: Uji E-Stop NC %I0.1 Fail-Safe (0 Konflik)" },
    ],
    "pbr-enterprise-sha256": [
      { mode: "sod_flow", exp: 0.35, en: "Step 1/4: 6-Division SoD RBAC (DRAFT -> APPROVED)", id: "Tahap 1/4: Alur RBAC SoD 6 Divisi (DRAFT -> APPROVED)" },
      { mode: "occ_409", exp: 0.22, en: "Step 2/4: HTTP 409 OCC Stale-Write Guard", id: "Tahap 2/4: Kunci Konkurensi HTTP 409 OCC" },
      { mode: "lock_422", exp: 0.15, en: "Step 3/4: HTTP 422 Approved Lock + SHA-256 Chain Seal", id: "Tahap 3/4: Kunci HTTP 422 Approved + Segel Rantai SHA-256" },
      { mode: "etag_304", exp: 0, en: "Step 4/4: HTTP 304 Strong ETag (-85% Payload)", id: "Tahap 4/4: Strong ETag HTTP 304 (-85% Payload)" },
    ],
    "pbr-thesis-paddy": [
      { mode: "soil_nb_field", exp: 0.42, en: "Step 1/4: UNO Q10 Field Soil NB + FC-28 (93.34%, n=50)", id: "Tahap 1/4: NB Tanah UNO Q10 Lapangan + FC-28 (93,34%, n=50)" },
      { mode: "sd_offline", exp: 0.26, en: "Step 2/4: MicroSD SPI Offline Buffer (D10-D13)", id: "Tahap 2/4: Penyangga Offline MicroSD SPI (D10-D13)" },
      { mode: "solar_charge", exp: 0.18, en: "Step 3/4: 12 V 7 Ah SLA + PWM SCC + XL4015 Buck", id: "Tahap 3/4: SLA 12 V 7 Ah + PWM SCC + Buck XL4015" },
      { mode: "lte_uplink", exp: 0, en: "Step 4/4: SIM7000E 4G LTE / NB-IoT Uplink Burst", id: "Tahap 4/4: Pulsa Uplink SIM7000E 4G LTE / NB-IoT" },
    ],
    "pbr-fire-ews": [
      { mode: "stage0_normal", exp: 0, en: "Step 1/3: Stage 0 Normal (0/3 Votes · GPIO 2 Green)", id: "Tahap 1/3: Tahap 0 Normal (0/3 Voting · GPIO 2 Hijau)" },
      { mode: "stage1_waspada", exp: 0.30, en: "Step 2/3: Stage 1 Waspada (1/3 Vote · GPIO 4 Yellow)", id: "Tahap 2/3: Tahap 1 Waspada (1/3 Voting · GPIO 4 Kuning)" },
      { mode: "stage2_bahaya", exp: 0.50, en: "Step 3/3: Stage 2 Bahaya (>= 2/3 · GPIO 15 Red + GPIO 23 Piezo Buzzer)", id: "Tahap 3/3: Tahap 2 Bahaya (>= 2/3 · GPIO 15 Merah + Buzzer Piezo GPIO 23)" },
    ],
    "pbr-hydroponic": [
      { mode: "water_ok", exp: 0, en: "Step 1/3: [As-Built Monitoring] < 20.0 cm -> GPIO 12 LED1 CUKUP", id: "Tahap 1/3: [Monitoring As-Built] < 20,0 cm -> LED1 CUKUP (GPIO 12)" },
      { mode: "water_low", exp: 0.34, en: "Step 2/3: >= 20.0 cm -> GPIO 14 LED2 KURANG (Rev B: 1k/2k + Opt. Cutoff)", id: "Tahap 2/3: >= 20,0 cm -> LED2 KURANG (Rev B: Pembagi 1k/2k + Cutoff Opsional)" },
      { mode: "http_mysql", exp: 0.12, en: "Step 3/3: Prepared-SQL POST -> MySQL sensor_data.data", id: "Tahap 3/3: POST Prepared-SQL -> MySQL sensor_data.data" },
    ],
    "pbr-smart-parking": [
      { mode: "bay_clear", exp: 0, en: "Step 1/4: Bay Clear (TCRT5000 A1 > 850 · D10 OFF, 100.00% Sim)", id: "Tahap 1/4: Slot Kosong (TCRT5000 A1 > 850 · D10 Mati, Sim 100,00%)" },
      { mode: "bay_occupied", exp: 0.30, en: "Step 2/4: Bay Occupied (A1 <= 850 -> D10 LED) + 9,600 bps UART", id: "Tahap 2/4: Slot Terisi (A1 <= 850 -> LED D10) + UART 9.600 bps" },
      { mode: "thermal_alert", exp: 0.45, en: "Step 3/4: DHT22 Thermal >= 32.0 \u00b0C (D8 LED) & LDR Lamp (A0 -> D9)", id: "Tahap 3/4: Suhu DHT22 >= 32,0 \u00b0C (LED D8) & Lampu LDR (A0 -> D9)" },
      { mode: "shock_alarm", exp: 0.40, en: "Step 4/4: SW-420 Shock (D7) -> D11 LED + D12 Buzzer (Static Barrier)", id: "Tahap 4/4: Getar SW-420 (D7) -> LED D11 + Buzzer D12 (Palang Statis)" },
    ],
    "pbr-java-career-map": [
      { pin: "malang", en: "1/5: SMK Telkom Malang (TKJ 2018-2021 · UKK SRK/479)", id: "1/5: SMK Telkom Malang (TKJ 2018-2021 · UKK SRK/479)" },
      { pin: "uii", en: "2/5: UII Yogyakarta (B.Eng. IABEE 2021-2025 · GPA 3.20)", id: "2/5: UII Yogyakarta (S.T. IABEE 2021-2025 · IPK 3,20)" },
      { pin: "kkn", en: "3/5: KKN RTH Cingkrang, Gunung Kidul (2025 · JUPAMU DOI)", id: "3/5: KKN RTH Cingkrang, Gunung Kidul (2025 · DOI JUPAMU)" },
      { pin: "pln", en: "4/5: PT PLN (Persero) Sukoharjo (Oct-Nov 2024 · -53.4% SAIDI)", id: "4/5: PT PLN (Persero) Sukoharjo (Okt-Nov 2024 · SAIDI -53,4%)" },
      { pin: "inka", en: "5/5: PT INKA (Persero) Madiun (Aug 2026 - Present)", id: "5/5: PT INKA (Persero) Madiun (Agu 2026 - Kini)" },
    ],
  };

  function lang() {
    return typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
  }

  function isEco() {
    return document.documentElement.getAttribute("data-3d-mode") === "eco";
  }

  function isHrFastMode() {
    var root = document.documentElement;
    return root.getAttribute("data-visitor-mode") === "hr"
      || root.getAttribute("data-view-mode") === "hr"
      || window.location.search.indexOf("mode=hr") !== -1;
  }

  function isReduced() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function isMobile() {
    return (window.innerWidth || 1280) < 768;
  }

  function markInteraction() {
    lastInteractMs = performance.now();
  }

  function getRootPrefix() {
    var link = document.querySelector('link[href*="webgl-stage.css"]') || document.querySelector('link[href*="styles/"]');
    if (link) {
      var h = link.getAttribute("href") || "";
      var i = h.indexOf("styles/");
      if (i >= 0) return h.slice(0, i);
    }
    return "";
  }

  function loadScriptOnce(src, globalCheck, sriHash) {
    if (globalCheck()) return Promise.resolve(true);
    return new Promise(function (resolve) {
      var s = document.createElement("script");
      s.src = src;
      if (sriHash) {
        s.integrity = sriHash;
        s.crossOrigin = "anonymous";
      }
      s.async = true;
      s.onload = function () { resolve(Boolean(globalCheck())); };
      s.onerror = function () { resolve(false); };
      document.head.appendChild(s);
    });
  }

  function ensureThreeLoaded() {
    if (window.OBP_THREE && window.OBP_THREE.THREE) return Promise.resolve(true);
    if (!threeLoading) {
      var sri = getSriHash("three-pbr-bundle.min.js");
      threeLoading = loadScriptOnce(
        getRootPrefix() + "scripts/vendor/three-pbr-bundle.min.js?v=" + getAssetVer(),
        function () { return Boolean(window.OBP_THREE && window.OBP_THREE.THREE); },
        sri
      );
    }
    return threeLoading;
  }

  var _PBR_ASSET_VER = getAssetVer();

  function fetchGlbWithRetry(vUrl, attempt) {
    var delays = [0, 350, 900];
    return fetch(vUrl).then(function (r) {
      if (!r.ok) throw new Error("GLB HTTP " + r.status);
      return r.arrayBuffer();
    }).then(function (buf) {
      if (!buf || buf.byteLength < 20) throw new Error("GLB empty buffer");
      var magic = new DataView(buf).getUint32(0, true);
      if (magic !== 0x46546c67) throw new Error("GLB invalid magic 0x" + magic.toString(16));
      return buf;
    }).catch(function (err) {
      if (attempt < delays.length - 1) {
        logPbrEvent("load_retry", vUrl.split("/").pop(), "attempt=" + (attempt + 1) + " " + String(err));
        return new Promise(function (res) {
          window.setTimeout(function () { res(fetchGlbWithRetry(vUrl, attempt + 1)); }, delays[attempt + 1]);
        });
      }
      throw err;
    });
  }

  function fetchGlbBuffer(url) {
    var sep = url.indexOf("?") === -1 ? "?" : "&";
    var vUrl = url + sep + "v=" + getAssetVer();
    if (!glbBufferCache[vUrl]) {
      glbBufferCache[vUrl] = fetchGlbWithRetry(vUrl, 0).catch(function (err) {
        delete glbBufferCache[vUrl];
        logPbrEvent("load_err", url.split("/").pop(), String(err));
        throw err;
      });
    }
    return glbBufferCache[vUrl];
  }

  function loadManifest() {
    if (!manifestPromise) {
      manifestPromise = fetch(getRootPrefix() + "data/models_manifest.json?v=" + getAssetVer())
        .then(function (r) { return r.ok ? r.json() : null; })
        .catch(function () { return null; });
    }
    return manifestPromise;
  }

  function getContactShadowTexture() {
    if (sharedShadowTex) return sharedShadowTex;
    var THREE = window.OBP_THREE.THREE;
    var c = document.createElement("canvas");
    c.width = 256;
    c.height = 256;
    var ctx = c.getContext("2d");
    // Combined subtle CAD drafting grid + soft radial AO contact shadow in ONE texture = 1 draw call total!
    ctx.strokeStyle = "rgba(42, 74, 102, 0.26)";
    ctx.lineWidth = 1;
    for (var i = 0; i <= 256; i += 32) {
      ctx.beginPath(); ctx.moveTo(i + 0.5, 0); ctx.lineTo(i + 0.5, 256); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, i + 0.5); ctx.lineTo(256, i + 0.5); ctx.stroke();
    }
    var g = ctx.createRadialGradient(128, 128, 18, 128, 128, 118);
    g.addColorStop(0.0, "rgba(2, 5, 10, 0.68)");
    g.addColorStop(0.55, "rgba(2, 5, 10, 0.28)");
    g.addColorStop(1.0, "rgba(2, 5, 10, 0.0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 256, 256);
    // Feather outer edges so floor blends cleanly into dark backdrop
    ctx.globalCompositeOperation = "destination-in";
    var mask = ctx.createRadialGradient(128, 128, 56, 128, 128, 126);
    mask.addColorStop(0.0, "rgba(0,0,0,1)");
    mask.addColorStop(1.0, "rgba(0,0,0,0)");
    ctx.fillStyle = mask;
    ctx.fillRect(0, 0, 256, 256);
    sharedShadowTex = new THREE.CanvasTexture(c);
    sharedShadowTex.needsUpdate = true;
    return sharedShadowTex;
  }

  function getThemeBgHex(kind) {
    var isDark = document.documentElement.getAttribute("data-theme") === "dark";
    if (kind === "pbr-java-career-map") return isDark ? 0x090f17 : 0x0c141f;
    return isDark ? 0x0b1017 : 0x0f1722;
  }

  function syncThemeLighting() {
    var isDark = document.documentElement.getAttribute("data-theme") === "dark";
    if (sharedRenderer) {
      sharedRenderer.toneMappingExposure = isDark ? 1.18 : 1.12;
    }
    slots.forEach(function (s) {
      if (s.loaded && s.base && s.base.scene && s.kind !== "pbr-kkn-cingkrang") {
        s.base.scene.background.setHex(getThemeBgHex(s.kind));
      }
    });
  }

  function initSharedRenderer() {
    if (sharedRenderer) return true;
    if (!window.OBP_THREE || !window.OBP_THREE.THREE) return false;
    var THREE = window.OBP_THREE.THREE;
    var RoomEnvironment = window.OBP_THREE.RoomEnvironment;
    try {
      sharedRenderer = new THREE.WebGLRenderer({
        antialias: !isMobile(),
        alpha: true,
        powerPreference: "high-performance",
        preserveDrawingBuffer: true,
      });
      sharedRenderer.toneMapping = THREE.AgXToneMapping !== undefined ? THREE.AgXToneMapping : THREE.ACESFilmicToneMapping;
      var isDark = document.documentElement.getAttribute("data-theme") === "dark";
      sharedRenderer.toneMappingExposure = isDark ? 1.12 : 1.06;
      sharedRenderer.outputColorSpace = THREE.SRGBColorSpace;
      sharedRenderer.setPixelRatio(1);

      sharedRenderer.domElement.addEventListener("webglcontextlost", function (ev) {
        ev.preventDefault();
        contextLost = true;
        glErrorCount += 1;
        logPbrEvent("context_lost", "sharedRenderer", "WebGL context lost; showing Cycles posters");
        slots.forEach(function (s) {
          if (s.canvas) s.canvas.classList.remove("is-pbr-ready");
        });
      });
      function rebuildSharedEnvMap() {
        if (!RoomEnvironment || !sharedRenderer) return;
        try {
          if (sharedEnvMap && typeof sharedEnvMap.dispose === "function") sharedEnvMap.dispose();
          var pmrem = new THREE.PMREMGenerator(sharedRenderer);
          var envScene = new RoomEnvironment();
          sharedEnvMap = pmrem.fromScene(envScene, 0.04).texture;
          if (typeof envScene.dispose === "function") envScene.dispose();
          pmrem.dispose();
          slots.forEach(function (s) {
            if (s.scene) s.scene.environment = sharedEnvMap;
          });
        } catch (_envErr) {}
      }

      sharedRenderer.domElement.addEventListener("webglcontextrestored", function () {
        contextLost = false;
        rebuildSharedEnvMap();
        logPbrEvent("context_restored", "sharedRenderer", "WebGL context restored & envMap rebuilt");
        slots.forEach(function (s) {
          if (s.visible && s.loaded) renderSlot(s, performance.now() / 1000);
        });
        kickLoop();
      });

      sharedWireframeMat = new THREE.MeshBasicMaterial({
        color: 0x5eead4,
        wireframe: true,
        transparent: true,
        opacity: 0.78,
      });
      sharedEdgeMat = new THREE.LineBasicMaterial({
        color: 0x94a3b8,
        transparent: true,
        opacity: 0.21,
        depthWrite: false,
      });

      rebuildSharedEnvMap();
      return true;
    } catch (_e) {
      glErrorCount += 1;
      sharedRenderer = null;
      return false;
    }
  }

  function createBaseScene(bgHex, _showGrid) {
    var THREE = window.OBP_THREE.THREE;
    var scene = new THREE.Scene();
    if (sharedEnvMap) scene.environment = sharedEnvMap;
    scene.background = new THREE.Color(bgHex || 0x0b1017);

    // Calibrated 3-point CAD studio lighting (warm key + cool metallic rim + soft fill)
    var key = new THREE.DirectionalLight(0xfff5e6, 2.25);
    key.position.set(4.8, 6.8, 4.4);
    scene.add(key);

    var rim = new THREE.DirectionalLight(0x93c5fd, 1.25);
    rim.position.set(-4.8, 3.6, -4.0);
    scene.add(rim);

    var fill = new THREE.DirectionalLight(0xcbd5e1, 0.65);
    fill.position.set(-2.5, 2.2, 4.5);
    scene.add(fill);

    var amb = new THREE.HemisphereLight(0xdbeafe, 0x0b1119, 0.45);
    scene.add(amb);

    return { scene: scene, key: key, rim: rim, fill: fill, grid: null };
  }

  function attachContactShadow(baseScene, modelRoot) {
    var THREE = window.OBP_THREE.THREE;
    modelRoot.updateMatrixWorld(true);
    var box = new THREE.Box3().setFromObject(modelRoot);
    if (!Number.isFinite(box.min.y)) return;
    var sz = new THREE.Vector3();
    var cen = new THREE.Vector3();
    box.getSize(sz);
    box.getCenter(cen);
    var plane = new THREE.Mesh(
      new THREE.PlaneGeometry(Math.max(4.4, sz.x * 1.48), Math.max(3.6, sz.z * 1.56)),
      new THREE.MeshBasicMaterial({
        map: getContactShadowTexture(),
        transparent: true,
        depthWrite: false,
        opacity: 0.92,
      })
    );
    plane.rotation.x = -Math.PI * 0.5;
    plane.position.set(cen.x, box.min.y + 0.004, cen.z);
    plane.renderOrder = -1;
    baseScene.scene.add(plane);
    if (baseScene.grid) {
      baseScene.grid.position.y = box.min.y - 0.004;
    }
  }

  function addMergedCadEdges(gltfScene) {
    var THREE = window.OBP_THREE.THREE;
    var mergeGeometries = window.OBP_THREE.mergeGeometries;
    if (!mergeGeometries) return;

    // Group edges per top-level Explode node so edges move 100% locked with Explode CAD
    // while keeping total WebGL draw calls strictly <= 20 per scene.
    gltfScene.updateMatrixWorld(true);
    var edgeMat = sharedEdgeMat || new THREE.LineBasicMaterial({
      color: 0x94a3b8,
      transparent: true,
      opacity: 0.21,
      depthWrite: false,
    });

    var explodeRoots = [];
    gltfScene.traverse(function (o) {
      if (o.userData && Array.isArray(o.userData.explodeVec)) {
        explodeRoots.push(o);
      }
    });
    if (!explodeRoots.length) explodeRoots = [gltfScene];

    // Also include static root parts not inside an explodeVec group (e.g. grp_pole_20kv)
    var covered = new Set();
    explodeRoots.forEach(function (er) {
      er.traverse(function (o) { covered.add(o); });
    });
    var ungroupedGeos = [];
    var invSceneMat = new THREE.Matrix4().copy(gltfScene.matrixWorld).invert();

    function extractGroupEdges(groupNode, invGroupMat) {
      var geos = [];
      groupNode.traverse(function (o) {
        if (!o.isMesh || !o.geometry) return;
        if (/^(led_|fx_|grp_rotor|grp_plunger)/.test(o.name)) return;
        var mat = Array.isArray(o.material) ? o.material[0] : o.material;
        if (mat && mat.transparent) return;
        var relMat = new THREE.Matrix4().multiplyMatrices(invGroupMat, o.matrixWorld);
        // Threshold 35 deg: clean single-line CAD contours on 1-seg 45 deg chamfers, zero triple-lines on 2-seg 30 deg fillets!
        var eg = new THREE.EdgesGeometry(o.geometry, 35);
        if (eg.attributes && eg.attributes.position && eg.attributes.position.count > 0) {
          eg.applyMatrix4(relMat);
          geos.push(eg);
        } else {
          eg.dispose();
        }
      });
      if (!geos.length) return;
      var merged = mergeGeometries(geos, false);
      geos.forEach(function (g) { g.dispose(); });
      if (merged) {
        var lines = new THREE.LineSegments(merged, edgeMat);
        lines.name = "cad_edges_" + (groupNode.name || "grp");
        lines.frustumCulled = false;
        groupNode.add(lines);
      }
    }

    // Limit merged CAD edges to primary hard-surface housings -> strictly <= 20 draw calls across all models!
    explodeRoots.forEach(function (er) {
      if (/^(grp_el817_barrier|grp_contactor_scn2|grp_ct_busbar|grp_crossarm|grp_lamps_all|grp_cones_all|grp_etag_ring|inst_div_\d+|grp_ip_box_door|grp_heater_tank|grp_conveyor|grp_plc_rack|grp_filling_gantry|grp_i01_estop_iso13850|grp_bottles)$/.test(er.name)) return;
      var invMat = new THREE.Matrix4().copy(er.matrixWorld).invert();
      extractGroupEdges(er, invMat);
    });

    gltfScene.traverse(function (o) {
      if (covered.has(o) || !o.isMesh || !o.geometry) return;
      if (/^(led_|fx_|grp_rotor|grp_plunger|inst_bottle_|b1_)/.test(o.name)) return;
      if (o.parent && /^(inst_bottle_|grp_bottles)/.test(o.parent.name)) return;
      var mat = Array.isArray(o.material) ? o.material[0] : o.material;
      if (mat && mat.transparent) return;
      var relMat = new THREE.Matrix4().multiplyMatrices(invSceneMat, o.matrixWorld);
      var eg = new THREE.EdgesGeometry(o.geometry, 35);
      if (eg.attributes && eg.attributes.position && eg.attributes.position.count > 0) {
        eg.applyMatrix4(relMat);
        ungroupedGeos.push(eg);
      } else {
        eg.dispose();
      }
    });
    if (ungroupedGeos.length) {
      var mergedRoot = mergeGeometries(ungroupedGeos, false);
      ungroupedGeos.forEach(function (g) { g.dispose(); });
      if (mergedRoot) {
        var linesRoot = new THREE.LineSegments(mergedRoot, edgeMat);
        linesRoot.name = "cad_edges_root";
        gltfScene.add(linesRoot);
      }
    }
  }

  function buildMiniAppFallback(kind) {
    var THREE = window.OBP_THREE.THREE;
    var base = createBaseScene(0x0c131c, false);
    var g = new THREE.Group();
    base.scene.add(g);
    var mIron = new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.8, roughness: 0.3, envMapIntensity: 1.3 });
    var mTeal = new THREE.MeshStandardMaterial({ color: 0x5eead4, emissive: 0x14b8a6, emissiveIntensity: 0.7, metalness: 0.3, roughness: 0.25 });
    var mAmber = new THREE.MeshStandardMaterial({ color: 0xfde68a, emissive: 0xd97706, emissiveIntensity: 0.7, metalness: 0.35, roughness: 0.25 });
    var mBlue = new THREE.MeshStandardMaterial({ color: 0x60a5fa, emissive: 0x1d4ed8, emissiveIntensity: 0.6, metalness: 0.5, roughness: 0.25 });
    var mCopper = new THREE.MeshStandardMaterial({ color: 0xd97706, metalness: 0.9, roughness: 0.22, envMapIntensity: 1.35 });

    if (kind === "scada") {
      g.add(new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.35, 0.72), mIron));
      var led = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.14, 0.08), mTeal);
      led.position.set(0, 0.35, 0.39);
      g.add(led);
    } else if (kind === "plc") {
      g.add(new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.85, 0.45), mIron));
      [-0.4, 0, 0.4].forEach(function (x) {
        var d = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.18, 0.08), mAmber);
        d.position.set(x, 0.18, 0.25);
        g.add(d);
      });
    } else if (kind === "design") {
      g.add(new THREE.Mesh(new THREE.OctahedronGeometry(0.72, 0), mTeal));
      var rg = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.04, 10, 32), mBlue);
      rg.rotation.x = Math.PI * 0.42;
      g.add(rg);
    } else if (kind === "api") {
      g.add(new THREE.Mesh(new THREE.TorusKnotGeometry(0.5, 0.14, 40, 8), mBlue));
    } else {
      var st = new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.48, 1.0, 16), mCopper);
      st.rotation.z = Math.PI * 0.5;
      g.add(st);
      var sh = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 1.5, 10), mIron);
      sh.rotation.z = Math.PI * 0.5;
      g.add(sh);
    }
    return { base: base, root: g, nodes: {}, isMini: true };
  }

  function indexGlbNodes(gltfScene, slot) {
    var nodes = {};
    var origMaterials = new Map();
    var housingNodes = [];
    var housingMeshes = new Set();
    var clonedLedMats = [];
    var partInfos = [];
    var seenPartIds = {};

    gltfScene.traverse(function (o) {
      if (o.name) nodes[o.name] = o;
      // Preserve gltf-transform quantize baseScale so runtime scale animations never blow up meshes
      o.userData.baseScale = o.scale.clone();
      if (o.userData && Array.isArray(o.userData.explodeVec)) {
        o.userData.basePos = o.position.clone();
      }
      if (o.userData && o.userData.partInfo && o.userData.partInfo.partId) {
        var pid = String(o.userData.partInfo.partId);
        if (!seenPartIds[pid]) {
          seenPartIds[pid] = true;
          partInfos.push({ node: o, info: o.userData.partInfo });
        }
      }
      if (o.userData && o.userData.housing === true) {
        housingNodes.push(o);
      }
      if (o.isMesh && o.material) {
        if (/^(led_|fx_|inst_ct_)/.test(o.name)) {
          var cloned = Array.isArray(o.material)
            ? o.material.map(function (mm) { return mm.clone(); })
            : o.material.clone();
          o.material = cloned;
          (Array.isArray(cloned) ? cloned : [cloned]).forEach(function (cm) { clonedLedMats.push(cm); });
        }
        var mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach(function (mat) {
          if ("envMapIntensity" in mat) mat.envMapIntensity = 1.35;
          if (mat.transparent && "transmission" in mat) mat.transmission = 0;
        });
        origMaterials.set(o, o.material);
      }
    });

    // Traverse children of every housing node (never assume node itself is a Mesh)
    housingNodes.forEach(function (hn) {
      hn.traverse(function (ch) {
        if (ch.isMesh && origMaterials.has(ch)) {
          housingMeshes.add(ch);
        }
      });
    });

    if (slot) {
      slot.origMaterials = origMaterials;
      slot.housingNodes = housingNodes;
      slot.housingMeshes = housingMeshes;
      slot.clonedLedMats = clonedLedMats;
      slot.partInfos = partInfos;
      slot.xrayClones = new Map();
      // Auto-hide X-Ray Housing button on models with zero housing enclosure nodes (03, 07)
      document.querySelectorAll('[data-pbr-xray="' + slot.id + '"]').forEach(function (xb) {
        if (housingMeshes.size === 0) {
          xb.hidden = true;
          xb.setAttribute("aria-hidden", "true");
        } else {
          xb.hidden = false;
          xb.removeAttribute("aria-hidden");
        }
      });
      renderPartChips(slot);
    }
    return nodes;
  }

  function showPartHud(slot, info) {
    if (!slot || !info) return;
    slot.selectedPart = info;
    var hud = document.getElementById(slot.id + "-part-hud");
    if (hud) {
      var isId = lang() === "id";
      var lbl = isId ? (info.label_id || info.label_en) : (info.label_en || info.label_id);
      var sp = isId ? (info.spec_id || info.spec_en) : (info.spec_en || info.spec_id);
      var tag = info.honesty_tag || "[As-Built]";
      var ref = info.pinout_ref ? (" · " + info.pinout_ref) : "";
      while (hud.firstChild) hud.removeChild(hud.firstChild);

      var topRow = document.createElement("div");
      topRow.className = "pbr-part-hud-head";
      var titleBox = document.createElement("div");
      var head = document.createElement("strong");
      head.textContent = lbl + " ";
      var badge = document.createElement("span");
      badge.className = "pbr-honesty-tag";
      badge.textContent = tag + ref;
      titleBox.appendChild(head);
      titleBox.appendChild(badge);
      topRow.appendChild(titleBox);

      var actionsBox = document.createElement("div");
      actionsBox.className = "pbr-part-hud-actions";
      var pinoutTab = document.getElementById("tab-view-pinout");
      if (pinoutTab && info.partId) {
        var pinBtn = document.createElement("button");
        pinBtn.type = "button";
        pinBtn.className = "webgl-ctrl-btn pbr-part-pin-btn";
        pinBtn.textContent = isId ? "Lihat di Skematik" : "View in Schematic";
        pinBtn.addEventListener("click", function () {
          pinoutTab.click();
          try {
            window.dispatchEvent(new CustomEvent("obp:schematic-select-part", {
              detail: { partId: info.partId, slotId: slot.id }
            }));
          } catch (_e) {}
        });
        actionsBox.appendChild(pinBtn);
      }
      var closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "webgl-ctrl-btn pbr-part-close-btn";
      closeBtn.setAttribute("aria-label", isId ? "Tutup kartu spesifikasi komponen" : "Close component inspector");
      closeBtn.textContent = "x";
      closeBtn.addEventListener("click", function () {
        hud.hidden = true;
        var prevPart = slot.selectedPart;
        var prevPartId = prevPart && (typeof prevPart === "object" ? prevPart.partId : String(prevPart));
        slot.selectedPart = null;
        var chips = document.getElementById(slot.id + "-part-chips");
        if (chips) {
          chips.querySelectorAll("[data-part-id]").forEach(function (b) {
            b.classList.remove("is-active");
            b.setAttribute("aria-pressed", "false");
          });
        }
        var backBtn = null;
        if (chips && prevPartId) {
          var allChips = chips.querySelectorAll("[data-part-id]");
          for (var ci = 0; ci < allChips.length; ci += 1) {
            if (allChips[ci].getAttribute("data-part-id") === prevPartId) {
              backBtn = allChips[ci];
              break;
            }
          }
        }
        if (!backBtn && chips) backBtn = chips.querySelector("button");
        if (backBtn && typeof backBtn.focus === "function") backBtn.focus();
      });
      actionsBox.appendChild(closeBtn);
      topRow.appendChild(actionsBox);

      var desc = document.createElement("span");
      desc.className = "pbr-part-spec";
      desc.textContent = sp;
      hud.appendChild(topRow);
      hud.appendChild(desc);
      hud.hidden = false;
    }
    var chipWrap = document.getElementById(slot.id + "-part-chips");
    if (chipWrap) {
      chipWrap.querySelectorAll("[data-part-id]").forEach(function (b) {
        var on = b.getAttribute("data-part-id") === info.partId;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }
    try {
      window.dispatchEvent(new CustomEvent("obp:3d-part-selected", {
        detail: { slotId: slot.id, scene: slot.kind, partId: info.partId, info: info }
      }));
    } catch (_e2) {}
    logPbrEvent("pick_part", slot.id, info.partId);
  }

  function focusPartInSlot(slot, partIdOrNodeName) {
    if (!slot) return false;
    var query = String(partIdOrNodeName || "").trim().toLowerCase();
    if (!query) return false;
    if (!slot.loaded) {
      slot.pendingFocusPart = query;
      slot.visible = true;
      loadSlotModel(slot, true);
      return true;
    }
    var matchedItem = null;
    var list = slot.partInfos || [];
    for (var i = 0; i < list.length; i += 1) {
      var pid = String((list[i].info && list[i].info.partId) || "").toLowerCase();
      var nm = String((list[i].node && list[i].node.name) || "").toLowerCase();
      if (pid === query || nm === query) {
        matchedItem = list[i];
        break;
      }
    }
    if (!matchedItem) {
      for (var j = 0; j < list.length; j += 1) {
        var pid2 = String((list[j].info && list[j].info.partId) || "").toLowerCase();
        var nm2 = String((list[j].node && list[j].node.name) || "").toLowerCase();
        var lbl2 = String((list[j].info && list[j].info.label_en) || "").toLowerCase();
        if (pid2.indexOf(query) !== -1 || query.indexOf(pid2) !== -1 || nm2.indexOf(query) !== -1 || lbl2.indexOf(query) !== -1) {
          matchedItem = list[j];
          break;
        }
      }
    }
    var targetNode = matchedItem ? matchedItem.node : (slot.nodes && slot.nodes[partIdOrNodeName]) || null;
    if (!matchedItem && !targetNode) return false;
    if (targetNode && window.OBP_THREE && window.OBP_THREE.THREE) {
      var THREE = window.OBP_THREE.THREE;
      slot.modelRoot.updateMatrixWorld(true);
      var box = new THREE.Box3().setFromObject(targetNode);
      if (Number.isFinite(box.min.x)) {
        var cen = new THREE.Vector3();
        var sz = new THREE.Vector3();
        box.getCenter(cen);
        box.getSize(sz);
        var radius = Math.max(0.85, sz.length() * 0.65);
        slot.userOverride = true;
        slot.targetCam.tx = cen.x;
        slot.targetCam.ty = cen.y;
        slot.targetCam.tz = cen.z;
        slot.targetCam.dist = Math.max(2.9, Math.min(6.4, radius * 2.4));
      }
      slot.highlightNode = targetNode;
      slot.highlightUntilMs = performance.now() + 1800;
      slot.scanUntilMs = performance.now() + 900;
    }
    if (matchedItem && matchedItem.info) {
      showPartHud(slot, matchedItem.info);
    }
    markInteraction();
    renderSlot(slot, performance.now() / 1000);
    kickLoop();
    return Boolean(matchedItem || targetNode);
  }

  function renderPartChips(slot) {
    if (!slot || !slot.partInfos || !slot.partInfos.length) return;
    var wrap = document.getElementById(slot.id + "-part-chips");
    if (!wrap) return;
    var isId = lang() === "id";
    while (wrap.firstChild) wrap.removeChild(wrap.firstChild);
    slot.partInfos.slice(0, 8).forEach(function (item) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "webgl-ctrl-btn pbr-part-chip";
      btn.setAttribute("data-part-id", item.info.partId);
      btn.setAttribute("aria-pressed", slot.selectedPart && slot.selectedPart.partId === item.info.partId ? "true" : "false");
      var rawLbl = isId ? (item.info.label_id || item.info.label_en) : (item.info.label_en || item.info.label_id);
      btn.textContent = rawLbl.length > 26 ? (rawLbl.slice(0, 24) + "..") : rawLbl;
      btn.title = rawLbl;
      btn.addEventListener("click", function () {
        focusPartInSlot(slot, item.info.partId);
      });
      wrap.appendChild(btn);
    });
    if (slot.selectedPart) showPartHud(slot, slot.selectedPart);
  }

  function raycastPickSlot(slot, clientX, clientY) {
    if (!slot || !slot.loaded || !slot.camera || !slot.modelRoot || !window.OBP_THREE) return;
    var THREE = window.OBP_THREE.THREE;
    var rect = slot.canvas.getBoundingClientRect();
    if (rect.width < 10 || rect.height < 10) return;
    var ndc = new THREE.Vector2(
      ((clientX - rect.left) / rect.width) * 2 - 1,
      -((clientY - rect.top) / rect.height) * 2 + 1
    );
    var ray = new THREE.Raycaster();
    ray.setFromCamera(ndc, slot.camera);
    var hits = ray.intersectObject(slot.modelRoot, true);
    for (var i = 0; i < hits.length; i += 1) {
      var cur = hits[i].object;
      while (cur) {
        if (cur.userData && cur.userData.partInfo) {
          showPartHud(slot, cur.userData.partInfo);
          return;
        }
        cur = cur.parent;
      }
    }
  }

  function disposeXrayClones(slot) {
    if (!slot || !slot.xrayClones || slot.xrayClones.size === 0) return;
    slot.xrayClones.forEach(function (matOrArr) {
      var list = Array.isArray(matOrArr) ? matOrArr : [matOrArr];
      list.forEach(function (m) {
        if (m && typeof m.dispose === "function") m.dispose();
      });
    });
    slot.xrayClones.clear();
  }

  /* Single source of truth for Wireframe & X-Ray Housing material state (safe with gltf-transform dedup) */
  function applyViewState(slot) {
    if (!slot || !slot.loaded || !slot.origMaterials) return;
    var THREE = window.OBP_THREE && window.OBP_THREE.THREE;
    if (!THREE) return;
    var wfOn = Boolean(slot.wireframe);
    var xrayOn = Boolean(slot.xray) && slot.housingMeshes && slot.housingMeshes.size > 0;

    // Dispose temporary X-Ray clones whenever X-Ray is inactive or overridden by Wireframe
    if (!xrayOn || wfOn) {
      disposeXrayClones(slot);
    }

    slot.origMaterials.forEach(function (origMat, mesh) {
      if (wfOn) {
        mesh.material = sharedWireframeMat;
        mesh.renderOrder = 0;
      } else if (xrayOn && slot.housingMeshes.has(mesh)) {
        var xMat = slot.xrayClones.get(mesh);
        if (!xMat) {
          var makeXray = function (src) {
            var c = src.clone();
            c.transparent = true;
            c.opacity = 0.24;
            c.depthWrite = false;
            c.side = THREE.DoubleSide;
            c.needsUpdate = true;
            return c;
          };
          xMat = Array.isArray(origMat) ? origMat.map(makeXray) : makeXray(origMat);
          slot.xrayClones.set(mesh, xMat);
        }
        mesh.material = xMat;
        // Housing renders after solid internal parts (renderOrder=0) to avoid alpha-sorting artifacts
        mesh.renderOrder = 2;
      } else {
        mesh.material = origMat;
        mesh.renderOrder = 0;
      }
    });

    if (slot.modelRoot) {
      slot.modelRoot.traverse(function (o) {
        if (o.isLineSegments && o.name && o.name.indexOf("cad_edges_") === 0) {
          o.visible = !wfOn;
        }
      });
    }

    document.querySelectorAll('[data-pbr-wireframe="' + slot.id + '"]').forEach(function (wb) {
      wb.setAttribute("aria-pressed", wfOn ? "true" : "false");
      wb.classList.toggle("is-active", wfOn);
    });
    document.querySelectorAll('[data-pbr-xray="' + slot.id + '"]').forEach(function (xb) {
      xb.setAttribute("aria-pressed", xrayOn ? "true" : "false");
      xb.classList.toggle("is-active", xrayOn);
    });
    if (slot.canvas) {
      slot.canvas.setAttribute("data-wireframe", wfOn ? "true" : "false");
      slot.canvas.setAttribute("data-xray", xrayOn ? "true" : "false");
    }
  }

  function resetSlotView(slot) {
    if (!slot) return;
    if (slot.demoPlaying) stopSlotDemo(slot, false);
    var dc = DEFAULT_CAMS[slot.kind] || DEFAULT_CAMS["pbr-motor-inka"];
    slot.cam = { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz };
    slot.targetCam = { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz };
    slot.explode = 0;
    slot.targetExplode = 0;
    slot.scrollYawOffset = 0;
    slot.topViewActive = false;
    slot.userOverride = false;
    slot.wireframe = false;
    slot.xray = false;
    var er = document.getElementById(slot.id + "-exp");
    var ev = document.getElementById(slot.id + "-exp-val");
    if (er) er.value = "0";
    if (ev) ev.textContent = "0%";
    if (slot.loaded) {
      applyExplode(slot.modelRoot, 0);
      applyViewState(slot);
      markInteraction();
      renderSlot(slot, performance.now() / 1000);
    }
    var badge = document.getElementById(slot.id + "-demo-badge");
    if (badge) {
      badge.textContent = lang() === "id" ? "Tampilan direset (0%)" : "View reset (0%)";
    }
  }

  function disposeSlot(slot) {
    if (!slot) return;
    slot.demoPlaying = false;
    slot.demoElapsedSec = 0;
    disposeXrayClones(slot);
    if (slot.clonedLedMats) {
      slot.clonedLedMats.forEach(function (m) {
        if (m && typeof m.dispose === "function") m.dispose();
      });
      slot.clonedLedMats = [];
    }
    if (slot.base && slot.base.scene) {
      slot.base.scene.traverse(function (o) {
        if (o.isLineSegments && o.geometry) o.geometry.dispose();
        if (o.isMesh && o.geometry) o.geometry.dispose();
      });
    }
    if (slot.origMaterials) slot.origMaterials.clear();
  }

  function showSlotFallbackError(slot) {
    if (slot.canvas) slot.canvas.setAttribute("data-model-loaded", "error");
    var media = slot.canvas && slot.canvas.closest(".studio-3d-media");
    if (media) media.classList.add("is-photo-mode");
    var heroWrap = slot.canvas && slot.canvas.closest(".hero-3d-wrap");
    if (heroWrap) {
      heroWrap.classList.remove("is-3d-live");
      heroWrap.classList.add("is-2d-fallback");
    }
    var badge = document.getElementById(slot.id + "-demo-badge");
    if (badge) {
      badge.textContent = lang() === "id"
        ? "WebGL tidak tersedia - menampilkan fallback Poster Studio / Pinout SVG"
        : "WebGL unavailable - showing Studio Poster / Pinout SVG fallback";
    }
  }

  function syncTechPanelFromManifest(slot, meta) {
    if (!slot || !meta) return;
    var panel = document.querySelector('[data-pbr-tech-panel="' + slot.id + '"]');
    if (!panel) return;
    var isId = lang() === "id";
    var fmtNum = function (n) {
      return Number(n || 0).toLocaleString(isId ? "id-ID" : "en-US");
    };
    var kbFixed = Number(meta.size_kb || 0).toFixed(1);
    var kbStr = isId ? kbFixed.replace(".", ",") : kbFixed;
    var tEl = panel.querySelector("[data-tech-tris]");
    var dEl = panel.querySelector("[data-tech-dc]");
    var kEl = panel.querySelector("[data-tech-kb]");
    if (tEl && meta.tris) tEl.textContent = fmtNum(meta.tris) + " tris";
    if (dEl && meta.primitives) dEl.textContent = meta.primitives + (isId ? " primitif" : " prims");
    if (kEl && meta.size_kb) kEl.textContent = kbStr + " KB";
  }

  function applyExplode(root, amount) {
    if (!root) return;
    root.traverse(function (o) {
      if (o.userData && o.userData.basePos && Array.isArray(o.userData.explodeVec)) {
        var b = o.userData.basePos;
        var v = o.userData.explodeVec;
        o.position.set(b.x + v[0] * amount, b.y + v[1] * amount, b.z + v[2] * amount);
      }
    });
  }

  function setMatTint(obj, colorHex, emissiveHex, intensity) {
    if (!obj) return;
    obj.traverse(function (o) {
      if (o.isMesh && o.material) {
        var mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach(function (mat) {
          if (colorHex != null && mat.color) mat.color.setHex(colorHex);
          if (emissiveHex != null && mat.emissive) mat.emissive.setHex(emissiveHex);
          if (intensity != null && "emissiveIntensity" in mat) mat.emissiveIntensity = intensity;
        });
      }
    });
  }

  function updateSlotAnimation(slot, tSec) {
    if (!slot.loaded) return;
    var n = slot.nodes;
    var st = slot.state;
    var kind = slot.kind;
    var simSnap = (window.OBP_SIM && typeof window.OBP_SIM.getState === "function") ? window.OBP_SIM.getState(slot.id) : null;
    var tel = (simSnap && simSnap.telemetry) ? simSnap.telemetry : null;

    if (slot.isMini) {
      slot.modelRoot.rotation.y = tSec * 0.85;
      slot.modelRoot.rotation.x = Math.sin(tSec * 0.6) * 0.14;
      return;
    }

    applyExplode(slot.modelRoot, slot.explode);

    if (kind === "pbr-motor-inka" || kind === "pbr-hero-motor") {
      var mode = (simSnap && simSnap.mode) || st.mode || "normal";
      var isTrip = tel ? Boolean(tel.nvsLatched) : (mode === "trip" || mode === "simtrip" || mode === "estop" || mode === "overcurrent" || mode === "thermal" || mode === "voltage_fault");
      var isStandby = tel ? (tel.statusCode === "STANDBY") : false;
      var isInrush = tel ? (tel.statusCode === "DEBOUNCE" || mode === "dol_inrush") : (mode === "inrush" || mode === "dol_inrush" || mode === "fault");
      var isThermM = tel ? (tel.tempC >= 100.0 || tel.tripReason === "PT100") : (mode === "thermal");
      var isVoltM = tel ? (tel.voltageV < 342.0 || tel.tripReason === "UNDERVOLT") : (mode === "voltage_fault");
      var rpmRatio = tel ? (tel.rpm / 1465.0) : (isTrip ? 0 : (isInrush ? 1.35 : 1.0));
      var k1Open = tel ? !tel.k1Closed : isTrip;
      if (n.grp_rotor_shaft) n.grp_rotor_shaft.rotation.x = (isTrip || isStandby || rpmRatio <= 0.01) ? 0 : (tSec * 4.6 * Math.max(0.35, rpmRatio));
      if (n.grp_plunger) {
        if (n.grp_plunger.userData.baseZ == null) n.grp_plunger.userData.baseZ = n.grp_plunger.position.z;
        n.grp_plunger.position.z = n.grp_plunger.userData.baseZ + (k1Open ? 0.06 : 0.0);
      }
      setMatTint(n.led_contactor_plunger, isTrip ? 0xfda4af : (isInrush ? 0xfde68a : (isStandby ? 0x64748b : 0x5eead4)), isTrip ? 0xe11d48 : (isInrush ? 0xd97706 : (isStandby ? 0x1e293b : 0x14b8a6)), isStandby ? 0.25 : 1.45);
      setMatTint(n.led_core1, isVoltM ? 0xfde68a : (isTrip ? 0xfda4af : (isInrush ? 0xfde68a : 0x5eead4)), isVoltM ? 0xd97706 : (isTrip ? 0xe11d48 : (isInrush ? 0xd97706 : 0x14b8a6)), 1.45);
      setMatTint(n.led_pt100, isThermM ? 0xfda4af : (isTrip ? 0xfde68a : 0x5eead4), isThermM ? 0xe11d48 : (isTrip ? 0xd97706 : 0x14b8a6), isThermM ? 1.75 : 1.4);
      setMatTint(n.fx_opto_wall, isTrip ? 0xfda4af : (isInrush ? 0xfde68a : 0x5eead4), null, null);
    } else if (kind === "pbr-pln-pdkb") {
      var pmPln = (simSnap && simSnap.mode) || st.mode || "pdkb_live";
      var out = tel ? !tel.energized : (pmPln === "outage");
      var isLbs = tel ? (!tel.lbsClosed || pmPln === "lbs_switch") : (pmPln === "lbs_switch");
      var isK3 = pmPln === "k3_trafo";
      if (n.grp_pdkb_truck) n.grp_pdkb_truck.visible = !out;
      if (n.grp_pdkb_bucket) {
        if (n.grp_pdkb_bucket.userData.baseX == null) n.grp_pdkb_bucket.userData.baseX = n.grp_pdkb_bucket.position.x;
        n.grp_pdkb_bucket.position.x = n.grp_pdkb_bucket.userData.baseX + Math.sin(tSec * (isK3 ? 0.5 : 1.1)) * (isK3 ? 0.02 : 0.04);
      }
      setMatTint(n.led_pmt_status, out ? 0xfda4af : (isLbs ? 0xfde68a : 0x5eead4), out ? 0xe11d48 : (isLbs ? 0xd97706 : 0x14b8a6), 1.5);
      if (n.fx_jumper_bypass) n.fx_jumper_bypass.visible = !out;
      if (n.fx_wires_20kv) setMatTint(n.fx_wires_20kv, out ? 0x64748b : (isK3 ? 0x5eead4 : 0xfde68a), out ? 0x4c0519 : (isK3 ? 0x0f766e : 0xd97706), out ? 0.18 : 1.4);
      for (var w = 0; w < 3; w += 1) {
        setMatTint(n["fx_wire_" + w], out ? 0x64748b : 0xfde68a, out ? 0x4c0519 : 0xd97706, out ? 0.18 : 1.4);
      }
    } else if (kind === "pbr-kkn-cingkrang") {
      var kMode = (simSnap && simSnap.mode) || st.mode || "night_ldr";
      var isOvercast = tel ? Boolean(tel.overcast) : (kMode === "overcast");
      var hr = tel ? Number(tel.hour) : (st.hour != null ? Number(st.hour) : ((kMode === "day" || kMode === "day_charge") ? 12 : (isOvercast ? 15 : 21)));
      var night = tel ? Boolean(tel.lampsOn) : (!isOvercast && (hr < 6 || hr >= 18));
      slot.base.key.intensity = night ? 0.62 : (isOvercast ? 1.25 : 2.35);
      slot.base.scene.background.setHex(night ? 0x070d16 : (isOvercast ? 0x16202c : 0x102234));
      if (n.fx_cones_all) n.fx_cones_all.visible = night;
      if (n.led_lamps_all) setMatTint(n.led_lamps_all, night ? 0xfef08a : 0x94a3b8, night ? 0xf59e0b : 0x1e293b, night ? 1.65 : 0.05);
      for (var p = 1; p <= 6; p += 1) {
        if (n["fx_cone_" + p]) n["fx_cone_" + p].visible = night;
        setMatTint(n["led_lamp_" + p], night ? 0xfef08a : 0x94a3b8, night ? 0xf59e0b : 0x1e293b, night ? 1.6 : 0.05);
      }
    } else if (kind === "pbr-plc-s71200") {
      var plcM = (simSnap && simSnap.mode) || st.mode || "auto_cycle";
      var es = tel ? !tel.iStopNC : (plcM === "estop");
      var isLowLvl = tel ? Boolean(tel.qRefill) : (plcM === "low_level");
      var isThermH = tel ? Boolean(tel.qHeater) : (plcM === "thermal_hold");
      var cyc = (es || isLowLvl) ? 0.48 : (tSec * 0.24) % 1;
      var atSens = tel ? Boolean(tel.i02Sensor) : (cyc > 0.35 && cyc < 0.68);
      var filling = tel ? Boolean(tel.qFillValve) : (!es && !isLowLvl && atSens);
      var qConv = tel ? Boolean(tel.qConveyor) : (!es && !isLowLvl && !filling);
      var bx = tel ? Number(tel.bottleX) : (cyc < 0.35 ? (-1.65 + (cyc / 0.35) * 1.65) : (cyc < 0.68 ? 0 : ((cyc - 0.68) / 0.32) * 1.75));
      var fp = tel ? Number(tel.fillFrac) : (isLowLvl ? 0.25 : (cyc < 0.35 ? 0.12 : (cyc < 0.68 ? (0.12 + ((cyc - 0.35) / 0.33) * 0.88) : 1.0)));
      if (n.inst_bottle_1) n.inst_bottle_1.position.x = bx;
      if (n.fx_fill_level && n.fx_fill_level.userData.baseScale) {
        n.fx_fill_level.scale.y = n.fx_fill_level.userData.baseScale.y * Math.max(0.08, fp);
      }
      if (n.fx_fluid_stream) n.fx_fluid_stream.visible = filling;
      setMatTint(n.fx_laser_i02, atSens ? 0xfde68a : 0x5eead4, atSens ? 0xd97706 : 0x14b8a6, 1.3);
      setMatTint(n.led_i01_estop, es ? 0xfda4af : 0x5eead4, es ? 0xe11d48 : 0x14b8a6, 1.5);
      setMatTint(n.led_i02_sensor, atSens ? 0xfde68a : 0x334155, atSens ? 0xd97706 : 0x000000, atSens ? 1.4 : 0.1);
      setMatTint(n.led_q00_conv, qConv ? 0x5eead4 : 0x334155, qConv ? 0x14b8a6 : 0x000000, qConv ? 1.35 : 0.1);
      setMatTint(n.led_q01_fill, filling ? 0x60a5fa : 0x334155, filling ? 0x2563eb : 0x000000, filling ? 1.55 : 0.1);
      setMatTint(n.led_q04_heat, isThermH ? 0xfde68a : 0x334155, isThermH ? 0xd97706 : 0x000000, isThermH ? 1.75 : 0.12);
    } else if (kind === "pbr-enterprise-sha256") {
      var eMode = (simSnap && simSnap.mode) || st.mode || "sod_flow";
      var etag = eMode === "etag" || eMode === "etag_304";
      var is409 = eMode === "occ_409";
      var is422 = eMode === "lock_422";
      var hi = tel ? Number(tel.activeDiv || 1) : ((Math.floor(tSec * 1.5) % 6) + 1);
      if (n.grp_sha256_vault) n.grp_sha256_vault.rotation.y = tSec * (etag ? 1.9 : (is422 ? 0.15 : 0.75));
      if (n.grp_etag_ring) n.grp_etag_ring.rotation.y = -tSec * (etag ? 1.7 : (is409 ? 0.1 : 0.6));
      if (n.led_sha256_core) setMatTint(n.led_sha256_core, is422 ? 0xfda4af : (etag ? 0x5eead4 : 0x60a5fa), is422 ? 0xe11d48 : (etag ? 0x14b8a6 : 0x2563eb), 1.6);
      for (var d = 1; d <= 6; d += 1) {
        var act = d === hi || etag;
        var col = is409 ? 0xfde68a : (is422 ? 0xfda4af : (act ? 0x5eead4 : 0x3b82f6));
        var em = is409 ? 0xd97706 : (is422 ? 0xe11d48 : (act ? 0x14b8a6 : 0x1d4ed8));
        setMatTint(n["led_div_" + d], col, em, act || is409 || is422 ? 1.5 : 0.35);
      }
    } else if (kind === "pbr-thesis-paddy") {
      var tMode = (simSnap && simSnap.mode) || st.mode || "lte_uplink";
      var sc = tMode === "scan" || tMode === "soil_nb_field";
      var isOff = tel ? !tel.lteOnline : (tMode === "sd_offline");
      var isSol = tMode === "solar_charge" || (tel && tel.pvIrrad >= 90);
      if (n.fx_rf_ring && n.fx_rf_ring.userData.baseScale) {
        n.fx_rf_ring.visible = !isOff;
        var u = (tSec * 0.8) % 1;
        n.fx_rf_ring.scale.copy(n.fx_rf_ring.userData.baseScale).multiplyScalar(0.55 + u * 1.15);
      }
      setMatTint(n.led_soil_scan, isOff ? 0xfda4af : (sc || isSol ? 0xfde68a : 0x5eead4), isOff ? 0xe11d48 : (sc || isSol ? 0xd97706 : 0x14b8a6), 1.5);
    } else if (kind === "pbr-fire-ews") {
      var fm = (simSnap && simSnap.mode) || st.mode || "stage1_waspada";
      var fVotes = tel ? Number(tel.votes) : (fm === "stage2_bahaya" ? 2 : (fm === "stage1_waspada" ? 1 : 0));
      var isBahaya = tel ? (tel.stage === 2) : (fm === "stage2_bahaya" || fm === "siren");
      var isWaspada = tel ? (tel.stage === 1) : (fm === "stage1_waspada" || fm === "stage2");
      var isSafe = tel ? (tel.stage === 0) : (fm === "stage0_normal" || fm === "safe");
      var isStrobe3 = fVotes >= 3 && (isReduced() || Math.sin(tSec * 15.7) > 0);
      // Firmware EWS_Kebakaran_Hutan.ino: 0/3 Green (buzzer OFF), 1/3 Yellow + 200ms beep, 2/3 Red + 500ms pulse, 3/3 5x all-LED strobe + 1kHz
      setMatTint(n.led_stage1_green, (isSafe || isStrobe3) ? 0x5eead4 : 0x334155, (isSafe || isStrobe3) ? 0x14b8a6 : 0x000000, (isSafe || isStrobe3) ? 1.5 : 0.1);
      setMatTint(n.led_stage2_yellow, (isWaspada || isStrobe3) ? 0xfde68a : 0x334155, (isWaspada || isStrobe3) ? 0xd97706 : 0x000000, (isWaspada || isStrobe3) ? 1.55 : 0.1);
      setMatTint(n.led_stage3_red, ((isBahaya && fVotes < 3) || isStrobe3) ? 0xfda4af : 0x334155, ((isBahaya && fVotes < 3) || isStrobe3) ? 0xe11d48 : 0x000000, ((isBahaya && fVotes < 3) || isStrobe3) ? 1.65 : 0.1);
      if (n.fx_buzzer_ring && n.fx_buzzer_ring.userData.baseScale) {
        var beep1 = isWaspada && (isReduced() || ((tSec % 1.2) < 0.25));
        n.fx_buzzer_ring.visible = isBahaya || beep1;
        var bp = isReduced() ? 1.0 : (0.75 + ((tSec * (isBahaya ? 2.2 : 1.4)) % 1) * (isBahaya ? 0.95 : 0.55));
        n.fx_buzzer_ring.scale.copy(n.fx_buzzer_ring.userData.baseScale).multiplyScalar(bp);
      }
    } else if (kind === "pbr-hydroponic") {
      var hMode = (simSnap && simSnap.mode) || st.mode || "water_ok";
      var lowW = tel ? Boolean(tel.isLow) : (hMode === "low" || hMode === "water_low");
      var isHttp = hMode === "http_mysql";
      if (n.fx_water_level && n.fx_water_level.userData.baseScale) {
        var targetFill = tel ? Number(tel.fillRatio) : (lowW ? 0.34 : 0.88);
        n.fx_water_level.scale.y = n.fx_water_level.userData.baseScale.y * Math.max(0.10, targetFill + Math.sin(tSec * 1.4) * 0.025);
      }
      if (n.fx_sonar_cone && n.fx_sonar_cone.userData.baseScale) {
        var spWave = 0.85 + ((tSec * 1.1) % 1) * 0.3;
        n.fx_sonar_cone.scale.y = n.fx_sonar_cone.userData.baseScale.y * spWave;
      }
      setMatTint(n.led_water_ok, !lowW ? (isHttp ? 0x60a5fa : 0x5eead4) : 0x334155, !lowW ? (isHttp ? 0x2563eb : 0x14b8a6) : 0x000000, !lowW ? 1.5 : 0.1);
      setMatTint(n.led_water_low, lowW ? 0xfda4af : 0x334155, lowW ? 0xe11d48 : 0x000000, lowW ? 1.6 : 0.1);
    } else if (kind === "pbr-smart-parking") {
      var pm = (simSnap && simSnap.mode) || st.mode || "bay_occupied";
      var isOcc = tel ? Boolean(tel.carPresent) : !(pm === "free" || pm === "bay_clear");
      var isTherm = tel ? Boolean(tel.tempHigh) : (pm === "thermal" || pm === "thermal_alert");
      var isNight = tel ? Boolean(tel.ldrDark) : (pm === "night_lamp" || isTherm);
      var isShock = tel ? Boolean(tel.shockTrig) : (pm === "shock_alarm");
      if (n.grp_car_bay1) n.grp_car_bay1.visible = isOcc;
      // Firmware smart-parking-arduino-uno.ino: D10=TCRT5000 occ (led_bay_occupied), D11=SW-420 shock LED (led_bay_free node), D8=DHT22 thermal (led_thermal_warn)
      setMatTint(n.led_bay_occupied, isOcc ? 0xfda4af : 0x334155, isOcc ? 0xe11d48 : 0x000000, isOcc ? 1.5 : 0.1);
      setMatTint(n.led_bay_free, isShock ? 0xfda4af : 0x334155, isShock ? 0xe11d48 : 0x000000, isShock ? 1.65 : 0.1);
      setMatTint(n.led_thermal_warn, isTherm ? 0xfde68a : 0x334155, isTherm ? 0xd97706 : 0x000000, isTherm ? 1.65 : 0.1);
      setMatTint(n.led_park_lamp, isNight ? 0xfef08a : 0x94a3b8, isNight ? 0xf59e0b : 0x1e293b, isNight ? 1.65 : 0.12);
      if (n.fx_uart_bus) {
        var pulseOn = Math.sin(tSec * (isShock ? 14.0 : 8.0)) > 0;
        setMatTint(n.fx_uart_bus, isShock ? 0xfda4af : (pulseOn ? 0x60a5fa : 0x3b82f6), isShock ? 0xe11d48 : (pulseOn ? 0x2563eb : 0x1d4ed8), pulseOn || isShock ? 1.6 : 0.55);
      }
    } else if (kind === "pbr-java-career-map") {
      var focus = (tel && tel.activePin) || st.activePin || "inka";
      Object.keys(JAVA_PINS).forEach(function (k) {
        var isHi = focus === "all_route" || k === focus;
        var pin = n["led_pin_" + k];
        var ring = n["fx_ring_" + k];
        if (pin && pin.userData.baseScale) {
          pin.rotation.y = tSec * (isHi ? 2.2 : 0.8);
          pin.scale.copy(pin.userData.baseScale).multiplyScalar(isHi ? 1.22 : 0.90);
        }
        if (ring && ring.userData.baseScale) {
          ring.scale.copy(ring.userData.baseScale).multiplyScalar(isHi ? (1.14 + Math.sin(tSec * 3) * 0.10) : 0.90);
        }
      });
    }
  }

  function getCallouts(slot) {
    var st = slot.state;
    var isId = lang() === "id";
    var k = slot.kind;
    var exp = slot.explode || 0;
    if (k === "pbr-hero-motor") return [];
    if (k === "pbr-motor-inka") {
      var m0 = st.mode || "normal";
      var txt0 = (m0 === "trip" || m0 === "overcurrent")
        ? (isId ? "TRIP ARUS LEBIH 29,49 A (NVS)" : "OVERCURRENT TRIP 29.49 A (NVS)")
        : (m0 === "thermal" ? (isId ? "TRIP TERMAL PT100 >= 100,0 \u00b0C" : "PT100 THERMAL TRIP >= 100.0 \u00b0C")
        : (m0 === "voltage_fault" ? (isId ? "GANGGUAN TEGANGAN < 342 VAC" : "VOLTAGE FAULT < 342 VAC")
        : ((m0 === "inrush" || m0 === "dol_inrush") ? (isId ? "INRUSH DOL 6x (DEBOUNCE 7,0 s)" : "6x DOL INRUSH (7.0 s DEBOUNCE)") : (isId ? "15 kW · 25,64 A NORMAL" : "15 kW · 25.64 A NORMAL"))));
      var isAl = m0 === "trip" || m0 === "overcurrent" || m0 === "thermal" || m0 === "voltage_fault";
      var isWr = m0 === "inrush" || m0 === "dol_inrush";
      return [
        { pos: [-1.52, 0.88 + exp * 0.28, -0.05], text: txt0, col: isAl ? "#FDA4AF" : (isWr ? "#FDE68A" : "#5EEAD4") },
        { pos: [-0.08, 0.72 + exp * 0.68, -0.05], text: isId ? "ISOLASI EL817 5 kV" : "EL817 5 kV ISOLATION", col: "#5EEAD4" },
        { pos: [1.74, 0.66 + exp * 0.20, -0.35], text: "PM2230 + ESP32 CORE 1/0", col: "#93C5FD" },
      ];
    }
    if (k === "pbr-pln-pdkb") {
      var pmP = st.mode || "pdkb_live";
      var out = pmP === "outage";
      var topTxt = out ? (isId ? "TANPA PDKB: PADAM" : "NO PDKB: OUTAGE")
        : (pmP === "lbs_switch" ? (isId ? "LBS / PMT VAKUM 20 kV · TRANSFER" : "20 kV LBS / VACUUM PMT · TRANSFER")
        : (pmP === "k3_trafo" ? (isId ? "K3 TRAFO 20 kV/400 V + LA/FCO (0 K3)" : "K3 20 kV/400 V TRAFO + LA/FCO (0 HSE/K3)")
        : (isId ? "20 kV PDKB AKTIF · SAIDI -53,4% · 0 K3" : "20 kV PDKB LIVE · SAIDI -53.4% · 0 HSE/K3")));
      return [
        { pos: [-0.28, 2.26 + exp * 0.55, -0.42], text: topTxt, col: out ? "#FDA4AF" : "#FDE68A" },
        { pos: [-1.62, 0.64 + exp * 0.20, -0.35], text: out ? (isId ? "PMT TERBUKA" : "PMT OPEN") : (isId ? "PMT VAKUM / LBS TERTUTUP" : "VACUUM PMT / LBS CLOSED"), col: out ? "#FDA4AF" : "#5EEAD4" },
      ];
    }
    if (k === "pbr-kkn-cingkrang") {
      var km = st.mode || "night_ldr";
      var ov = km === "overcast";
      var hr = st.hour != null ? Number(st.hour) : ((km === "day" || km === "day_charge") ? 12 : (ov ? 15 : 21));
      var ng = !ov && (hr < 6 || hr >= 18);
      return [
        { pos: [-1.42, 0.42 + exp * 0.25, -1.04], text: isId ? "PANGGUNG" : "STAGE", col: "#CBD5E1" },
        { pos: [1.22, 0.38 + exp * 0.20, -0.78], text: isId ? "TAMAN" : "GARDEN", col: "#86EFAC" },
        { pos: [0.0, -0.15 + exp * 0.14, 1.38], text: isId ? "PARKIR" : "PARKING", col: "#93C5FD" },
        { pos: [0.0, 1.66 + exp * 0.52, 0.0], text: ov ? (isId ? "RTH CINGKRANG · MENDUNG (DURASI LEBIH SINGKAT)" : "RTH CINGKRANG · OVERCAST (SHORTER RUNTIME)") : (ng ? (isId ? "RTH CINGKRANG · 6 TITIK LED (~11-12 JAM)" : "RTH CINGKRANG · 6 LED POINTS (~11-12 h)") : (isId ? "RTH CINGKRANG · PENGISIAN SURYA SIANG" : "RTH CINGKRANG · DAYTIME SOLAR CHARGE")), col: ng ? "#FDE68A" : "#5EEAD4" },
      ];
    }
    if (k === "pbr-plc-s71200") {
      var pm4 = st.mode || "auto_cycle";
      var es = pm4 === "estop";
      var ll = pm4 === "low_level";
      var th = pm4 === "thermal_hold";
      return [
        { pos: [-1.52, 1.12 + exp * 0.52, -0.96], text: es ? (isId ? "E-STOP NC %I0.1 TERPUTUS!" : "E-STOP NC %I0.1 TRIPPED!") : (ll ? (isId ? "LEVEL < 50 L · KATUP %Q0.6 + ALARM %Q0.5" : "LEVEL < 50 L · REFILL %Q0.6 + ALARM %Q0.5") : (isId ? "SIEMENS S7-1200 · FOTOLISTRIK + KATUP 5 s" : "SIEMENS S7-1200 · PHOTOELECTRIC + 5 s VALVE")), col: (es || ll) ? "#FDA4AF" : "#5EEAD4" },
        { pos: [1.15, 1.54 + exp * 0.45, -0.55], text: es ? (isId ? "OUTPUT MATI AMAN" : "FAIL-SAFE HALT") : (th ? (isId ? "PEMANAS %Q0.4 AKTIF (< 63,0 \u00b0C)" : "HEATER %Q0.4 ACTIVE (< 63.0 \u00b0C)") : (isId ? "Pemanas < 63,0 \u00b0C · E-Stop NC" : "Heater < 63.0 \u00b0C · E-Stop NC")), col: es ? "#FDA4AF" : (th ? "#FDE68A" : "#93C5FD") },
      ];
    }
    if (k === "pbr-enterprise-sha256") {
      var em = st.mode || "sod_flow";
      var et = em === "etag" || em === "etag_304";
      var topE = et ? (isId ? "HTTP 304 ETag (-85% PAYLOAD)" : "HTTP 304 ETag (-85% PAYLOAD)")
        : (em === "occ_409" ? (isId ? "HTTP 409 OCC · BLOKIR TULIS USANG" : "HTTP 409 OCC · STALE-WRITE GUARD")
        : (em === "lock_422" ? (isId ? "HTTP 422 · KUNCI STATUS APPROVED" : "HTTP 422 · APPROVED IMMUTABLE LOCK")
        : (isId ? "TATA KELOLA RBAC SoD 6 DIVISI" : "6-DIVISION SoD RBAC GOVERNANCE")));
      return [
        { pos: [0.0, 1.18 + exp * 0.68, 0.0], text: topE, col: em === "lock_422" ? "#FDA4AF" : (et ? "#5EEAD4" : "#FDE68A") },
        { pos: [0.0, -0.68, 1.85 + exp * 0.45], text: isId ? "SEGEL SHA-256 · 394 TES · 6.255 ASERSI" : "SHA-256 SEAL · 394 TESTS · 6,255 ASSERTS", col: "#93C5FD" },
      ];
    }
    if (k === "pbr-thesis-paddy") {
      var tm6 = st.mode || "lte_uplink";
      var sc = tm6 === "scan" || tm6 === "soil_nb_field";
      var off = tm6 === "sd_offline";
      var sol = tm6 === "solar_charge";
      return [
        { pos: [-0.28, 2.30 + exp * 0.52, -0.15], text: off ? (isId ? "OFFLINE · REKAM MICROSD SPI (D10-D13)" : "OFFLINE · MICROSD SPI LOGGER (D10-D13)") : (sol ? (isId ? "SURYA 12 V 7 Ah SLA + PWM SCC + XL4015" : "SOLAR 12 V 7 Ah SLA + PWM SCC + XL4015") : "SIM7000E 4G LTE / NB-IoT · 12 V 7 Ah SLA"), col: off ? "#FDA4AF" : "#93C5FD" },
        { pos: [1.26, -0.54 + exp * 0.12, 0.72], text: sc ? (isId ? "NB TANAH UNO Q10 LAPANGAN · 6 SAMPEL" : "FIELD SOIL NB (UNO Q10) · 6 SAMPLES") : (isId ? "FC-28 (93,34%, n=50) · TCS3200" : "FC-28 (93.34%, n=50) · TCS3200"), col: "#FDE68A" },
      ];
    }
    if (k === "pbr-fire-ews") {
      var fm0 = st.mode || "stage1_waspada";
      var isB = fm0 === "stage2_bahaya" || fm0 === "siren";
      var isS = fm0 === "stage0_normal" || fm0 === "safe";
      return [
        { pos: [0.0, 0.92 + exp * 0.45, 0.0], text: isB ? (isId ? "TAHAP 2 BAHAYA (>= 2/3) · BUZZER PIEZO GPIO 23" : "STAGE 2 BAHAYA (>= 2/3) · PIEZO BUZZER GPIO 23") : (isS ? (isId ? "TAHAP 0 NORMAL (0/3) · LED HIJAU GPIO 2" : "STAGE 0 NORMAL (0/3) · GREEN LED GPIO 2") : (isId ? "TAHAP 1 WASPADA (1/3) · LED KUNING GPIO 4" : "STAGE 1 WASPADA (1/3) · YELLOW LED GPIO 4")), col: isB ? "#FDA4AF" : (isS ? "#5EEAD4" : "#FDE68A") },
        { pos: [0.95 + exp * 0.35, 0.32, 0.25], text: isId ? "IR + DHT11 + MQ-135 (PEMBAGI REV B · ROC SIM)" : "IR + DHT11 + MQ-135 (REV B DIVIDER · SIM ROC)", col: "#93C5FD" },
      ];
    }
    if (k === "pbr-hydroponic") {
      var hm0 = st.mode || "water_ok";
      var lw0 = hm0 === "low" || hm0 === "water_low";
      var ht0 = hm0 === "http_mysql";
      return [
        { pos: [0.0, 1.25 + exp * 0.55, 0.0], text: lw0 ? (isId ? "HC-SR04 >= 20,0 cm · LED2 KURANG (MONITORING)" : "HC-SR04 >= 20.0 cm · LED2 KURANG (MONITORING)") : (ht0 ? (isId ? "POST PREPARED-SQL -> MYSQL sensor_data" : "PREPARED-SQL POST -> MYSQL sensor_data") : (isId ? "HC-SR04 < 20,0 cm · LED1 CUKUP (AS-BUILT)" : "HC-SR04 < 20.0 cm · LED1 CUKUP (AS-BUILT)")), col: lw0 ? "#FDA4AF" : "#5EEAD4" },
        { pos: [1.05 + exp * 0.55, 0.38, 0.15], text: isId ? "REV B: PEMBAGI ECHO 1k/2k + CUTOFF OPSIONAL" : "REV B: 1k/2k ECHO DIVIDER + OPT. CUTOFF", col: "#93C5FD" },
      ];
    }
    if (k === "pbr-smart-parking") {
      var pm0 = st.mode || "bay_occupied";
      var isC = pm0 === "free" || pm0 === "bay_clear";
      var isT = pm0 === "thermal" || pm0 === "thermal_alert";
      var isSh = pm0 === "shock_alarm";
      var isNl = pm0 === "night_lamp";
      var tPark = isC ? (isId ? "SLOT KOSONG (TCRT5000 > 850 · D10 MATI)" : "BAY CLEAR (TCRT5000 > 850 · D10 OFF)")
        : (isT ? (isId ? "PERINGATAN TERMAL DHT22 >= 32,0 \u00b0C (LED D8)" : "DHT22 THERMAL ALERT >= 32.0 \u00b0C (D8 LED)")
        : (isSh ? (isId ? "ALARM GETARAN SW-420 (D7) -> LED D11 + BUZZER D12" : "SW-420 SHOCK ALARM (D7) -> D11 LED + D12 BUZZER")
        : (isNl ? (isId ? "LAMPU MALAM LDR OTOMATIS (A0 -> D9)" : "LDR NIGHT LAMP AUTO-ON (A0 -> D9)")
        : (isId ? "SLOT TERISI (TCRT5000 <= 850 · LED D10)" : "BAY OCCUPIED (TCRT5000 <= 850 · D10 LED)"))));
      return [
        { pos: [-0.45, 0.95 + exp * 0.45, 0.0], text: tPark, col: isC ? "#5EEAD4" : ((isT || isNl) ? "#FDE68A" : "#FDA4AF") },
        { pos: [1.02 + exp * 0.45, 0.42, -0.2], text: isId ? "UNO <-> ESP8266 UART 9.600 bps (PALANG STATIS)" : "UNO <-> ESP8266 9,600 bps UART (STATIC BARRIER)", col: "#93C5FD" },
      ];
    }
    if (k === "pbr-java-career-map") {
      var yStagger = { malang: 1.02, uii: 1.04, pln: 1.38, kkn: 0.72, inka: 1.04 };
      return Object.keys(JAVA_PINS).map(function (pk) {
        var p = JAVA_PINS[pk];
        return { pos: [p.x, yStagger[pk] || 0.96, p.z], text: p.name, col: p.col };
      });
    }
    return [];
  }

  function splitCalloutLines(text, ctx, maxInnerW) {
    var parts = text.split(" · ");
    if (parts.length >= 2) {
      var mid = Math.ceil(parts.length / 2);
      var l1 = parts.slice(0, mid).join(" · ");
      var l2 = parts.slice(mid).join(" · ");
      if (ctx.measureText(l1).width <= maxInnerW && ctx.measureText(l2).width <= maxInnerW) {
        return [l1, l2];
      }
    }
    var words = text.split(/\s+/);
    if (words.length >= 2) {
      var best = Math.ceil(words.length / 2);
      return [words.slice(0, best).join(" "), words.slice(best).join(" ")];
    }
    return [text];
  }

  function drawCallouts(ctx, w, h, camera, labels) {
    if (!labels || !labels.length) return;
    var THREE = window.OBP_THREE.THREE;
    var maxW = Math.max(120, w - 16);
    ctx.save();
    for (var i = 0; i < labels.length; i += 1) {
      var lb = labels[i];
      var v = new THREE.Vector3(lb.pos[0], lb.pos[1], lb.pos[2]).project(camera);
      if (v.z > 1) continue;
      var fontSize = 11;
      ctx.font = "600 " + fontSize + "px ui-monospace, SFMono-Regular, Menlo, monospace";
      var tw = ctx.measureText(lb.text).width + 12;
      while (tw > maxW && fontSize > 8.5) {
        fontSize -= 0.5;
        ctx.font = "600 " + fontSize + "px ui-monospace, SFMono-Regular, Menlo, monospace";
        tw = ctx.measureText(lb.text).width + 12;
      }
      var lines = [lb.text];
      if (tw > maxW) {
        lines = splitCalloutLines(lb.text, ctx, maxW - 12);
        var longest = lines.reduce(function (m, s) { return Math.max(m, ctx.measureText(s).width); }, 0);
        tw = Math.min(maxW, longest + 12);
      } else {
        tw = Math.min(maxW, tw);
      }
      var boxH = lines.length > 1 ? 28 : 17;
      var half = tw * 0.5;
      var rawX = (v.x * 0.5 + 0.5) * w;
      var sx = Math.max(half + 6, Math.min(w - half - 6, rawX));
      var sy = Math.max(20, Math.min(h - boxH, (-v.y * 0.5 + 0.5) * h));
      var x0 = sx - half;
      var y0 = sy - 11;
      ctx.fillStyle = "rgba(11, 15, 20, 0.86)";
      ctx.fillRect(x0, y0, tw, boxH);
      ctx.strokeStyle = lb.col || "#5EEAD4";
      ctx.lineWidth = 1;
      ctx.strokeRect(x0, y0, tw, boxH);
      ctx.fillStyle = lb.col || "#5EEAD4";
      ctx.textAlign = "center";
      if (lines.length > 1) {
        ctx.fillText(lines[0], sx, sy + 1, tw - 8);
        ctx.fillText(lines[1], sx, sy + 12, tw - 8);
      } else {
        ctx.fillText(lines[0], sx, sy + 1, tw - 8);
      }
    }
    ctx.restore();
  }

  function drawScanOverlay(ctx, w, h, slot) {
    if (!slot.scanUntilMs) return;
    var now = performance.now();
    if (now >= slot.scanUntilMs) {
      slot.scanUntilMs = 0;
      return;
    }
    var prog = 1 - (slot.scanUntilMs - now) / 1400;
    var y = Math.round(prog * h);
    ctx.save();
    var grad = ctx.createLinearGradient(0, Math.max(0, y - 28), 0, Math.min(h, y + 6));
    grad.addColorStop(0, "rgba(94, 234, 212, 0.0)");
    grad.addColorStop(0.82, "rgba(94, 234, 212, 0.24)");
    grad.addColorStop(1, "rgba(94, 234, 212, 0.85)");
    ctx.fillStyle = grad;
    ctx.fillRect(0, Math.max(0, y - 28), w, 34);
    ctx.restore();
  }

  function loadSlotModel(slot, forceOptIn) {
    if (slot.loading || slot.loaded || isEco()) return;
    if (!forceOptIn && isHrFastMode() && slot.kind !== "pbr-hero-motor") return;
    slot.loading = true;
    ensureThreeLoaded().then(function (ok) {
      if (!ok || !initSharedRenderer()) {
        slot.loading = false;
        showSlotFallbackError(slot);
        return;
      }
      var THREE = window.OBP_THREE.THREE;
      var MeshoptDecoder = window.OBP_THREE.MeshoptDecoder;
      // Camera FOV strictly 36 deg (industrial CAD telephoto perspective, 34-38 deg range)
      slot.camera = new THREE.PerspectiveCamera(36, 1.5, 0.1, 60);

      if (slot.kind === "pbr-app-preview") {
        var mini = buildMiniAppFallback(slot.param);
        slot.base = mini.base;
        slot.modelRoot = mini.root;
        slot.nodes = mini.nodes;
        slot.isMini = true;
        slot.loaded = true;
        slot.loading = false;
        kickLoop();
        return;
      }

      var decoderReady = (MeshoptDecoder && MeshoptDecoder.ready) ? MeshoptDecoder.ready : Promise.resolve();
      Promise.all([loadManifest(), decoderReady]).then(function (res) {
        var mf = res[0];
        var lookupKey = slot.kind === "pbr-hero-motor" ? "pbr-motor-inka" : slot.kind;
        var meta = (mf && mf.models && mf.models[lookupKey]) || null;
        slot.manifestMeta = meta;
        var rel = (meta && meta.file) || MODEL_FILES[slot.kind];
        if (!rel) {
          slot.loading = false;
          showSlotFallbackError(slot);
          return;
        }
        var loader = new window.OBP_THREE.GLTFLoader();
        if (MeshoptDecoder && typeof loader.setMeshoptDecoder === "function") {
          loader.setMeshoptDecoder(MeshoptDecoder);
        }
        var onParsed = function (gltf) {
          slot.base = createBaseScene(getThemeBgHex(slot.kind), true);
          slot.modelRoot = gltf.scene;
          slot.nodes = indexGlbNodes(gltf.scene, slot);
          addMergedCadEdges(gltf.scene);
          slot.base.scene.add(slot.modelRoot);
          attachContactShadow(slot.base, slot.modelRoot);
          slot.loaded = true;
          slot.loading = false;
          slot.renderedCount = 0;
          applyViewState(slot);
          syncTechPanelFromManifest(slot, meta);
          logPbrEvent("load_ok", slot.id, (meta && meta.size_kb ? meta.size_kb + " KB" : rel));
          if (slot.canvas) {
            slot.canvas.setAttribute("data-model-loaded", "true");
            if (meta && meta.tris) slot.canvas.setAttribute("data-tris", String(meta.tris));
            if (meta && meta.draw_calls) slot.canvas.setAttribute("data-draw-calls", String(meta.draw_calls));
            if (meta && meta.primitives) slot.canvas.setAttribute("data-primitives", String(meta.primitives));
            if (meta && meta.size_kb) slot.canvas.setAttribute("data-size-kb", String(meta.size_kb));
            slot.canvas.setAttribute("data-has-xray", slot.housingMeshes && slot.housingMeshes.size > 0 ? "true" : "false");
          }
          bindScrollParallaxForSlot(slot);
          if (slot.pendingFocusPart) {
            var pf = slot.pendingFocusPart;
            slot.pendingFocusPart = null;
            focusPartInSlot(slot, pf);
          }
          kickLoop();
        };
        var onErr = function () {
          slot.loading = false;
          glErrorCount += 1;
          showSlotFallbackError(slot);
        };
        var fullUrl = getRootPrefix() + rel;
        fetchGlbBuffer(fullUrl).then(function (buf) {
          // Stagger shader/edge compilation across gallery cards to keep main-thread TBT low
          var slotIdx = Math.max(0, slots.indexOf(slot));
          var delayMs = slotIdx === 0 ? 16 : (slotIdx % 5) * 85;
          window.setTimeout(function () {
            loader.parse(buf.slice(0), "", onParsed, onErr);
          }, delayMs);
        }).catch(onErr);
      });
    });
  }

  function renderSlot(slot, tSec) {
    if (!slot.visible || !slot.loaded || !sharedRenderer || contextLost || !slot.ctx2d || isEco()) return;
    var parent = slot.canvas.parentElement;
    if (!parent) return;
    var cw = parent.clientWidth || 320;
    var ch = parent.clientHeight || 200;
    if (cw < 20 || ch < 20) return;

    var dprCap = isMobile() ? 1.25 : 1.75;
    var dpr = Math.min(window.devicePixelRatio || 1, dprCap);
    var tw = Math.min(1200, Math.round(cw * dpr));
    var th = Math.min(675, Math.round(ch * dpr));
    if (slot.canvas.width !== tw || slot.canvas.height !== th) {
      slot.canvas.width = tw;
      slot.canvas.height = th;
    }

    slot.explode += (slot.targetExplode - slot.explode) * 0.14;
    if (!slot.dragging) {
      slot.cam.yaw += (slot.targetCam.yaw - slot.cam.yaw) * 0.08;
      slot.cam.pitch += (slot.targetCam.pitch - slot.cam.pitch) * 0.08;
      slot.cam.dist += (slot.targetCam.dist - slot.cam.dist) * 0.08;
      slot.cam.tx += ((slot.targetCam.tx || 0) - slot.cam.tx) * 0.08;
      slot.cam.ty += ((slot.targetCam.ty || 0) - slot.cam.ty) * 0.08;
      slot.cam.tz += ((slot.targetCam.tz || 0) - slot.cam.tz) * 0.08;
    }

    var motionFrozen = isReduced() || slot.paused || document.documentElement.classList.contains("motion-paused");
    var tUse = motionFrozen ? (slot.frozenT || 0) : tSec;
    if (!motionFrozen) slot.frozenT = tSec;
    var autoYaw = (slot.dragging || motionFrozen || slot.topViewActive) ? 0 : Math.sin(tUse * 0.3 + slot.seed) * 0.09;
    var yaw = slot.cam.yaw + autoYaw + (slot.scrollYawOffset || 0);
    var pitch = Math.max(0.08, Math.min(1.38, slot.cam.pitch));
    var d = slot.cam.dist;

    slot.camera.aspect = tw / Math.max(1, th);
    slot.camera.position.set(
      slot.cam.tx + d * Math.cos(pitch) * Math.sin(yaw),
      slot.cam.ty + d * Math.sin(pitch),
      slot.cam.tz + d * Math.cos(pitch) * Math.cos(yaw)
    );
    slot.camera.lookAt(slot.cam.tx, slot.cam.ty, slot.cam.tz);
    slot.camera.updateProjectionMatrix();

    updateSlotAnimation(slot, tUse);

    sharedRenderer.setSize(tw, th, false);
    sharedRenderer.info.reset();
    sharedRenderer.render(slot.base.scene, slot.camera);
    slot.lastDrawCalls = sharedRenderer.info.render.calls;
    slot.lastTriangles = sharedRenderer.info.render.triangles;
    if (slot.canvas && !slot.isMini) {
      if (!slot.canvas.getAttribute("data-tris")) {
        slot.canvas.setAttribute("data-tris", String(slot.lastTriangles));
      }
      if (!slot.canvas.getAttribute("data-draw-calls")) {
        slot.canvas.setAttribute("data-draw-calls", String(slot.lastDrawCalls));
      }
    }

    slot.ctx2d.clearRect(0, 0, tw, th);
    slot.ctx2d.drawImage(sharedRenderer.domElement, 0, 0, tw, th);

    drawCallouts(slot.ctx2d, tw, th, slot.camera, getCallouts(slot));
    drawScanOverlay(slot.ctx2d, tw, th, slot);
    renderedFrames += 1;
    slot.renderedCount = (slot.renderedCount || 0) + 1;
    if (slot.renderedCount >= 2 && slot.canvas && !slot.canvas.classList.contains("is-pbr-ready")) {
      slot.canvas.classList.add("is-pbr-ready");
    }
    if (slot.kind === "pbr-hero-motor" && !slot.userForced2d) {
      var hw = slot.canvas.closest(".hero-3d-wrap");
      if (hw && !hw.classList.contains("is-3d-live")) {
        hw.classList.remove("is-2d-fallback");
        hw.classList.add("is-3d-live");
        var ht = document.getElementById("hero-3d-toggle");
        if (ht) {
          ht.setAttribute("aria-pressed", "true");
          ht.classList.add("is-active");
          ht.textContent = lang() === "id" ? "Skematik 2D" : "2D Schematic";
        }
      }
    }
  }

  /* Adaptive FPS Loop: 60fps while interacting/demoing/scanning, ~26fps idle, 0fps offscreen/hidden.
   * All demo steps advance on deterministic delta-time (0 setInterval timers). */
  var lastLoopNowMs = 0;
  function loop(nowMs) {
    rafId = null;
    if (document.hidden || isEco() || !sharedRenderer) {
      lastLoopNowMs = 0;
      return;
    }
    var dtSec = lastLoopNowMs > 0 ? Math.min(0.12, Math.max(0, (nowMs - lastLoopNowMs) / 1000)) : 0.016;
    lastLoopNowMs = nowMs;

    var highRate = (nowMs - lastInteractMs) < 1600 || slots.some(function (s) {
      return s.visible && (s.dragging || s.demoPlaying || (s.scanUntilMs && nowMs < s.scanUntilMs));
    });
    if (!highRate && (nowMs - lastIdleDrawMs) < 38) {
      rafId = window.requestAnimationFrame(loop);
      return;
    }
    lastIdleDrawMs = nowMs;

    var tSec = (nowMs || 0) / 1000;
    var anyVis = false;
    for (var i = 0; i < slots.length; i += 1) {
      var sl = slots[i];
      if (sl.demoPlaying && !document.hidden && !isEco()) {
        var seq = DEMO_SCRIPTS[sl.kind];
        if (seq && seq.length) {
          sl.demoElapsedSec = (sl.demoElapsedSec || 0) + dtSec;
          if (sl.demoElapsedSec >= 2.4) {
            sl.demoElapsedSec -= 2.4;
            sl.demoStepIdx = (sl.demoStepIdx + 1) % seq.length;
            applyDemoStep(sl, seq[sl.demoStepIdx]);
          }
        }
      }
      if (sl.visible && sl.loaded) {
        anyVis = true;
        renderSlot(sl, tSec);
      }
    }
    if (anyVis && !isReduced()) rafId = window.requestAnimationFrame(loop);
  }

  function kickLoop() {
    if (document.hidden || isEco()) return;
    if (!rafId) rafId = window.requestAnimationFrame(loop);
  }

  /* Native Passive Scroll Parallax (Desktop >= 1024px, Zero GSAP, Yields Immediately on User Interaction) */
  function updateScrollParallax() {
    scrollParallaxRaf = 0;
    if ((window.innerWidth || 0) < 1024 || isEco() || isReduced() || isHrFastMode()) return;
    var vh = window.innerHeight || 800;
    var updated = false;
    for (var i = 0; i < slots.length; i++) {
      var slot = slots[i];
      if (!slot.scrollBound || !slot.loaded || !slot.visible || slot.userOverride || slot.demoPlaying) continue;
      var el = slot.parallaxEl || slot.canvas;
      var rect = el.getBoundingClientRect();
      var span = vh * 0.70 + rect.height;
      if (span <= 0) continue;
      var raw = (vh * 0.85 - rect.top) / span;
      var progress = Math.max(0, Math.min(1, raw));
      var nextOffset = (progress - 0.5) * 0.28;
      if (Math.abs((slot.scrollYawOffset || 0) - nextOffset) > 0.002) {
        slot.scrollYawOffset = nextOffset;
        updated = true;
      }
    }
    if (updated) {
      markInteraction();
      kickLoop();
    }
  }

  function bindScrollParallaxForSlot(slot) {
    if (slot.scrollBound || slot.isMini || slot.kind === "pbr-hero-motor" || isMobile() || isEco() || isReduced() || isHrFastMode()) return;
    slot.scrollBound = true;
    slot.parallaxEl = slot.canvas.closest(".studio-3d-card, .java-career-stage") || slot.canvas;
    if (!scrollParallaxBound) {
      scrollParallaxBound = true;
      window.addEventListener("scroll", function () {
        if (!scrollParallaxRaf) {
          scrollParallaxRaf = window.requestAnimationFrame(updateScrollParallax);
        }
      }, { passive: true });
    }
  }

  function refreshScrollTriggersDebounced() {
    if (!scrollParallaxRaf && scrollParallaxBound) {
      scrollParallaxRaf = window.requestAnimationFrame(updateScrollParallax);
    }
  }

  function applyDemoStep(slot, step) {
    if (!step) return;
    if (step.mode) {
      slot.state.mode = step.mode;
      if (window.OBP_SIM && typeof window.OBP_SIM.setMode === "function") {
        window.OBP_SIM.setMode(slot.id, step.mode);
      }
    }
    if (step.hour != null) {
      slot.state.hour = step.hour;
      if (window.OBP_SIM && typeof window.OBP_SIM.setParam === "function") {
        window.OBP_SIM.setParam(slot.id, "hour", step.hour);
      }
      var hl = document.getElementById("kkn-solar-hour-val");
      var hi = document.getElementById("kkn-solar-hour-range");
      if (hl) hl.textContent = String(step.hour).padStart(2, "0") + ":00 WIB";
      if (hi) hi.value = String(step.hour);
    }
    if (step.exp != null) {
      slot.targetExplode = step.exp;
      var er = document.getElementById(slot.id + "-exp");
      var ev = document.getElementById(slot.id + "-exp-val");
      if (er) er.value = String(Math.round(step.exp * 100));
      if (ev) ev.textContent = Math.round(step.exp * 100) + "%";
    }
    if (step.pin && JAVA_PINS[step.pin]) {
      var p = JAVA_PINS[step.pin];
      slot.state.activePin = step.pin;
      slot.targetCam = { yaw: p.cam.yaw, pitch: p.cam.pitch, dist: p.cam.dist, tx: p.cam.tx, ty: p.cam.ty, tz: p.cam.tz };
      if (window.OBP_SIM && typeof window.OBP_SIM.setMode === "function") {
        window.OBP_SIM.setMode(slot.id, step.pin);
      }
    }
    var badge = document.getElementById(slot.id + "-demo-badge");
    if (badge) badge.textContent = lang() === "id" ? step.id : step.en;
    markInteraction();
    kickLoop();
  }

  function stopSlotDemo(slot, resetUi) {
    slot.demoPlaying = false;
    slot.demoElapsedSec = 0;
    var btn = document.querySelector('[data-pbr-demo="' + slot.id + '"]');
    if (btn) {
      btn.setAttribute("aria-pressed", "false");
      btn.classList.remove("is-active");
      btn.textContent = lang() === "id" ? "Demo Otomasi" : "Auto Demo";
    }
    if (resetUi) {
      var badge = document.getElementById(slot.id + "-demo-badge");
      if (badge) badge.textContent = lang() === "id" ? "Siap (Interaktif)" : "Ready (Interactive)";
    }
  }

  function toggleSlotDemo(slot) {
    if (slot.demoPlaying) {
      stopSlotDemo(slot, false);
      return;
    }
    var seq = DEMO_SCRIPTS[slot.kind];
    if (!seq || !seq.length) return;
    slot.userOverride = false;
    slot.demoPlaying = true;
    slot.demoElapsedSec = 0;
    slot.demoStepIdx = 0;
    var card = slot.canvas.closest(".studio-3d-card");
    if (card) {
      var media = card.querySelector(".studio-3d-media");
      if (media) media.classList.remove("is-photo-mode");
    }
    var btn = document.querySelector('[data-pbr-demo="' + slot.id + '"]');
    if (btn) {
      btn.setAttribute("aria-pressed", "true");
      btn.classList.add("is-active");
      btn.textContent = lang() === "id" ? "Jeda Demo" : "Pause Demo";
    }
    loadSlotModel(slot, true);
    applyDemoStep(slot, seq[0]);
    kickLoop();
  }

  function boot() {
    var nodes = document.querySelectorAll("canvas[data-pbr-scene]");
    nodes.forEach(function (canvas, idx) {
      if (canvas.dataset.pbrBound) return;
      canvas.dataset.pbrBound = "1";
      var kind = canvas.getAttribute("data-pbr-scene");
      var dc = DEFAULT_CAMS[kind] || DEFAULT_CAMS["pbr-motor-inka"];
      var slot = {
        id: canvas.id || ("pbr-" + idx),
        canvas: canvas,
        ctx2d: canvas.getContext("2d"),
        kind: kind,
        param: canvas.getAttribute("data-pbr-param") || "",
        base: null,
        modelRoot: null,
        nodes: {},
        camera: null,
        cam: { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz },
        targetCam: { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz },
        state: { mode: canvas.getAttribute("data-pbr-mode") || "normal", activePin: "inka" },
        explode: 0,
        targetExplode: 0,
        wireframe: false,
        xray: false,
        origMaterials: null,
        housingNodes: [],
        housingMeshes: new Set(),
        xrayClones: new Map(),
        clonedLedMats: [],
        manifestMeta: null,
        scrollYawOffset: 0,
        topViewActive: false,
        scanUntilMs: 0,
        userOverride: false,
        demoPlaying: false,
        demoElapsedSec: 0,
        demoStepIdx: 0,
        pendingFocusPart: null,
        highlightNode: null,
        highlightUntilMs: 0,
        dragging: false,
        dragMoved: 0,
        downX: 0,
        downY: 0,
        paused: false,
        frozenT: 0,
        renderedCount: 0,
        partInfos: [],
        selectedPart: null,
        lastX: 0,
        lastY: 0,
        seed: idx * 0.85,
        visible: false,
        loading: false,
        loaded: false,
        scrollBound: false,
        lastDrawCalls: 0,
        lastTriangles: 0,
        isMini: kind === "pbr-app-preview",
      };

      if (!slot.isMini) {
        if (!canvas.hasAttribute("tabindex")) canvas.setAttribute("tabindex", "0");
        canvas.removeAttribute("aria-hidden");
        if (!canvas.getAttribute("role")) canvas.setAttribute("role", "img");
        if (!canvas.getAttribute("aria-label")) {
          canvas.setAttribute("aria-label", "Interactive 3D CAD viewport (" + kind + "): arrow keys orbit, +/- zoom, R reset, X X-Ray, W wireframe, Space pause");
        }
      }

      canvas.addEventListener("pointerdown", function (ev) {
        slot.dragging = true;
        slot.dragMoved = 0;
        slot.downX = ev.clientX;
        slot.downY = ev.clientY;
        slot.userOverride = true;
        slot.topViewActive = false;
        if (slot.demoPlaying) stopSlotDemo(slot, false);
        slot.lastX = ev.clientX;
        slot.lastY = ev.clientY;
        markInteraction();
      });
      window.addEventListener("pointermove", function (ev) {
        if (!slot.dragging) return;
        var dx = ev.clientX - slot.lastX;
        var dy = ev.clientY - slot.lastY;
        slot.dragMoved += Math.hypot(dx, dy);
        slot.cam.yaw -= dx * 0.008;
        slot.cam.pitch = Math.max(0.08, Math.min(1.38, slot.cam.pitch + dy * 0.006));
        slot.targetCam.yaw = slot.cam.yaw;
        slot.targetCam.pitch = slot.cam.pitch;
        slot.lastX = ev.clientX;
        slot.lastY = ev.clientY;
        markInteraction();
        renderSlot(slot, performance.now() / 1000);
      });
      window.addEventListener("pointerup", function (ev) {
        if (!slot.dragging) return;
        slot.dragging = false;
        if (slot.dragMoved < 6 && ev.target === slot.canvas) {
          raycastPickSlot(slot, ev.clientX, ev.clientY);
        }
      });
      canvas.addEventListener("dblclick", function () {
        resetSlotView(slot);
      });
      canvas.addEventListener("wheel", function (ev) {
        var inFullscreen = Boolean(fullscreenDialog && fullscreenDialog.open && fullscreenSlot === slot);
        if (!ev.ctrlKey && !inFullscreen) return;
        ev.preventDefault();
        slot.userOverride = true;
        var nextD = Math.max(2.6, Math.min(9.5, slot.targetCam.dist + (ev.deltaY > 0 ? 0.45 : -0.45)));
        slot.targetCam.dist = nextD;
        slot.cam.dist = nextD;
        markInteraction();
        renderSlot(slot, performance.now() / 1000);
      }, { passive: false });
      canvas.addEventListener("keydown", function (ev) {
        if (slot.isMini) return;
        var handled = true;
        if (ev.key === "ArrowLeft") slot.targetCam.yaw -= 0.16;
        else if (ev.key === "ArrowRight") slot.targetCam.yaw += 0.16;
        else if (ev.key === "ArrowUp") slot.targetCam.pitch = Math.min(1.36, slot.targetCam.pitch + 0.12);
        else if (ev.key === "ArrowDown") slot.targetCam.pitch = Math.max(0.08, slot.targetCam.pitch - 0.12);
        else if (ev.key === "+" || ev.key === "=") slot.targetCam.dist = Math.max(2.6, slot.targetCam.dist - 0.45);
        else if (ev.key === "-" || ev.key === "_") slot.targetCam.dist = Math.min(9.5, slot.targetCam.dist + 0.45);
        else if (ev.key === "r" || ev.key === "R") { resetSlotView(slot); }
        else if (ev.key === "w" || ev.key === "W") { slot.wireframe = !slot.wireframe; applyViewState(slot); }
        else if (ev.key === "x" || ev.key === "X") { slot.xray = !slot.xray; applyViewState(slot); }
        else if (ev.key === " ") {
          slot.paused = !slot.paused;
          if (window.OBP_SIM && typeof window.OBP_SIM.setPaused === "function") {
            window.OBP_SIM.setPaused(slot.id, slot.paused);
          }
          document.querySelectorAll('[data-pbr-pause="' + slot.id + '"]').forEach(function (pb) {
            pb.setAttribute("aria-pressed", slot.paused ? "true" : "false");
            pb.classList.toggle("is-active", slot.paused);
            var isIdK = lang() === "id";
            pb.textContent = slot.paused ? (isIdK ? "Lanjut" : "Resume") : (isIdK ? "Jeda" : "Pause");
          });
        }
        else handled = false;
        if (handled) {
          ev.preventDefault();
          slot.userOverride = true;
          slot.cam.yaw = slot.targetCam.yaw;
          slot.cam.pitch = slot.targetCam.pitch;
          slot.cam.dist = slot.targetCam.dist;
          markInteraction();
          renderSlot(slot, performance.now() / 1000);
          kickLoop();
        }
      });

      if (typeof IntersectionObserver === "function") {
        var io = new IntersectionObserver(function (entries) {
          entries.forEach(function (ent) {
            slot.visible = ent.isIntersecting;
            if (slot.visible) {
              if (!slot.loaded && !slot.loading) loadSlotModel(slot);
              kickLoop();
            }
          });
        }, { rootMargin: "40px 0px" });
        io.observe(canvas);
      } else {
        slot.visible = true;
        loadSlotModel(slot, true);
      }
      slots.push(slot);
    });

    // Bind Hero GBR. 00 CAD controls: [Skematik 2D], [Pindai], [Sudut Atas], and AUTO/FAULT/E-STOP bus
    var heroSlot = slots.filter(function (s) { return s.id === "hero-3d-canvas"; })[0];
    var heroWrap = document.getElementById("hero-3d-wrap");
    var heroToggle = document.getElementById("hero-3d-toggle");
    var heroScan = document.getElementById("hero-3d-scan");
    var heroTop = document.getElementById("hero-3d-top");

    if (heroToggle && heroWrap) {
      heroToggle.dataset.pbrHeroHandled = "1";
      heroToggle.addEventListener("click", function () {
        var next2d = !heroWrap.classList.contains("is-2d-fallback");
        if (heroSlot) heroSlot.userForced2d = next2d;
        heroWrap.classList.toggle("is-2d-fallback", next2d);
        heroWrap.classList.toggle("is-3d-live", !next2d);
        heroToggle.setAttribute("aria-pressed", next2d ? "false" : "true");
        heroToggle.classList.toggle("is-active", !next2d);
        var isId = lang() === "id";
        heroToggle.textContent = next2d ? (isId ? "Muat Visual 3D" : "Load 3D Visual") : (isId ? "Skematik 2D" : "2D Schematic");
        if (typeof window.OBP_SET_HERO_CAPTION === "function") {
          window.OBP_SET_HERO_CAPTION(next2d ? "2d" : "3d");
        }
        if (!next2d && heroSlot) {
          heroSlot.visible = true;
          loadSlotModel(heroSlot);
          markInteraction();
          kickLoop();
        }
      });
    }
    if (heroScan && heroSlot) {
      heroScan.addEventListener("click", function () {
        if (heroWrap && heroWrap.classList.contains("is-2d-fallback") && heroToggle) heroToggle.click();
        heroSlot.scanUntilMs = performance.now() + 1400;
        if (typeof window.OBP_SET_HERO_CAPTION === "function") window.OBP_SET_HERO_CAPTION("scan");
        markInteraction();
        kickLoop();
      });
    }
    if (heroTop && heroSlot) {
      heroTop.addEventListener("click", function () {
        if (heroWrap && heroWrap.classList.contains("is-2d-fallback") && heroToggle) heroToggle.click();
        heroSlot.topViewActive = !heroSlot.topViewActive;
        heroTop.classList.toggle("is-active", heroSlot.topViewActive);
        heroTop.setAttribute("aria-pressed", heroSlot.topViewActive ? "true" : "false");
        var dc = heroSlot.topViewActive ? HERO_TOP_CAM : DEFAULT_CAMS["pbr-hero-motor"];
        heroSlot.targetCam = { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz };
        if (typeof window.OBP_SET_HERO_CAPTION === "function") {
          window.OBP_SET_HERO_CAPTION(heroSlot.topViewActive ? "top" : "orbit");
        }
        markInteraction();
        kickLoop();
      });
    }
    document.querySelectorAll("[data-bus-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (!heroSlot) return;
        var m = btn.getAttribute("data-bus-mode") || "auto";
        heroSlot.state.mode = m === "auto" ? "normal" : m;
        markInteraction();
        kickLoop();
      });
    });

    // Bind PBR mode buttons, 0-100% Explode sliders, KKN 24h slider, Demo Otomasi, Photo toggle & Java pins
    document.querySelectorAll("[data-pbr-target][data-pbr-set-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-target");
        var md = btn.getAttribute("data-pbr-set-mode");
        slots.forEach(function (s) {
          if (s.id === tid) {
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, true);
            s.state.mode = md;
            if (md === "day") s.state.hour = 12;
            if (md === "night") s.state.hour = 21;
            var card = s.canvas.closest(".studio-3d-card");
            if (card) {
              var media = card.querySelector(".studio-3d-media");
              if (media) media.classList.remove("is-photo-mode");
            }
            loadSlotModel(s);
            markInteraction();
            renderSlot(s, performance.now() / 1000);
          }
        });
        if (btn.parentElement) {
          btn.parentElement.querySelectorAll("[data-pbr-set-mode], [data-sc-photo]").forEach(function (sib) {
            var act = sib === btn;
            sib.classList.toggle("is-active", act);
            sib.setAttribute("aria-pressed", act ? "true" : "false");
          });
        }
        logPbrEvent("mode_change", tid, md);
        kickLoop();
      });
    });

    // Camera Presets (ISO / FRONT / TOP / SIDE / ZOOM+ / ZOOM-)
    document.querySelectorAll("[data-pbr-cam]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-target");
        var preset = btn.getAttribute("data-pbr-cam") || "iso";
        slots.forEach(function (s) {
          if (s.id !== tid) return;
          var dc = DEFAULT_CAMS[s.kind] || DEFAULT_CAMS["pbr-motor-inka"];
          s.userOverride = true;
          s.topViewActive = preset === "top";
          if (preset === "iso") s.targetCam = { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz };
          else if (preset === "front") s.targetCam = { yaw: 0.0, pitch: 0.22, dist: dc.dist * 0.94, tx: dc.tx, ty: dc.ty, tz: dc.tz };
          else if (preset === "top") s.targetCam = { yaw: 0.0, pitch: 1.30, dist: dc.dist * 1.05, tx: dc.tx, ty: dc.ty, tz: dc.tz };
          else if (preset === "side") s.targetCam = { yaw: 1.48, pitch: 0.26, dist: dc.dist * 0.98, tx: dc.tx, ty: dc.ty, tz: dc.tz };
          else if (preset === "zoom_in") s.targetCam.dist = Math.max(2.6, s.targetCam.dist - 0.7);
          else if (preset === "zoom_out") s.targetCam.dist = Math.min(9.5, s.targetCam.dist + 0.7);
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
          markInteraction();
          renderSlot(s, performance.now() / 1000);
          logPbrEvent("preset_cam", tid, preset);
        });
        kickLoop();
      });
    });

    // Per-Slot Pause Motion Toggle
    document.querySelectorAll("[data-pbr-pause]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-pause");
        slots.forEach(function (s) {
          if (s.id !== tid) return;
          s.paused = !s.paused;
          btn.setAttribute("aria-pressed", s.paused ? "true" : "false");
          btn.classList.toggle("is-active", s.paused);
          var isId = lang() === "id";
          btn.textContent = s.paused ? (isId ? "Lanjut" : "Resume") : (isId ? "Jeda" : "Pause");
          if (window.OBP_SIM && typeof window.OBP_SIM.setPaused === "function") {
            window.OBP_SIM.setPaused(tid, s.paused);
          }
          if (!s.paused) kickLoop();
        });
      });
    });

    // Fullscreen Studio <dialog> (Modern Web Guidance: showModal, closedby=any, Esc & backdrop close, 0 innerHTML)
    function ensureFullscreenDialog() {
      if (fullscreenDialog) return fullscreenDialog;
      var dlg = document.createElement("dialog");
      dlg.id = "studio-3d-fullscreen-dialog";
      dlg.className = "modal-dialog studio-3d-fs-dialog";
      dlg.setAttribute("closedby", "any");
      dlg.setAttribute("aria-labelledby", "studio-3d-fs-title");

      var bar = document.createElement("div");
      bar.className = "modal-bar";
      var headWrap = document.createElement("div");
      var badge = document.createElement("span");
      badge.className = "ask-badge mono";
      badge.textContent = "3D STUDIO FULLSCREEN INSPECTOR";
      var h2 = document.createElement("h2");
      h2.id = "studio-3d-fs-title";
      h2.textContent = "3D CAD Model";
      headWrap.appendChild(badge);
      headWrap.appendChild(h2);

      var ctrlWrap = document.createElement("div");
      ctrlWrap.className = "deck-controls";
      var resetBtn = document.createElement("button");
      resetBtn.type = "button";
      resetBtn.className = "hdr-btn";
      resetBtn.id = "studio-3d-fs-reset";
      resetBtn.textContent = "Reset View";
      var closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "hdr-btn";
      closeBtn.id = "studio-3d-fs-close";
      closeBtn.textContent = "Close (Esc)";
      ctrlWrap.appendChild(resetBtn);
      ctrlWrap.appendChild(closeBtn);
      bar.appendChild(headWrap);
      bar.appendChild(ctrlWrap);

      var stage = document.createElement("div");
      stage.id = "studio-3d-fs-stage";
      stage.className = "studio-3d-fs-stage";
      dlg.appendChild(bar);
      dlg.appendChild(stage);
      document.body.appendChild(dlg);
      function restoreCanvas() {
        if (fullscreenSlot && fullscreenOrigParent) {
          var media = fullscreenSlot.canvas.parentElement;
          if (fullscreenOrigNext && fullscreenOrigNext.parentNode === fullscreenOrigParent) {
            fullscreenOrigParent.insertBefore(media, fullscreenOrigNext);
          } else {
            fullscreenOrigParent.appendChild(media);
          }
          fullscreenSlot.visible = true;
          renderSlot(fullscreenSlot, performance.now() / 1000);
        }
        fullscreenSlot = null;
        fullscreenOrigParent = null;
        fullscreenOrigNext = null;
        if (fullscreenOpener && typeof fullscreenOpener.focus === "function") fullscreenOpener.focus();
        fullscreenOpener = null;
      }
      dlg.addEventListener("close", restoreCanvas);
      dlg.addEventListener("click", function (ev) { if (ev.target === dlg) dlg.close(); });
      closeBtn.addEventListener("click", function () { dlg.close(); });
      resetBtn.addEventListener("click", function () { if (fullscreenSlot) resetSlotView(fullscreenSlot); });
      fullscreenDialog = dlg;
      return dlg;
    }

    document.querySelectorAll("[data-pbr-fullscreen]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-fullscreen");
        var slot = slots.find(function (s) { return s.id === tid; });
        if (!slot || !slot.canvas || !slot.canvas.parentElement) return;
        var dlg = ensureFullscreenDialog();
        var stage = dlg.querySelector("#studio-3d-fs-stage");
        var card = slot.canvas.closest(".studio-3d-card");
        var h3 = card && card.querySelector("h3");
        var ttl = dlg.querySelector("#studio-3d-fs-title");
        if (ttl) ttl.textContent = (h3 && h3.textContent) || slot.kind;
        var media = slot.canvas.parentElement;
        fullscreenSlot = slot;
        fullscreenOrigParent = media.parentElement;
        fullscreenOrigNext = media.nextSibling;
        fullscreenOpener = btn;
        stage.appendChild(media);
        slot.visible = true;
        if (!slot.loaded && !slot.loading) loadSlotModel(slot, true);
        if (typeof dlg.showModal === "function" && !dlg.open) dlg.showModal();
        logPbrEvent("fullscreen_open", tid, slot.kind);
        markInteraction();
        window.setTimeout(function () { renderSlot(slot, performance.now() / 1000); kickLoop(); }, 40);
      });
    });

    document.querySelectorAll("[data-pbr-explode]").forEach(function (rng) {
      rng.addEventListener("input", function () {
        var tid = rng.getAttribute("data-pbr-explode");
        var val = Number(rng.value || 0) / 100;
        var out = document.getElementById(tid + "-exp-val");
        if (out) out.textContent = Math.round(val * 100) + "%";
        slots.forEach(function (s) {
          if (s.id === tid) {
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, false);
            s.targetExplode = val;
            markInteraction();
            renderSlot(s, performance.now() / 1000);
          }
        });
        kickLoop();
      });
    });

    document.querySelectorAll("[data-pbr-demo]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-demo");
        slots.forEach(function (s) { if (s.id === tid) toggleSlotDemo(s); });
      });
    });

    document.querySelectorAll("[data-pbr-wireframe]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-wireframe");
        slots.forEach(function (s) {
          if (s.id === tid) {
            s.userOverride = true;
            s.wireframe = !s.wireframe;
            var card = s.canvas.closest(".studio-3d-card, .webgl-stage-shell");
            if (card) {
              var media = card.querySelector(".studio-3d-media");
              if (media) media.classList.remove("is-photo-mode");
            }
            if (!s.loaded && !s.loading) loadSlotModel(s);
            else {
              applyViewState(s);
              markInteraction();
              renderSlot(s, performance.now() / 1000);
            }
          }
        });
        kickLoop();
      });
    });

    document.querySelectorAll("[data-pbr-xray]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-xray");
        slots.forEach(function (s) {
          if (s.id === tid) {
            s.userOverride = true;
            s.xray = !s.xray;
            var card = s.canvas.closest(".studio-3d-card, .webgl-stage-shell");
            if (card) {
              var media = card.querySelector(".studio-3d-media");
              if (media) media.classList.remove("is-photo-mode");
            }
            if (!s.loaded && !s.loading) loadSlotModel(s);
            else {
              applyViewState(s);
              markInteraction();
              renderSlot(s, performance.now() / 1000);
            }
          }
        });
        kickLoop();
      });
    });

    document.querySelectorAll("[data-pbr-reset]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-reset");
        slots.forEach(function (s) {
          if (s.id === tid) resetSlotView(s);
        });
      });
    });

    document.querySelectorAll("[data-sc-photo]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var card = btn.closest(".studio-3d-card, .webgl-stage-shell");
        if (!card) return;
        var media = card.querySelector(".studio-3d-media");
        if (!media) return;
        var showPhoto = !media.classList.contains("is-photo-mode");
        media.classList.toggle("is-photo-mode", showPhoto);
        btn.classList.toggle("is-active", showPhoto);
        btn.setAttribute("aria-pressed", showPhoto ? "true" : "false");
      });
    });

    if (typeof MutationObserver === "function") {
      new MutationObserver(function () {
        syncThemeLighting();
        slots.forEach(function (s) {
          if (s.visible && s.loaded) renderSlot(s, performance.now() / 1000);
        });
      }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    }
    window.addEventListener("pagehide", function () {
      slots.forEach(disposeSlot);
      if (sharedRenderer) {
        sharedRenderer.dispose();
        sharedRenderer = null;
      }
    });

    var kknHr = document.getElementById("kkn-solar-hour-range");
    if (kknHr) {
      kknHr.addEventListener("input", function () {
        var h = Number(kknHr.value || 21);
        var lbl = document.getElementById("kkn-solar-hour-val");
        if (lbl) lbl.textContent = String(h).padStart(2, "0") + ":00 WIB";
        if (window.OBP_SIM && typeof window.OBP_SIM.setParam === "function") {
          window.OBP_SIM.setParam("showcase-3d-kkn", "hour", h);
        }
        slots.forEach(function (s) {
          if (s.id === "showcase-3d-kkn") {
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, false);
            s.state.hour = h;
            markInteraction();
            renderSlot(s, performance.now() / 1000);
          }
        });
        kickLoop();
      });
    }

    // Bind 2-way Digital Twin events (obp:3d-sim-state & obp:3d-focus-node) idempotently once
    var JAVA_DESC_MAP = {
      en: {
        malang: "SMK Telkom Malang (2018 - 2021): Computer & Network Engineering (TKJ, avg 89.94/100), UKK Network Technician certification (PT BEON Intermedia x MikroTik, Reg. SRK/479).",
        uii: "UII Yogyakarta (2021 - 2025): B.Eng. Electrical Engineering (BAN-PT Unggul & IABEE Washington Accord, GPA 3.20/4.00), 4G LTE/NB-IoT Thesis 93.34% (n=50), S7-1200 Lab, TOEFL ITP 590.",
        pln: "PT PLN (Persero) - Sukoharjo, Central Java (Oct - Nov 2024): 20 kV PDKB (Window A: SAIDI -53.4%, SAIFI -68.4%), 0 HSE/K3 incidents.",
        kkn: "RTH Cingkrang, Desa Tepus (KKN UII 70, Jan - Feb 2025): Field Technical Team Leader & co-author of 6-point solar LED lighting study (~11-12 h/night, ~1-week test), JUPAMU DOI 10.66031.",
        inka: "PT INKA (Persero) Madiun (Aug 2026 - Present): 15 kW 3-Phase Motor Protection Web SCADA + Multi-Division Cost Governance Platform (394 tests)."
      },
      id: {
        malang: "SMK Telkom Malang (2018 - 2021): Teknik Komputer & Jaringan (TKJ, rata-rata 89,94/100), sertifikasi UKK Teknisi Jaringan (PT BEON Intermedia x MikroTik, No. Reg. SRK/479).",
        uii: "UII Yogyakarta (2021 - 2025): S.T. Teknik Elektro (BAN-PT Unggul & IABEE Washington Accord, IPK 3,20/4,00), Skripsi 4G LTE/NB-IoT 93,34% (n=50), Lab PLC S7-1200, TOEFL ITP 590.",
        pln: "PT PLN (Persero) - Sukoharjo, Jawa Tengah (Kerja Praktik, Okt - Nov 2024): PDKB 20 kV (Jendela A: SAIDI -53,4%, SAIFI -68,4%), 0 insiden HSE/K3.",
        kkn: "RTH Cingkrang, Desa Tepus (KKN UII 70, Jan - Feb 2025): Ketua Tim Teknis & rekan penulis kajian 6 titik PJU LED surya (~11-12 jam/malam, uji ~1 pekan), JUPAMU DOI 10.66031.",
        inka: "PT INKA (Persero) Madiun (Magang, Agu 2026 - Kini): Proteksi Motor 3 fasa 15 kW Web SCADA Dual-Core + Platform Tata Kelola Biaya Multi-Divisi (394 tes)."
      }
    };

    if (!window.__OBP_PBR_SIM_BOUND) {
      window.__OBP_PBR_SIM_BOUND = true;
      window.addEventListener("obp:3d-sim-state", function (ev) {
        var det = ev && ev.detail;
        if (!det || !det.slotId) return;
        var slot = slots.find(function (s) { return s.id === det.slotId; });
        if (det.mode) {
          document.querySelectorAll('[data-pbr-target="' + det.slotId + '"][data-pbr-set-mode]').forEach(function (b) {
            var on = b.getAttribute("data-pbr-set-mode") === det.mode;
            b.classList.toggle("is-active", on);
            b.setAttribute("aria-pressed", on ? "true" : "false");
          });
        }
        if (det.slotId === "showcase-3d-kkn" && det.params && det.params.hour != null) {
          var kknInp = document.getElementById("kkn-solar-hour-range");
          var kknOut = document.getElementById("kkn-solar-hour-val");
          var hh = Math.round(Number(det.params.hour));
          if (kknInp && document.activeElement !== kknInp) kknInp.value = String(hh);
          if (kknOut) kknOut.textContent = String(hh).padStart(2, "0") + ":00 WIB";
        }
        if (det.telemetry && det.telemetry.activePin && JAVA_PINS[det.telemetry.activePin]) {
          var pinKey = det.telemetry.activePin;
          document.querySelectorAll("[data-java-pin]").forEach(function (jb) {
            var onPin = jb.getAttribute("data-java-pin") === pinKey;
            jb.classList.toggle("is-active", onPin);
            jb.setAttribute("aria-pressed", onPin ? "true" : "false");
          });
          var jReadout = document.getElementById("java-career-readout");
          if (jReadout) {
            var locMap = lang() === "id" ? JAVA_DESC_MAP.id : JAVA_DESC_MAP.en;
            jReadout.textContent = locMap[pinKey] || locMap.inka;
          }
        }
        if (!slot) return;
        if (det.mode) slot.state.mode = det.mode;
        if (det.params && det.params.hour != null) slot.state.hour = det.params.hour;
        if (det.telemetry && det.telemetry.activePin && JAVA_PINS[det.telemetry.activePin]) {
          var prevPin = slot.state.activePin;
          slot.state.activePin = det.telemetry.activePin;
          if (prevPin !== det.telemetry.activePin) {
            var jp = JAVA_PINS[det.telemetry.activePin];
            slot.targetCam = { yaw: jp.cam.yaw, pitch: jp.cam.pitch, dist: jp.cam.dist, tx: jp.cam.tx, ty: jp.cam.ty, tz: jp.cam.tz };
          }
        }
        markInteraction();
        if (slot.loaded && slot.visible) renderSlot(slot, performance.now() / 1000);
        kickLoop();
      });

      window.addEventListener("obp:3d-focus-node", function (ev) {
        var det = ev && ev.detail;
        if (!det || !det.partId) return;
        var slot = slots.find(function (s) { return s.id === det.slotId; }) || slots[0];
        if (!slot) return;
        var card = slot.canvas && slot.canvas.closest(".studio-3d-card, .webgl-stage-shell");
        if (card) {
          var media = card.querySelector(".studio-3d-media");
          if (media) media.classList.remove("is-photo-mode");
        }
        focusPartInSlot(slot, det.partId);
      });
    }

    document.querySelectorAll("[data-java-pin]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-java-pin");
        var p = JAVA_PINS[key];
        if (window.OBP_SIM && typeof window.OBP_SIM.setMode === "function") {
          window.OBP_SIM.setMode("java-career-3d-canvas", key);
        }
        slots.forEach(function (s) {
          if (s.id === "java-career-3d-canvas" && p) {
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, false);
            s.state.activePin = key;
            s.targetCam = { yaw: p.cam.yaw, pitch: p.cam.pitch, dist: p.cam.dist, tx: p.cam.tx, ty: p.cam.ty, tz: p.cam.tz };
            if (!s.loaded && !s.loading) loadSlotModel(s, true);
            markInteraction();
            renderSlot(s, performance.now() / 1000);
          }
        });
        if (btn.parentElement) {
          btn.parentElement.querySelectorAll("[data-java-pin]").forEach(function (sib) {
            sib.classList.toggle("is-active", sib === btn);
            sib.setAttribute("aria-pressed", sib === btn ? "true" : "false");
          });
        }
        var infoEl = document.getElementById("java-career-readout");
        if (infoEl) {
          var desc = lang() === "id" ? JAVA_DESC_MAP.id : JAVA_DESC_MAP.en;
          infoEl.textContent = desc[key] || desc.inka;
        }
        kickLoop();
      });
    });

    document.querySelectorAll("details").forEach(function (dt) {
      dt.addEventListener("toggle", refreshScrollTriggersDebounced);
    });

    window.addEventListener("pointermove", function (ev) {
      _globalPointerX = (ev.clientX / Math.max(1, window.innerWidth || 1)) - 0.5;
      _globalPointerY = (ev.clientY / Math.max(1, window.innerHeight || 1)) - 0.5;
    }, { passive: true });
    window.addEventListener("obp:langchange", function () {
      slots.forEach(function (s) {
        if (s.manifestMeta) syncTechPanelFromManifest(s, s.manifestMeta);
        if (s.partInfos && s.partInfos.length) renderPartChips(s);
        if (s.loaded) renderSlot(s, performance.now() / 1000);
        if (!s.demoPlaying) stopSlotDemo(s, true);
      });
      if (heroToggle && heroWrap) {
        var isIdLang = lang() === "id";
        var in2d = heroWrap.classList.contains("is-2d-fallback");
        heroToggle.textContent = in2d ? (isIdLang ? "Muat Visual 3D" : "Load 3D Visual") : (isIdLang ? "Skematik 2D" : "2D Schematic");
      }
      var act = document.querySelector("[data-java-pin].is-active");
      if (act) act.click();
    });
    window.addEventListener("obp:viewmode", refreshScrollTriggersDebounced);
    document.addEventListener("visibilitychange", kickLoop);
    if (isEco()) {
      document.querySelectorAll(".studio-3d-media").forEach(function (m) {
        m.classList.add("is-photo-mode");
      });
    }
    window.addEventListener("obp:3dmode", function () {
      if (isEco()) {
        document.querySelectorAll(".studio-3d-media").forEach(function (m) {
          m.classList.add("is-photo-mode");
        });
      } else {
        document.querySelectorAll(".studio-3d-media.is-photo-mode").forEach(function (m) {
          m.classList.remove("is-photo-mode");
        });
        slots.forEach(function (s) {
          var r = s.canvas && s.canvas.getBoundingClientRect ? s.canvas.getBoundingClientRect() : null;
          if (r && r.width > 0 && r.height > 0) s.visible = true;
          if (s.visible && !s.loaded && !s.loading) loadSlotModel(s);
          if (s.visible && s.loaded) renderSlot(s, performance.now() / 1000);
        });
      }
      if (typeof window.OBP_SET_HERO_CAPTION === "function") {
        window.OBP_SET_HERO_CAPTION(isEco() ? "eco" : "full3d");
      }
      kickLoop();
    });
    var modeBtn = document.getElementById("engine3d-mode-btn");
    if (modeBtn) modeBtn.addEventListener("click", function () {
      window.setTimeout(function () {
        if (!isEco()) slots.forEach(function (s) { if (s.visible && !s.loaded) loadSlotModel(s); });
        if (typeof window.OBP_SET_HERO_CAPTION === "function") {
          window.OBP_SET_HERO_CAPTION(isEco() ? "eco" : "full3d");
        }
        kickLoop();
      }, 40);
    });
  }

  var pbrBooted = false;
  function bootOnce() {
    if (pbrBooted) return;
    pbrBooted = true;
    boot();
  }

  function wakeFullSlots() {
    bootOnce();
    window.setTimeout(function () {
      slots.forEach(function (s) {
        var r = s.canvas && s.canvas.getBoundingClientRect ? s.canvas.getBoundingClientRect() : null;
        if (r && r.width > 0 && r.height > 0 && r.bottom > -240 && r.top < (window.innerHeight || 900) + 240) {
          s.visible = true;
          if (!s.loaded && !s.loading) loadSlotModel(s);
        }
      });
      refreshScrollTriggersDebounced();
      kickLoop();
    }, 80);
  }

  function initLazyOrBoot() {
    window.addEventListener("obp:viewmode-full", wakeFullSlots);
    // Zero cold-load TBT: Studio Cycles posters render sharply at FCP/LCP while Three.js + PMREM
    // boot strictly on first human interaction (pointerdown/keydown/touchstart/wheel/scroll) or loadSlotById().
    if (!isHrFastMode()) {
      var onFirstInteract = function () {
        window.removeEventListener("pointerdown", onFirstInteract, true);
        window.removeEventListener("keydown", onFirstInteract, true);
        window.removeEventListener("touchstart", onFirstInteract, true);
        window.removeEventListener("wheel", onFirstInteract, true);
        window.removeEventListener("scroll", onFirstScroll, true);
        bootOnce();
      };
      var onFirstScroll = function () {
        if ((window.scrollY || 0) > 60) onFirstInteract();
      };
      window.addEventListener("pointerdown", onFirstInteract, { capture: true, passive: true });
      window.addEventListener("keydown", onFirstInteract, { capture: true, passive: true });
      window.addEventListener("touchstart", onFirstInteract, { capture: true, passive: true });
      window.addEventListener("wheel", onFirstInteract, { capture: true, passive: true });
      window.addEventListener("scroll", onFirstScroll, { capture: true, passive: true });
      return;
    }
    // Home Executive Summary: defer Three.js strictly until user clicks a 3D control or switches to Full Technical View.
    ["hero-3d-wrap", "hero-3d-toggle", "hero-3d-scan", "hero-3d-top", "hero-mode-full", "hr-exit-btn", "engine3d-mode-btn"].forEach(function (elId) {
      var el = document.getElementById(elId);
      if (el) {
        el.addEventListener("pointerdown", bootOnce, { capture: true, once: true });
        el.addEventListener("click", wakeFullSlots, { once: true });
      }
    });
    var onHomeScrollAbout = function () {
      var jc = document.getElementById("java-career-3d-canvas");
      if (!jc) return;
      var r = jc.getBoundingClientRect();
      if (r.top < (window.innerHeight || 900) + 260) {
        window.removeEventListener("scroll", onHomeScrollAbout);
        bootOnce();
      }
    };
    window.addEventListener("scroll", onHomeScrollAbout, { passive: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initLazyOrBoot);
  } else {
    initLazyOrBoot();
  }

  window.OBP3D_PBR = {
    bootNow: bootOnce,
    getRendererCanvas: function () { return sharedRenderer ? sharedRenderer.domElement : null; },
    refreshScrollTriggers: refreshScrollTriggersDebounced,
    setExplode: function (id, pct) {
      slots.forEach(function (s) {
        if (s.id === id) {
          s.userOverride = true;
          s.explode = pct / 100;
          s.targetExplode = pct / 100;
          renderSlot(s, performance.now() / 1000);
        }
      });
    },
    auditExplodeCycle: function (id) {
      var s = slots.find(function (x) { return x.id === id; });
      if (!s || !s.loaded || !s.modelRoot) return { ok: false, reason: "not_loaded" };
      var prevVis = s.visible;
      s.visible = true;
      var snap = function () {
        var out = {};
        s.modelRoot.traverse(function (o) {
          if (!o.name) return;
          out[o.name] = {
            p: [o.position.x, o.position.y, o.position.z],
            sc: [o.scale.x, o.scale.y, o.scale.z],
            hasExplode: Boolean(o.userData && Array.isArray(o.userData.explodeVec)),
            hasBaseScale: Boolean(o.userData && o.userData.baseScale),
          };
        });
        return out;
      };
      var tFixed = 1.0;
      s.userOverride = true;
      s.explode = 0; s.targetExplode = 0; renderSlot(s, tFixed);
      var s0 = snap();
      s.explode = 0.5; s.targetExplode = 0.5; renderSlot(s, tFixed);
      var s50 = snap();
      s.explode = 1.0; s.targetExplode = 1.0; renderSlot(s, tFixed);
      var s100 = snap();
      s.explode = 0; s.targetExplode = 0; renderSlot(s, tFixed);
      var sBack = snap();
      s.visible = prevVis;
      var maxPosDrift = 0;
      var maxScaleDrift = 0;
      var movedAt50 = 0;
      var movedAt100 = 0;
      Object.keys(s0).forEach(function (k) {
        var a = s0[k], b = sBack[k], m50 = s50[k], m100 = s100[k];
        for (var i = 0; i < 3; i += 1) {
          maxPosDrift = Math.max(maxPosDrift, Math.abs(a.p[i] - b.p[i]));
          maxScaleDrift = Math.max(maxScaleDrift, Math.abs(a.sc[i] - b.sc[i]));
        }
        if (a.hasExplode) {
          var d50 = Math.hypot(m50.p[0] - a.p[0], m50.p[1] - a.p[1], m50.p[2] - a.p[2]);
          var d100 = Math.hypot(m100.p[0] - a.p[0], m100.p[1] - a.p[1], m100.p[2] - a.p[2]);
          if (d50 > 0.05) movedAt50 += 1;
          if (d100 > d50 + 0.05) movedAt100 += 1;
        }
      });
      return {
        ok: maxPosDrift < 1e-5 && maxScaleDrift < 1e-5 && movedAt50 > 0 && movedAt100 === movedAt50,
        nodesChecked: Object.keys(s0).length,
        explodeGroupsMoved50: movedAt50,
        explodeGroupsMoved100: movedAt100,
        maxPosDrift: maxPosDrift,
        maxScaleDrift: maxScaleDrift,
      };
    },
    loadSlotById: function (id) {
      bootOnce();
      var s = slots.find(function (x) { return x.id === id; });
      if (!s) return false;
      s.visible = true;
      if (!s.loaded && !s.loading) loadSlotModel(s);
      return true;
    },
    getNodeNames: function (id) {
      var s = slots.find(function (x) { return x.id === id; });
      if (!s || !s.loaded || !s.nodes) return [];
      return Object.keys(s.nodes);
    },
    focusNode: function (id, partId) {
      bootOnce();
      var s = slots.find(function (x) { return x.id === id; }) || slots[0];
      if (!s) return false;
      return focusPartInSlot(s, partId);
    },
    getSlotSnapshot: function (id) {
      var s = slots.find(function (x) { return x.id === id; });
      if (!s || !s.loaded || !s.nodes) return null;
      renderSlot(s, performance.now() / 1000);
      var out = { id: s.id, kind: s.kind, mode: s.state.mode, nodes: {} };
      Object.keys(s.nodes).forEach(function (k) {
        var o = s.nodes[k];
        if (!o) return;
        var em = null;
        if (o.isMesh && o.material) {
          var mat = Array.isArray(o.material) ? o.material[0] : o.material;
          if (mat && mat.emissive) em = mat.emissive.getHex();
        }
        out.nodes[k] = {
          vis: Boolean(o.visible),
          px: Number(o.position.x.toFixed(4)),
          py: Number(o.position.y.toFixed(4)),
          pz: Number(o.position.z.toFixed(4)),
          rx: Number(o.rotation.x.toFixed(4)),
          ry: Number(o.rotation.y.toFixed(4)),
          sy: Number(o.scale.y.toFixed(4)),
          em: em
        };
      });
      return out;
    },
    auditViewCombo: function (id) {
      var s = slots.find(function (x) { return x.id === id; });
      if (!s || !s.loaded || !s.origMaterials) return { ok: false, reason: "not_loaded" };
      var tFixed = 1.0;
      var hasHousing = s.housingMeshes && s.housingMeshes.size > 0;

      // 1) Wireframe ON
      s.wireframe = true; applyViewState(s); renderSlot(s, tFixed);
      var wfAllSet = true;
      s.origMaterials.forEach(function (_orig, mesh) {
        if (mesh.material !== sharedWireframeMat) wfAllSet = false;
      });

      // 2) X-Ray ON while Wireframe ON (order invariance test)
      s.xray = true; applyViewState(s); renderSlot(s, tFixed);
      var wfStillWins = true;
      s.origMaterials.forEach(function (_orig, mesh) {
        if (mesh.material !== sharedWireframeMat) wfStillWins = false;
      });

      // 3) Wireframe OFF while X-Ray stays ON + Explode 50%
      s.wireframe = false; s.explode = 0.5; s.targetExplode = 0.5;
      applyViewState(s); renderSlot(s, tFixed);
      var xrayHousingOk = true;
      var xraySolidOk = true;
      s.origMaterials.forEach(function (orig, mesh) {
        if (hasHousing && s.housingMeshes.has(mesh)) {
          if (mesh.material === orig || mesh.renderOrder !== 2) xrayHousingOk = false;
        } else {
          if (mesh.material !== orig || mesh.renderOrder !== 0) xraySolidOk = false;
        }
      });

      // 4) Reset View restores 100% original material references, 0 clones, 0% explode
      resetSlotView(s);
      var allRestored = true;
      s.origMaterials.forEach(function (orig, mesh) {
        if (mesh.material !== orig || mesh.renderOrder !== 0) allRestored = false;
      });
      var clonesZero = !s.xrayClones || s.xrayClones.size === 0;
      return {
        ok: wfAllSet && wfStillWins && xrayHousingOk && xraySolidOk && allRestored && clonesZero && s.explode === 0,
        hasHousing: hasHousing,
        housingMeshCount: s.housingMeshes ? s.housingMeshes.size : 0,
        wfAllSet: wfAllSet,
        wfStillWins: wfStillWins,
        xrayHousingOk: xrayHousingOk,
        xraySolidOk: xraySolidOk,
        allRestored: allRestored,
        clonesZero: clonesZero,
      };
    },
    getStats: function () {
      var perSlot = {};
      slots.forEach(function (s) {
        perSlot[s.id] = {
          loaded: s.loaded,
          drawCalls: s.lastDrawCalls,
          triangles: s.lastTriangles,
          wireframe: Boolean(s.wireframe),
          xray: Boolean(s.xray),
          hasHousing: Boolean(s.housingMeshes && s.housingMeshes.size > 0),
        };
      });
      return {
        threeLoaded: Boolean(window.OBP_THREE && window.OBP_THREE.THREE),
        meshoptReady: Boolean(window.OBP_THREE && window.OBP_THREE.MeshoptDecoder && window.OBP_THREE.MeshoptDecoder.supported),
        gsapLoaded: false,
        rendererReady: Boolean(sharedRenderer),
        slotCount: slots.length,
        loadedSlots: slots.filter(function (s) { return s.loaded; }).length,
        renderedFrames: renderedFrames,
        glErrors: glErrorCount,
        perSlot: perSlot,
      };
    },
  };
})();
