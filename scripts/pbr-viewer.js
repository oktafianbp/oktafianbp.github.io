/* Industrial CAD Three.js PBR engine v3.0:
 * - Lazy-loaded Three.js + CSP-safe MeshoptDecoder + 6 live ANSI/ISA-101 HP-HMI CanvasTexture screens.
 * - Bundled OrthographicCamera (Persp/Ortho), Global Tone (AgX / Khronos PBR Neutral), Global Section Cutaway.
 * - HiDPI ISO 128-22 margin callouts with 45-deg elbow leader lines, clickable X/Y/Z Axis Triad, 65%/35% Split Fullscreen <dialog>.
 * - Zero innerHTML, zero eval, strict CSP-safe, 100% Gate 30/32/33 invariant compliant.
 */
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
  var sharedTurntableAlphaMap = null;
  var sharedWireframeMat = null;
  var sharedEdgeMat = null;
  var sharedEdgeMatContrast = null;
  var globalToneMode = "agx";
  var globalLightingMode = "studio_pbr";
  var toneOverride = null;
  var rafId = null;
  var lastIdleDrawMs = 0;
  var lastInteractMs = 0;
  var glErrorCount = 0;
  var renderedFrames = 0;
  var contextLost = false;
  var fullscreenDialog = null;
  var fullscreenSlot = null;
  var fullscreenRestoreList = [];
  var fullscreenOpener = null;

  // Top-level buffered standalone app states (registered outside lazy boot() so cold events are never missed)
  var bufferedAppStates = {
    scada: null,
    plc: null,
    twin: null,
    twinPaused: false,
  };
  var lastPlcSig = "";

  var FAULT_ONLY_FX = [
    "fx_stator_thermal",
    "fx_buzzer_wave",
    "fx_occ_409_shield",
    "fx_flame_ir_cone",
    "fx_mq135_smoke_plume",
    "fx_dht11_heat_glow",
    "fx_buzzer_d12_ring",
    "fx_sw420_shock_ring",
    "fx_dht22_heat_glow",
  ];

  var REVB_HARDWARE_NODES = [
    "grp_revb_hardware",
    "act_mcb_handle",
    "grp_revb_kms_hsm",
    "grp_revb_safety_relay",
    "grp_revb_cap_probe",
    "grp_revb_divider",
    "grp_revb_uart_divider",
  ];

  var SCREEN_RES_MAP = {
    motor_lcd_16x2: [256, 96],
    motor_pm2230: [192, 128],
    pln_ocr_relay: [192, 128],
    plc_ktp400: [256, 160],
    vault_sha256: [256, 128],
    paddy_pwm_scc: [192, 128],
    fire_ssd1306: [192, 96],
  };

  var SCENE_SCALE_LABELS = {
    "pbr-hero-motor": { en: "BENCH 15 kW", id: "BENCH 15 kW" },
    "pbr-motor-inka": { en: "BENCH 15 kW", id: "BENCH 15 kW" },
    "pbr-pln-pdkb": { en: "NORM. 20 kV (~12 m)", id: "SKALA 20 kV (~12 m)" },
    "pbr-kkn-cingkrang": { en: "NORM. PARK (6 POLES)", id: "SKALA RTH (6 TIANG)" },
    "pbr-plc-s71200": { en: "NORM. PLC LINE", id: "SKALA LINI PLC" },
    "pbr-enterprise-sha256": { en: "ARCH. VAULT", id: "ARS. BRANKAS" },
    "pbr-thesis-paddy": { en: "NORM. 2.2 m MAST", id: "SKALA TIANG 2,2 m" },
    "pbr-java-career-map": { en: "NORM. JAVA (~350 km)", id: "SKALA JAWA (~350 km)" },
    "pbr-fire-ews": { en: "BENCH EWS IP65", id: "BENCH EWS IP65" },
    "pbr-hydroponic": { en: "BENCH NFT 20 cm", id: "BENCH NFT 20 cm" },
    "pbr-smart-parking": { en: "BENCH DUAL-MCU", id: "BENCH DUAL-MCU" },
  };

  var SCENE_SCALE_CALIBRATION = {
    "pbr-hero-motor": { worldPerMeter: 2.2, refLabel: "100 mm", refMeters: 0.10 },
    "pbr-motor-inka": { worldPerMeter: 2.2, refLabel: "100 mm", refMeters: 0.10 },
    "pbr-pln-pdkb": { worldPerMeter: 0.38, refLabel: "1.0 m", refMeters: 1.0 },
    "pbr-kkn-cingkrang": { worldPerMeter: 0.25, refLabel: "2.0 m", refMeters: 2.0 },
    "pbr-plc-s71200": { worldPerMeter: 1.8, refLabel: "100 mm", refMeters: 0.10 },
    "pbr-enterprise-sha256": { skipScaleBar: true },
    "pbr-thesis-paddy": { worldPerMeter: 1.1, refLabel: "0.5 m", refMeters: 0.5 },
    "pbr-java-career-map": { worldPerMeter: 0.000014, refLabel: "100 km", refMeters: 100000 },
    "pbr-fire-ews": { worldPerMeter: 8.5, refLabel: "50 mm", refMeters: 0.05 },
    "pbr-hydroponic": { worldPerMeter: 2.0, refLabel: "100 mm", refMeters: 0.10 },
    "pbr-smart-parking": { worldPerMeter: 1.6, refLabel: "200 mm", refMeters: 0.20 },
  };

  var KKN_ZONE_CAMS = {
    panggung: { yaw: -0.82, pitch: 0.44, dist: 4.5, tx: -1.25, ty: 0.15, tz: -0.90 },
    taman: { yaw: 0.42, pitch: 0.46, dist: 4.5, tx: 1.10, ty: 0.15, tz: -0.68 },
    parkir: { yaw: -0.15, pitch: 0.48, dist: 4.7, tx: 0.05, ty: 0.12, tz: 1.15 },
  };

  var DEEP_LINK_MODEL_MAP = {
    "1": "showcase-3d-motor",
    "01": "showcase-3d-motor",
    motor: "showcase-3d-motor",
    "motor-3d": "showcase-3d-motor",
    "motor-scada": "showcase-3d-motor",
    "motor-15kw-scada": "showcase-3d-motor",
    "pbr-motor-inka": "showcase-3d-motor",
    "showcase-3d-motor": "showcase-3d-motor",
    "2": "showcase-3d-pln",
    "02": "showcase-3d-pln",
    pln: "showcase-3d-pln",
    "pln-3d": "showcase-3d-pln",
    "pln-20kv-pdkb": "showcase-3d-pln",
    "pbr-pln-pdkb": "showcase-3d-pln",
    "showcase-3d-pln": "showcase-3d-pln",
    "3": "showcase-3d-kkn",
    "03": "showcase-3d-kkn",
    solar: "showcase-3d-kkn",
    kkn: "showcase-3d-kkn",
    "solar-3d": "showcase-3d-kkn",
    "kkn-rth-cingkrang": "showcase-3d-kkn",
    "kkn-rth-cingkrang-solar": "showcase-3d-kkn",
    "pbr-kkn-cingkrang": "showcase-3d-kkn",
    "showcase-3d-kkn": "showcase-3d-kkn",
    "4": "showcase-3d-enterprise",
    "04": "showcase-3d-enterprise",
    vault: "showcase-3d-enterprise",
    enterprise: "showcase-3d-enterprise",
    "vault-3d": "showcase-3d-enterprise",
    "cost-governance-vault": "showcase-3d-enterprise",
    "enterprise-cost-governance": "showcase-3d-enterprise",
    "pbr-enterprise-sha256": "showcase-3d-enterprise",
    "showcase-3d-enterprise": "showcase-3d-enterprise",
    "5": "showcase-3d-plc",
    "05": "showcase-3d-plc",
    plc: "showcase-3d-plc",
    "plc-3d": "showcase-3d-plc",
    "plc-s71200-line": "showcase-3d-plc",
    "s7-1200-plc-suite": "showcase-3d-plc",
    "pbr-plc-s71200": "showcase-3d-plc",
    "showcase-3d-plc": "showcase-3d-plc",
    "6": "showcase-3d-thesis",
    "06": "showcase-3d-thesis",
    thesis: "showcase-3d-thesis",
    paddy: "showcase-3d-thesis",
    "thesis-3d": "showcase-3d-thesis",
    "skripsi-sawah-4g": "showcase-3d-thesis",
    "solar-paddy-telemetry": "showcase-3d-thesis",
    "pbr-thesis-paddy": "showcase-3d-thesis",
    "showcase-3d-thesis": "showcase-3d-thesis",
    "7": "showcase-3d-fire",
    "07": "showcase-3d-fire",
    fire: "showcase-3d-fire",
    "fire-3d": "showcase-3d-fire",
    "forest-fire-ews": "showcase-3d-fire",
    "pbr-fire-ews": "showcase-3d-fire",
    "showcase-3d-fire": "showcase-3d-fire",
    "8": "showcase-3d-hydroponic",
    "08": "showcase-3d-hydroponic",
    hydroponic: "showcase-3d-hydroponic",
    hydro: "showcase-3d-hydroponic",
    "hydroponic-3d": "showcase-3d-hydroponic",
    "hydroponic-telemetry": "showcase-3d-hydroponic",
    "pbr-hydroponic": "showcase-3d-hydroponic",
    "showcase-3d-hydroponic": "showcase-3d-hydroponic",
    "9": "showcase-3d-parking",
    "09": "showcase-3d-parking",
    parking: "showcase-3d-parking",
    "parking-3d": "showcase-3d-parking",
    "smart-parking-dual-mcu": "showcase-3d-parking",
    "smart-parking-telemetry": "showcase-3d-parking",
    "pbr-smart-parking": "showcase-3d-parking",
    "showcase-3d-parking": "showcase-3d-parking",
    "10": "showcase-3d-java",
    java: "showcase-3d-java",
    map: "showcase-3d-java",
    "java-3d": "showcase-3d-java",
    "peta-jawa-3d": "showcase-3d-java",
    "pbr-java-career-map": "showcase-3d-java",
    "showcase-3d-java": "showcase-3d-java",
  };

  var SCENE_REVB_PARAM_MAP = {
    "pbr-motor-inka": "rev_b",
    "pbr-hero-motor": "rev_b",
    "pbr-plc-s71200": "rev_b_plc",
    "pbr-enterprise-sha256": "rev_b_kms",
    "pbr-thesis-paddy": "rev_b_cap",
    "pbr-fire-ews": "rev_b_adc",
    "pbr-hydroponic": "rev_b_cutoff",
    "pbr-smart-parking": "rev_b_uart",
  };

  var HR_CONTROL_SELECTOR = [
    "[data-pbr-wireframe]",
    "[data-pbr-xray]",
    "[data-pbr-explode]",
    "[data-pbr-cam]",
    "[data-pbr-pause]",
    "[data-pbr-reset]",
    "[data-pbr-fullscreen]",
    "[data-pbr-demo]",
    "[data-sc-photo]",
    "[data-pbr-trace]",
    "[data-pbr-ortho]",
    "[data-pbr-labels]",
    "[data-pbr-tone]",
    "[data-pbr-lighting]",
    "[data-pbr-cad-edges]",
    "[data-pbr-export]",
    "[data-pbr-section]",
    "[data-pbr-section-axis]",
    ".wb-tab",
    ".showcase-3d-canvas",
  ].join(", ");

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
      toneMapping: globalToneMode === "neutral" ? "NeutralToneMapping" : "AgXToneMapping",
      lightingMode: globalLightingMode,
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
    return (m && m.getAttribute("content")) || "20270102b";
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
    malang: { name: "SMK Telkom Malang (2018)", x: 2.04, z: 0.46, col: "#FDA4AF", azRad: 1.95, idx: 0, cam: { yaw: 0.62, pitch: 0.50, dist: 4.3, tx: 1.92, ty: 0.18, tz: 0.40 } },
    uii: { name: "UII Yogyakarta (2021)", x: -1.15, z: -0.15, col: "#60A5FA", azRad: 4.28, idx: 1, cam: { yaw: -0.35, pitch: 0.54, dist: 4.3, tx: -1.05, ty: 0.1, tz: -0.15 } },
    pln: { name: "PT PLN Sukoharjo (2024)", x: -0.15, z: -0.42, col: "#FDE68A", azRad: 0.49, idx: 2, cam: { yaw: -0.1, pitch: 0.52, dist: 4.2, tx: -0.15, ty: 0.1, tz: -0.38 } },
    kkn: { name: "KKN RTH Cingkrang (2025)", x: -0.55, z: 0.75, col: "#5EEAD4", azRad: 2.93, idx: 3, cam: { yaw: 0.25, pitch: 0.52, dist: 4.3, tx: -0.5, ty: 0.1, tz: 0.68 } },
    inka: { name: "PT INKA Madiun (2026)", x: 1.45, z: -0.1, col: "#5EEAD4", azRad: 1.36, idx: 4, cam: { yaw: 0.52, pitch: 0.48, dist: 4.3, tx: 1.35, ty: 0.15, tz: -0.1 } },
  };

  var JAVA_DESC_MAP = {
    en: {
      malang: "SMK Telkom Malang (2018 - 2021): Computer & Network Engineering (TKJ, avg 89.94/100), UKK Network Technician certification (PT BEON Intermedia x MikroTik, Reg. SRK/479).",
      uii: "UII Yogyakarta (2021 - 2025): B.Eng. Electrical Engineering (BAN-PT Unggul & IABEE Washington Accord, GPA 3.20/4.00), 4G LTE/NB-IoT Thesis FC-28 93.34% (n=50), S7-1200 Lab, TOEFL ITP 590.",
      pln: "PT PLN (Persero) - Sukoharjo, Central Java (Oct - Nov 2024): 20 kV PDKB (Window A: SAIDI -53.4%, SAIFI -68.4%), 0 HSE/K3 incidents.",
      kkn: "RTH Cingkrang, Desa Tepus (KKN UII 70, Jan - Feb 2025): Field Technical Team Leader & co-author of 6-point solar LED lighting study (~11-12 h/night, ~1-week test), JUPAMU DOI 10.66031.",
      inka: "PT INKA (Persero) Madiun (Aug 2026 - Present): 15 kW 3-Phase Motor Protection Web SCADA + Multi-Division Cost Governance Platform (394 tests).",
    },
    id: {
      malang: "SMK Telkom Malang (2018 - 2021): Teknik Komputer & Jaringan (TKJ, rata-rata 89,94/100), sertifikasi UKK Teknisi Jaringan (PT BEON Intermedia x MikroTik, No. Reg. SRK/479).",
      uii: "UII Yogyakarta (2021 - 2025): S.T. Teknik Elektro (BAN-PT Unggul & IABEE Washington Accord, IPK 3,20/4,00), Skripsi 4G LTE/NB-IoT FC-28 93,34% (n=50), Lab PLC S7-1200, TOEFL ITP 590.",
      pln: "PT PLN (Persero) - Sukoharjo, Jawa Tengah (Kerja Praktik, Okt - Nov 2024): PDKB 20 kV (Jendela A: SAIDI -53,4%, SAIFI -68,4%), 0 insiden HSE/K3.",
      kkn: "RTH Cingkrang, Desa Tepus (KKN UII 70, Jan - Feb 2025): Ketua Tim Teknis & rekan penulis kajian 6 titik PJU LED surya (~11-12 jam/malam, uji ~1 pekan), JUPAMU DOI 10.66031.",
      inka: "PT INKA (Persero) Madiun (Magang, Agu 2026 - Kini): Proteksi Motor 3 fasa 15 kW Web SCADA Dual-Core + Platform Tata Kelola Biaya Multi-Divisi (394 tes).",
    },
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
      { mode: "stage0_normal", exp: 0, en: "Step 1/4: Stage 0 Normal (0/3 Votes · GPIO 2 Green)", id: "Tahap 1/4: Tahap 0 Normal (0/3 Voting · GPIO 2 Hijau)" },
      { mode: "stage1_waspada", exp: 0.30, en: "Step 2/4: Stage 1 Waspada (1/3 Vote · GPIO 4 Yellow)", id: "Tahap 2/4: Tahap 1 Waspada (1/3 Voting · GPIO 4 Kuning)" },
      { mode: "stage2_bahaya", exp: 0.45, en: "Step 3/4: Stage 2 Bahaya (2/3 · GPIO 15 Red + G23 Pulse)", id: "Tahap 3/4: Tahap 2 Bahaya (2/3 · GPIO 15 Merah + Pulsa G23)" },
      { mode: "stage2_strobe3", exp: 0.55, en: "Step 4/4: Stage 2 Critical Strobe (3/3 · 1 kHz G23)", id: "Tahap 4/4: Tahap 2 Strobe Kritis (3/3 · 1 kHz G23)" },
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
      { pin: "pln", en: "3/5: PT PLN (Persero) Sukoharjo (Oct-Nov 2024 · -53.4% SAIDI)", id: "3/5: PT PLN (Persero) Sukoharjo (Okt-Nov 2024 · SAIDI -53,4%)" },
      { pin: "kkn", en: "4/5: KKN RTH Cingkrang, Gunung Kidul (Jan-Feb 2025 · JUPAMU DOI)", id: "4/5: KKN RTH Cingkrang, Gunung Kidul (Jan-Feb 2025 · DOI JUPAMU)" },
      { pin: "inka", en: "5/5: PT INKA (Persero) Madiun (Aug 2026 - Present)", id: "5/5: PT INKA (Persero) Madiun (Agu 2026 - Kini)" },
    ],
  };

  function lang() {
    return typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
  }

  function fmtNum(val, dec, isId) {
    var n = Number(val);
    if (!Number.isFinite(n)) n = 0;
    var s = dec != null ? n.toFixed(dec) : String(n);
    return isId ? s.replace(".", ",") : s;
  }

  function fmtCurrentLcd(cur, isId) {
    var n = Number(cur);
    if (!Number.isFinite(n)) n = 0;
    if (n >= 1000) return fmtNum(n / 1000, 2, isId) + "kA";
    return fmtNum(n, 2, isId) + "A";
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

  function isCanvasNearViewport(canvas) {
    if (!canvas || typeof canvas.getBoundingClientRect !== "function") return false;
    var r = canvas.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return false;
    var vh = window.innerHeight || 900;
    return r.bottom > -120 && r.top < vh + 120;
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

  function notifyStudioToast(msg) {
    if (!msg) return;
    if (typeof window.OBPToast === "function") {
      window.OBPToast(msg);
      return;
    }
    var toastEl = document.getElementById("toast-announcer");
    if (toastEl) {
      toastEl.textContent = msg;
      toastEl.classList.add("toast-visible");
      window.setTimeout(function () {
        toastEl.classList.remove("toast-visible");
      }, 3200);
    }
  }

  function isSlotInPhotoMode(slot) {
    if (!slot || !slot.canvas) return false;
    var media = slot.canvas.closest(".studio-3d-media");
    if (media && media.classList.contains("is-photo-mode")) return true;
    return Boolean(document.querySelector('[data-sc-photo="' + slot.id + '"][aria-pressed="true"]'));
  }

  // Single shared Photo Mode exit helper (BUG-4 / BUG-15)
  function exitPhotoMode(slot) {
    if (!slot || !slot.canvas) return;
    slot.photoMode = false;
    var media = slot.canvas.closest(".studio-3d-media");
    if (media) media.classList.remove("is-photo-mode");
    var btns = document.querySelectorAll('[data-sc-photo="' + slot.id + '"]');
    if (btns.length) {
      btns.forEach(function (b) {
        b.classList.remove("is-active");
        b.setAttribute("aria-pressed", "false");
      });
    } else {
      var host = slot.canvas.closest(".studio-3d-card, .webgl-stage-shell, .studio-3d-fs-dialog");
      if (host) {
        host.querySelectorAll("[data-sc-photo]").forEach(function (b) {
          b.classList.remove("is-active");
          b.setAttribute("aria-pressed", "false");
        });
      }
    }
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

  // BUG-23 fix: reset threeLoading on failed load so Retry 3D can recover cleanly
  function ensureThreeLoaded() {
    if (window.OBP_THREE && window.OBP_THREE.THREE) return Promise.resolve(true);
    if (!threeLoading) {
      var sri = getSriHash("three-pbr-bundle.min.js");
      threeLoading = loadScriptOnce(
        getRootPrefix() + "scripts/vendor/three-pbr-bundle.min.js?v=" + getAssetVer(),
        function () { return Boolean(window.OBP_THREE && window.OBP_THREE.THREE); },
        sri
      ).then(function (ok) {
        if (!ok) threeLoading = null;
        return ok;
      }).catch(function () {
        threeLoading = null;
        return false;
      });
    }
    return threeLoading;
  }

  // BUG-21 fix: AbortController 12,000 ms timeout + fail-fast HTTP 4xx (no useless retry stall)
  function fetchGlbWithRetry(vUrl, attempt) {
    var delays = [0, 350, 900];
    var ctrl = typeof AbortController === "function" ? new AbortController() : null;
    var timer = ctrl ? window.setTimeout(function () { try { ctrl.abort(); } catch (_a) {} }, 12000) : null;
    var fetchOpts = ctrl ? { signal: ctrl.signal } : {};
    return fetch(vUrl, fetchOpts).then(function (r) {
      if (timer) window.clearTimeout(timer);
      if (!r.ok) {
        var eHttp = new Error("GLB HTTP " + r.status);
        if (r.status >= 400 && r.status < 500) eHttp.noRetry = true;
        throw eHttp;
      }
      return r.arrayBuffer();
    }).then(function (buf) {
      if (!buf || buf.byteLength < 20) throw new Error("GLB empty buffer");
      var magic = new DataView(buf).getUint32(0, true);
      if (magic !== 0x46546c67) throw new Error("GLB invalid magic 0x" + magic.toString(16));
      return buf;
    }).catch(function (err) {
      if (timer) window.clearTimeout(timer);
      if ((!err || !err.noRetry) && attempt < delays.length - 1) {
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

  function getTurntableAlphaMap() {
    if (sharedTurntableAlphaMap) return sharedTurntableAlphaMap;
    var THREE = window.OBP_THREE.THREE;
    var c = document.createElement("canvas");
    c.width = 256;
    c.height = 256;
    var ctx = c.getContext("2d");
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, 256, 256);
    var g = ctx.createRadialGradient(128, 128, 44, 128, 128, 124);
    g.addColorStop(0.0, "#FFFFFF");
    g.addColorStop(0.62, "#E8E8E8");
    g.addColorStop(0.84, "#606060");
    g.addColorStop(1.0, "#000000");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 256, 256);
    sharedTurntableAlphaMap = new THREE.CanvasTexture(c);
    sharedTurntableAlphaMap.needsUpdate = true;
    return sharedTurntableAlphaMap;
  }

  function getThemeBgHex(kind) {
    var isDark = document.documentElement.getAttribute("data-theme") === "dark";
    if (kind === "pbr-java-career-map") return isDark ? 0x090f17 : 0x0c141f;
    return isDark ? 0x0b1017 : 0x0f1722;
  }

  function getLightingModeMeta(mode, isId) {
    if (mode === "daylight_5600k") {
      return {
        btn: isId ? "Cahaya: Siang 5600 K" : "Light: Daylight 5600 K",
        pill: isId ? "Siang 5600 K" : "Daylight 5600 K",
      };
    }
    if (mode === "technical_cad") {
      return {
        btn: isId ? "Cahaya: CAD Teknis" : "Light: Technical CAD",
        pill: isId ? "CAD Teknis" : "Technical CAD",
      };
    }
    return {
      btn: isId ? "Cahaya: Studio PBR" : "Light: Studio PBR",
      pill: "Studio PBR",
    };
  }

  function syncStudioStatusPill() {
    var statusEl = document.getElementById("studio-status-pill");
    if (!statusEl) return;
    var isId = lang() === "id";
    var toneLbl = globalToneMode === "neutral" ? (isId ? "PBR Netral" : "PBR Neutral") : "AgX";
    var lightMeta = getLightingModeMeta(globalLightingMode, isId);
    statusEl.textContent = isId
      ? ("10/10 Model CAD · " + toneLbl + " · " + lightMeta.pill + " · Klik Komponen / Seret Orbit")
      : ("10/10 CAD Models · " + toneLbl + " · " + lightMeta.pill + " · Click Part / Drag Orbit");
  }

  function syncToneButtons() {
    var isIdT = lang() === "id";
    var isNeutral = globalToneMode === "neutral";
    document.querySelectorAll("#studio-tone-toggle, [data-pbr-tone]").forEach(function (tb) {
      tb.classList.toggle("is-active", isNeutral);
      tb.setAttribute("aria-pressed", isNeutral ? "true" : "false");
      tb.textContent = isNeutral
        ? (isIdT ? "Tone: PBR Netral" : "Tone: PBR Neutral")
        : "Tone: AgX";
    });
    syncStudioStatusPill();
  }

  function syncLightingButtons() {
    var isIdL = lang() === "id";
    var lightMeta = getLightingModeMeta(globalLightingMode, isIdL);
    var isCustom = globalLightingMode !== "studio_pbr";
    document.querySelectorAll("[data-pbr-lighting]").forEach(function (lb) {
      lb.setAttribute("data-lighting-mode", globalLightingMode);
      lb.setAttribute("aria-pressed", isCustom ? "true" : "false");
      lb.classList.toggle("is-active", isCustom);
      lb.textContent = lightMeta.btn;
    });
    syncStudioStatusPill();
  }

  function applyLightingModeToBase(base) {
    if (!base) return;
    if (globalLightingMode === "daylight_5600k") {
      if (base.key) { base.key.color.setHex(0xffffff); base.key.intensity = 2.8; }
      if (base.fill) { base.fill.color.setHex(0xf8fafc); base.fill.intensity = 1.35; }
      if (base.rim) { base.rim.color.setHex(0xe2e8f0); base.rim.intensity = 1.1; }
      if (base.amb) { base.amb.color.setHex(0xffffff); base.amb.groundColor.setHex(0x1e293b); base.amb.intensity = 0.85; }
      if (base.grid) base.grid.visible = false;
    } else if (globalLightingMode === "technical_cad") {
      if (base.key) { base.key.color.setHex(0xf8fafc); base.key.intensity = 2.35; }
      if (base.fill) { base.fill.color.setHex(0xe2e8f0); base.fill.intensity = 1.15; }
      if (base.rim) { base.rim.color.setHex(0x5eead4); base.rim.intensity = 1.55; }
      if (base.amb) { base.amb.color.setHex(0xe2e8f0); base.amb.groundColor.setHex(0x111827); base.amb.intensity = 0.65; }
      if (base.grid) base.grid.visible = true;
    } else {
      if (base.key) { base.key.color.setHex(0xfff6e9); base.key.intensity = 2.25; }
      if (base.rim) { base.rim.color.setHex(0x5eead4); base.rim.intensity = 1.25; }
      if (base.fill) { base.fill.color.setHex(0x93c5fd); base.fill.intensity = 0.72; }
      if (base.amb) { base.amb.color.setHex(0xdbeafe); base.amb.groundColor.setHex(0x0b1119); base.amb.intensity = 0.48; }
      if (base.grid) base.grid.visible = false;
    }
  }

  function syncSlotCadEdges(slot) {
    if (!slot) return;
    var mode = slot.cadEdgesMode || "subtle";
    if (mode !== "subtle" && mode !== "contrast" && mode !== "off") mode = "subtle";
    var useContrast = mode === "contrast" || (globalLightingMode === "technical_cad" && mode !== "off");
    var effMat = useContrast ? (sharedEdgeMatContrast || sharedEdgeMat) : sharedEdgeMat;
    var wfOn = Boolean(slot.wireframe);
    var showEdges = !wfOn && mode !== "off";
    if (slot.modelRoot) {
      slot.modelRoot.traverse(function (o) {
        if (o.isLineSegments && ((o.userData && o.userData.isCadEdge) || (o.name && o.name.indexOf("cad_edges_") === 0))) {
          if (effMat && o.material !== effMat) o.material = effMat;
          o.visible = showEdges;
        }
      });
    }
    var isId = lang() === "id";
    var btnText = mode === "off"
      ? (isId ? "Garis CAD: Mati" : "CAD Edges: Off")
      : (useContrast
        ? (isId ? "Garis CAD: Kontras" : "CAD Edges: Contrast")
        : (isId ? "Garis CAD: Halus" : "CAD Edges: Subtle"));
    var isPressed = mode !== "subtle" || useContrast;
    document.querySelectorAll('[data-pbr-cad-edges="' + slot.id + '"]').forEach(function (eb) {
      eb.setAttribute("data-cad-edges-mode", mode);
      eb.setAttribute("aria-pressed", isPressed ? "true" : "false");
      eb.classList.toggle("is-active", isPressed);
      eb.textContent = btnText;
    });
    if (slot.canvas) {
      slot.canvas.setAttribute("data-cad-edges", mode);
    }
  }

  function applyGlobalToneMapping() {
    globalToneMode = toneOverride || (globalLightingMode === "technical_cad" ? "neutral" : "agx");
    if (!sharedRenderer || !window.OBP_THREE || !window.OBP_THREE.THREE) return;
    var THREE = window.OBP_THREE.THREE;
    if (globalToneMode === "neutral" && THREE.NeutralToneMapping !== undefined) {
      sharedRenderer.toneMapping = THREE.NeutralToneMapping;
    } else if (THREE.AgXToneMapping !== undefined) {
      sharedRenderer.toneMapping = THREE.AgXToneMapping;
    } else {
      sharedRenderer.toneMapping = THREE.ACESFilmicToneMapping;
    }
    var isDark = document.documentElement.getAttribute("data-theme") === "dark";
    sharedRenderer.toneMappingExposure = globalToneMode === "neutral" ? 1.04 : (isDark ? 1.14 : 1.08);
  }

  function syncThemeLighting() {
    applyGlobalToneMapping();
    slots.forEach(function (s) {
      if (s.loaded && s.base && s.base.scene) {
        applyLightingModeToBase(s.base);
        if (s.kind !== "pbr-kkn-cingkrang") {
          s.base.scene.background.setHex(getThemeBgHex(s.kind));
        }
        s.shadowDirty = true;
      }
      syncSlotCadEdges(s);
    });
  }

  function buildStudioSoftboxEnv(THREE) {
    var envScene = new THREE.Scene();
    envScene.background = new THREE.Color(0x0d141d);
    var disposables = [];

    var roomGeo = new THREE.BoxGeometry(12, 8, 12);
    var roomMat = new THREE.MeshBasicMaterial({
      color: 0x0d141d,
      side: THREE.BackSide,
      toneMapped: false,
    });
    var roomMesh = new THREE.Mesh(roomGeo, roomMat);
    roomMesh.position.set(0, 1.5, 0);
    envScene.add(roomMesh);
    disposables.push(roomGeo, roomMat);

    function addSoftboxPanel(w, h, pos, lookTarget, hexCol, gain) {
      var geo = new THREE.PlaneGeometry(w, h);
      var col = new THREE.Color(hexCol).multiplyScalar(gain);
      var mat = new THREE.MeshBasicMaterial({
        color: col,
        side: THREE.DoubleSide,
        toneMapped: false,
      });
      var mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(pos[0], pos[1], pos[2]);
      mesh.lookAt(lookTarget[0], lookTarget[1], lookTarget[2]);
      envScene.add(mesh);
      disposables.push(geo, mat);
    }

    // Warm overhead key softbox (#FFF5E6), cool teal rim strip (#5EEAD4), industrial sky fill (#7DD3FC)
    addSoftboxPanel(5.2, 3.2, [1.6, 5.2, 1.2], [0, 0, 0], 0xfff5e6, 2.8);
    addSoftboxPanel(4.4, 1.1, [-4.8, 2.1, -3.4], [0, 0.4, 0], 0x5eead4, 2.1);
    addSoftboxPanel(4.2, 2.0, [-3.8, 3.0, 2.8], [0, 0.4, 0], 0x7dd3fc, 1.5);
    addSoftboxPanel(2.6, 1.2, [4.8, 1.8, -2.2], [0, 0.4, 0], 0xe2e8f0, 1.05);

    envScene.dispose = function () {
      for (var i = 0; i < disposables.length; i += 1) {
        if (disposables[i] && typeof disposables[i].dispose === "function") {
          disposables[i].dispose();
        }
      }
      disposables.length = 0;
    };
    return envScene;
  }

  var PBR_TEXTURE_MAP_KEYS = [
    "map",
    "normalMap",
    "roughnessMap",
    "metalnessMap",
    "aoMap",
    "emissiveMap",
    "alphaMap",
    "bumpMap",
    "clearcoatMap",
    "clearcoatNormalMap",
    "clearcoatRoughnessMap",
  ];

  function forEachSlotMaterial(slot, cb) {
    if (!slot) return;
    var visited = new Set();
    var inspectMat = function (matOrArr) {
      if (!matOrArr) return;
      var list = Array.isArray(matOrArr) ? matOrArr : [matOrArr];
      for (var i = 0; i < list.length; i += 1) {
        var m = list[i];
        if (!m || visited.has(m)) continue;
        visited.add(m);
        cb(m);
      }
    };
    if (slot.origMaterials) {
      slot.origMaterials.forEach(function (origMat) { inspectMat(origMat); });
    }
    if (slot.modelRoot) {
      slot.modelRoot.traverse(function (o) {
        if (o.isMesh && o.material) inspectMat(o.material);
      });
    }
  }

  function slotHasBrokenTextures(slot) {
    var broken = false;
    forEachSlotMaterial(slot, function (m) {
      if (broken) return;
      for (var k = 0; k < PBR_TEXTURE_MAP_KEYS.length; k += 1) {
        var t = m[PBR_TEXTURE_MAP_KEYS[k]];
        if (t && t.isTexture && t !== sharedEnvMap && t !== sharedTurntableAlphaMap) {
          var img = t.image;
          if (!img || !(img.width > 0 || img.naturalWidth > 0)) {
            broken = true;
            return;
          }
        }
      }
    });
    return broken;
  }

  function markSlotTexturesNeedsUpdate(slot) {
    var touched = new Set();
    forEachSlotMaterial(slot, function (m) {
      for (var k = 0; k < PBR_TEXTURE_MAP_KEYS.length; k += 1) {
        var t = m[PBR_TEXTURE_MAP_KEYS[k]];
        if (t && t.isTexture && !touched.has(t) && t !== sharedEnvMap && t !== sharedTurntableAlphaMap) {
          touched.add(t);
          t.needsUpdate = true;
        }
      }
    });
  }

  function setContextStatusPill(slot, visible, msg) {
    if (!slot || !slot.canvas) return;
    var media = slot.canvas.closest(".studio-3d-media") || slot.canvas.parentElement;
    if (!media) return;
    var existing = media.querySelector(".pbr-ctx-status");
    if (!visible) {
      if (existing && existing.parentNode) existing.parentNode.removeChild(existing);
      return;
    }
    if (!existing) {
      existing = document.createElement("div");
      existing.className = "pbr-ctx-status mono";
      existing.setAttribute("role", "status");
      existing.setAttribute("aria-live", "polite");
      media.appendChild(existing);
    }
    existing.textContent = msg;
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
      applyGlobalToneMapping();
      sharedRenderer.outputColorSpace = THREE.SRGBColorSpace;
      sharedRenderer.localClippingEnabled = false;
      sharedRenderer.setPixelRatio(1);
      sharedRenderer.shadowMap.enabled = true;
      sharedRenderer.shadowMap.type = THREE.PCFSoftShadowMap;
      sharedRenderer.shadowMap.autoUpdate = false;

      sharedRenderer.domElement.addEventListener("webglcontextlost", function (ev) {
        ev.preventDefault();
        contextLost = true;
        glErrorCount += 1;
        logPbrEvent("context_lost", "sharedRenderer", "WebGL context lost; showing Cycles posters");
        var lostMsg = lang() === "id"
          ? "Konteks WebGL terputus - menampilkan Poster Studio"
          : "WebGL context lost - showing Studio Poster";
        slots.forEach(function (s) {
          if (s.canvas) s.canvas.classList.remove("is-pbr-ready");
          setContextStatusPill(s, true, lostMsg);
        });
      });

      function rebuildSharedEnvMap() {
        if (!sharedRenderer) return;
        var pmrem = null;
        var envScene = null;
        try {
          if (sharedEnvMap && typeof sharedEnvMap.dispose === "function") sharedEnvMap.dispose();
          pmrem = new THREE.PMREMGenerator(sharedRenderer);
          try {
            envScene = buildStudioSoftboxEnv(THREE);
          } catch (_sbErr) {
            envScene = RoomEnvironment ? new RoomEnvironment() : null;
          }
          if (envScene) {
            sharedEnvMap = pmrem.fromScene(envScene, 0.04).texture;
            if (typeof envScene.dispose === "function") envScene.dispose();
          }
          pmrem.dispose();
          // BUG-20 fix: assign to s.base.scene (NOT nonexistent s.scene)
          slots.forEach(function (s) {
            if (s.base && s.base.scene) s.base.scene.environment = sharedEnvMap;
          });
        } catch (_envErr) {
          if (envScene && typeof envScene.dispose === "function") {
            try { envScene.dispose(); } catch (_d1) {}
          }
          if (pmrem && typeof pmrem.dispose === "function") {
            try { pmrem.dispose(); } catch (_d2) {}
          }
          if (RoomEnvironment && sharedRenderer) {
            try {
              var pmremFb = new THREE.PMREMGenerator(sharedRenderer);
              var envFb = new RoomEnvironment();
              sharedEnvMap = pmremFb.fromScene(envFb, 0.04).texture;
              if (typeof envFb.dispose === "function") envFb.dispose();
              pmremFb.dispose();
              slots.forEach(function (s) {
                if (s.base && s.base.scene) s.base.scene.environment = sharedEnvMap;
              });
            } catch (_fbErr) {}
          }
        }
      }

      sharedRenderer.domElement.addEventListener("webglcontextrestored", function () {
        contextLost = false;
        applyGlobalToneMapping();
        rebuildSharedEnvMap();
        if (sharedTurntableAlphaMap) sharedTurntableAlphaMap.needsUpdate = true;
        logPbrEvent("context_restored", "sharedRenderer", "WebGL context restored & envMap/textures rebuilt");
        slots.forEach(function (s) {
          setContextStatusPill(s, false, "");
          if (!s.loaded) return;
          if (s.screenPlanes && s.screenPlanes.length) {
            s.screenPlanes.forEach(function (scr) {
              scr.lastHash = "";
              if (scr.tex) scr.tex.needsUpdate = true;
            });
          }
          if (!s.isMini && s.glbUrl && slotHasBrokenTextures(s)) {
            reparseSlotFromBuffer(s);
            return;
          }
          if (s.base) {
            if (s.base.key && s.base.key.shadow && s.base.key.shadow.map && typeof s.base.key.shadow.map.dispose === "function") {
              s.base.key.shadow.map.dispose();
              s.base.key.shadow.map = null;
            }
            applyLightingModeToBase(s.base);
          }
          syncSlotCadEdges(s);
          markSlotTexturesNeedsUpdate(s);
          s.shadowDirty = true;
          if (s.visible && s.loaded) {
            s.forceScreenSync = true;
            renderSlot(s, performance.now() / 1000);
          }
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
      sharedEdgeMatContrast = new THREE.LineBasicMaterial({
        color: 0xe2e8f0,
        transparent: true,
        opacity: 0.62,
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

  function createBaseScene(bgHex, showGrid) {
    var THREE = window.OBP_THREE.THREE;
    var scene = new THREE.Scene();
    if (sharedEnvMap) scene.environment = sharedEnvMap;
    scene.background = new THREE.Color(bgHex || 0x0b1017);

    var key = new THREE.DirectionalLight(0xfff6e9, 2.25);
    key.position.set(4.8, 6.8, 4.4);
    key.castShadow = true;
    var sRes = isMobile() ? 512 : 1024;
    key.shadow.mapSize.set(sRes, sRes);
    key.shadow.bias = -0.0005;
    key.shadow.normalBias = 0.02;
    key.shadow.camera.near = 0.5;
    key.shadow.camera.far = 26;
    scene.add(key);
    scene.add(key.target);

    var rim = new THREE.DirectionalLight(0x5eead4, 1.25);
    rim.position.set(-4.8, 3.6, -4.0);
    scene.add(rim);

    var fill = new THREE.DirectionalLight(0x93c5fd, 0.72);
    fill.position.set(-2.5, 2.2, 4.5);
    scene.add(fill);

    var amb = new THREE.HemisphereLight(0xdbeafe, 0x0b1119, 0.48);
    scene.add(amb);

    var grid = null;
    if (showGrid !== false && typeof THREE.GridHelper === "function") {
      grid = new THREE.GridHelper(6, 12, 0x3b5978, 0x1e2c3b);
      grid.name = "studio_floor_grid";
      grid.visible = false;
      scene.add(grid);
    }

    var base = { scene: scene, key: key, rim: rim, fill: fill, amb: amb, grid: grid, turntable: null };
    applyLightingModeToBase(base);
    return base;
  }

  function configureShadowCasters(modelRoot) {
    if (!modelRoot || !window.OBP_THREE || !window.OBP_THREE.THREE) return;
    var THREE = window.OBP_THREE.THREE;
    var skipRe = /^(led_|fx_|lcd_|cad_edges_|decal_|runtime_screen_)/;
    var candidates = [];
    var tmpBox = new THREE.Box3();
    var tmpSz = new THREE.Vector3();

    function hasSkippedAncestor(node) {
      var cur = node;
      while (cur && cur !== modelRoot) {
        if (cur.name && skipRe.test(cur.name)) return true;
        cur = cur.parent;
      }
      return false;
    }

    modelRoot.updateMatrixWorld(true);
    modelRoot.traverse(function (o) {
      if (!o.isMesh || !o.geometry) return;
      o.castShadow = false;
      o.receiveShadow = false;
      if (hasSkippedAncestor(o)) return;
      var mats = Array.isArray(o.material) ? o.material : [o.material];
      for (var i = 0; i < mats.length; i += 1) {
        var m = mats[i];
        if (!m || m.transparent || (m.opacity != null && m.opacity < 0.95) || ("transmission" in m && m.transmission > 0)) {
          return;
        }
      }
      tmpBox.setFromObject(o);
      if (!Number.isFinite(tmpBox.min.x)) return;
      tmpBox.getSize(tmpSz);
      var vol = tmpSz.x * tmpSz.y * tmpSz.z;
      var score = vol + tmpSz.length() * 0.15;
      if (score > 0.0005) {
        candidates.push({ mesh: o, score: score });
      }
    });

    candidates.sort(function (a, b) { return b.score - a.score; });
    var maxCasters = Math.min(6, candidates.length);
    for (var ci = 0; ci < maxCasters; ci += 1) {
      candidates[ci].mesh.castShadow = true;
      candidates[ci].mesh.receiveShadow = true;
    }
  }

  function attachContactShadow(baseScene, modelRoot, slot) {
    var THREE = window.OBP_THREE.THREE;
    modelRoot.updateMatrixWorld(true);
    var box = new THREE.Box3().setFromObject(modelRoot);
    if (!Number.isFinite(box.min.y)) return;
    if (slot) slot.modelBounds = box.clone();
    var sz = new THREE.Vector3();
    var cen = new THREE.Vector3();
    box.getSize(sz);
    box.getCenter(cen);
    var discRadius = Math.max(2.6, Math.hypot(sz.x, sz.z) * 0.72);
    var disc = new THREE.Mesh(
      new THREE.CircleGeometry(discRadius, 48),
      new THREE.MeshStandardMaterial({
        color: 0x151e29,
        roughness: 0.85,
        metalness: 0.08,
        alphaMap: getTurntableAlphaMap(),
        transparent: true,
        depthWrite: false,
        envMapIntensity: 0.65,
      })
    );
    disc.name = "studio_turntable_disc";
    disc.rotation.x = -Math.PI * 0.5;
    disc.position.set(cen.x, box.min.y - 0.002, cen.z);
    disc.receiveShadow = true;
    disc.castShadow = false;
    disc.renderOrder = -1;
    baseScene.scene.add(disc);
    baseScene.turntable = disc;

    if (baseScene.grid) {
      var gridScale = Math.max(1.0, Math.min(2.2, discRadius / 3.0));
      baseScene.grid.scale.set(gridScale, 1, gridScale);
      baseScene.grid.position.set(cen.x, box.min.y - 0.005, cen.z);
    }

    if (baseScene.key && baseScene.key.shadow && baseScene.key.shadow.camera) {
      var key = baseScene.key;
      var halfExt = Math.max(1.8, Math.max(sz.x, sz.y, sz.z) * 0.85 + 0.85);
      key.position.set(cen.x + 4.8, cen.y + Math.max(5.5, sz.y * 2.2 + 3.2), cen.z + 4.4);
      key.target.position.set(cen.x, cen.y, cen.z);
      key.target.updateMatrixWorld(true);
      key.shadow.camera.left = -halfExt;
      key.shadow.camera.right = halfExt;
      key.shadow.camera.top = halfExt;
      key.shadow.camera.bottom = -halfExt;
      key.shadow.camera.near = 0.5;
      key.shadow.camera.far = Math.max(24, halfExt * 6 + 12);
      key.shadow.camera.updateProjectionMatrix();
    }
  }

  function addMergedCadEdges(gltfScene) {
    var THREE = window.OBP_THREE.THREE;
    var mergeGeometries = window.OBP_THREE.mergeGeometries;
    if (!mergeGeometries) return;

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
        if (/^(led_|fx_|lcd_|act_|grp_rotor|grp_plunger|grp_revb_)/.test(o.name)) return;
        var mat = Array.isArray(o.material) ? o.material[0] : o.material;
        if (mat && mat.transparent) return;
        var relMat = new THREE.Matrix4().multiplyMatrices(invGroupMat, o.matrixWorld);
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
        lines.userData.isCadEdge = true;
        lines.frustumCulled = false;
        groupNode.add(lines);
      }
    }

    // Selective CAD edges on hero mechanical assemblies while staying strictly <= 42 draw calls
    var addedGroups = 0;
    explodeRoots.forEach(function (er) {
      if (addedGroups >= 5) return;
      if (/^(grp_el817_barrier|grp_ct_busbar|grp_crossarm|grp_lamps_all|grp_cones_all|grp_etag_ring|inst_div_\d+|grp_ip_box_door|grp_bottles|grp_revb_.*)$/.test(er.name)) return;
      var invMat = new THREE.Matrix4().copy(er.matrixWorld).invert();
      extractGroupEdges(er, invMat);
      addedGroups += 1;
    });

    gltfScene.traverse(function (o) {
      if (covered.has(o) || !o.isMesh || !o.geometry) return;
      if (/^(led_|fx_|lcd_|act_|grp_rotor|grp_plunger|inst_bottle_|b1_|grp_revb_)/.test(o.name)) return;
      if (o.parent && /^(inst_bottle_|grp_bottles|grp_revb_|act_)/.test(o.parent.name)) return;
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
        linesRoot.userData.isCadEdge = true;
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
      o.userData.baseScale = o.scale.clone();
      o.userData.basePosInit = o.position.clone();
      o.userData.baseRotInit = o.rotation.clone();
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
        if (/^(led_|fx_|inst_ct_|act_refill_valve_glow)/.test(o.name)) {
          var cloned = Array.isArray(o.material)
            ? o.material.map(function (mm) { return mm.clone(); })
            : o.material.clone();
          o.material = cloned;
          (Array.isArray(cloned) ? cloned : [cloned]).forEach(function (cm) { clonedLedMats.push(cm); });
        }
        var mats = Array.isArray(o.material) ? o.material : [o.material];
        var maxAniso = (sharedRenderer && sharedRenderer.capabilities && typeof sharedRenderer.capabilities.getMaxAnisotropy === "function")
          ? sharedRenderer.capabilities.getMaxAnisotropy()
          : 1;
        var targetAniso = Math.min(8, Math.max(1, maxAniso));
        mats.forEach(function (mat) {
          if ("envMapIntensity" in mat) mat.envMapIntensity = 1.35;
          if (mat.transparent && "transmission" in mat) mat.transmission = 0;
          ["map", "normalMap", "roughnessMap", "metalnessMap"].forEach(function (tk) {
            var tex = mat[tk];
            if (tex && tex.isTexture) {
              tex.anisotropy = targetAniso;
              tex.needsUpdate = true;
            }
          });
        });
        origMaterials.set(o, o.material);
      }
    });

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
      slot.highlightClones = new Map();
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

  /* Mount 6 ANSI/ISA-101 HP-HMI CanvasTexture screens AFTER indexGlbNodes() so they stay outside slot.origMaterials */
  function attachInstrumentScreens(slot) {
    if (!slot || !slot.modelRoot || !window.OBP_THREE) return;
    var THREE = window.OBP_THREE.THREE;
    slot.screenPlanes = [];
    slot.screenHashes = {};
    slot.modelRoot.traverse(function (o) {
      if (!o.userData || !o.userData.screenSpec) return;
      var spec = o.userData.screenSpec;
      var res = SCREEN_RES_MAP[spec.kind] || [192, 112];
      var cvs = document.createElement("canvas");
      cvs.width = res[0];
      cvs.height = res[1];
      var ctx = cvs.getContext("2d");
      var tex = new THREE.CanvasTexture(cvs);
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.minFilter = THREE.LinearFilter;
      tex.magFilter = THREE.LinearFilter;
      var mat = new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide });
      var geo = new THREE.PlaneGeometry(Number(spec.w) || 0.3, Number(spec.h) || 0.14);
      var mesh = new THREE.Mesh(geo, mat);
      mesh.name = "runtime_screen_" + (o.name || spec.kind);
      mesh.position.set(0, 0, 0.003);
      o.add(mesh);
      slot.screenPlanes.push({
        nodeName: o.name || spec.kind,
        spec: spec,
        canvas: cvs,
        ctx: ctx,
        tex: tex,
        mat: mat,
        geo: geo,
        mesh: mesh,
        lastHash: "",
        lastDrawMs: 0,
      });
    });
  }

  function drawIsa101Screen(scr, data) {
    var ctx = scr.ctx;
    var w = scr.canvas.width;
    var h = scr.canvas.height;
    var accent = data.tone === "err" ? "#FDA4AF" : (data.tone === "warn" ? "#FDE68A" : (data.tone === "muted" ? "#94A3B8" : "#5EEAD4"));
    var sym = data.tone === "err" ? "\u25A0" : (data.tone === "warn" ? "\u25B2" : (data.tone === "muted" ? "\u25CB" : "\u25CF"));

    ctx.fillStyle = "#0B131E";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#26384F";
    ctx.lineWidth = 2;
    ctx.strokeRect(1, 1, w - 2, h - 2);

    // Header bar
    ctx.fillStyle = "#142234";
    ctx.fillRect(2, 2, w - 4, 22);
    ctx.fillStyle = "#CBD5E1";
    ctx.font = "700 11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.textAlign = "left";
    ctx.fillText(data.hdr || "HMI", 8, 16, w - 70);

    // Status pill with shape + text code (ISA-101)
    ctx.fillStyle = accent;
    ctx.textAlign = "right";
    ctx.fillText(sym + " " + (data.badge || "RUN"), w - 8, 16, 86);

    // Lines
    ctx.textAlign = "left";
    ctx.fillStyle = "#E2E8F0";
    ctx.font = "700 13px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillText(data.line1 || "", 8, 42, w - 16);
    ctx.fillStyle = "#94A3B8";
    ctx.font = "600 11px ui-monospace, SFMono-Regular, Menlo, monospace";
    ctx.fillText(data.line2 || "", 8, 60, w - 16);
    if (data.line3 && h >= 110) {
      ctx.fillStyle = accent;
      ctx.fillText(data.line3, 8, 78, w - 16);
    }

    // Moving Analog Indicator (MAI) bar along bottom
    var barY = h - 18;
    var barW = w - 16;
    ctx.fillStyle = "#1E293B";
    ctx.fillRect(8, barY, barW, 8);
    if (data.tripFrac != null) {
      var tx = 8 + Math.round(Math.max(0, Math.min(1, data.tripFrac)) * barW);
      ctx.fillStyle = "#E11D48";
      ctx.fillRect(tx, barY - 2, 2, 12);
    }
    var frac = Math.max(0, Math.min(1, Number(data.barFrac != null ? data.barFrac : 0.5)));
    ctx.fillStyle = accent;
    ctx.fillRect(8, barY, Math.round(frac * barW), 8);
  }

  function updateInstrumentScreens(slot, tel, mode, nowMs) {
    if (!slot || !slot.screenPlanes || !slot.screenPlanes.length) return;
    var app = slot.appState || null;
    var isId = lang() === "id";
    for (var i = 0; i < slot.screenPlanes.length; i += 1) {
      var scr = slot.screenPlanes[i];
      var kind = scr.spec.kind;
      var payload = null;
      if (kind === "motor_lcd_16x2") {
        var deEn1 = app ? (app.pmtClosed === false || app.lbsClosed === false || app.energized === false) : false;
        var isSc1 = Boolean(app && app.shortCircuitFault);
        var rawC1 = app ? Number(app.iAvg != null ? app.iAvg : 0) : (tel && tel.currentA != null ? Number(tel.currentA) : 25.64);
        var cur = deEn1 ? 0.0 : rawC1;
        var dispCur1 = isSc1
          ? (rawC1 >= 1000 ? rawC1 : (Number(app && app.faultIscA || 0) >= 1000 ? Number(app.faultIscA) : 20210.0))
          : cur;
        var tmp = app ? Number(app.tempC != null ? app.tempC : 68.4) : (tel && tel.tempC != null ? Number(tel.tempC) : 68.4);
        var vln = app ? Number(app.vLine != null ? app.vLine : 380) : (tel && tel.voltageV != null ? Number(tel.voltageV) : 380);
        var kw1 = tel && tel.powerKw != null ? Number(tel.powerKw) : (deEn1 ? 0.0 : (1.732 * vln * cur * 0.89 / 1000));
        var trip = app ? Boolean(app.nvsLatched || isSc1 || (app.km1Closed === false && !deEn1)) : Boolean(tel && tel.nvsLatched);
        var isWarn1 = !trip && !deEn1 && (cur >= 29.49 || kw1 > 16.5 || mode === "overload_16kw" || (tel && tel.statusCode === "WARN_OVERLOAD"));
        var debSec1 = app ? Number(app.debounceSec || 0) : (tel ? Number(tel.debounceSec || 0) : 0);
        var pg = tel ? Number(tel.lcdPage || 0) : (Math.floor((nowMs || 0) / 2500) % 3);
        var l1;
        var l2;
        var badge1;
        var tone1;
        if (deEn1 && !isSc1 && !trip) {
          l1 = "I:" + fmtCurrentLcd(0, isId) + " " + (isId ? "MATI" : "DE-ENERGIZED");
          l2 = "PMT:" + (app.pmtClosed === false ? "OPEN" : "CL") + " LBS:" + (app.lbsClosed === false ? "OPEN" : "CL");
          badge1 = "OPEN";
          tone1 = "muted";
        } else {
          l1 = pg === 1
            ? ("PT100:" + fmtNum(tmp, 1, isId) + "C RPM:" + (tel ? tel.rpm : ((trip || deEn1) ? 0 : 1465)))
            : (pg === 2
              ? ("NVS:" + (trip ? "LOCK" : "OK") + " " + (tel && tel.revB ? "REV-B" : "REV-A"))
              : ("I:" + fmtCurrentLcd(dispCur1, isId) + " V:" + fmtNum(vln, 0, isId) + "V"));
          l2 = isSc1
            ? ("ISC:" + fmtCurrentLcd(dispCur1, isId) + " TRIP")
            : ("P:" + fmtNum(kw1, 2, isId) + "kW DEB:" + fmtNum(debSec1, 1, isId) + "s");
          badge1 = trip ? "TRIP" : (isWarn1 ? "WARN" : "RUN");
          tone1 = trip ? "err" : (isWarn1 ? "warn" : "ok");
        }
        payload = { hdr: "LCD 16x2 I2C", badge: badge1, tone: tone1, line1: l1, line2: l2, barFrac: Math.min(1, cur / 40.0), tripFrac: 29.49 / 40.0 };
      } else if (kind === "motor_pm2230") {
        var deEn2 = app ? (app.pmtClosed === false || app.lbsClosed === false || app.energized === false) : false;
        var isNdeath2 = Boolean(app && app.ndeath);
        var isSc2 = Boolean(app && app.shortCircuitFault);
        var rawC2 = app ? Number(app.iAvg != null ? app.iAvg : 0) : (tel && tel.currentA != null ? Number(tel.currentA) : 25.64);
        var c2 = deEn2 ? 0.0 : rawC2;
        var v2 = app ? Number(app.vLine != null ? app.vLine : 380) : (tel && tel.voltageV != null ? Number(tel.voltageV) : 380);
        var kw2 = tel && tel.powerKw != null ? Number(tel.powerKw) : (deEn2 ? 0.0 : (1.732 * v2 * c2 * 0.89 / 1000));
        var tr2 = app ? Boolean(app.nvsLatched || isSc2 || (app.km1Closed === false && !deEn2)) : Boolean(tel && tel.nvsLatched);
        var isWarn2 = !tr2 && !deEn2 && (c2 >= 29.49 || kw2 > 16.5 || mode === "overload_16kw" || (tel && tel.statusCode === "WARN_OVERLOAD"));
        if (isNdeath2) {
          payload = { hdr: "PM2230 RS485", badge: "NDEATH", tone: "err", line1: isId ? "KOMUNIKASI PUTUS" : "COMM STALE", line2: "QUALITY: BAD_COMM", line3: "Iavg: --- A", barFrac: 0.0, tripFrac: 16.5 / 22.0 };
        } else if (deEn2 && !tr2) {
          payload = { hdr: "PM2230 RS485", badge: "OPEN", tone: "muted", line1: "Iavg: " + fmtNum(0, 2, isId) + " A", line2: isId ? "NON-ENERGI / TERBUKA" : "DE-ENERGIZED / OPEN", line3: "P: " + fmtNum(0, 2, isId) + " kW", barFrac: 0.0, tripFrac: 16.5 / 22.0 };
        } else {
          var p3Line2 = isSc2
            ? ("Isc: " + fmtCurrentLcd(rawC2 >= 1000 ? rawC2 : (Number(app && app.faultIscA || 0) >= 1000 ? Number(app.faultIscA) : 20210.0), isId) + " TRIP")
            : ("P: " + fmtNum(kw2, 2, isId) + " kW PF " + fmtNum(0.89, 2, isId));
          payload = {
            hdr: "PM2230 RS485",
            badge: tr2 ? "TRIP" : (isWarn2 ? "WARN" : "MODBUS"),
            tone: tr2 ? "err" : (isWarn2 ? "warn" : "ok"),
            line1: "Iavg: " + (c2 >= 1000 ? fmtCurrentLcd(c2, isId) : (fmtNum(c2, 2, isId) + " A")),
            line2: "Vll: " + fmtNum(v2, 1, isId) + " VAC",
            line3: p3Line2,
            barFrac: Math.min(1, kw2 / 22.0),
            tripFrac: 16.5 / 22.0,
          };
        }
      } else if (kind === "pln_ocr_relay") {
        var kv = tel && tel.voltageKv != null ? Number(tel.voltageKv) : (mode === "outage" ? 0.0 : 20.0);
        var mw = tel && tel.loadMw != null ? Number(tel.loadMw) : (mode === "outage" ? 0.0 : 3.74);
        if (app && app.pdkb) mw = (1.73205 * 20.0 * Number(app.pdkb.cur || 50) * Number(app.pdkb.pf || 0.85)) / 1000.0;
        var out2 = kv < 1.0 || mode === "outage";
        var xfer = mode === "lbs_switch";
        var lbsTxt = out2 ? (isId ? "TERBUKA" : "OPEN") : (xfer ? "BYPASS" : (isId ? "TERTUTUP" : "CLOSED"));
        payload = {
          hdr: "OCR/GFR 20 kV",
          badge: out2 ? (isId ? "PADAM" : "OUTAGE") : (xfer ? "XFER" : "PDKB"),
          tone: out2 ? "err" : (xfer ? "warn" : "ok"),
          line1: "V: " + fmtNum(kv, 1, isId) + " kV SUTM",
          line2: "LBS: " + lbsTxt,
          line3: (isId ? "Beban: " : "Load: ") + fmtNum(mw, 2, isId) + " MW (Sim)",
          barFrac: kv / 24.0,
          tripFrac: 18.0 / 24.0,
        };
      } else if (kind === "plc_ktp400") {
        var es4 = app ? (app.estopOk === false || app.iStop === false) : (tel ? !tel.iStopNC : mode === "estop");
        var wb4 = tel ? Boolean(tel.wireBreak) : (mode === "wire_break");
        var m01_4 = Boolean(app && app.m01);
        var q00 = app ? Boolean(app.q00) : (tel ? Boolean(tel.qConveyor) : true);
        var q01 = app ? Boolean(app.q01) : (tel ? Boolean(tel.qFillValve) : false);
        var q04 = app ? Boolean(app.q04Heat) : Boolean(tel && tel.qHeater);
        var q06 = app ? Boolean(app.q06Refill) : Boolean(tel && tel.qRefill);
        var t4 = (app && app.tankTempC != null) ? Number(app.tankTempC) : (tel && tel.tankTempC != null ? Number(tel.tankTempC) : 64.5);
        var l4 = (app && app.tankLevelL != null) ? Number(app.tankLevelL) : (tel && tel.tankLevelL != null ? Number(tel.tankLevelL) : 82);
        var i4 = app ? Number(app.iCurrentA != null ? app.iCurrentA : (app.iRms != null ? app.iRms : 25.64)) : null;
        var ocWarn4 = Boolean(i4 != null && i4 >= 29.49 && !m01_4 && !es4);
        var badge4 = es4 ? "E-STOP" : ((wb4 || m01_4) ? "FAULT" : (ocWarn4 ? "WARN" : (q01 ? (isId ? "ISI" : "FILL") : (l4 < 50 ? (isId ? "RENDAH" : "LOW") : "RUN"))));
        var tone4 = (es4 || wb4 || m01_4) ? "err" : ((l4 < 50 || q04 || ocWarn4) ? "warn" : "ok");
        var l1_4 = wb4
          ? (isId ? "PUTUS <3,6mA (%IW)" : "WIRE BREAK <3.6mA")
          : (m01_4
            ? ("M0.1 LOCK I:" + fmtNum(i4 != null ? i4 : 29.49, 1, isId) + "A")
            : ("T:" + fmtNum(t4, 1, isId) + "C L:" + fmtNum(l4, 0, isId) + "L" + (i4 != null ? (" I:" + fmtNum(i4, 1, isId) + "A") : "")));
        var l2_4 = "Q0.0:" + (q00 ? "1" : "0") + " Q0.1:" + (q01 ? "1" : "0") + " H:" + (q04 ? "1" : "0") + " R:" + (q06 ? "1" : "0");
        var l3_4 = wb4
          ? (isId ? "<3,6mA FAIL-SAFE" : "<3.6mA FAIL-SAFE")
          : (m01_4 ? "M0.1 FAULT LATCH" : ("MUTEX:" + (!(q00 && q01) ? "SAFE" : "ERR") + " " + (tel && tel.revB ? "PLd" : "AS-B")));
        payload = { hdr: "KTP400 BASIC", badge: badge4, tone: tone4, line1: l1_4, line2: l2_4, line3: l3_4, barFrac: l4 / 100.0, tripFrac: 0.5 };
      } else if (kind === "vault_sha256") {
        var m5 = mode || "sod_flow";
        var code5 = tel ? (tel.httpCode || "HTTP 200") : "HTTP 200";
        var t5 = (m5 === "lock_422" || m5 === "sod_403") ? "err" : (m5 === "occ_409" ? "warn" : "ok");
        payload = {
          hdr: "SHA-256 LEDGER",
          badge: code5.replace("HTTP ", ""),
          tone: t5,
          line1: (isId ? "STATUS: " : "STATE: ") + m5.toUpperCase(),
          line2: "DIV " + (tel ? tel.activeDiv : 1) + "/6 · " + (tel ? (tel.incoterms || "CIF") : "CIF"),
          line3: (tel && tel.revB ? "KMS HMAC+WORM" : (isId ? "SEGEL 394 TES" : "394 TESTS SEAL")),
          barFrac: m5 === "etag_304" ? 0.15 : 0.85,
          tripFrac: 0.9,
        };
      } else if (kind === "paddy_pwm_scc") {
        var pApp = app && app.paddy ? app.paddy : null;
        var pvV6 = pApp && pApp.pvV != null ? Number(pApp.pvV) : (tel && tel.pvV != null ? Number(tel.pvV) : 20.60);
        var slaV6 = pApp && pApp.slaV != null ? Number(pApp.slaV) : (tel && tel.slaV != null ? Number(tel.slaV) : 12.39);
        var lte6 = pApp && pApp.lteOnline != null ? Boolean(pApp.lteOnline) : (tel ? Boolean(tel.lteOnline) : (mode !== "sd_offline"));
        var fert6 = pApp && pApp.nbFertile != null ? Boolean(pApp.nbFertile) : (tel ? Boolean(tel.nbFertile) : true);
        payload = {
          hdr: "PWM SCC 12V",
          badge: lte6 ? "4G LTE" : "SD 30s",
          tone: !lte6 ? "warn" : (pvV6 < 18.2 ? "warn" : "ok"),
          line1: "PV:" + fmtNum(pvV6, 2, isId) + "V SLA:" + fmtNum(slaV6, 2, isId) + "V",
          line2: isId ? ("XL4015: REL " + fmtNum(5.0, 1, isId) + "V") : ("XL4015: " + fmtNum(5.0, 1, isId) + "V RAIL"),
          line3: "Q10 NB: " + (fert6 ? "SUBUR" : "KURANG"),
          barFrac: Math.max(0, Math.min(1, (slaV6 - 11.2) / 1.6)),
          tripFrac: (11.8 - 11.2) / 1.6,
        };
      } else if (kind === "fire_ssd1306") {
        var v8 = tel ? Number(tel.votes || 0) : (mode === "stage2_strobe3" ? 3 : (mode === "stage2_bahaya" ? 2 : (mode === "stage1_waspada" ? 1 : 0)));
        var st8 = v8 >= 2 ? 2 : (v8 === 1 ? 1 : 0);
        var tmp8 = tel ? Number(tel.dhtTemp || 28.5) : 28.5;
        var rev8 = Boolean(tel && tel.revB);
        var mqV8 = tel && tel.mqPinV != null ? Number(tel.mqPinV) : (rev8 ? 3.21 : 4.55);
        payload = {
          hdr: rev8 ? "SSD1306 REV-B" : "SSD1306 OLED",
          badge: v8 === 3 ? (isId ? "STROBO" : "STROBE") : (st8 === 2 ? "BAHAYA" : (st8 === 1 ? "WASPADA" : "NORMAL")),
          tone: st8 === 2 ? "err" : (st8 === 1 ? "warn" : "ok"),
          line1: "VOTE " + v8 + "/3 T:" + fmtNum(tmp8, 1, isId) + "C",
          line2: rev8
            ? ("REV-B " + fmtNum(mqV8, 2, isId) + "V <=3" + (isId ? ",3" : ".3") + "V")
            : ("IR:" + (tel ? tel.irAdc : 3820) + " MQ:" + (tel ? tel.mqAdc : 2640)),
          barFrac: v8 / 3.0,
          tripFrac: 0.66,
        };
      }
      if (!payload) continue;
      var sig = payload.hdr + "|" + payload.badge + "|" + payload.line1 + "|" + payload.line2 + "|" + (payload.line3 || "");
      var minInterval = 1000 / Math.max(1, Number(scr.spec.fps_cap) || 8);
      if (sig !== scr.lastHash && (slot.forceScreenSync || scr.lastDrawMs === 0 || (nowMs - scr.lastDrawMs) >= minInterval)) {
        drawIsa101Screen(scr, payload);
        scr.lastHash = sig;
        scr.lastDrawMs = nowMs;
        scr.tex.needsUpdate = true;
        slot.screenHashes[scr.nodeName] = sig;
      } else if (!slot.screenHashes[scr.nodeName]) {
        slot.screenHashes[scr.nodeName] = scr.lastHash || sig;
      }
    }
    slot.forceScreenSync = false;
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
              detail: { partId: info.partId, slotId: slot.id },
            }));
          } catch (_e) {}
        });
        actionsBox.appendChild(pinBtn);
      } else if (info.partId) {
        var scPinEl = slot.cardEl && slot.cardEl.querySelector("[data-sc-pinout]");
        var baseHref = (scPinEl && scPinEl.getAttribute("href")) || slot.pinoutHref || "";
        if (baseHref) {
          var pinLink = document.createElement("a");
          pinLink.className = "webgl-ctrl-btn pbr-part-pin-btn";
          pinLink.href = baseHref + (baseHref.indexOf("?") === -1 ? "?" : "&") + "part=" + encodeURIComponent(info.partId);
          pinLink.textContent = isId ? "Lihat Pinout IEC" : "Inspect IEC Pinout";
          actionsBox.appendChild(pinLink);
        }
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
        slot.highlightNode = null;
        slot.highlightUntilMs = 0;
        restoreHighlightClones(slot);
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
        else if (slot.canvas && typeof slot.canvas.focus === "function") slot.canvas.focus();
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
        detail: { slotId: slot.id, scene: slot.kind, partId: info.partId, info: info },
      }));
    } catch (_e2) {}
    logPbrEvent("pick_part", slot.id, info.partId);
  }

  function focusPartInSlot(slot, partIdOrNodeName) {
    if (!slot) return false;
    var query = String(partIdOrNodeName || "").trim().toLowerCase();
    if (!query) return false;
    exitPhotoMode(slot);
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
      if (slot.explode) applyExplode(slot.modelRoot, slot.explode);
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
      if (!slot.wireframe && !slot.xray) {
        restoreHighlightClones(slot);
        slot.highlightNode = targetNode;
        slot.highlightUntilMs = performance.now() + 1800;
      }
      slot.scanUntilMs = performance.now() + 900;
    }
    if (matchedItem && matchedItem.info) {
      showPartHud(slot, matchedItem.info);
      if (slot.kind === "pbr-kkn-cingkrang") {
        var zMatch = /^zone_(panggung|taman|parkir)$/i.exec(String(matchedItem.info.partId || ""));
        if (zMatch && KKN_ZONE_CAMS[zMatch[1].toLowerCase()]) {
          var zCam = KKN_ZONE_CAMS[zMatch[1].toLowerCase()];
          slot.userOverride = true;
          slot.targetCam = { yaw: zCam.yaw, pitch: zCam.pitch, dist: zCam.dist, tx: zCam.tx, ty: zCam.ty, tz: zCam.tz };
        }
      }
      if (slot.kind === "pbr-java-career-map") {
        var bMatch = /^beacon_(malang|uii|pln|kkn|inka)$/i.exec(String(matchedItem.info.partId || ""));
        if (bMatch && JAVA_PINS[bMatch[1].toLowerCase()]) {
          var pinKey = bMatch[1].toLowerCase();
          var jp = JAVA_PINS[pinKey];
          slot.userOverride = true;
          slot.state.activePin = pinKey;
          slot.targetCam = { yaw: jp.cam.yaw, pitch: jp.cam.pitch, dist: jp.cam.dist, tx: jp.cam.tx, ty: jp.cam.ty, tz: jp.cam.tz };
          if (window.OBP_SIM && typeof window.OBP_SIM.setMode === "function") {
            window.OBP_SIM.setMode(slot.id, pinKey);
          }
        }
      }
    }
    markInteraction();
    var prevVisF = slot.visible;
    slot.visible = true;
    renderSlot(slot, performance.now() / 1000);
    if (!prevVisF && !isCanvasNearViewport(slot.canvas)) {
      slot.visible = false;
    }
    kickLoop();
    return Boolean(matchedItem || targetNode);
  }

  /* Render ALL GLB partInfos (no 8-part truncation) with IEC 81346 tags when present */
  function renderPartChips(slot) {
    if (!slot || !slot.partInfos || !slot.partInfos.length) return;
    var wrap = document.getElementById(slot.id + "-part-chips");
    if (!wrap) return;
    var isId = lang() === "id";
    while (wrap.firstChild) wrap.removeChild(wrap.firstChild);
    slot.partInfos.forEach(function (item) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "webgl-ctrl-btn pbr-part-chip";
      btn.setAttribute("data-part-id", item.info.partId);
      btn.setAttribute("aria-pressed", slot.selectedPart && slot.selectedPart.partId === item.info.partId ? "true" : "false");
      var rawLbl = isId ? (item.info.label_id || item.info.label_en) : (item.info.label_en || item.info.label_id);
      var iecMatch = /^\s*(\[-[A-Za-z0-9/_-]+\])\s*(.*)$/.exec(rawLbl);
      if (iecMatch) {
        var tagSpan = document.createElement("span");
        tagSpan.className = "pbr-iec-tag mono";
        tagSpan.textContent = iecMatch[1];
        var lblSpan = document.createElement("span");
        lblSpan.className = "pbr-part-label";
        lblSpan.textContent = iecMatch[2] || rawLbl;
        btn.appendChild(tagSpan);
        btn.appendChild(lblSpan);
      } else {
        var fullSpan = document.createElement("span");
        fullSpan.className = "pbr-part-label";
        fullSpan.textContent = rawLbl;
        btn.appendChild(fullSpan);
      }
      btn.title = rawLbl + (item.info.honesty_tag ? (" " + item.info.honesty_tag) : "");
      btn.addEventListener("click", function () {
        focusPartInSlot(slot, item.info.partId);
      });
      wrap.appendChild(btn);
    });
    if (slot.selectedPart) showPartHud(slot, slot.selectedPart);
  }

  function raycastHitPart(slot, clientX, clientY) {
    var cam = slot && (slot.activeCamera || slot.camera);
    if (!slot || !slot.loaded || !cam || !slot.modelRoot || !window.OBP_THREE) return null;
    var THREE = window.OBP_THREE.THREE;
    var rect = slot.canvas.getBoundingClientRect();
    if (rect.width < 10 || rect.height < 10) return null;
    var ndc = new THREE.Vector2(
      ((clientX - rect.left) / rect.width) * 2 - 1,
      -((clientY - rect.top) / rect.height) * 2 + 1
    );
    var ray = new THREE.Raycaster();
    ray.setFromCamera(ndc, cam);
    var hits = ray.intersectObject(slot.modelRoot, true);
    for (var i = 0; i < hits.length; i += 1) {
      if (!hits[i].object.visible) continue;
      var cur = hits[i].object;
      while (cur) {
        if (cur.userData && cur.userData.partInfo) {
          return { node: cur, info: cur.userData.partInfo };
        }
        cur = cur.parent;
      }
    }
    return null;
  }

  function raycastPickSlot(slot, clientX, clientY) {
    var hit = raycastHitPart(slot, clientX, clientY);
    if (hit && hit.info) {
      if (slot.kind === "pbr-java-career-map" && /^beacon_(malang|uii|pln|kkn|inka)$/i.test(String(hit.info.partId || ""))) {
        focusPartInSlot(slot, hit.info.partId);
        return;
      }
      showPartHud(slot, hit.info);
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

  function disposeHighlightClonesOnly(slot) {
    if (!slot || !slot.highlightClones || slot.highlightClones.size === 0) return;
    slot.highlightClones.forEach(function (matOrArr) {
      var list = Array.isArray(matOrArr) ? matOrArr : [matOrArr];
      list.forEach(function (m) {
        if (m && typeof m.dispose === "function") m.dispose();
      });
    });
    slot.highlightClones.clear();
  }

  function restoreHighlightClones(slot) {
    if (!slot || !slot.highlightClones || slot.highlightClones.size === 0) return;
    if (slot.origMaterials && !slot.wireframe && !slot.xray) {
      slot.highlightClones.forEach(function (_mat, mesh) {
        var orig = slot.origMaterials.get(mesh);
        if (orig) mesh.material = orig;
      });
    }
    disposeHighlightClonesOnly(slot);
  }

  function applyHighlightClones(slot, targetNode) {
    if (!slot || !targetNode || !slot.origMaterials || slot.wireframe || slot.xray) return;
    if (slot.highlightClones && slot.highlightClones.size > 0) return;
    var selectedMeshes = new Set();
    targetNode.traverse(function (ch) {
      if (ch.isMesh && slot.origMaterials.has(ch)) selectedMeshes.add(ch);
    });
    if (selectedMeshes.size === 0) return;
    slot.origMaterials.forEach(function (origMat, mesh) {
      var isSel = selectedMeshes.has(mesh);
      var cloneFn = function (src) {
        var c = src.clone();
        if (isSel) {
          if (c.emissive) c.emissive.setHex(0x14b8a6);
          if ("emissiveIntensity" in c) c.emissiveIntensity = Math.max(0.55, (c.emissiveIntensity || 0) + 0.45);
        } else {
          if (c.color) c.color.multiplyScalar(0.65);
        }
        return c;
      };
      var cloned = Array.isArray(origMat) ? origMat.map(cloneFn) : cloneFn(origMat);
      slot.highlightClones.set(mesh, cloned);
      mesh.material = cloned;
    });
  }

  /* Single source of truth for Wireframe & X-Ray Housing material state (Gate 30 auditViewCombo safe) */
  function applyViewState(slot) {
    if (!slot || !slot.loaded || !slot.origMaterials) return;
    var THREE = window.OBP_THREE && window.OBP_THREE.THREE;
    if (!THREE) return;
    var wfOn = Boolean(slot.wireframe);
    var xrayOn = Boolean(slot.xray) && slot.housingMeshes && slot.housingMeshes.size > 0;

    // Always clear isolated highlight clones before swapping Wireframe/X-Ray materials (Step 3 safe)
    slot.highlightNode = null;
    slot.highlightUntilMs = 0;
    disposeHighlightClonesOnly(slot);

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
        mesh.renderOrder = 2;
      } else {
        mesh.material = origMat;
        mesh.renderOrder = 0;
      }
    });

    syncSlotCadEdges(slot);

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
    exitPhotoMode(slot);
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
    slot.cadEdgesMode = "subtle";
    slot.ortho = false;
    slot.clipPct = 0;
    slot.highlightNode = null;
    slot.highlightUntilMs = 0;
    restoreHighlightClones(slot);

    var er = document.getElementById(slot.id + "-exp");
    var ev = document.getElementById(slot.id + "-exp-val");
    if (er) er.value = "0";
    if (ev) ev.textContent = "0%";
    document.querySelectorAll('[data-pbr-section="' + slot.id + '"]').forEach(function (sr) { sr.value = "0"; });
    var sv = document.getElementById(slot.id + "-sec-val");
    if (sv) sv.textContent = lang() === "id" ? "Mati" : "Off";
    document.querySelectorAll('[data-pbr-ortho="' + slot.id + '"]').forEach(function (ob) {
      ob.classList.remove("is-active");
      ob.setAttribute("aria-pressed", "false");
      ob.textContent = "Persp";
    });
    if (slot.loaded) {
      applyExplode(slot.modelRoot, 0);
      applyViewState(slot);
      markInteraction();
      renderSlot(slot, performance.now() / 1000);
    }
    syncSlotCadEdges(slot);
    var badge = document.getElementById(slot.id + "-demo-badge");
    if (badge) {
      badge.textContent = lang() === "id" ? "Tampilan direset (0%)" : "View reset (0%)";
    }
  }

  /* Safe VRAM texture + shadow-map disposal: called STRICTLY inside disposeSlot() (NEVER inside clone helpers) */
  function disposeMaterialMaps(root, base, origMaterials) {
    var disposedTextures = new Set();
    var disposeTexFromMat = function (matOrArr) {
      if (!matOrArr) return;
      var list = Array.isArray(matOrArr) ? matOrArr : [matOrArr];
      for (var i = 0; i < list.length; i += 1) {
        var m = list[i];
        if (!m) continue;
        for (var k = 0; k < PBR_TEXTURE_MAP_KEYS.length; k += 1) {
          var t = m[PBR_TEXTURE_MAP_KEYS[k]];
          if (
            t
            && !disposedTextures.has(t)
            && t !== sharedEnvMap
            && t !== sharedTurntableAlphaMap
            && typeof t.dispose === "function"
          ) {
            disposedTextures.add(t);
            t.dispose();
          }
        }
      }
    };
    if (origMaterials && typeof origMaterials.forEach === "function") {
      origMaterials.forEach(function (origMat) {
        disposeTexFromMat(origMat);
      });
    }
    if (root) {
      root.traverse(function (o) {
        if (o.isMesh && o.material) disposeTexFromMat(o.material);
      });
    }
    if (base && base.scene) {
      base.scene.traverse(function (o) {
        if (o.isMesh && o.material) disposeTexFromMat(o.material);
      });
    }
    if (base && base.key && base.key.shadow && base.key.shadow.map && typeof base.key.shadow.map.dispose === "function") {
      base.key.shadow.map.dispose();
      base.key.shadow.map = null;
    }
  }

  function disposeSlot(slot) {
    if (!slot) return;
    slot.demoPlaying = false;
    slot.demoElapsedSec = 0;
    slot.highlightNode = null;
    slot.highlightUntilMs = 0;
    disposeXrayClones(slot);
    disposeHighlightClonesOnly(slot);
    disposeMaterialMaps(slot.modelRoot, slot.base, slot.origMaterials);
    if (slot.screenPlanes && slot.screenPlanes.length) {
      slot.screenPlanes.forEach(function (scr) {
        if (scr.geo && typeof scr.geo.dispose === "function") scr.geo.dispose();
        if (scr.mat && typeof scr.mat.dispose === "function") scr.mat.dispose();
        if (scr.tex && typeof scr.tex.dispose === "function") scr.tex.dispose();
      });
      slot.screenPlanes = [];
    }
    var disposedMats = new Set();
    if (slot.clonedLedMats) {
      slot.clonedLedMats.forEach(function (m) {
        if (m && !disposedMats.has(m) && m !== sharedWireframeMat && m !== sharedEdgeMat && m !== sharedEdgeMatContrast && typeof m.dispose === "function") {
          disposedMats.add(m);
          m.dispose();
        }
      });
      slot.clonedLedMats = [];
    }
    if (slot.origMaterials) {
      slot.origMaterials.forEach(function (origMat) {
        var list = Array.isArray(origMat) ? origMat : [origMat];
        list.forEach(function (m) {
          if (m && !disposedMats.has(m) && m !== sharedWireframeMat && m !== sharedEdgeMat && m !== sharedEdgeMatContrast && typeof m.dispose === "function") {
            disposedMats.add(m);
            m.dispose();
          }
        });
      });
      slot.origMaterials.clear();
    }
    if (slot.base && slot.base.scene) {
      slot.base.scene.traverse(function (o) {
        if (o.isLineSegments) {
          if (o.geometry) o.geometry.dispose();
          var lm = Array.isArray(o.material) ? o.material : [o.material];
          lm.forEach(function (m) {
            if (m && !disposedMats.has(m) && m !== sharedWireframeMat && m !== sharedEdgeMat && m !== sharedEdgeMatContrast && typeof m.dispose === "function") {
              disposedMats.add(m);
              m.dispose();
            }
          });
        }
        if (o.isMesh) {
          if (o.geometry) o.geometry.dispose();
          var mm = Array.isArray(o.material) ? o.material : [o.material];
          mm.forEach(function (m) {
            if (m && !disposedMats.has(m) && m !== sharedWireframeMat && m !== sharedEdgeMat && m !== sharedEdgeMatContrast && typeof m.dispose === "function") {
              disposedMats.add(m);
              m.dispose();
            }
          });
        }
      });
    }
    slot.loaded = false;
    slot.loading = false;
    slot.base = null;
    slot.modelRoot = null;
    slot.modelBounds = null;
    slot.nodes = {};
    slot.screenHashes = {};
    slot.calloutHits = [];
    slot.triadHits = [];
    slot.lastAnimT = null;
    slot.renderedCount = 0;
    slot.shadowDirty = true;
    slot._shadowExplode = null;
    if (slot.canvas) {
      slot.canvas.classList.remove("is-pbr-ready");
      slot.canvas.removeAttribute("data-model-loaded");
    }
  }

  function enforceMobileVramCap(incomingSlot) {
    if (!isMobile()) return;
    var loadedList = slots.filter(function (s) { return s.loaded && !s.isMini && s !== incomingSlot; });
    var vhCenter = (window.innerHeight || 800) * 0.5;
    while (loadedList.length >= 4) {
      var victim = null;
      var bestScore = -1;
      for (var i = 0; i < loadedList.length; i += 1) {
        var cand = loadedList[i];
        if (cand.visible || cand === fullscreenSlot) continue;
        var rect = cand.canvas && typeof cand.canvas.getBoundingClientRect === "function" ? cand.canvas.getBoundingClientRect() : null;
        var distPx = rect ? Math.abs(((rect.top + rect.bottom) * 0.5) - vhCenter) : 99999;
        var ageBias = Math.max(0, performance.now() - (cand.lastUsedMs || 0)) * 0.01;
        var score = distPx + ageBias;
        if (score > bestScore) {
          bestScore = score;
          victim = cand;
        }
      }
      if (!victim) break;
      disposeSlot(victim);
      logPbrEvent("mobile_lru_evict", victim.id, "cap=4");
      loadedList = loadedList.filter(function (s) { return s !== victim; });
    }
  }

  /* BUG-21 fix: NEVER add .is-photo-mode on GLB error; keep Cycles <picture> visible + EN/ID pill + Retry 3D */
  function showSlotFallbackError(slot, reason) {
    if (slot.canvas) {
      slot.canvas.setAttribute("data-model-loaded", "error");
      slot.canvas.classList.remove("is-pbr-ready");
    }
    var media = slot.canvas && slot.canvas.closest(".studio-3d-media");
    if (media) {
      media.classList.add("is-glb-error");
      var box = media.querySelector(".pbr-glb-error-pill");
      if (!box) {
        box = document.createElement("div");
        box.className = "pbr-glb-error-pill";
        box.setAttribute("role", "status");
        box.setAttribute("aria-live", "polite");
        var txtSpan = document.createElement("span");
        txtSpan.className = "pbr-glb-error-msg";
        var retryBtn = document.createElement("button");
        retryBtn.type = "button";
        retryBtn.className = "webgl-ctrl-btn pbr-retry-btn";
        retryBtn.setAttribute("data-pbr-retry", slot.id);
        retryBtn.addEventListener("click", function () {
          media.classList.remove("is-glb-error");
          if (box.parentNode) box.parentNode.removeChild(box);
          slot.loading = false;
          slot.loaded = false;
          if (slot.canvas) slot.canvas.removeAttribute("data-model-loaded");
          loadSlotModel(slot, true);
        });
        box.appendChild(txtSpan);
        box.appendChild(retryBtn);
        media.appendChild(box);
      }
      var isId = lang() === "id";
      var msgEl = box.querySelector(".pbr-glb-error-msg");
      var btnEl = box.querySelector(".pbr-retry-btn");
      if (msgEl) {
        var rClean = reason ? String(reason).replace(/\s+/g, " ").trim().slice(0, 64) : "";
        var suffix = rClean ? (" [" + rClean + "]") : "";
        msgEl.textContent = isId
          ? ("3D GLB gagal dimuat" + suffix + " (Poster Studio aktif)")
          : ("3D GLB unavailable" + suffix + " (Studio Poster active)");
      }
      if (btnEl) btnEl.textContent = isId ? "Coba Lagi 3D" : "Retry 3D";
    }
    var heroWrap = slot.canvas && slot.canvas.closest(".hero-3d-wrap");
    if (heroWrap) {
      heroWrap.classList.remove("is-3d-live");
      heroWrap.classList.add("is-2d-fallback");
    }
    var badge = document.getElementById(slot.id + "-demo-badge");
    if (badge) {
      badge.textContent = lang() === "id"
        ? "WebGL/GLB tidak tersedia - Poster Studio tetap aktif"
        : "WebGL/GLB unavailable - Studio Poster remains active";
    }
    logPbrEvent("fallback_poster", slot.id, String(reason || "error"));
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

  function applyBufferedAppStateToSlot(slot) {
    if (!slot) return;
    if (slot.id === "scada-3d-canvas" && bufferedAppStates.scada) {
      slot.appState = bufferedAppStates.scada;
      slot.state.mode = bufferedAppStates.scada.mode || "normal";
    } else if (slot.id === "plc-3d-canvas" && bufferedAppStates.plc) {
      slot.appState = bufferedAppStates.plc;
      slot.state.mode = bufferedAppStates.plc.estopOk === false ? "estop" : "auto_cycle";
    } else if ((slot.id === "twin-pbr-pdkb" || slot.id === "twin-pbr-solar" || slot.id === "twin-pbr-paddy") && bufferedAppStates.twin) {
      slot.appState = bufferedAppStates.twin;
      slot.paused = Boolean(bufferedAppStates.twinPaused);
    }
  }

  function updateSlotAnimation(slot, tSec) {
    if (!slot.loaded) return;
    var n = slot.nodes;
    var st = slot.state;
    var kind = slot.kind;
    var app = slot.appState || null;
    var simSnap = (window.OBP_SIM && typeof window.OBP_SIM.getState === "function") ? window.OBP_SIM.getState(slot.id) : null;
    var tel = (simSnap && simSnap.telemetry) ? simSnap.telemetry : null;
    slot.revB = Boolean(tel && tel.revB);

    // Deterministic dtAnim so repeated renderSlot(s, tFixed=1.0) in Gate 30 auditExplodeCycle has 0.0 drift
    var firstFrame = slot.lastAnimT == null;
    var dtAnim = firstFrame ? 0 : Math.max(0, Math.min(0.1, tSec - slot.lastAnimT));
    slot.lastAnimT = tSec;
    var lerpK = firstFrame ? 1.0 : Math.min(1.0, dtAnim * 10.0);

    // Highlight clone lifecycle (skip whenever Wireframe or X-Ray is active)
    if (slot.highlightNode) {
      if (slot.wireframe || slot.xray || performance.now() >= slot.highlightUntilMs) {
        slot.highlightNode = null;
        slot.highlightUntilMs = 0;
        restoreHighlightClones(slot);
      } else {
        applyHighlightClones(slot, slot.highlightNode);
      }
    }

    if (slot.isMini) {
      slot.modelRoot.rotation.y = tSec * 0.85;
      slot.modelRoot.rotation.x = Math.sin(tSec * 0.6) * 0.14;
      return;
    }

    applyExplode(slot.modelRoot, slot.explode);

    if (kind === "pbr-motor-inka" || kind === "pbr-hero-motor") {
      var mode = (app && app.mode) || (simSnap && simSnap.mode) || st.mode || "normal";
      var revB = Boolean(tel && tel.revB);
      var deEnergized = app ? (app.pmtClosed === false || app.lbsClosed === false || app.energized === false) : false;
      var isShortCircuit = Boolean(app && app.shortCircuitFault);
      var isTrip = app ? Boolean(app.nvsLatched || isShortCircuit || (app.km1Closed === false && !deEnergized))
        : (tel ? Boolean(tel.nvsLatched) : (mode === "trip" || mode === "simtrip" || mode === "estop" || mode === "overcurrent" || mode === "thermal" || mode === "voltage_fault" || mode === "overvoltage" || mode === "stale_sensor"));
      var isStandby = deEnergized || (tel ? (tel.statusCode === "STANDBY") : false);
      var isOverload16 = !isTrip && !deEnergized && ((tel && (tel.statusCode === "WARN_OVERLOAD" || Number(tel.powerKw || 0) > 16.5)) || mode === "overload_16kw");
      var isInrush = app ? Boolean(app.inrushActive && !deEnergized && !isTrip)
        : (tel ? (tel.statusCode === "DEBOUNCE" || isOverload16 || mode === "dol_inrush") : (mode === "inrush" || mode === "dol_inrush" || mode === "overload_16kw" || mode === "fault"));
      var tempC = app ? Number(app.tempC || 68.4) : (tel ? Number(tel.tempC || 68.4) : (mode === "thermal" ? 104.0 : 68.4));
      var isThermM = tempC >= 100.0 || (tel && tel.tripReason === "PT100") || mode === "thermal";
      var isVoltM = (tel && (tel.voltageV < 342.0 || tel.voltageV > 399.0 || tel.tripReason === "UNDERVOLT" || tel.tripReason === "OVERVOLT")) || mode === "voltage_fault" || mode === "overvoltage";
      var rpmRatio = app ? ((isTrip || deEnergized) ? 0 : (app.inrushActive ? 1.15 : 1.0)) : (tel ? (tel.rpm / 1465.0) : (isTrip ? 0 : (isInrush ? 1.15 : 1.0)));
      var k1Open = app ? (deEnergized || app.km1Closed === false || isTrip) : (tel ? !tel.k1Closed : isTrip);
      var buzzerActive = tel ? Boolean(tel.buzzerOn) : isTrip;

      var showRevB = revB || isShortCircuit;
      slot.revB = showRevB;
      if (n.grp_revb_hardware) n.grp_revb_hardware.visible = showRevB;
      if (n.act_mcb_handle) {
        n.act_mcb_handle.visible = showRevB;
        var tgtMcb = (isTrip || isShortCircuit) ? -0.58 : 0.0;
        n.act_mcb_handle.rotation.x += (tgtMcb - n.act_mcb_handle.rotation.x) * lerpK;
      }
      var spinAngle = (isTrip || isStandby || deEnergized || rpmRatio <= 0.01) ? 0 : (tSec * 4.6 * Math.max(0.35, rpmRatio));
      if (n.grp_rotor_shaft) n.grp_rotor_shaft.rotation.x = spinAngle;
      if (n.act_cooling_fan) n.act_cooling_fan.rotation.x = spinAngle * 1.15;
      if (n.grp_plunger) {
        if (n.grp_plunger.userData.baseZ == null) n.grp_plunger.userData.baseZ = n.grp_plunger.position.z;
        n.grp_plunger.position.z = n.grp_plunger.userData.baseZ + (k1Open ? 0.06 : 0.0);
      }
      if (n.fx_phase_bus_glow) {
        n.fx_phase_bus_glow.visible = !deEnergized && (!k1Open || isInrush);
        setMatTint(n.fx_phase_bus_glow, (isInrush || isOverload16) ? 0xfde68a : 0x5eead4, (isInrush || isOverload16) ? 0xd97706 : 0x14b8a6, (isInrush || isOverload16) ? 1.65 : 1.1);
      }
      if (n.fx_stator_thermal) {
        var hotStator = tempC >= 85.0 || isThermM;
        n.fx_stator_thermal.visible = hotStator;
        if (hotStator && n.fx_stator_thermal.userData.baseScale) {
          var thScale = 0.96 + Math.sin(tSec * 4.5) * 0.05;
          n.fx_stator_thermal.scale.copy(n.fx_stator_thermal.userData.baseScale).multiplyScalar(thScale);
          setMatTint(n.fx_stator_thermal, isThermM ? 0xfda4af : 0xfde68a, isThermM ? 0xe11d48 : 0xd97706, isThermM ? 1.75 : 1.2);
        }
      }
      if (n.fx_buzzer_wave) {
        n.fx_buzzer_wave.visible = buzzerActive;
        if (buzzerActive && n.fx_buzzer_wave.userData.baseScale) {
          var bw = 0.78 + ((tSec * 2.1) % 1) * 0.65;
          n.fx_buzzer_wave.scale.copy(n.fx_buzzer_wave.userData.baseScale).multiplyScalar(bw);
        }
      }
      var greenOn = !k1Open && !deEnergized;
      setMatTint(n.led_pilot_green_no, greenOn ? (isOverload16 ? 0xfde68a : 0x5eead4) : 0x334155, greenOn ? (isOverload16 ? 0xd97706 : 0x14b8a6) : 0x000000, greenOn ? 1.55 : 0.1);
      setMatTint(n.led_pilot_red_nc, (k1Open || isTrip) ? 0xfda4af : 0x334155, (k1Open || isTrip) ? 0xe11d48 : 0x000000, (k1Open || isTrip) ? 1.65 : 0.1);
      setMatTint(n.led_contactor_plunger, isTrip ? 0xfda4af : ((isInrush || isOverload16) ? 0xfde68a : (isStandby ? 0x64748b : 0x5eead4)), isTrip ? 0xe11d48 : ((isInrush || isOverload16) ? 0xd97706 : (isStandby ? 0x1e293b : 0x14b8a6)), isStandby ? 0.25 : 1.45);
      setMatTint(n.led_core1, isVoltM ? 0xfde68a : (isTrip ? 0xfda4af : ((isInrush || isOverload16) ? 0xfde68a : 0x5eead4)), isVoltM ? 0xd97706 : (isTrip ? 0xe11d48 : ((isInrush || isOverload16) ? 0xd97706 : 0x14b8a6)), 1.45);
      setMatTint(n.led_pt100, isThermM ? 0xfda4af : ((isTrip || isOverload16) ? 0xfde68a : 0x5eead4), isThermM ? 0xe11d48 : ((isTrip || isOverload16) ? 0xd97706 : 0x14b8a6), isThermM ? 1.75 : 1.4);
      setMatTint(n.fx_opto_wall, isTrip ? 0xfda4af : ((isInrush || isOverload16) ? 0xfde68a : 0x5eead4), null, null);
    } else if (kind === "pbr-pln-pdkb") {
      var pmPln = (simSnap && simSnap.mode) || st.mode || "pdkb_live";
      var out = tel ? !tel.energized : (pmPln === "outage");
      var isLbs = tel ? (!tel.lbsClosed || pmPln === "lbs_switch") : (pmPln === "lbs_switch");
      var isK3 = pmPln === "k3_trafo";
      if (n.grp_pdkb_truck) n.grp_pdkb_truck.visible = !out;
      if (n.grp_pdkb_bucket) {
        if (n.grp_pdkb_bucket.userData.baseX == null) n.grp_pdkb_bucket.userData.baseX = n.grp_pdkb_bucket.position.x;
        // Halt bucket oscillation when truck hidden in outage mode
        n.grp_pdkb_bucket.position.x = out
          ? n.grp_pdkb_bucket.userData.baseX
          : (n.grp_pdkb_bucket.userData.baseX + Math.sin(tSec * (isK3 ? 0.5 : 1.1)) * (isK3 ? 0.02 : 0.04));
      }
      if (n.act_boom_arm) {
        var tgtBoom = isK3 ? -0.14 : (isLbs ? -0.06 : 0.0);
        n.act_boom_arm.rotation.z += (tgtBoom - n.act_boom_arm.rotation.z) * lerpK;
      }
      if (n.act_lbs_blades) {
        var tgtLbs = (out || isLbs) ? 0.55 : 0.0;
        n.act_lbs_blades.rotation.x += (tgtLbs - n.act_lbs_blades.rotation.x) * lerpK;
      }
      if (n.act_fco_tube) {
        var tgtFco = out ? -0.72 : 0.0;
        n.act_fco_tube.rotation.x += (tgtFco - n.act_fco_tube.rotation.x) * lerpK;
      }
      var pdkbLoadA = (app && app.pdkb) ? Number(app.pdkb.cur || 50) : (tel && tel.loadCurrentA != null ? Number(tel.loadCurrentA) : 120);
      var pdkbVDrop = (tel && tel.vDropPct != null) ? Number(tel.vDropPct) : 0;
      var pdkbHighLoad = pdkbLoadA >= 240 || pdkbVDrop >= 3.0;
      var pdkbCritLoad = pdkbLoadA >= 320 || pdkbVDrop >= 5.0;
      var pulseSpeed = 2.4 + Math.max(0.1, Math.min(3.0, pdkbLoadA / 95.0)) * 2.0;
      var loadGlow = 0.9 + Math.max(0, Math.min(0.85, (pdkbLoadA - 50) / 350));
      if (n.fx_live_pulse_main) {
        n.fx_live_pulse_main.visible = !out && !isLbs;
        setMatTint(n.fx_live_pulse_main, pdkbHighLoad ? 0xfda4af : 0xfde68a, pdkbCritLoad ? 0xe11d48 : (pdkbHighLoad ? 0xf97316 : 0xd97706), loadGlow + Math.sin(tSec * pulseSpeed) * 0.45);
      }
      if (n.fx_live_pulse_bypass) {
        n.fx_live_pulse_bypass.visible = !out && (pmPln === "pdkb_live" || isLbs);
        setMatTint(n.fx_live_pulse_bypass, 0x5eead4, 0x14b8a6, 1.0 + (loadGlow * 0.3) + Math.cos(tSec * (pulseSpeed + 0.5)) * 0.45);
      }
      setMatTint(n.led_ocr_trip, out ? 0xfda4af : (isLbs || pdkbHighLoad ? 0xfde68a : 0x5eead4), out ? 0xe11d48 : (pdkbCritLoad ? 0xe11d48 : (isLbs || pdkbHighLoad ? 0xd97706 : 0x14b8a6)), out ? 1.8 : (isLbs || pdkbHighLoad ? 1.45 : 0.45));
      setMatTint(n.led_pmt_status, out ? 0xfda4af : (isLbs ? 0xfde68a : 0x5eead4), out ? 0xe11d48 : (isLbs ? 0xd97706 : 0x14b8a6), 1.5);
      if (n.fx_jumper_bypass) n.fx_jumper_bypass.visible = !out;
      if (n.fx_wires_20kv) setMatTint(n.fx_wires_20kv, out ? 0x64748b : (pdkbCritLoad ? 0xfda4af : (isK3 ? 0x5eead4 : 0xfde68a)), out ? 0x4c0519 : (pdkbCritLoad ? 0xe11d48 : (isK3 ? 0x0f766e : 0xd97706)), out ? 0.18 : (1.1 + loadGlow * 0.35));
    } else if (kind === "pbr-kkn-cingkrang") {
      var kMode = (simSnap && simSnap.mode) || st.mode || "night_ldr";
      var appSolar = app && app.solar ? app.solar : null;
      var appHr = appSolar ? Number(appSolar.hour != null ? appSolar.hour : appSolar.hr) : null;
      var isOvercast = appSolar ? Boolean(appSolar.overcast) : (tel ? Boolean(tel.overcast) : (kMode === "overcast"));
      var hr = appHr != null ? appHr : (tel ? Number(tel.hour) : (st.hour != null ? Number(st.hour) : ((kMode === "day" || kMode === "day_charge") ? 12 : (isOvercast ? 15 : 21))));
      var night = appHr != null ? (appHr < 6 || appHr >= 18) : (tel ? Boolean(tel.lampsOn) : (!isOvercast && (hr < 6 || hr >= 18)));
      var pvPct = appSolar ? Number(appSolar.pvW || 0) : (tel ? Number(tel.pvPct || 0) : (night ? 0 : (isOvercast ? 35 : 85)));
      var nightFrac = night ? ((hr >= 18 ? (hr - 18) : (hr + 6)) / 11.0) : 0.0;
      var socPct = appSolar && appSolar.soc != null
        ? Number(appSolar.soc)
        : (tel && tel.socPct != null ? Number(tel.socPct) : (night ? Math.round(92 - nightFrac * 34) : 88));
      var moonBoost = night ? (0.46 + Math.sin(nightFrac * Math.PI) * 0.28) : 0;
      var dischargeDim = night ? (hr >= 21 ? Math.max(0.46, 1.0 - (hr - 20) * 0.17) : Math.max(0.62, socPct / 100)) : 1.0;
      var coneDim = night ? Math.max(0.36, dischargeDim * (isOvercast ? 0.82 : 1.0) * (0.55 + (socPct / 100) * 0.45)) : 1.0;
      slot.base.key.intensity = night ? (moonBoost * (isOvercast ? 0.78 : 1.0)) : (isOvercast ? 0.88 : 2.35);
      slot.base.scene.background.setHex(night ? (nightFrac > 0.35 && nightFrac < 0.72 ? 0x050911 : 0x080f1a) : (isOvercast ? 0x1a2634 : 0x102234));
      if (n.fx_cones_all) {
        n.fx_cones_all.visible = night;
        if (night) {
          n.fx_cones_all.traverse(function (o) {
            if (o.isMesh && o.material) {
              var cmList = Array.isArray(o.material) ? o.material : [o.material];
              cmList.forEach(function (cm) {
                if (cm.transparent) {
                  if (cm.userData && cm.userData.baseOpacity == null) cm.userData.baseOpacity = cm.opacity;
                  var bOp = (cm.userData && cm.userData.baseOpacity != null) ? cm.userData.baseOpacity : 0.32;
                  cm.opacity = bOp * coneDim;
                }
                if ("emissiveIntensity" in cm) cm.emissiveIntensity = 0.35 + coneDim * 0.75;
              });
            }
          });
        }
      }
      if (n.led_lamps_all) setMatTint(n.led_lamps_all, night ? (dischargeDim < 0.72 ? 0xfcd34d : 0xfef08a) : 0x94a3b8, night ? 0xf59e0b : 0x1e293b, night ? (0.85 + dischargeDim * (0.65 + (socPct / 100) * 0.35)) : 0.05);
      if (n.fx_pv_charge_bar) {
        n.fx_pv_charge_bar.visible = !night && pvPct > 2;
        if (n.fx_pv_charge_bar.userData.baseScale) {
          n.fx_pv_charge_bar.scale.x = n.fx_pv_charge_bar.userData.baseScale.x * Math.max(0.12, Math.min(1.0, pvPct / 100));
        }
        setMatTint(n.fx_pv_charge_bar, isOvercast ? 0x94a3b8 : 0x5eead4, isOvercast ? 0x475569 : 0x14b8a6, isOvercast ? 0.45 : 1.15);
      }
      if (n.fx_sun_arc_indicator) {
        n.fx_sun_arc_indicator.visible = true;
        var arcFrac = night ? nightFrac : Math.max(0, Math.min(1, (hr - 6) / 12));
        n.fx_sun_arc_indicator.rotation.z = (arcFrac - 0.5) * 1.1;
        setMatTint(n.fx_sun_arc_indicator, night ? 0x93c5fd : (isOvercast ? 0x64748b : 0xfde68a), night ? 0x1d4ed8 : (isOvercast ? 0x334155 : 0xd97706), night ? 0.65 : (isOvercast ? 0.38 : 1.55));
      }
      setMatTint(n.led_ldr_sensor_all, night ? 0xfde68a : 0x475569, night ? 0xd97706 : 0x000000, night ? 1.55 : 0.1);
      if (n.led_soc_pack_all) {
        var socCol = socPct >= 80 ? 0x5eead4 : (socPct >= 66 ? 0xfde68a : 0xfda4af);
        var socEm = socPct >= 80 ? 0x14b8a6 : (socPct >= 66 ? 0xd97706 : 0xe11d48);
        setMatTint(n.led_soc_pack_all, socCol, socEm, 0.55 + (socPct / 100) * 1.1);
        if (n.led_soc_pack_all.userData.baseScale) {
          n.led_soc_pack_all.scale.x = n.led_soc_pack_all.userData.baseScale.x * (0.45 + 0.55 * Math.max(0, Math.min(1, socPct / 100)));
        }
      }
    } else if (kind === "pbr-plc-s71200") {
      var plcM = (simSnap && simSnap.mode) || st.mode || "auto_cycle";
      var revBPlc = Boolean(tel && tel.revB);
      if (n.grp_revb_safety_relay) n.grp_revb_safety_relay.visible = revBPlc;
      var es = app ? (app.estopOk === false || app.iStop === false) : (tel ? !tel.iStopNC : (plcM === "estop"));
      var m01Fault = Boolean(app && app.m01);
      var wireBrk = tel ? Boolean(tel.wireBreak) : (plcM === "wire_break");
      var tankTemp = (app && app.tankTempC != null) ? Number(app.tankTempC) : (tel && tel.tankTempC != null ? Number(tel.tankTempC) : 64.5);
      var tankLvl = (app && app.tankLevelL != null) ? Number(app.tankLevelL) : (tel && tel.tankLevelL != null ? Number(tel.tankLevelL) : (plcM === "low_level" ? 38 : 82));
      var isLowLvl = app ? Boolean(app.q06Refill || tankLvl < 50) : (tel ? Boolean(tel.qRefill) : (plcM === "low_level"));
      var isThermH = app ? Boolean(app.q04Heat || tankTemp < 63.0) : (tel ? Boolean(tel.qHeater) : (plcM === "thermal_hold"));
      var isOcWarnPlc = Boolean(app && Number(app.iCurrentA != null ? app.iCurrentA : (app.iRms || 0)) >= 29.49 && !es && !m01Fault);
      var cyc = (es || m01Fault || wireBrk) ? 0.48 : (tSec * 0.24) % 1;
      var atSens = app ? Boolean(app.iBottle) : (tel ? Boolean(tel.i02Sensor) : (cyc > 0.35 && cyc < 0.68));
      var filling = app ? Boolean(app.q01) : (tel ? Boolean(tel.qFillValve) : (!es && !wireBrk && atSens));
      var qConv = app ? Boolean(app.q00) : (tel ? Boolean(tel.qConveyor) : (!es && !wireBrk && !filling));
      var bx;
      if (app) {
        if (slot.appBottleX == null) slot.appBottleX = (atSens || filling) ? 0.0 : -0.85;
        if (!es && !m01Fault) {
          if (atSens || filling) {
            if (isReduced() || firstFrame) slot.appBottleX = 0.0;
            else if (dtAnim > 0) slot.appBottleX += (0.0 - slot.appBottleX) * Math.min(1.0, dtAnim * 12.0);
          } else if (qConv && !filling && dtAnim > 0) {
            slot.appBottleX += dtAnim * 0.72;
            if (slot.appBottleX > 1.75) slot.appBottleX = -1.65;
          }
        }
        bx = slot.appBottleX;
      } else {
        bx = tel ? Number(tel.bottleX) : (cyc < 0.35 ? (-1.65 + (cyc / 0.35) * 1.65) : (cyc < 0.68 ? 0 : ((cyc - 0.68) / 0.32) * 1.75));
      }
      var fillProgApp = app ? Math.max(0, Math.min(1, Number(app.fillProgress || 0))) : 0;
      var fp = app
        ? (filling ? (0.12 + fillProgApp * 0.88) : (fillProgApp >= 0.98 ? 1.0 : 0.12))
        : (tel ? Number(tel.fillFrac) : (isLowLvl ? 0.25 : (cyc < 0.35 ? 0.12 : (cyc < 0.68 ? (0.12 + ((cyc - 0.35) / 0.33) * 0.88) : 1.0))));

      if (n.inst_bottle_1) n.inst_bottle_1.position.x = bx;
      if (n.fx_fill_level && n.fx_fill_level.userData.baseScale) {
        n.fx_fill_level.scale.y = n.fx_fill_level.userData.baseScale.y * Math.max(0.08, fp);
      }
      if (n.fx_fluid_stream) n.fx_fluid_stream.visible = filling;
      if (n.act_estop_mushroom && n.act_estop_mushroom.userData.basePosInit) {
        var tgtEy = n.act_estop_mushroom.userData.basePosInit.y + (es ? -0.045 : 0.0);
        n.act_estop_mushroom.position.y += (tgtEy - n.act_estop_mushroom.position.y) * lerpK;
      }
      if (n.act_conveyor_rollers && qConv) {
        n.act_conveyor_rollers.rotation.z = -tSec * 2.8;
      }
      if (n.fx_tank_liquid && n.fx_tank_liquid.userData.baseScale) {
        n.fx_tank_liquid.scale.y = n.fx_tank_liquid.userData.baseScale.y * Math.max(0.15, tankLvl / 100.0);
      }
      if (n.fx_heater_coil_glow) {
        var hotTank = tankTemp > 65.0;
        n.fx_heater_coil_glow.visible = isThermH || hotTank;
        if (isThermH) {
          setMatTint(n.fx_heater_coil_glow, 0xfde68a, 0xd97706, 1.55 + Math.sin(tSec * 5.0) * 0.35);
        } else if (hotTank) {
          var hotFrac = Math.max(0, Math.min(1, (tankTemp - 65.0) / 10.0));
          setMatTint(n.fx_heater_coil_glow, hotFrac > 0.5 ? 0xfda4af : 0xfbbf24, hotFrac > 0.5 ? 0xe11d48 : 0xea580c, 0.75 + hotFrac * 1.15);
        }
      }
      if (n.act_refill_valve_glow) {
        n.act_refill_valve_glow.visible = isLowLvl;
        if (isLowLvl) setMatTint(n.act_refill_valve_glow, 0x60a5fa, 0x2563eb, 1.6);
      }
      var redFault4 = es || isLowLvl || wireBrk || m01Fault;
      var greenRun4 = !es && !wireBrk && !m01Fault && (qConv || filling);
      setMatTint(n.led_stack_green, greenRun4 ? 0x5eead4 : 0x334155, greenRun4 ? 0x14b8a6 : 0x000000, greenRun4 ? 1.55 : 0.1);
      setMatTint(n.led_stack_amber, (isThermH || filling || isOcWarnPlc) ? 0xfde68a : 0x334155, (isThermH || filling || isOcWarnPlc) ? 0xd97706 : 0x000000, (isThermH || filling || isOcWarnPlc) ? 1.65 : 0.1);
      setMatTint(n.led_stack_red, redFault4 ? 0xfda4af : 0x334155, redFault4 ? 0xe11d48 : 0x000000, redFault4 ? 1.75 : 0.1);
      setMatTint(n.fx_laser_i02, atSens ? 0xfde68a : 0x5eead4, atSens ? 0xd97706 : 0x14b8a6, 1.3);
      setMatTint(n.led_i01_estop, es ? 0xfda4af : 0x5eead4, es ? 0xe11d48 : 0x14b8a6, 1.5);
      setMatTint(n.led_i02_sensor, atSens ? 0xfde68a : 0x334155, atSens ? 0xd97706 : 0x000000, atSens ? 1.4 : 0.1);
      setMatTint(n.led_q00_conv, qConv ? 0x5eead4 : 0x334155, qConv ? 0x14b8a6 : 0x000000, qConv ? 1.35 : 0.1);
      setMatTint(n.led_q01_fill, filling ? 0x60a5fa : 0x334155, filling ? 0x2563eb : 0x000000, filling ? 1.55 : 0.1);
      setMatTint(n.led_q04_heat, isThermH ? 0xfde68a : 0x334155, isThermH ? 0xd97706 : 0x000000, isThermH ? 1.75 : 0.12);
    } else if (kind === "pbr-enterprise-sha256") {
      var eMode = (simSnap && simSnap.mode) || st.mode || "sod_flow";
      if (n.grp_revb_kms_hsm) n.grp_revb_kms_hsm.visible = Boolean(tel && tel.revB);
      var etag = eMode === "etag" || eMode === "etag_304";
      var is409 = eMode === "occ_409";
      var is403 = eMode === "sod_403";
      var is422 = eMode === "lock_422";
      var hi = tel ? Number(tel.activeDiv || 1) : ((Math.floor(tSec * 1.5) % 6) + 1);
      if (n.grp_sha256_vault) n.grp_sha256_vault.rotation.y = tSec * (etag ? 1.9 : (is422 ? 0.12 : 0.75));
      if (n.grp_etag_ring) n.grp_etag_ring.rotation.y = -tSec * (etag ? 1.7 : (is409 || is403 ? 0.1 : 0.6));
      if (n.fx_occ_409_shield) {
        n.fx_occ_409_shield.visible = is409 || is403;
        if (is409 || is403) setMatTint(n.fx_occ_409_shield, is403 ? 0xfda4af : 0xfde68a, is403 ? 0xe11d48 : 0xd97706, 1.55);
      }
      if (n.act_lock_422_clamp && n.act_lock_422_clamp.userData.basePosInit) {
        var tgtCy = n.act_lock_422_clamp.userData.basePosInit.y + (is422 ? -0.14 : 0.0);
        n.act_lock_422_clamp.position.y += (tgtCy - n.act_lock_422_clamp.position.y) * lerpK;
      }
      if (n.fx_sod_packet) {
        var ang = (is422 || is403) ? 0.5 : (tSec * (etag ? 2.4 : 1.4));
        n.fx_sod_packet.position.x = Math.cos(ang) * 1.32;
        n.fx_sod_packet.position.z = Math.sin(ang) * 1.32;
        setMatTint(n.fx_sod_packet, (is422 || is403) ? 0xfda4af : (is409 ? 0xfde68a : 0x5eead4), (is422 || is403) ? 0xe11d48 : (is409 ? 0xd97706 : 0x14b8a6), 1.6);
      }
      if (n.fx_sha256_links) {
        n.fx_sha256_links.rotation.y = tSec * (is422 ? 0.05 : 0.55);
        setMatTint(n.fx_sha256_links, is422 ? 0xfda4af : (etag ? 0x5eead4 : 0x60a5fa), is422 ? 0xe11d48 : (etag ? 0x14b8a6 : 0x2563eb), 1.45);
      }
      if (n.led_sha256_core) setMatTint(n.led_sha256_core, (is422 || is403) ? 0xfda4af : (etag ? 0x5eead4 : 0x60a5fa), (is422 || is403) ? 0xe11d48 : (etag ? 0x14b8a6 : 0x2563eb), 1.6);
      for (var d = 1; d <= 6; d += 1) {
        var act = d === hi || etag;
        var col = is409 ? 0xfde68a : ((is422 || is403) ? 0xfda4af : (act ? 0x5eead4 : 0x3b82f6));
        var em = is409 ? 0xd97706 : ((is422 || is403) ? 0xe11d48 : (act ? 0x14b8a6 : 0x1d4ed8));
        setMatTint(n["led_div_" + d], col, em, act || is409 || is422 || is403 ? 1.5 : 0.35);
      }
    } else if (kind === "pbr-thesis-paddy") {
      var tMode = (simSnap && simSnap.mode) || st.mode || "lte_uplink";
      if (n.grp_revb_cap_probe) n.grp_revb_cap_probe.visible = Boolean(tel && tel.revB);
      var sc = tMode === "scan" || tMode === "soil_nb_field";
      var pApp6 = app && app.paddy ? app.paddy : null;
      var isOff = pApp6 && pApp6.lteOnline != null ? !pApp6.lteOnline : (tel ? !tel.lteOnline : (tMode === "sd_offline"));
      var moist6 = pApp6
        ? Number(pApp6.moisture != null ? pApp6.moisture : (pApp6.moist != null ? pApp6.moist : 68))
        : (tel && tel.moisture != null ? Number(tel.moisture) : 68);
      var rgb6 = pApp6 ? Number(pApp6.rgb != null ? pApp6.rgb : (pApp6.green != null ? pApp6.green : 0.46)) : 0.46;
      var pv6 = pApp6 && pApp6.pvV != null
        ? Math.max(0, Math.min(100, Math.round(((Number(pApp6.pvV) - 17.36) / (21.41 - 17.36)) * 100)))
        : (tel && tel.pvIrrad != null ? Number(tel.pvIrrad) : (tMode === "solar_charge" ? 100 : 80));
      if (n.fx_rf_ring && n.fx_rf_ring.userData.baseScale) {
        n.fx_rf_ring.visible = !isOff;
        var u = (tSec * 0.8) % 1;
        n.fx_rf_ring.scale.copy(n.fx_rf_ring.userData.baseScale).multiplyScalar(0.55 + u * 1.15);
      }
      if (n.act_ip_door_hinge) {
        var tgtDoor = (isOff || sc) ? -0.35 : 0.0;
        n.act_ip_door_hinge.rotation.y += (tgtDoor - n.act_ip_door_hinge.rotation.y) * lerpK;
      }
      if (n.fx_soil_moisture_zone) {
        var mCol = moist6 < 45 ? 0xfde68a : (moist6 <= 80 ? 0x5eead4 : 0x60a5fa);
        var mEm = moist6 < 45 ? 0xd97706 : (moist6 <= 80 ? 0x14b8a6 : 0x2563eb);
        setMatTint(n.fx_soil_moisture_zone, mCol, mEm, 0.95 + (moist6 / 100) * 0.45);
      }
      if (n.fx_tcs3200_beam) {
        n.fx_tcs3200_beam.visible = sc || Boolean(pApp6) || (Math.sin(tSec * 2.5) > 0.35);
        var bCol = rgb6 < 0.34 ? 0xfde68a : (sc ? 0xffffff : 0x5eead4);
        var bEm = rgb6 < 0.34 ? 0xd97706 : (sc ? 0x5eead4 : 0x14b8a6);
        setMatTint(n.fx_tcs3200_beam, bCol, bEm, sc ? 1.8 : 1.05);
      }
      if (n.fx_pv_sun_charge && n.fx_pv_sun_charge.userData.baseScale) {
        n.fx_pv_sun_charge.visible = pv6 > 10;
        n.fx_pv_sun_charge.scale.x = n.fx_pv_sun_charge.userData.baseScale.x * Math.max(0.2, pv6 / 100);
      }
      setMatTint(n.led_microsd_spi, isOff ? 0xfda4af : 0x334155, isOff ? 0xe11d48 : 0x000000, isOff ? 1.65 : 0.15);
      setMatTint(n.led_sla_soc, pv6 >= 40 ? 0x5eead4 : 0xfde68a, pv6 >= 40 ? 0x14b8a6 : 0xd97706, 1.45);
      setMatTint(n.led_soil_scan, isOff ? 0xfda4af : (sc ? 0xfde68a : 0x5eead4), isOff ? 0xe11d48 : (sc ? 0xd97706 : 0x14b8a6), 1.5);
    } else if (kind === "pbr-fire-ews") {
      var fm = (simSnap && simSnap.mode) || st.mode || "stage1_waspada";
      var fVotes = tel ? Number(tel.votes) : (fm === "stage2_strobe3" ? 3 : (fm === "stage2_bahaya" ? 2 : (fm === "stage1_waspada" ? 1 : 0)));
      var isBahaya = tel ? (tel.stage === 2) : (fm === "stage2_bahaya" || fm === "stage2_strobe3" || fm === "siren");
      var isWaspada = tel ? (tel.stage === 1) : (fm === "stage1_waspada" || fm === "stage2");
      var isSafe = tel ? (tel.stage === 0) : (fm === "stage0_normal" || fm === "safe");
      var isStrobe3 = fVotes >= 3 && (isReduced() || Math.sin(tSec * 15.7) > 0);
      var fIr8 = tel ? Boolean(tel.irFlame) : (fm === "stage2_bahaya" || fm === "stage2_strobe3");
      var fGas8 = tel ? Boolean(tel.mqGas) : (fm !== "stage0_normal");
      var fHot8 = tel ? (Number(tel.dhtTemp || 28.5) >= 30.0) : (fm === "stage2_strobe3");
      var revB8 = Boolean(tel && tel.revB);
      var buzzerActive8 = tel ? Boolean(tel.buzzerOn) : isBahaya;

      if (n.act_front_lid_hinge) {
        var tgtLid = (fVotes >= 3 || revB8) ? -0.22 : 0.0;
        n.act_front_lid_hinge.rotation.x += (tgtLid - n.act_front_lid_hinge.rotation.x) * lerpK;
      }
      if (n.fx_flame_ir_cone) n.fx_flame_ir_cone.visible = fIr8;
      if (n.fx_mq135_smoke_plume) n.fx_mq135_smoke_plume.visible = fGas8;
      if (n.fx_dht11_heat_glow) n.fx_dht11_heat_glow.visible = fHot8;
      setMatTint(n.led_revb_adc_guard, revB8 ? 0x5eead4 : (fGas8 ? 0xfde68a : 0x334155), revB8 ? 0x14b8a6 : (fGas8 ? 0xd97706 : 0x000000), revB8 ? 1.55 : (fGas8 ? 1.2 : 0.1));
      setMatTint(n.led_stage1_green, (isSafe || isStrobe3) ? 0x5eead4 : 0x334155, (isSafe || isStrobe3) ? 0x14b8a6 : 0x000000, (isSafe || isStrobe3) ? 1.5 : 0.1);
      setMatTint(n.led_stage2_yellow, (isWaspada || isStrobe3) ? 0xfde68a : 0x334155, (isWaspada || isStrobe3) ? 0xd97706 : 0x000000, (isWaspada || isStrobe3) ? 1.55 : 0.1);
      setMatTint(n.led_stage3_red, ((isBahaya && fVotes < 3) || isStrobe3) ? 0xfda4af : 0x334155, ((isBahaya && fVotes < 3) || isStrobe3) ? 0xe11d48 : 0x000000, ((isBahaya && fVotes < 3) || isStrobe3) ? 1.65 : 0.1);
      if (n.fx_buzzer_ring && n.fx_buzzer_ring.userData.baseScale) {
        n.fx_buzzer_ring.visible = buzzerActive8;
        var bp = isReduced() ? 1.0 : (0.75 + ((tSec * 2.2) % 1) * 0.95);
        n.fx_buzzer_ring.scale.copy(n.fx_buzzer_ring.userData.baseScale).multiplyScalar(bp);
      }
    } else if (kind === "pbr-hydroponic") {
      var hMode = (simSnap && simSnap.mode) || st.mode || "water_ok";
      var lowW = tel ? Boolean(tel.isLow) : (hMode === "low" || hMode === "water_low");
      var isHttp = hMode === "http_mysql";
      var revB9 = Boolean(tel && tel.revB);
      var pumpRun = tel ? Boolean(tel.pumpRunning) : true;
      var airT9 = tel ? Number(tel.airTempC || 26.5) : 26.5;

      if (n.grp_revb_divider) n.grp_revb_divider.visible = revB9;
      if (n.act_pump_impeller && pumpRun) {
        n.act_pump_impeller.rotation.y = tSec * 6.5;
      }
      if (n.fx_nft_flow_stream) {
        n.fx_nft_flow_stream.visible = pumpRun;
        if (pumpRun) setMatTint(n.fx_nft_flow_stream, 0x5eead4, 0x14b8a6, 0.95 + Math.sin(tSec * 3.5) * 0.35);
      }
      if (n.fx_dht22_thermal_aura) {
        var aCol = airT9 > 30 ? 0xfde68a : (airT9 < 22 ? 0x60a5fa : 0x5eead4);
        var aEm = airT9 > 30 ? 0xd97706 : (airT9 < 22 ? 0x2563eb : 0x14b8a6);
        setMatTint(n.fx_dht22_thermal_aura, aCol, aEm, 0.85);
      }
      if (n.fx_wifi_mysql_pulse) {
        n.fx_wifi_mysql_pulse.visible = isHttp || (Math.sin(tSec * 2.2) > 0.25);
        var wifiScale = isHttp ? (0.82 + ((tSec * 1.8) % 1) * 0.68) : 1.0;
        if (n.fx_wifi_mysql_pulse.userData.baseScale) {
          n.fx_wifi_mysql_pulse.scale.copy(n.fx_wifi_mysql_pulse.userData.baseScale).multiplyScalar(wifiScale);
        }
        setMatTint(n.fx_wifi_mysql_pulse, 0x60a5fa, 0x2563eb, isHttp ? (1.25 + Math.sin(tSec * 6.0) * 0.55) : 0.9);
      }
      setMatTint(n.led_revb_relay_cutoff, (revB9 && !pumpRun) ? 0xfda4af : (revB9 ? 0x5eead4 : 0x334155), (revB9 && !pumpRun) ? 0xe11d48 : (revB9 ? 0x14b8a6 : 0x000000), revB9 ? 1.55 : 0.1);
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
      if (n.grp_revb_uart_divider) n.grp_revb_uart_divider.visible = Boolean(tel && tel.revB);
      if (n.grp_car_bay1 && n.grp_car_bay1.userData.basePosInit) {
        var driveTarget = isOcc ? 0.0 : -1.35;
        if (slot.carDriveOff == null || isReduced() || firstFrame) {
          slot.carDriveOff = driveTarget;
        } else if (dtAnim > 0) {
          slot.carDriveOff += (driveTarget - slot.carDriveOff) * Math.min(1.0, dtAnim * 5.5);
        }
        var expOffX = (n.grp_car_bay1.userData.explodeVec ? n.grp_car_bay1.userData.explodeVec[0] * slot.explode : 0);
        n.grp_car_bay1.position.x = n.grp_car_bay1.userData.basePosInit.x + expOffX + slot.carDriveOff;
        n.grp_car_bay1.visible = isOcc || Math.abs(slot.carDriveOff - (-1.35)) > 0.05;
      }
      if (n.fx_tcrt5000_ir_beam && n.fx_tcrt5000_ir_beam.userData.baseScale) {
        n.fx_tcrt5000_ir_beam.visible = true;
        n.fx_tcrt5000_ir_beam.scale.y = n.fx_tcrt5000_ir_beam.userData.baseScale.y * (isOcc ? 0.45 : 1.0);
        setMatTint(n.fx_tcrt5000_ir_beam, isOcc ? 0xfde68a : 0x5eead4, isOcc ? 0xd97706 : 0x14b8a6, 1.45);
      }
      if (n.fx_park_lamp_cone) n.fx_park_lamp_cone.visible = isNight;
      if (n.fx_buzzer_d12_ring) {
        n.fx_buzzer_d12_ring.visible = isShock;
        if (isShock && n.fx_buzzer_d12_ring.userData.baseScale) {
          n.fx_buzzer_d12_ring.scale.copy(n.fx_buzzer_d12_ring.userData.baseScale).multiplyScalar(0.8 + ((tSec * 2.4) % 1) * 0.7);
        }
      }
      if (n.fx_sw420_shock_ring) {
        n.fx_sw420_shock_ring.visible = isShock;
        if (isShock && n.fx_sw420_shock_ring.userData.baseScale) {
          n.fx_sw420_shock_ring.scale.copy(n.fx_sw420_shock_ring.userData.baseScale).multiplyScalar(0.85 + ((tSec * 2.0) % 1) * 0.65);
        }
      }
      if (n.fx_dht22_heat_glow) n.fx_dht22_heat_glow.visible = isTherm;
      // Firmware smart-parking-arduino-uno.ino: ONLY 4 LEDs + 1 buzzer (D10 occ, D11 shock, D8 thermal, D9 lamp, D12 buzzer)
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
      var focusMeta = JAVA_PINS[focus] || JAVA_PINS.inka;
      if (n.act_compass_needle) {
        n.act_compass_needle.rotation.y += (focusMeta.azRad - n.act_compass_needle.rotation.y) * lerpK;
      }
      for (var rp = 1; rp <= 4; rp += 1) {
        var rNode = n["fx_route_pulse_" + rp];
        if (rNode) {
          var lit = rp <= focusMeta.idx;
          setMatTint(rNode, lit ? 0x5eead4 : 0x334155, lit ? 0x14b8a6 : 0x000000, lit ? (1.2 + Math.sin(tSec * 3.0 - rp) * 0.35) : 0.15);
        }
      }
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

    updateInstrumentScreens(slot, tel, (simSnap && simSnap.mode) || st.mode, performance.now());
  }

  function resolveAnchorPos(slot, nodeName, fallback) {
    if (slot && slot.nodes && nodeName && slot.nodes[nodeName] && window.OBP_THREE) {
      var THREE = window.OBP_THREE.THREE;
      var box = new THREE.Box3().setFromObject(slot.nodes[nodeName]);
      if (Number.isFinite(box.min.x)) {
        var c = new THREE.Vector3();
        box.getCenter(c);
        return [c.x, c.y, c.z];
      }
    }
    return fallback;
  }

  function getCallouts(slot) {
    if (slot.labelMode === "off" || slot.kind === "pbr-hero-motor") return [];
    var isId = lang() === "id";
    if (slot.labelMode === "selected") {
      if (!slot.selectedPart) return [];
      var match = (slot.partInfos || []).find(function (it) { return it.info && it.info.partId === slot.selectedPart.partId; });
      if (!match) return [];
      var sLbl = isId ? (match.info.label_id || match.info.label_en) : (match.info.label_en || match.info.label_id);
      return [{ pos: resolveAnchorPos(slot, match.node.name, [0, 0.4, 0]), text: sLbl, col: "#5EEAD4", partId: match.info.partId }];
    }

    var simSnap = (window.OBP_SIM && typeof window.OBP_SIM.getState === "function") ? window.OBP_SIM.getState(slot.id) : null;
    var tel = (simSnap && simSnap.telemetry) ? simSnap.telemetry : null;
    var app = slot.appState || null;
    var st = slot.state;
    var k = slot.kind;
    var exp = slot.explode || 0;

    if (k === "pbr-motor-inka") {
      var curStr;
      var tmpStr;
      var stCode;
      var col0;
      var p1Txt = "-P1 PM2230 + ESP32 CORE 1/0";
      var p1Col = "#93C5FD";
      if (app) {
        var deEnC = app.pmtClosed === false || app.lbsClosed === false || app.energized === false;
        var isScC = Boolean(app.shortCircuitFault);
        var rawC = Number(app.iAvg || 0);
        curStr = isScC
          ? fmtCurrentLcd(rawC >= 1000 ? rawC : (Number(app.faultIscA || 0) >= 1000 ? Number(app.faultIscA) : 20210.0), isId)
          : (fmtNum(deEnC ? 0.0 : rawC, 2, isId) + " A");
        tmpStr = fmtNum(Number(app.tempC || 62.4), 1, isId);
        stCode = isScC ? "TRIP ISC" : (app.nvsLatched ? "TRIP" : (deEnC ? (isId ? "OPEN" : "DE-ENERGIZED") : (app.inrushActive ? "INRUSH" : "RUN")));
        col0 = (isScC || app.nvsLatched) ? "#FDA4AF" : ((deEnC || app.inrushActive) ? "#FDE68A" : "#5EEAD4");
        if (app.ndeath) {
          p1Txt = isId ? "-P1 PM2230 · NDEATH (PUTUS)" : "-P1 PM2230 · NDEATH (STALE)";
          p1Col = "#FDA4AF";
        }
      } else {
        curStr = fmtNum(tel && tel.currentA != null ? Number(tel.currentA) : 25.64, 2, isId) + " A";
        tmpStr = fmtNum(tel && tel.tempC != null ? Number(tel.tempC) : 68.4, 1, isId);
        stCode = tel ? tel.statusCode : (st.mode || "RUN").toUpperCase();
        col0 = stCode === "TRIP" ? "#FDA4AF" : ((stCode === "DEBOUNCE" || stCode === "WARN_OVERLOAD") ? "#FDE68A" : "#5EEAD4");
      }
      return [
        { pos: resolveAnchorPos(slot, "grp_motor_15kw", [-1.52, 0.88 + exp * 0.28, -0.05]), text: "-M1 · " + curStr + " · " + tmpStr + " \u00b0C · " + stCode, col: col0, partId: "motor_15kw_stator" },
        { pos: resolveAnchorPos(slot, "grp_el817_barrier", [-0.08, 0.72 + exp * 0.68, -0.05]), text: isId ? "-K1 EL817 ISOLASI 5 kV" : "-K1 EL817 5 kV BARRIER", col: "#5EEAD4", partId: "el817_5kv_barrier" },
        { pos: resolveAnchorPos(slot, "grp_esp32_pm2230", [1.74, 0.66 + exp * 0.20, -0.35]), text: p1Txt, col: p1Col, partId: "scada_lv_bay" },
      ];
    }
    if (k === "pbr-pln-pdkb") {
      if (app && app.pdkb) {
        var pCur = Number(app.pdkb.cur || 50);
        var pPf = Number(app.pdkb.pf || 0.85);
        var pMw = (1.73205 * 20.0 * pCur * pPf) / 1000.0;
        return [
          { pos: resolveAnchorPos(slot, "grp_crossarm", [-0.28, 2.26 + exp * 0.55, -0.42]), text: fmtNum(20.0, 1, isId) + " kV SUTM · " + fmtNum(pCur, 1, isId) + " A · " + fmtNum(pMw, 2, isId) + " MW", col: "#FDE68A", partId: "wires_20kv_sutm" },
          { pos: resolveAnchorPos(slot, "grp_pmt_lbs", [-1.62, 0.64 + exp * 0.20, -0.35]), text: (isId ? "-Q1 PMT VAKUM · PF " : "-Q1 VACUUM PMT · PF ") + fmtNum(pPf, 2, isId) + (isId ? " · SAIDI -53,4%" : " · SAIDI -53.4%"), col: "#5EEAD4", partId: "pmt_lbs_ds_switchgear" },
        ];
      }
      var out = tel ? !tel.energized : (st.mode === "outage");
      var rawStP = tel ? tel.statusCode : "PDKB_LIVE";
      var stP = isId
        ? ({ PDKB_LIVE: "PDKB AKTIF", TRANSFER: "TRANSFER LBS", K3_INSPECT: "INSPEKSI K3", OUTAGE: "PADAM" }[rawStP] || rawStP)
        : rawStP;
      var mwP = tel && tel.loadMw != null ? fmtNum(tel.loadMw, 2, isId) + " MW" : "";
      var linePln = out
        ? (fmtNum(0.0, 1, isId) + (isId ? " kV PADAM" : " kV OUTAGE"))
        : (fmtNum(20.0, 1, isId) + " kV SUTM" + (mwP ? (" · " + mwP) : "") + " · " + stP);
      return [
        { pos: resolveAnchorPos(slot, "grp_crossarm", [-0.28, 2.26 + exp * 0.55, -0.42]), text: linePln, col: out ? "#FDA4AF" : "#FDE68A", partId: "wires_20kv_sutm" },
        { pos: resolveAnchorPos(slot, "grp_pmt_lbs", [-1.62, 0.64 + exp * 0.20, -0.35]), text: out ? (isId ? "-Q1 PMT/LBS TERBUKA" : "-Q1 PMT/LBS OPEN") : (isId ? "-Q1 PMT VAKUM · SAIDI -53,4%" : "-Q1 VACUUM PMT · SAIDI -53.4%"), col: out ? "#FDA4AF" : "#5EEAD4", partId: "pmt_lbs_ds_switchgear" },
      ];
    }
    if (k === "pbr-kkn-cingkrang") {
      var appS = app && app.solar ? app.solar : null;
      var hr = appS ? Number(appS.hour != null ? appS.hour : appS.hr) : (tel && tel.hour != null ? Number(tel.hour) : 21);
      var ng = appS ? (hr < 6 || hr >= 18) : (tel ? Boolean(tel.lampsOn) : (hr < 6 || hr >= 18));
      var socC = appS && appS.soc != null ? Number(appS.soc) : (tel && tel.socPct != null ? Number(tel.socPct) : null);
      var pvWC = appS ? Number(appS.pvW || 0) : (tel ? Number(tel.pvPct || 0) : 0);
      var lampTxt = String(hr).padStart(2, "0") + ":00 WIB · "
        + (ng ? (isId ? "6 LED NYALA" : "6 LED ON") : ("PV " + pvWC + (appS ? " W" : "%")))
        + (socC != null ? (" · SOC " + socC + "%") : "");
      return [
        { pos: resolveAnchorPos(slot, "grp_zone_panggung", [-1.42, 0.42, -1.04]), text: isId ? "PANGGUNG" : "STAGE", col: "#CBD5E1", partId: "zone_panggung" },
        { pos: resolveAnchorPos(slot, "grp_zone_taman", [1.22, 0.38, -0.78]), text: isId ? "TAMAN" : "GARDEN", col: "#86EFAC", partId: "zone_taman" },
        { pos: resolveAnchorPos(slot, "grp_lamps_all", [0.0, 1.5, 0.0]), text: lampTxt, col: ng ? "#FDE68A" : "#5EEAD4", partId: "lamps_all" },
      ];
    }
    if (k === "pbr-plc-s71200") {
      var st4;
      var t4;
      var l4;
      var col4;
      if (app) {
        var es4c = app.estopOk === false || app.iStop === false;
        var m01c = Boolean(app.m01);
        var fpPct = Math.round(Math.max(0, Math.min(1, Number(app.fillProgress || 0))) * 100);
        st4 = es4c ? "E-STOP" : (m01c ? "FAULT M0.1" : (app.q01 ? ((isId ? "ISI " : "FILL ") + fpPct + "%") : (app.q00 ? "RUN Q0.0" : (isId ? "SIAGA" : "IDLE"))));
        t4 = fmtNum(Number(app.tankTempC != null ? app.tankTempC : 64.5), 1, isId);
        l4 = fmtNum(Number(app.tankLevelL != null ? app.tankLevelL : 82), 0, isId);
        col4 = (es4c || m01c) ? "#FDA4AF" : (app.q01 ? "#FDE68A" : "#5EEAD4");
      } else {
        var rawSt4 = tel ? tel.statusCode : "AUTO";
        st4 = isId
          ? ({ CONVEYING: "KONVEYOR", FILLING: "MENGISI", LOW_LEVEL: "LEVEL RENDAH", WIRE_BREAK: "PUTUS <3,6mA", PASTEURIZE_HOLD: "TAHAN SUHU", STOPPED: "BERHENTI", ESTOP: "E-STOP", AUTO: "OTOMATIS" }[rawSt4] || rawSt4)
          : rawSt4;
        t4 = fmtNum(tel && tel.tankTempC != null ? Number(tel.tankTempC) : 64.5, 1, isId);
        l4 = fmtNum(tel && tel.tankLevelL != null ? Number(tel.tankLevelL) : 82, 0, isId);
        col4 = (rawSt4 === "ESTOP" || rawSt4 === "WIRE_BREAK") ? "#FDA4AF" : "#5EEAD4";
      }
      var lNum4 = app && app.tankLevelL != null ? Number(app.tankLevelL) : (tel && tel.tankLevelL != null ? Number(tel.tankLevelL) : 82);
      return [
        { pos: resolveAnchorPos(slot, "grp_plc_rack", [-1.52, 1.12, -0.96]), text: "-A1 S7-1200 · " + st4, col: col4, partId: "plc_s71200_rack" },
        { pos: resolveAnchorPos(slot, "grp_heater_tank", [1.15, 1.54, -0.55]), text: "-E1 " + t4 + " \u00b0C · " + l4 + " L", col: lNum4 < 50 ? "#FDA4AF" : "#93C5FD", partId: "tank_thermal_level_loop" },
      ];
    }
    if (k === "pbr-enterprise-sha256") {
      var http5 = tel ? tel.httpCode : "HTTP 200 SoD";
      return [
        { pos: resolveAnchorPos(slot, "grp_sha256_vault", [0.0, 1.18, 0.0]), text: http5 + (isId ? " · BRANKAS SHA-256" : " · SHA-256 VAULT"), col: http5.indexOf("422") !== -1 || http5.indexOf("403") !== -1 ? "#FDA4AF" : "#5EEAD4", partId: "sha256_audit_vault" },
        { pos: resolveAnchorPos(slot, "grp_etag_ring", [0.0, -0.68, 1.85]), text: isId ? "394 TES · SoD 6-DIV" : "394 TESTS · 6-DIV SoD", col: "#93C5FD", partId: "http_304_etag_ring" },
      ];
    }
    if (k === "pbr-thesis-paddy") {
      var pAppC = app && app.paddy ? app.paddy : null;
      var m6Val = pAppC
        ? Number(pAppC.moisture != null ? pAppC.moisture : (pAppC.moist != null ? pAppC.moist : 68))
        : (tel && tel.moisture != null ? Number(tel.moisture) : 68);
      var m6 = fmtNum(m6Val, 0, isId);
      var lte6 = pAppC && pAppC.lteOnline != null ? Boolean(pAppC.lteOnline) : (tel ? Boolean(tel.lteOnline) : true);
      var fert6 = pAppC && pAppC.nbFertile != null ? Boolean(pAppC.nbFertile) : (tel ? Boolean(tel.nbFertile) : true);
      return [
        { pos: resolveAnchorPos(slot, "grp_mast_22m", [-0.28, 2.30, -0.15]), text: lte6 ? (isId ? "SIM7000E 4G LTE AKTIF" : "SIM7000E 4G LTE ONLINE") : "MICROSD SPI OFFLINE (30 s)", col: lte6 ? "#93C5FD" : "#FDA4AF", partId: "sim7000e_rf_uplink" },
        { pos: resolveAnchorPos(slot, "grp_soil_probes", [1.26, -0.54, 0.72]), text: "FC-28 " + m6 + "% (" + fmtNum(93.34, 2, isId) + "%) · Q10 " + (fert6 ? "SUBUR" : "KURANG"), col: fert6 ? "#5EEAD4" : "#FDE68A", partId: "fc28_tcs3200_soil_pod" },
      ];
    }
    if (k === "pbr-fire-ews") {
      var v8 = tel && tel.votes != null ? Number(tel.votes) : 1;
      var rawSt8 = tel ? tel.statusCode : "STAGE1_WASPADA";
      var st8 = isId
        ? ({ STAGE0_NORMAL: "TAHAP 0 NORMAL", STAGE1_WASPADA: "TAHAP 1 WASPADA", STAGE2_BAHAYA: "TAHAP 2 BAHAYA", STAGE2_STROBE3: "TAHAP 2 STROBO" }[rawSt8] || rawSt8)
        : rawSt8;
      return [
        { pos: resolveAnchorPos(slot, "grp_esp32_pcb", [0.0, 0.92, 0.0]), text: v8 + (isId ? "/3 VOTING · " : "/3 VOTE · ") + st8, col: v8 >= 2 ? "#FDA4AF" : (v8 === 1 ? "#FDE68A" : "#5EEAD4"), partId: "esp32_oled_revb_pcb" },
        { pos: resolveAnchorPos(slot, "grp_sensors", [0.95, 0.32, 0.25]), text: isId ? "API IR + MQ-135 + DHT11 (G23)" : "IR + MQ-135 + DHT11 (G23 BZ)", col: "#93C5FD", partId: "sensor_fusion_cluster" },
      ];
    }
    if (k === "pbr-hydroponic") {
      var d9 = fmtNum(tel && tel.distanceCm != null ? Number(tel.distanceCm) : 14.0, 1, isId);
      var low9 = tel ? Boolean(tel.isLow) : false;
      return [
        { pos: resolveAnchorPos(slot, "grp_nft_rack", [0.0, 1.25, 0.0]), text: "HC-SR04 " + d9 + " cm · " + (low9 ? (isId ? "LED2 KURANG" : "LED2 LOW") : (isId ? "LED1 CUKUP" : "LED1 OK")), col: low9 ? "#FDA4AF" : "#5EEAD4", partId: "nft_rack_sensors" },
        { pos: resolveAnchorPos(slot, "grp_esp32_box", [1.05, 0.38, 0.15]), text: "ESP32 + DHT22 -> MYSQL", col: "#93C5FD", partId: "esp32_telemetry_controller" },
      ];
    }
    if (k === "pbr-smart-parking") {
      var rawSt10 = tel ? tel.statusCode : "BAY_OCCUPIED";
      var st10 = isId
        ? ({ BAY_OCCUPIED: "SLOT TERISI", BAY_CLEAR: "SLOT KOSONG", THERMAL_ALERT: "SUHU TINGGI", NIGHT_LAMP: "LAMPU MALAM", SHOCK_ALARM: "ALARM GETAR" }[rawSt10] || rawSt10)
        : rawSt10;
      return [
        { pos: resolveAnchorPos(slot, "grp_car_bay1", [-0.45, 0.95, 0.0]), text: st10 + " · TCRT5000 A1", col: rawSt10 === "BAY_CLEAR" ? "#5EEAD4" : (rawSt10 === "SHOCK_ALARM" ? "#FDA4AF" : "#FDE68A"), partId: "parked_sedan_bay1" },
        { pos: resolveAnchorPos(slot, "grp_dual_mcu_box", [1.02, 0.42, -0.2]), text: isId ? "UNO <-> ESP8266 9.600 bps" : "UNO <-> ESP8266 9,600 bps", col: "#93C5FD", partId: "dual_mcu_enclosure" },
      ];
    }
    if (k === "pbr-java-career-map") {
      return Object.keys(JAVA_PINS).map(function (pk) {
        var p = JAVA_PINS[pk];
        return { pos: resolveAnchorPos(slot, "led_pin_" + pk, [p.x, 0.96, p.z]), text: p.name, col: p.col, partId: "beacon_" + pk };
      });
    }
    return [];
  }

  /* HiDPI CSS-pixel ISO 128-22 peripheral margin-rail callouts with 45-deg elbow leaders + click hitboxes */
  function drawIsoCallouts(ctx, cw, ch, camera, labels, slot) {
    if (slot) slot.calloutHits = [];
    if (!labels || !labels.length || cw < 180 || ch < 120) return;
    var THREE = window.OBP_THREE.THREE;
    var items = [];
    ctx.font = "600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    for (var i = 0; i < labels.length; i += 1) {
      var lb = labels[i];
      var v = new THREE.Vector3(lb.pos[0], lb.pos[1], lb.pos[2]).project(camera);
      if (v.z > 1 || v.z < -1) continue;
      var ax = (v.x * 0.5 + 0.5) * cw;
      var ay = (-v.y * 0.5 + 0.5) * ch;
      if (ax < -40 || ax > cw + 40 || ay < -40 || ay > ch + 40) continue;
      var maxBoxW = Math.min(220, cw * 0.44);
      var textW = ctx.measureText(lb.text).width;
      var boxW = Math.min(maxBoxW, textW + 14);
      var side = ax <= cw * 0.5 ? "left" : "right";
      items.push({
        ax: Math.max(12, Math.min(cw - 12, ax)),
        ay: Math.max(18, Math.min(ch - 32, ay)),
        boxW: boxW,
        boxH: 18,
        side: side,
        y: Math.max(14, Math.min(ch - 44, ay - 9)),
        text: lb.text,
        col: lb.col || "#5EEAD4",
        partId: lb.partId || "",
      });
    }
    ["left", "right"].forEach(function (side) {
      var group = items.filter(function (it) { return it.side === side; }).sort(function (a, b) { return a.ay - b.ay; });
      for (var j = 1; j < group.length; j += 1) {
        if (group[j].y < group[j - 1].y + 23) {
          group[j].y = group[j - 1].y + 23;
        }
      }
      for (var k = group.length - 1; k >= 0; k -= 1) {
        var maxY = ch - 42 - (group.length - 1 - k) * 23;
        if (group[k].y > maxY) group[k].y = Math.max(10, maxY);
      }
    });

    items.forEach(function (it) {
      var bx = it.side === "left" ? 8 : (cw - 8 - it.boxW);
      var by = it.y;
      var edgeX = it.side === "left" ? (bx + it.boxW) : bx;
      var edgeY = by + it.boxH * 0.5;
      var dy = edgeY - it.ay;
      var elbowX = it.side === "left"
        ? Math.max(edgeX + 4, it.ax - Math.abs(dy) * 0.65)
        : Math.min(edgeX - 4, it.ax + Math.abs(dy) * 0.65);

      if (slot && it.partId) {
        slot.calloutHits.push({ bx: bx, by: by, bw: it.boxW, bh: it.boxH, partId: it.partId });
      }

      // 1 px ISO 128-22 45-deg elbow leader + 3 px surface terminator dot
      ctx.beginPath();
      ctx.strokeStyle = it.col;
      ctx.globalAlpha = 0.78;
      ctx.lineWidth = 1;
      ctx.moveTo(it.ax, it.ay);
      ctx.lineTo(elbowX, edgeY);
      ctx.lineTo(edgeX, edgeY);
      ctx.stroke();

      ctx.globalAlpha = 1;
      ctx.fillStyle = it.col;
      ctx.beginPath();
      ctx.arc(it.ax, it.ay, 2.5, 0, Math.PI * 2);
      ctx.fill();

      // Callout box
      ctx.fillStyle = "rgba(11, 15, 22, 0.88)";
      ctx.fillRect(bx, by, it.boxW, it.boxH);
      ctx.fillStyle = it.col;
      ctx.fillRect(bx, by, 2.5, it.boxH);
      ctx.strokeStyle = "rgba(148, 163, 184, 0.35)";
      ctx.lineWidth = 1;
      ctx.strokeRect(bx + 0.5, by + 0.5, it.boxW - 1, it.boxH - 1);

      ctx.fillStyle = "#F1F5F9";
      ctx.font = "600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(it.text, bx + 7, edgeY + 0.5, it.boxW - 12);
    });
  }

  /* Clickable 2D-projected X/Y/Z Axis Orientation Triad (bottom-left) + Scale pill (bottom-right) + Micro-hint */
  function drawCadOverlays(ctx, cw, ch, camera, slot) {
    if (!window.OBP_THREE || !camera || cw < 160 || ch < 120) return;
    var THREE = window.OBP_THREE.THREE;
    var invQ = camera.quaternion.clone().invert();
    var cx = 30;
    var cy = ch - 30;
    var r = 17;
    var axes = [
      { axis: "x", label: "X", v: new THREE.Vector3(1, 0, 0).applyQuaternion(invQ), col: "#FDA4AF" },
      { axis: "y", label: "Y", v: new THREE.Vector3(0, 1, 0).applyQuaternion(invQ), col: "#5EEAD4" },
      { axis: "z", label: "Z", v: new THREE.Vector3(0, 0, 1).applyQuaternion(invQ), col: "#93C5FD" },
    ].sort(function (a, b) { return a.v.z - b.v.z; });

    ctx.fillStyle = "rgba(11, 15, 22, 0.72)";
    ctx.beginPath();
    ctx.arc(cx, cy, 24, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(148, 163, 184, 0.28)";
    ctx.lineWidth = 1;
    ctx.stroke();

    slot.triadHits = [];
    axes.forEach(function (ax) {
      var ex = cx + ax.v.x * r;
      var ey = cy - ax.v.y * r;
      ctx.beginPath();
      ctx.strokeStyle = ax.col;
      ctx.lineWidth = 1.6;
      ctx.moveTo(cx, cy);
      ctx.lineTo(ex, ey);
      ctx.stroke();

      ctx.fillStyle = ax.col;
      ctx.beginPath();
      ctx.arc(ex, ey, 5.5, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#0B1017";
      ctx.font = "700 8.5px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(ax.label, ex, ey + 0.5);
      slot.triadHits.push({ axis: ax.axis, x: ex, y: ey, r: 9 });
    });

    // Bottom-right Calibrated Honest Scale & Rendering policy pill
    var scaleEntry = SCENE_SCALE_LABELS[slot.kind] || { en: "BENCH CAD", id: "BENCH CAD" };
    var scaleTxt = lang() === "id" ? scaleEntry.id : scaleEntry.en;
    var pillTxt = scaleTxt + " · " + (slot.ortho ? "ORTHO" : "PERSP") + " · " + (globalToneMode === "neutral" ? "NEUTRAL" : "AGX");
    ctx.font = "600 9.5px ui-monospace, SFMono-Regular, Menlo, monospace";
    var pw = ctx.measureText(pillTxt).width + 12;
    var px = cw - pw - 8;
    var py = ch - 24;
    ctx.fillStyle = "rgba(11, 15, 22, 0.78)";
    ctx.fillRect(px, py, pw, 16);
    ctx.strokeStyle = "rgba(148, 163, 184, 0.30)";
    ctx.lineWidth = 1;
    ctx.strokeRect(px + 0.5, py + 0.5, pw - 1, 15);
    ctx.fillStyle = "#CBD5E1";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(pillTxt, px + 6, py + 8.5);

    // Focal-Plane Calibrated Metric Scale Bar stacked ABOVE bottom-right pill (0 px collision with Axis Triad)
    var cal = SCENE_SCALE_CALIBRATION[slot.kind];
    if (cw >= 440 && cal && !cal.skipScaleBar && cal.worldPerMeter > 0) {
      var worldPerPx = 0;
      if (slot.ortho) {
        worldPerPx = (camera.top - camera.bottom) / ((camera.zoom || 1) * Math.max(1, ch));
      } else {
        var targetVec = new THREE.Vector3(slot.cam.tx || 0, slot.cam.ty || 0, slot.cam.tz || 0);
        var distFocal = Math.max(0.1, camera.position.distanceTo(targetVec));
        worldPerPx = (2 * distFocal * Math.tan((camera.fov * Math.PI / 180) / 2)) / Math.max(1, ch);
      }
      if (worldPerPx > 1e-9 && Number.isFinite(worldPerPx)) {
        var pxPerMeter = cal.worldPerMeter / worldPerPx;
        var chosenM = cal.refMeters || 0.1;
        var chosenPx = chosenM * pxPerMeter;
        if (chosenPx < 36 || chosenPx > 110) {
          var targetM = 68 / Math.max(1e-12, pxPerMeter);
          var exp10 = Math.floor(Math.log(targetM) / Math.LN10);
          var pow10 = Math.pow(10, exp10);
          var steps = [0.2, 0.5, 1, 2, 5, 10, 20];
          var bestErr = Infinity;
          for (var si = 0; si < steps.length; si += 1) {
            var candM = pow10 * steps[si];
            var candPx = candM * pxPerMeter;
            var err = (candPx >= 36 && candPx <= 110) ? Math.abs(candPx - 68) : (1000 + Math.abs(candPx - 68));
            if (err < bestErr) {
              bestErr = err;
              chosenM = candM;
              chosenPx = candPx;
            }
          }
        }
        var barPx = Math.max(36, Math.min(110, Math.round(chosenPx)));
        var isIdSc = lang() === "id";
        var fmtUnitVal = function (v) {
          var rounded = Math.round(v * 100) / 100;
          var s = (rounded % 1 === 0) ? String(Math.round(rounded)) : String(rounded);
          return isIdSc ? s.replace(".", ",") : s;
        };
        var barLbl;
        if (cal.refLabel && Math.abs(chosenM - cal.refMeters) < Math.max(1e-6, cal.refMeters * 0.01)) {
          barLbl = isIdSc ? cal.refLabel.replace(".", ",") : cal.refLabel;
        } else if (chosenM >= 1000) {
          barLbl = fmtUnitVal(chosenM / 1000) + " km";
        } else if (chosenM >= 1) {
          barLbl = fmtUnitVal(chosenM) + " m";
        } else {
          barLbl = fmtUnitVal(chosenM * 1000) + " mm";
        }
        ctx.font = "600 9.5px ui-monospace, SFMono-Regular, Menlo, monospace";
        var lblW = ctx.measureText(barLbl).width;
        var sbW = Math.ceil(barPx + lblW + 18);
        var sbX = cw - 8 - sbW;
        var sbY = py - 20;
        if (sbX > 62) {
          ctx.fillStyle = "rgba(11, 15, 22, 0.78)";
          ctx.fillRect(sbX, sbY, sbW, 16);
          ctx.strokeStyle = "rgba(148, 163, 184, 0.30)";
          ctx.lineWidth = 1;
          ctx.strokeRect(sbX + 0.5, sbY + 0.5, sbW - 1, 15);

          ctx.fillStyle = "#E2E8F0";
          ctx.textAlign = "left";
          ctx.textBaseline = "middle";
          ctx.fillText(barLbl, sbX + 6, sbY + 8.5);

          var ruleX1 = sbX + 12 + lblW;
          var ruleX2 = ruleX1 + barPx;
          var ruleY = sbY + 10.5;
          ctx.beginPath();
          ctx.strokeStyle = "#5EEAD4";
          ctx.lineWidth = 1.4;
          ctx.moveTo(ruleX1, ruleY - 4);
          ctx.lineTo(ruleX1, ruleY);
          ctx.lineTo(ruleX2, ruleY);
          ctx.lineTo(ruleX2, ruleY - 4);
          ctx.moveTo(Math.round((ruleX1 + ruleX2) * 0.5), ruleY - 2.5);
          ctx.lineTo(Math.round((ruleX1 + ruleX2) * 0.5), ruleY);
          ctx.stroke();
        }
      }
    }

    // Top-left fading interaction micro-hint (vanishes after first user interaction)
    if (!slot.userInteractedOnce && !slot.isMini && slot.kind !== "pbr-hero-motor" && cw >= 320) {
      var hint = lang() === "id" ? "Seret Orbit · Klik Part · Ctrl+Gulir" : "Drag Orbit · Click Part · Ctrl+Scroll";
      var hw = ctx.measureText(hint).width + 12;
      ctx.fillStyle = "rgba(11, 15, 22, 0.72)";
      ctx.fillRect(8, 8, hw, 16);
      ctx.fillStyle = "#94A3B8";
      ctx.fillText(hint, 14, 16.5);
    }
  }

  function drawScanOverlay(ctx, cw, ch, slot) {
    if (!slot.scanUntilMs) return;
    var now = performance.now();
    if (now >= slot.scanUntilMs) {
      slot.scanUntilMs = 0;
      return;
    }
    var prog = 1 - (slot.scanUntilMs - now) / 1400;
    var y = Math.round(prog * ch);
    var grad = ctx.createLinearGradient(0, Math.max(0, y - 28), 0, Math.min(ch, y + 6));
    grad.addColorStop(0, "rgba(94, 234, 212, 0.0)");
    grad.addColorStop(0.82, "rgba(94, 234, 212, 0.24)");
    grad.addColorStop(1, "rgba(94, 234, 212, 0.85)");
    ctx.fillStyle = grad;
    ctx.fillRect(0, Math.max(0, y - 28), cw, 34);
  }

  function mountParsedGltfToSlot(slot, gltf, meta, rel, isReparse) {
    if (!isReparse) enforceMobileVramCap(slot);
    slot.base = createBaseScene(getThemeBgHex(slot.kind), true);
    slot.modelRoot = gltf.scene;
    slot.nodes = indexGlbNodes(gltf.scene, slot);
    // Clean boot: explicitly force fault-only fx_* and ALL Rev B hardware invisible before first renderSlot()
    FAULT_ONLY_FX.forEach(function (fn) {
      if (slot.nodes[fn]) slot.nodes[fn].visible = false;
    });
    REVB_HARDWARE_NODES.forEach(function (rn) {
      if (slot.nodes[rn]) slot.nodes[rn].visible = false;
    });

    addMergedCadEdges(gltf.scene);
    attachInstrumentScreens(slot);
    slot.base.scene.add(slot.modelRoot);
    attachContactShadow(slot.base, slot.modelRoot, slot);
    configureShadowCasters(slot.modelRoot);
    applyBufferedAppStateToSlot(slot);

    slot.loaded = true;
    slot.loading = false;
    slot.lastUsedMs = performance.now();
    slot.renderedCount = 0;
    slot.forceScreenSync = true;
    slot.shadowDirty = true;
    slot._shadowExplode = null;
    applyViewState(slot);
    syncTechPanelFromManifest(slot, meta);
    logPbrEvent(isReparse ? "reparse_ok" : "load_ok", slot.id, (meta && meta.size_kb ? meta.size_kb + " KB" : rel));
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
      var wasVisP = slot.visible;
      slot.visible = true;
      renderSlot(slot, performance.now() / 1000);
      focusPartInSlot(slot, pf);
      slot.visible = wasVisP && isCanvasNearViewport(slot.canvas);
    } else {
      var wasVis = slot.visible;
      slot.visible = true;
      renderSlot(slot, performance.now() / 1000);
      slot.visible = wasVis && isCanvasNearViewport(slot.canvas);
    }
    kickLoop();
  }

  function reparseSlotFromBuffer(slot) {
    if (!slot || !slot.glbUrl || slot.isMini || slot.loading || !window.OBP_THREE || !window.OBP_THREE.GLTFLoader) return;
    var MeshoptDecoder = window.OBP_THREE.MeshoptDecoder;
    var saved = {
      visible: slot.visible,
      cam: Object.assign({}, slot.cam),
      targetCam: Object.assign({}, slot.targetCam),
      explode: slot.explode,
      targetExplode: slot.targetExplode,
      wireframe: slot.wireframe,
      xray: slot.xray,
      ortho: slot.ortho,
      clipPct: slot.clipPct,
      clipAxis: slot.clipAxis,
      state: Object.assign({}, slot.state),
      appState: slot.appState,
      selectedPart: slot.selectedPart,
      manifestMeta: slot.manifestMeta,
      glbUrl: slot.glbUrl,
    };
    disposeSlot(slot);
    slot.glbUrl = saved.glbUrl;
    slot.manifestMeta = saved.manifestMeta;
    slot.visible = saved.visible;
    slot.loading = true;
    var decoderReady = (MeshoptDecoder && MeshoptDecoder.ready) ? MeshoptDecoder.ready : Promise.resolve();
    Promise.all([decoderReady, fetchGlbBuffer(slot.glbUrl)]).then(function (res) {
      var buf = res[1];
      var loader = new window.OBP_THREE.GLTFLoader();
      if (MeshoptDecoder && typeof loader.setMeshoptDecoder === "function") {
        loader.setMeshoptDecoder(MeshoptDecoder);
      }
      loader.parse(buf.slice(0), "", function (gltf) {
        slot.cam = saved.cam;
        slot.targetCam = saved.targetCam;
        slot.explode = saved.explode;
        slot.targetExplode = saved.targetExplode;
        slot.wireframe = saved.wireframe;
        slot.xray = saved.xray;
        slot.ortho = saved.ortho;
        slot.clipPct = saved.clipPct;
        slot.clipAxis = saved.clipAxis;
        slot.state = saved.state;
        slot.appState = saved.appState;
        slot.selectedPart = saved.selectedPart;
        mountParsedGltfToSlot(slot, gltf, saved.manifestMeta, saved.glbUrl, true);
      }, function (err) {
        slot.loading = false;
        glErrorCount += 1;
        showSlotFallbackError(slot, err);
      });
    }).catch(function (err) {
      slot.loading = false;
      glErrorCount += 1;
      showSlotFallbackError(slot, err);
    });
  }

  function loadSlotModel(slot, forceOptIn) {
    if (slot.loading || slot.loaded || isEco()) return;
    if (!forceOptIn && isHrFastMode() && slot.kind !== "pbr-hero-motor") return;
    slot.loading = true;
    ensureThreeLoaded().then(function (ok) {
      if (!ok || !initSharedRenderer()) {
        slot.loading = false;
        showSlotFallbackError(slot, "three_or_webgl_unavailable");
        return;
      }
      var THREE = window.OBP_THREE.THREE;
      var MeshoptDecoder = window.OBP_THREE.MeshoptDecoder;
      slot.camera = new THREE.PerspectiveCamera(36, 1.5, 0.1, 60);
      slot.orthoCamera = new THREE.OrthographicCamera(-3, 3, 2, -2, 0.1, 60);
      slot.clipPlane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 10);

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
          showSlotFallbackError(slot, "missing_model_path");
          return;
        }
        var loader = new window.OBP_THREE.GLTFLoader();
        if (MeshoptDecoder && typeof loader.setMeshoptDecoder === "function") {
          loader.setMeshoptDecoder(MeshoptDecoder);
        }
        var onParsed = function (gltf) {
          mountParsedGltfToSlot(slot, gltf, meta, rel, false);
        };
        var onErr = function (err) {
          slot.loading = false;
          glErrorCount += 1;
          showSlotFallbackError(slot, err);
        };
        var fullUrl = getRootPrefix() + rel;
        slot.glbUrl = fullUrl;
        fetchGlbBuffer(fullUrl).then(function (buf) {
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
    slot.lastUsedMs = performance.now();
    var parent = slot.canvas.parentElement;
    if (!parent) return;
    var cw = parent.clientWidth || 320;
    var ch = parent.clientHeight || 200;
    if (cw < 20 || ch < 20) return;
    slot.lastCssW = cw;
    slot.lastCssH = ch;

    // BUG-16 fix: uniform aspect-preserving pixel clamp (0% stretch on split / fullscreen viewports)
    var mob = isMobile();
    var dprCap = mob ? 1.35 : 1.85;
    var dpr = Math.min(window.devicePixelRatio || 1, dprCap);
    var maxW = mob ? 960 : 1440;
    var maxH = mob ? 540 : 810;
    var scale = Math.min(1, maxW / Math.max(1, cw * dpr), maxH / Math.max(1, ch * dpr));
    var tw = Math.max(20, Math.round(cw * dpr * scale));
    var th = Math.max(20, Math.round(ch * dpr * scale));
    if (slot.canvas.width !== tw || slot.canvas.height !== th) {
      slot.canvas.width = tw;
      slot.canvas.height = th;
    }

    // BUG-13 fix: instant snap under prefers-reduced-motion: reduce (WCAG 2.2 SC 2.3.3)
    if (isReduced()) {
      slot.explode = slot.targetExplode;
      if (!slot.dragging) {
        slot.cam.yaw = slot.targetCam.yaw;
        slot.cam.pitch = slot.targetCam.pitch;
        slot.cam.dist = slot.targetCam.dist;
        slot.cam.tx = slot.targetCam.tx || 0;
        slot.cam.ty = slot.targetCam.ty || 0;
        slot.cam.tz = slot.targetCam.tz || 0;
      }
    } else {
      slot.explode += (slot.targetExplode - slot.explode) * 0.14;
      if (!slot.dragging) {
        slot.cam.yaw += (slot.targetCam.yaw - slot.cam.yaw) * 0.08;
        slot.cam.pitch += (slot.targetCam.pitch - slot.cam.pitch) * 0.08;
        slot.cam.dist += (slot.targetCam.dist - slot.cam.dist) * 0.08;
        slot.cam.tx += ((slot.targetCam.tx || 0) - slot.cam.tx) * 0.08;
        slot.cam.ty += ((slot.targetCam.ty || 0) - slot.cam.ty) * 0.08;
        slot.cam.tz += ((slot.targetCam.tz || 0) - slot.cam.tz) * 0.08;
      }
    }
    slot.explodeCurrent = slot.explode;

    var motionFrozen = isReduced() || slot.paused || document.documentElement.classList.contains("motion-paused");
    var tUse = motionFrozen ? (slot.frozenT || 0) : tSec;
    if (!motionFrozen) slot.frozenT = tSec;
    var autoYaw = (slot.dragging || motionFrozen || slot.topViewActive) ? 0 : Math.sin(tUse * 0.3 + slot.seed) * 0.09;
    var yaw = slot.cam.yaw + autoYaw + (slot.scrollYawOffset || 0);
    var pitch = Math.max(0.08, Math.min(1.38, slot.cam.pitch));
    var d = slot.cam.dist;
    var camX = slot.cam.tx + d * Math.cos(pitch) * Math.sin(yaw);
    var camY = slot.cam.ty + d * Math.sin(pitch);
    var camZ = slot.cam.tz + d * Math.cos(pitch) * Math.cos(yaw);

    var THREE = window.OBP_THREE.THREE;
    var activeCam = (slot.ortho && slot.orthoCamera) ? slot.orthoCamera : slot.camera;
    if (slot.ortho && slot.orthoCamera) {
      var halfH = d * Math.tan(THREE.MathUtils.degToRad(18));
      var halfW = halfH * (tw / Math.max(1, th));
      slot.orthoCamera.left = -halfW;
      slot.orthoCamera.right = halfW;
      slot.orthoCamera.top = halfH;
      slot.orthoCamera.bottom = -halfH;
      slot.orthoCamera.position.set(camX, camY, camZ);
      slot.orthoCamera.lookAt(slot.cam.tx, slot.cam.ty, slot.cam.tz);
      slot.orthoCamera.updateProjectionMatrix();
    } else {
      slot.camera.aspect = tw / Math.max(1, th);
      slot.camera.position.set(camX, camY, camZ);
      slot.camera.lookAt(slot.cam.tx, slot.cam.ty, slot.cam.tz);
      slot.camera.updateProjectionMatrix();
    }
    slot.activeCamera = activeCam;

    updateSlotAnimation(slot, tUse);

    // 5-field cached shadow state delta: let Three.js r170 run updateMatrixWorld -> shadowMap.render -> info.reset -> main pass
    var curExp = Number(slot.explodeCurrent || 0);
    var curXray = Boolean(slot.xray);
    var curRevB = Boolean(slot.revB);
    var curClip = Number(slot.clipPct || 0);
    var shadowDelta = Boolean(slot.shadowDirty)
      || slot._shadowExplode == null
      || Math.abs(curExp - (slot._shadowExplode || 0)) > 0.01
      || curXray !== slot._shadowXray
      || curRevB !== slot._shadowRevB
      || curClip !== (slot._shadowClip || 0)
      || globalLightingMode !== slot._shadowLight;
    if (shadowDelta) {
      slot._shadowExplode = curExp;
      slot._shadowXray = curXray;
      slot._shadowRevB = curRevB;
      slot._shadowClip = curClip;
      slot._shadowLight = globalLightingMode;
      slot.shadowDirty = false;
      sharedRenderer.shadowMap.needsUpdate = true;
    }

    // Global section cutaway clipping plane + temporary DoubleSide interior visibility (zero persistent material mutation)
    var savedSides = null;
    if (slot.clipPct > 0 && slot.clipPlane && slot.modelBounds) {
      var ax = slot.clipAxis || "x";
      var bMin = slot.modelBounds.min[ax];
      var bMax = slot.modelBounds.max[ax];
      var cutPos = bMax - (slot.clipPct / 100) * (bMax - bMin) * 0.85;
      slot.clipPlane.normal.set(ax === "x" ? -1 : 0, ax === "y" ? -1 : 0, ax === "z" ? -1 : 0);
      slot.clipPlane.constant = cutPos;
      sharedRenderer.clippingPlanes = [slot.clipPlane];
      if (!slot.wireframe && slot.origMaterials) {
        savedSides = [];
        slot.origMaterials.forEach(function (_orig, mesh) {
          var list = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
          list.forEach(function (mat) {
            if (mat && mat.side !== THREE.DoubleSide) {
              savedSides.push([mat, mat.side]);
              mat.side = THREE.DoubleSide;
            }
          });
        });
      }
    } else {
      sharedRenderer.clippingPlanes = [];
    }

    sharedRenderer.setSize(tw, th, false);
    sharedRenderer.info.reset();
    try {
      sharedRenderer.render(slot.base.scene, activeCam);
    } finally {
      sharedRenderer.clippingPlanes = [];
      if (savedSides) {
        for (var si = 0; si < savedSides.length; si += 1) {
          savedSides[si][0].side = savedSides[si][1];
        }
      }
    }

    slot.lastDrawCalls = sharedRenderer.info.render.calls;
    slot.lastTriangles = sharedRenderer.info.render.triangles;
    if (slot.canvas && !slot.isMini) {
      if (!slot.canvas.getAttribute("data-tris")) {
        slot.canvas.setAttribute("data-tris", String(slot.lastTriangles));
      }
      slot.canvas.setAttribute("data-draw-calls", String(slot.lastDrawCalls));
    }

    slot.ctx2d.clearRect(0, 0, tw, th);
    slot.ctx2d.drawImage(sharedRenderer.domElement, 0, 0, tw, th);

    // HiDPI CSS-pixel overlay space (BUG-7 / BUG-18)
    slot.ctx2d.save();
    slot.ctx2d.scale(tw / cw, th / ch);
    drawIsoCallouts(slot.ctx2d, cw, ch, activeCam, getCallouts(slot), slot);
    if (!slot.isMini) drawCadOverlays(slot.ctx2d, cw, ch, activeCam, slot);
    drawScanOverlay(slot.ctx2d, cw, ch, slot);
    slot.ctx2d.restore();

    renderedFrames += 1;
    slot.renderedCount = (slot.renderedCount || 0) + 1;
    // BUG-24 fix: reduced-motion renders 1 frame and stops, so mark ready at frame 1 under isReduced()
    var readyThreshold = isReduced() ? 1 : 2;
    if (slot.renderedCount >= readyThreshold && slot.canvas && !slot.canvas.classList.contains("is-pbr-ready")) {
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
        if (!isCanvasNearViewport(sl.canvas)) {
          sl.visible = false;
          continue;
        }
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
    exitPhotoMode(slot);
    slot.userOverride = false;
    slot.demoPlaying = true;
    slot.demoElapsedSec = 0;
    slot.demoStepIdx = 0;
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

  function snapCamPreset(slot, preset) {
    var dc = DEFAULT_CAMS[slot.kind] || DEFAULT_CAMS["pbr-motor-inka"];
    slot.userOverride = true;
    slot.topViewActive = preset === "top";
    if (preset === "iso") slot.targetCam = { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz };
    else if (preset === "front") slot.targetCam = { yaw: 0.0, pitch: 0.22, dist: dc.dist * 0.94, tx: dc.tx, ty: dc.ty, tz: dc.tz };
    else if (preset === "top") slot.targetCam = { yaw: 0.0, pitch: 1.30, dist: dc.dist * 1.05, tx: dc.tx, ty: dc.ty, tz: dc.tz };
    else if (preset === "side") slot.targetCam = { yaw: 1.48, pitch: 0.26, dist: dc.dist * 0.98, tx: dc.tx, ty: dc.ty, tz: dc.tz };
    else if (preset === "zoom_in") slot.targetCam.dist = Math.max(2.6, slot.targetCam.dist - 0.7);
    else if (preset === "zoom_out") slot.targetCam.dist = Math.min(9.5, slot.targetCam.dist + 0.7);
  }

  function boot() {
    var nodes = document.querySelectorAll("canvas[data-pbr-scene]");
    nodes.forEach(function (canvas, idx) {
      if (canvas.dataset.pbrBound) return;
      canvas.dataset.pbrBound = "1";
      var kind = canvas.getAttribute("data-pbr-scene");
      var dc = DEFAULT_CAMS[kind] || DEFAULT_CAMS["pbr-motor-inka"];
      // Cache parent card & locale-aware pinout href BEFORE fullscreen <dialog> reparenting
      var cardEl = canvas.closest(".studio-3d-card");
      var pinoutEl = cardEl && cardEl.querySelector("[data-sc-pinout]");
      var pinoutHref = (pinoutEl && pinoutEl.getAttribute("href")) || "";
      var slot = {
        id: canvas.id || ("pbr-" + idx),
        canvas: canvas,
        ctx2d: canvas.getContext("2d"),
        cardEl: cardEl || null,
        pinoutHref: pinoutHref,
        glbUrl: "",
        kind: kind,
        param: canvas.getAttribute("data-pbr-param") || "",
        base: null,
        modelRoot: null,
        modelBounds: null,
        nodes: {},
        camera: null,
        orthoCamera: null,
        activeCamera: null,
        ortho: false,
        clipPlane: null,
        clipPct: 0,
        clipAxis: "x",
        labelMode: (window.innerWidth || 1280) < 640 ? "selected" : "auto",
        triadHits: [],
        calloutHits: [],
        lastUsedMs: 0,
        appBottleX: null,
        carDriveOff: null,
        cam: { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz },
        targetCam: { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz },
        state: { mode: canvas.getAttribute("data-pbr-mode") || "normal", activePin: "inka" },
        appState: null,
        explode: 0,
        explodeCurrent: 0,
        targetExplode: 0,
        wireframe: false,
        xray: false,
        cadEdgesMode: "subtle",
        revB: false,
        photoMode: false,
        shadowDirty: true,
        _shadowExplode: null,
        _shadowXray: false,
        _shadowRevB: false,
        _shadowClip: 0,
        _shadowLight: "",
        origMaterials: null,
        housingNodes: [],
        housingMeshes: new Set(),
        xrayClones: new Map(),
        highlightClones: new Map(),
        clonedLedMats: [],
        screenPlanes: [],
        screenHashes: {},
        forceScreenSync: false,
        manifestMeta: null,
        scrollYawOffset: 0,
        topViewActive: false,
        scanUntilMs: 0,
        userOverride: false,
        userInteractedOnce: false,
        demoPlaying: false,
        demoElapsedSec: 0,
        demoStepIdx: 0,
        pendingFocusPart: null,
        highlightNode: null,
        highlightUntilMs: 0,
        dragging: false,
        dragMoved: 0,
        lastHoverMs: 0,
        lastAnimT: null,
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
        if (slot.labelMode === "selected") {
          var isIdBoot = lang() === "id";
          document.querySelectorAll('[data-pbr-labels="' + slot.id + '"]').forEach(function (lb) {
            lb.textContent = isIdBoot ? "Label: Terpilih" : "Labels: Selected";
          });
        }
      }

      // Pointer Capture + Hover Raycast + Clickable Triad (BUG-9 / BUG-14)
      canvas.addEventListener("pointerdown", function (ev) {
        exitPhotoMode(slot);
        slot.userInteractedOnce = true;
        slot.dragging = true;
        slot.dragMoved = 0;
        slot.downX = ev.clientX;
        slot.downY = ev.clientY;
        slot.userOverride = true;
        slot.topViewActive = false;
        if (slot.demoPlaying) stopSlotDemo(slot, false);
        slot.lastX = ev.clientX;
        slot.lastY = ev.clientY;
        if (typeof canvas.setPointerCapture === "function") {
          try { canvas.setPointerCapture(ev.pointerId); } catch (_pc) {}
        }
        if (!slot.loaded && !slot.loading) loadSlotModel(slot, true);
        markInteraction();
      });

      canvas.addEventListener("pointermove", function (ev) {
        if (slot.dragging) {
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
          return;
        }
        if (isMobile() || !slot.loaded || slot.isMini) return;
        var now = performance.now();
        if ((now - slot.lastHoverMs) < 90) return;
        slot.lastHoverMs = now;
        var rect = canvas.getBoundingClientRect();
        var scaleX = (slot.lastCssW || rect.width || 1) / Math.max(1, rect.width);
        var scaleY = (slot.lastCssH || rect.height || 1) / Math.max(1, rect.height);
        var lx = (ev.clientX - rect.left) * scaleX;
        var ly = (ev.clientY - rect.top) * scaleY;
        var onTriad = (slot.triadHits || []).some(function (th) { return Math.hypot(lx - th.x, ly - th.y) <= th.r; });
        if (onTriad) {
          canvas.style.cursor = "pointer";
          return;
        }
        var onCallout = (slot.calloutHits || []).some(function (ch) {
          return lx >= ch.bx && lx <= (ch.bx + ch.bw) && ly >= ch.by && ly <= (ch.by + ch.bh);
        });
        if (onCallout) {
          canvas.style.cursor = "pointer";
          return;
        }
        var hit = raycastHitPart(slot, ev.clientX, ev.clientY);
        canvas.style.cursor = hit ? "pointer" : "grab";
      });

      function endPointerDrag(ev) {
        if (!slot.dragging) return;
        slot.dragging = false;
        if (typeof canvas.releasePointerCapture === "function" && ev && ev.pointerId != null) {
          try { canvas.releasePointerCapture(ev.pointerId); } catch (_rc) {}
        }
        if (slot.dragMoved < 6 && ev) {
          var rect = canvas.getBoundingClientRect();
          var scaleX2 = (slot.lastCssW || rect.width || 1) / Math.max(1, rect.width);
          var scaleY2 = (slot.lastCssH || rect.height || 1) / Math.max(1, rect.height);
          var lx = (ev.clientX - rect.left) * scaleX2;
          var ly = (ev.clientY - rect.top) * scaleY2;
          var triadHit = (slot.triadHits || []).find(function (th) { return Math.hypot(lx - th.x, ly - th.y) <= th.r; });
          if (triadHit) {
            var preset = triadHit.axis === "x" ? "side" : (triadHit.axis === "y" ? "top" : "front");
            snapCamPreset(slot, preset);
            markInteraction();
            renderSlot(slot, performance.now() / 1000);
            kickLoop();
            return;
          }
          var calloutHit = (slot.calloutHits || []).find(function (ch) {
            return lx >= ch.bx && lx <= (ch.bx + ch.bw) && ly >= ch.by && ly <= (ch.by + ch.bh);
          });
          if (calloutHit && calloutHit.partId) {
            focusPartInSlot(slot, calloutHit.partId);
            return;
          }
          raycastPickSlot(slot, ev.clientX, ev.clientY);
        }
      }
      canvas.addEventListener("pointerup", endPointerDrag);
      canvas.addEventListener("pointercancel", endPointerDrag);

      canvas.addEventListener("dblclick", function () {
        resetSlotView(slot);
      });
      canvas.addEventListener("wheel", function (ev) {
        var inFullscreen = Boolean(fullscreenDialog && fullscreenDialog.open && fullscreenSlot === slot);
        if (!ev.ctrlKey && !inFullscreen) return;
        ev.preventDefault();
        slot.userInteractedOnce = true;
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
        } else {
          handled = false;
        }
        if (handled) {
          ev.preventDefault();
          exitPhotoMode(slot);
          slot.userInteractedOnce = true;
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

    // Hero GBR. 00 CAD controls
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
          loadSlotModel(heroSlot, true);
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

    // Mode buttons (legacy & direct)
    document.querySelectorAll("[data-pbr-target][data-pbr-set-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-target");
        var md = btn.getAttribute("data-pbr-set-mode");
        slots.forEach(function (s) {
          if (s.id === tid) {
            exitPhotoMode(s);
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, true);
            s.state.mode = md;
            if (md === "day") s.state.hour = 12;
            if (md === "night") s.state.hour = 21;
            loadSlotModel(s, true);
            markInteraction();
            renderSlot(s, performance.now() / 1000);
          }
        });
        logPbrEvent("mode_change", tid, md);
        kickLoop();
      });
    });

    // Camera Presets
    document.querySelectorAll("[data-pbr-cam]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-target");
        var preset = btn.getAttribute("data-pbr-cam") || "iso";
        slots.forEach(function (s) {
          if (s.id !== tid) return;
          exitPhotoMode(s);
          snapCamPreset(s, preset);
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
          markInteraction();
          renderSlot(s, performance.now() / 1000);
          logPbrEvent("preset_cam", tid, preset);
        });
        kickLoop();
      });
    });

    // Trace Scan Sweep ([data-pbr-trace])
    document.querySelectorAll("[data-pbr-trace]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-trace");
        slots.forEach(function (s) {
          if (s.id !== tid) return;
          exitPhotoMode(s);
          s.scanUntilMs = performance.now() + 1400;
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
          markInteraction();
          renderSlot(s, performance.now() / 1000);
        });
        kickLoop();
      });
    });

    // Projection Persp/Ortho Toggle ([data-pbr-ortho])
    document.querySelectorAll("[data-pbr-ortho]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-ortho");
        slots.forEach(function (s) {
          if (s.id !== tid) return;
          exitPhotoMode(s);
          s.ortho = !s.ortho;
          var isIdO = lang() === "id";
          document.querySelectorAll('[data-pbr-ortho="' + tid + '"]').forEach(function (ob) {
            ob.classList.toggle("is-active", s.ortho);
            ob.setAttribute("aria-pressed", s.ortho ? "true" : "false");
            ob.textContent = s.ortho ? (isIdO ? "Orto" : "Ortho") : "Persp";
          });
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
          markInteraction();
          renderSlot(s, performance.now() / 1000);
          logPbrEvent("projection", tid, s.ortho ? "ortho" : "persp");
        });
        kickLoop();
      });
    });

    // Callout Labels Cycle: Auto -> Selected -> Off ([data-pbr-labels])
    document.querySelectorAll("[data-pbr-labels]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-labels");
        var order = ["auto", "selected", "off"];
        slots.forEach(function (s) {
          if (s.id !== tid) return;
          exitPhotoMode(s);
          var nxt = order[(order.indexOf(s.labelMode || "auto") + 1) % order.length];
          s.labelMode = nxt;
          var isId = lang() === "id";
          var txtMap = {
            auto: isId ? "Label: Otomatis" : "Labels: Auto",
            selected: isId ? "Label: Terpilih" : "Labels: Selected",
            off: isId ? "Label: Mati" : "Labels: Off",
          };
          document.querySelectorAll('[data-pbr-labels="' + tid + '"]').forEach(function (lb) {
            lb.textContent = txtMap[nxt];
            lb.setAttribute("aria-pressed", nxt !== "off" ? "true" : "false");
            lb.classList.toggle("is-active", nxt !== "off");
          });
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
          markInteraction();
          renderSlot(s, performance.now() / 1000);
        });
        kickLoop();
      });
    });

    // Sync initial lighting/tone controls from DOM attributes if present
    var initLightEl = document.querySelector("[data-pbr-lighting]");
    if (initLightEl) {
      var initLM = initLightEl.getAttribute("data-lighting-mode");
      if (initLM === "daylight_5600k" || initLM === "technical_cad" || initLM === "studio_pbr") {
        globalLightingMode = initLM;
      }
      syncLightingButtons();
    }

    // Global Tone Mapping Toggle ([data-pbr-tone]: AgX <-> Khronos PBR Neutral)
    document.querySelectorAll("[data-pbr-tone]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        globalToneMode = globalToneMode === "agx" ? "neutral" : "agx";
        toneOverride = globalToneMode;
        applyGlobalToneMapping();
        syncToneButtons();
        slots.forEach(function (s) {
          if (s.visible && s.loaded) renderSlot(s, performance.now() / 1000);
        });
        logPbrEvent("tone_mapping", "global", globalToneMode);
        kickLoop();
      });
    });

    // Unified 3-Mode Studio Lighting Rig Cycle ([data-pbr-lighting]: studio_pbr -> daylight_5600k -> technical_cad)
    var LIGHTING_ORDER = ["studio_pbr", "daylight_5600k", "technical_cad"];
    document.querySelectorAll("[data-pbr-lighting]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var idxL = LIGHTING_ORDER.indexOf(globalLightingMode);
        globalLightingMode = LIGHTING_ORDER[(idxL + 1) % LIGHTING_ORDER.length];
        toneOverride = null;
        globalToneMode = globalLightingMode === "technical_cad" ? "neutral" : "agx";
        applyGlobalToneMapping();
        syncToneButtons();
        syncLightingButtons();
        slots.forEach(function (s) {
          if (s.loaded && s.base) {
            applyLightingModeToBase(s.base);
            s.shadowDirty = true;
            if (s.visible) renderSlot(s, performance.now() / 1000);
          }
          syncSlotCadEdges(s);
        });
        logPbrEvent("lighting_mode", "global", globalLightingMode);
        kickLoop();
      });
    });

    // 1-Click Client-Side Studio PNG Export ([data-pbr-export])
    document.querySelectorAll("[data-pbr-export]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-export");
        var slot = slots.find(function (s) { return s.id === tid; });
        if (!slot || !slot.canvas) return;
        var isIdE = lang() === "id";
        if (isEco() || contextLost) {
          notifyStudioToast(isIdE
            ? "Ekspor PNG tidak tersedia saat Mode Hemat atau konteks WebGL terputus. Beralih ke 3D: Penuh atau muat ulang halaman lalu coba lagi."
            : "PNG export unavailable in Eco Mode or while WebGL context is lost. Switch to 3D: Full or reload the page and retry.");
          return;
        }
        if (slot.photoMode || isSlotInPhotoMode(slot)) {
          exitPhotoMode(slot);
        }
        if (!slot.loaded) {
          slot.visible = true;
          if (!slot.loading) loadSlotModel(slot, true);
          notifyStudioToast(isIdE
            ? "Memuat model 3D; klik Ekspor PNG lagi setelah siap."
            : "Loading 3D model; click Export PNG again when ready.");
          return;
        }
        if (!sharedRenderer || (slot.canvas.parentElement && slot.canvas.parentElement.clientWidth < 20)) {
          notifyStudioToast(isIdE
            ? "Kanvas 3D belum terlihat atau renderer belum siap; buka kartu 3D lalu klik Ekspor PNG lagi."
            : "3D canvas is hidden or renderer not ready; open the 3D card and click Export PNG again.");
          return;
        }
        var prevVis = slot.visible;
        slot.visible = true;
        renderSlot(slot, performance.now() / 1000);
        slot.visible = prevVis;
        try {
          var dataUrl = slot.canvas.toDataURL("image/png");
          var dl = document.createElement("a");
          dl.href = dataUrl;
          dl.download = (slot.kind || slot.id) + "-studio.png";
          document.body.appendChild(dl);
          dl.click();
          document.body.removeChild(dl);
          notifyStudioToast(isIdE
            ? ("PNG Studio diekspor: " + dl.download)
            : ("Studio PNG exported: " + dl.download));
          logPbrEvent("export_png", slot.id, dl.download);
        } catch (_expErr) {
          notifyStudioToast(isIdE
            ? "Gagal mengekspor PNG Studio dari kanvas WebGL. Klik Reset Tampilan atau coba di browser desktop."
            : "Failed to export Studio PNG from WebGL canvas. Click Reset View or retry in a desktop browser.");
        }
      });
    });

    // Section Cutaway Slider & Axis ([data-pbr-section], [data-pbr-section-axis])
    document.querySelectorAll("[data-pbr-section]").forEach(function (rng) {
      rng.addEventListener("input", function () {
        var tid = rng.getAttribute("data-pbr-section");
        var pct = Math.max(0, Math.min(100, Number(rng.value || 0)));
        var out = document.getElementById(tid + "-sec-val");
        if (out) out.textContent = pct > 0 ? (Math.round(pct) + "%") : (lang() === "id" ? "Mati" : "Off");
        slots.forEach(function (s) {
          if (s.id !== tid) return;
          exitPhotoMode(s);
          s.clipPct = pct;
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
          markInteraction();
          renderSlot(s, performance.now() / 1000);
        });
        kickLoop();
      });
    });
    document.querySelectorAll("[data-pbr-section-axis]").forEach(function (sel) {
      sel.addEventListener("click", function () {
        var tid = sel.getAttribute("data-pbr-section-axis");
        var axOrder = ["x", "y", "z"];
        slots.forEach(function (s) {
          if (s.id !== tid) return;
          exitPhotoMode(s);
          s.clipAxis = axOrder[(axOrder.indexOf(s.clipAxis || "x") + 1) % axOrder.length];
          s.shadowDirty = true;
          sel.textContent = (lang() === "id" ? "Sumbu " : "Axis ") + s.clipAxis.toUpperCase();
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
          markInteraction();
          renderSlot(s, performance.now() / 1000);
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
          exitPhotoMode(s);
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

    // 65%/35% Split Fullscreen Workbench <dialog> with Idempotent Sync Restore (BUG-6 / BUG-22 / v3.7 Race Fix)
    function moveNodeToFullscreen(node, container) {
      if (!node || !node.parentNode || !container) return;
      if (fullscreenRestoreList.some(function (it) { return it.node === node; })) return;
      var anchor = document.createComment("pbr-fs-anchor");
      node.parentNode.insertBefore(anchor, node);
      fullscreenRestoreList.push({ node: node, anchor: anchor });
      container.appendChild(node);
    }

    function restoreFullscreenNodes(skipFocus) {
      if (!fullscreenRestoreList.length && !fullscreenSlot) return;
      var slotToRedraw = fullscreenSlot;
      var openerToFocus = fullscreenOpener;
      var list = fullscreenRestoreList.slice();
      fullscreenRestoreList = [];
      fullscreenSlot = null;
      fullscreenOpener = null;
      for (var i = list.length - 1; i >= 0; i -= 1) {
        var item = list[i];
        if (item.anchor && item.anchor.parentNode) {
          item.anchor.parentNode.insertBefore(item.node, item.anchor);
          item.anchor.parentNode.removeChild(item.anchor);
        }
      }
      if (slotToRedraw) {
        slotToRedraw.visible = true;
        renderSlot(slotToRedraw, performance.now() / 1000);
      }
      if (!skipFocus && openerToFocus && typeof openerToFocus.focus === "function") {
        openerToFocus.focus();
      }
    }

    function syncFullscreenDialogLabels() {
      if (!fullscreenDialog) return;
      var isIdFs = lang() === "id";
      var fsReset = fullscreenDialog.querySelector("#studio-3d-fs-reset");
      var fsClose = fullscreenDialog.querySelector("#studio-3d-fs-close");
      if (fsReset) fsReset.textContent = isIdFs ? "Reset Tampilan" : "Reset View";
      if (fsClose) fsClose.textContent = isIdFs ? "Tutup (Esc)" : "Close (Esc)";
    }

    function ensureFullscreenDialog() {
      if (fullscreenDialog) {
        syncFullscreenDialogLabels();
        return fullscreenDialog;
      }
      var isIdFs = lang() === "id";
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
      badge.textContent = "3D CAD SPLIT WORKBENCH";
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
      resetBtn.textContent = isIdFs ? "Reset Tampilan" : "Reset View";
      var closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "hdr-btn";
      closeBtn.id = "studio-3d-fs-close";
      closeBtn.textContent = isIdFs ? "Tutup (Esc)" : "Close (Esc)";
      ctrlWrap.appendChild(resetBtn);
      ctrlWrap.appendChild(closeBtn);
      bar.appendChild(headWrap);
      bar.appendChild(ctrlWrap);

      var body = document.createElement("div");
      body.className = "studio-3d-fs-body";
      var stage = document.createElement("div");
      stage.id = "studio-3d-fs-stage";
      stage.className = "studio-3d-fs-stage";
      var inspector = document.createElement("div");
      inspector.id = "studio-3d-fs-inspector";
      inspector.className = "studio-3d-fs-inspector";
      body.appendChild(stage);
      body.appendChild(inspector);

      dlg.appendChild(bar);
      dlg.appendChild(body);
      document.body.appendChild(dlg);

      dlg.addEventListener("close", function () {
        if (!dlg.open) restoreFullscreenNodes(false);
      });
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
        // Synchronous idempotent restore before re-entry eliminates async dlg.close() node-trap race
        if (fullscreenRestoreList.length) restoreFullscreenNodes(true);
        if (dlg.open) dlg.close();
        if (fullscreenRestoreList.length) restoreFullscreenNodes(true);
        syncFullscreenDialogLabels();

        var stage = dlg.querySelector("#studio-3d-fs-stage");
        var inspPane = dlg.querySelector("#studio-3d-fs-inspector");
        var host = slot.canvas.closest(".studio-3d-card, .webgl-stage-shell, .java-career-stage");
        var titleNode = host && host.querySelector("h3, h2, .webgl-pill");
        if (!titleNode) titleNode = document.querySelector(".project-hero-title, h1");
        var ttl = dlg.querySelector("#studio-3d-fs-title");
        if (ttl) ttl.textContent = (titleNode && titleNode.textContent.trim()) || slot.kind;

        fullscreenSlot = slot;
        fullscreenOpener = btn;

        var media = slot.canvas.closest(".studio-3d-media") || slot.canvas.parentElement;
        moveNodeToFullscreen(media, stage);
        if (host) {
          var viewBar = host.querySelector(".pbr-view-bar") || host.querySelector(".webgl-stage-actions");
          if (viewBar) moveNodeToFullscreen(viewBar, stage);
          var extHudMount = host.querySelector('[data-pbr-sim-hud-mount="' + slot.id + '"]');
          if (extHudMount) moveNodeToFullscreen(extHudMount, stage);

          var wbInspector = host.querySelector(".studio-3d-inspector");
          if (wbInspector) {
            moveNodeToFullscreen(wbInspector, inspPane);
          } else {
            var simDeck = host.querySelector(".sim-deck-box, [data-pbr-sim-deck]");
            if (simDeck) moveNodeToFullscreen(simDeck, inspPane);
            var partHud = document.getElementById(slot.id + "-part-hud");
            if (partHud) moveNodeToFullscreen(partHud, inspPane);
            var partChips = document.getElementById(slot.id + "-part-chips");
            if (partChips) moveNodeToFullscreen(partChips, inspPane);
          }
        }
        // Guarantee Part HUD is inside fullscreen dialog even on standalone app / non-standard host markup
        var hudCheck = document.getElementById(slot.id + "-part-hud");
        if (hudCheck && !dlg.contains(hudCheck)) {
          moveNodeToFullscreen(hudCheck, inspPane);
        }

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
            exitPhotoMode(s);
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, false);
            s.targetExplode = val;
            if (!s.loaded && !s.loading) loadSlotModel(s, true);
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
            exitPhotoMode(s);
            s.userOverride = true;
            s.wireframe = !s.wireframe;
            if (!s.loaded && !s.loading) loadSlotModel(s, true);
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
            exitPhotoMode(s);
            s.userOverride = true;
            s.xray = !s.xray;
            if (!s.loaded && !s.loading) loadSlotModel(s, true);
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

    document.querySelectorAll("[data-pbr-cad-edges]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-cad-edges");
        slots.forEach(function (s) {
          if (s.id === tid) {
            exitPhotoMode(s);
            s.userOverride = true;
            var cur = s.cadEdgesMode || "subtle";
            var next = cur === "subtle"
              ? (globalLightingMode === "technical_cad" ? "off" : "contrast")
              : (cur === "contrast" ? "off" : "subtle");
            s.cadEdgesMode = next;
            syncSlotCadEdges(s);
            if (!s.loaded && !s.loading) loadSlotModel(s, true);
            else {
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

    // BUG-4 / BUG-15 fix: resolve Photo/SVG target via explicit data-sc-photo="<slotId>" (works inside Fullscreen too)
    document.querySelectorAll("[data-sc-photo]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-sc-photo") || "";
        var slot = tid ? slots.find(function (s) { return s.id === tid; }) : null;
        var media = (slot && slot.canvas && slot.canvas.closest(".studio-3d-media")) || null;
        if (!media) {
          var host = btn.closest(".studio-3d-card, .webgl-stage-shell, .studio-3d-fs-dialog");
          if (host) media = host.querySelector(".studio-3d-media");
        }
        if (!media) return;
        var showPhoto = !media.classList.contains("is-photo-mode");
        media.classList.toggle("is-photo-mode", showPhoto);
        if (slot) slot.photoMode = showPhoto;
        if (tid) {
          document.querySelectorAll('[data-sc-photo="' + tid + '"]').forEach(function (b) {
            b.classList.toggle("is-active", showPhoto);
            b.setAttribute("aria-pressed", showPhoto ? "true" : "false");
          });
        } else {
          btn.classList.toggle("is-active", showPhoto);
          btn.setAttribute("aria-pressed", showPhoto ? "true" : "false");
        }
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

    // BUG-25 fix: BFCache safe pagehide + close open fullscreen dialog before dispose + pageshow recovery
    window.addEventListener("pagehide", function (ev) {
      if (ev && ev.persisted) return;
      if (fullscreenDialog && fullscreenDialog.open) {
        try { fullscreenDialog.close(); } catch (_fc) {}
      }
      if (fullscreenRestoreList.length) restoreFullscreenNodes(true);
      slots.forEach(disposeSlot);
      if (sharedRenderer) {
        sharedRenderer.dispose();
        sharedRenderer = null;
      }
    });
    window.addEventListener("pageshow", function (ev) {
      if (ev && ev.persisted) {
        slots.forEach(function (s) {
          if (s.visible && s.loaded) renderSlot(s, performance.now() / 1000);
        });
        kickLoop();
      }
    });

    // Bind 2-way Digital Twin events (obp:3d-sim-state & obp:3d-focus-node)
    if (!window.__OBP_PBR_SIM_BOUND) {
      window.__OBP_PBR_SIM_BOUND = true;
      window.addEventListener("obp:3d-sim-state", function (ev) {
        var det = ev && ev.detail;
        if (!det || !det.slotId) return;
        var slot = slots.find(function (s) { return s.id === det.slotId; });
        if (det.telemetry && det.telemetry.activePin && JAVA_PINS[det.telemetry.activePin]) {
          var pinKey = det.telemetry.activePin;
          var jReadout = document.getElementById("java-career-readout");
          if (jReadout) {
            var locMap = lang() === "id" ? JAVA_DESC_MAP.id : JAVA_DESC_MAP.en;
            jReadout.textContent = locMap[pinKey] || locMap.inka;
          }
        }
        if (!slot) return;
        if (det.userInitiated) exitPhotoMode(slot);
        if (det.mode && det.mode !== slot.state.mode) {
          slot.shadowDirty = true;
        }
        if (det.mode) {
          slot.state.mode = det.mode;
          if (slot.canvas) slot.canvas.setAttribute("data-pbr-mode", det.mode);
        }
        if (det.params && det.params.hour != null) slot.state.hour = det.params.hour;
        if (det.telemetry && det.telemetry.focusZone && slot.kind === "pbr-kkn-cingkrang") {
          var zCam = KKN_ZONE_CAMS[det.telemetry.focusZone];
          if (zCam) {
            slot.userOverride = true;
            slot.targetCam = { yaw: zCam.yaw, pitch: zCam.pitch, dist: zCam.dist, tx: zCam.tx, ty: zCam.ty, tz: zCam.tz };
          }
        }
        if (det.telemetry && det.telemetry.activePin && JAVA_PINS[det.telemetry.activePin]) {
          var prevPin = slot.state.activePin;
          slot.state.activePin = det.telemetry.activePin;
          if (prevPin !== det.telemetry.activePin) {
            var jp = JAVA_PINS[det.telemetry.activePin];
            slot.userOverride = true;
            slot.targetCam = { yaw: jp.cam.yaw, pitch: jp.cam.pitch, dist: jp.cam.dist, tx: jp.cam.tx, ty: jp.cam.ty, tz: jp.cam.tz };
          }
        }
        if (det.userInitiated) {
          slot.forceScreenSync = true;
          markInteraction();
          if (slot.loaded && slot.visible) renderSlot(slot, performance.now() / 1000);
          kickLoop();
        }
      });

      window.addEventListener("obp:3d-focus-node", function (ev) {
        var det = ev && ev.detail;
        if (!det || !det.partId) return;
        var slot = slots.find(function (s) { return s.id === det.slotId; }) || slots[0];
        if (!slot) return;
        if (slot.kind === "pbr-kkn-cingkrang" && /^zone_(panggung|taman|parkir)$/.test(det.partId)) {
          var zKey = det.partId.replace("zone_", "");
          var zc = KKN_ZONE_CAMS[zKey];
          if (zc) {
            slot.userOverride = true;
            slot.targetCam = { yaw: zc.yaw, pitch: zc.pitch, dist: zc.dist, tx: zc.tx, ty: zc.ty, tz: zc.tz };
          }
        }
        focusPartInSlot(slot, det.partId);
      });
    }

    document.querySelectorAll("details").forEach(function (dt) {
      dt.addEventListener("toggle", refreshScrollTriggersDebounced);
    });

    window.addEventListener("obp:langchange", function () {
      var isIdLang = lang() === "id";
      var lblMap = {
        auto: isIdLang ? "Label: Otomatis" : "Labels: Auto",
        selected: isIdLang ? "Label: Terpilih" : "Labels: Selected",
        off: isIdLang ? "Label: Mati" : "Labels: Off",
      };
      slots.forEach(function (s) {
        if (s.manifestMeta) syncTechPanelFromManifest(s, s.manifestMeta);
        if (s.partInfos && s.partInfos.length) renderPartChips(s);
        document.querySelectorAll('[data-pbr-labels="' + s.id + '"]').forEach(function (lb) {
          lb.textContent = lblMap[s.labelMode || "auto"] || lblMap.auto;
        });
        document.querySelectorAll('[data-pbr-ortho="' + s.id + '"]').forEach(function (ob) {
          ob.textContent = s.ortho ? (isIdLang ? "Orto" : "Ortho") : "Persp";
        });
        document.querySelectorAll('[data-pbr-section-axis="' + s.id + '"]').forEach(function (axb) {
          axb.textContent = (isIdLang ? "Sumbu " : "Axis ") + String(s.clipAxis || "x").toUpperCase();
        });
        var secVal = document.getElementById(s.id + "-sec-val");
        if (secVal && !s.clipPct) secVal.textContent = isIdLang ? "Mati" : "Off";
        syncSlotCadEdges(s);
        if (s.loaded) {
          s.forceScreenSync = true;
          renderSlot(s, performance.now() / 1000);
        }
        if (!s.demoPlaying) stopSlotDemo(s, true);
      });
      syncToneButtons();
      syncLightingButtons();
      document.querySelectorAll("[data-pbr-export]").forEach(function (eb) {
        eb.textContent = isIdLang ? "Ekspor PNG" : "Export PNG";
      });
      syncFullscreenDialogLabels();
      if (heroToggle && heroWrap) {
        var in2d = heroWrap.classList.contains("is-2d-fallback");
        heroToggle.textContent = in2d ? (isIdLang ? "Muat Visual 3D" : "Load 3D Visual") : (isIdLang ? "Skematik 2D" : "2D Schematic");
      }
      // Sync #java-career-readout directly from OBP_SIM state (no deleted [data-java-pin] click)
      var jReadout = document.getElementById("java-career-readout");
      if (jReadout) {
        var jState = window.OBP_SIM && typeof window.OBP_SIM.getState === "function" ? window.OBP_SIM.getState("java-career-3d-canvas") : null;
        var pinKey = (jState && jState.telemetry && jState.telemetry.activePin) || "inka";
        var locMap = lang() === "id" ? JAVA_DESC_MAP.id : JAVA_DESC_MAP.en;
        jReadout.textContent = locMap[pinKey] || locMap.inka;
      }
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
          if (s.visible && !s.loaded && !s.loading) loadSlotModel(s, true);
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
        if (!isEco()) slots.forEach(function (s) { if (s.visible && !s.loaded) loadSlotModel(s, true); });
        if (typeof window.OBP_SET_HERO_CAPTION === "function") {
          window.OBP_SET_HERO_CAPTION(isEco() ? "eco" : "full3d");
        }
        kickLoop();
      }, 40);
    });
  }

  // Register top-level standalone app state listeners OUTSIDE boot() (survive lazy boot delay)
  window.addEventListener("obp:scada-state", function (ev) {
    var det = ev && ev.detail;
    if (!det) return;
    bufferedAppStates.scada = det;
    var s = slots.find(function (x) { return x.id === "scada-3d-canvas"; });
    if (s) {
      s.appState = det;
      if (det.mode) s.state.mode = det.mode;
      s.forceScreenSync = true;
      markInteraction();
      if (s.loaded && s.visible) renderSlot(s, performance.now() / 1000);
      kickLoop();
    }
  });

  window.addEventListener("obp:plc-state", function (ev) {
    var det = ev && ev.detail;
    if (!det) return;
    bufferedAppStates.plc = det;
    // Battery guard: only trigger high-rate markInteraction() when observable state actually changes
      var sig = [
        Boolean(det.q00),
        Boolean(det.q01),
        Boolean(det.q04Heat),
        Boolean(det.q06Refill),
        Boolean(det.m01),
        Boolean(det.estopOk),
        Boolean(det.iStop !== false),
        Math.round(Number(det.tonElapsed || 0) * 10),
        Math.round(Number(det.fillProgress || 0) * 50),
        Math.round(Number(det.tankTempC || 0) * 2),
        Math.round(Number(det.tankLevelL || 0)),
        Boolean(det.iBottle),
        Math.round(Number(det.iCurrentA != null ? det.iCurrentA : (det.iRms || 0)) * 10),
      ].join("|");
      var changed = sig !== lastPlcSig;
      lastPlcSig = sig;
      var s = slots.find(function (x) { return x.id === "plc-3d-canvas"; });
      if (s) {
        s.appState = det;
        s.state.mode = (det.estopOk === false || det.iStop === false) ? "estop" : "auto_cycle";
        if (changed) {
          s.forceScreenSync = true;
          markInteraction();
          if (s.loaded && s.visible) renderSlot(s, performance.now() / 1000);
          kickLoop();
        }
      }
  });

  window.addEventListener("obp:twin-state", function (ev) {
    var det = ev && ev.detail;
    if (!det) return;
    bufferedAppStates.twin = det;
    ["twin-pbr-pdkb", "twin-pbr-solar", "twin-pbr-paddy"].forEach(function (id) {
      var s = slots.find(function (x) { return x.id === id; });
      if (s) {
        s.appState = det;
        s.forceScreenSync = true;
        if (s.loaded && s.visible) renderSlot(s, performance.now() / 1000);
      }
    });
    markInteraction();
    kickLoop();
  });

  window.addEventListener("obp:twin-flow-pause", function (ev) {
    var det = ev && ev.detail;
    bufferedAppStates.twinPaused = Boolean(det && det.paused);
    ["twin-pbr-pdkb", "twin-pbr-solar", "twin-pbr-paddy"].forEach(function (id) {
      var s = slots.find(function (x) { return x.id === id; });
      if (s) s.paused = bufferedAppStates.twinPaused;
    });
    if (!bufferedAppStates.twinPaused) kickLoop();
  });

  function applyDeepLinkFromUrl() {
    if (typeof URLSearchParams !== "function") return false;
    var params;
    try {
      params = new URLSearchParams(window.location.search || "");
    } catch (_e) {
      return false;
    }
    if ((params.get("view") || "").trim().toLowerCase() === "pinout") return false;
    var rawModel = (params.get("model") || "").trim().toLowerCase();
    var rawMode = (params.get("mode") || "").trim();
    var rawRev = (params.get("rev") || "").trim().toLowerCase();
    var rawExp = params.get("explode");
    var rawPart = (params.get("part") || "").trim();
    if (!rawModel && !rawPart && !rawMode && !rawRev && rawExp == null) return false;
    if (!rawModel && (rawMode === "hr" || rawMode === "full")) return false;

    var slotId = DEEP_LINK_MODEL_MAP[rawModel] || rawModel;
    var slot = slots.find(function (s) { return s.id === slotId || s.kind === slotId; });
    if (!slot && !rawModel && slots.length === 1) slot = slots[0];
    if (!slot) return false;
    if (slot.canvas && slot.canvas.closest("[hidden]")) return false;

    var card = slot.canvas && slot.canvas.closest(".studio-3d-card, .webgl-stage-shell");
    if (card && card.hidden) {
      var allBtn = document.querySelector('[data-studio-cat="all"]');
      if (allBtn) allBtn.click();
    }
    if (card && typeof card.scrollIntoView === "function") {
      card.scrollIntoView({ behavior: isReduced() ? "auto" : "smooth", block: "start" });
    }
    exitPhotoMode(slot);
    slot.visible = true;
    slot.userOverride = true;

    if (rawMode && rawMode !== "hr" && rawMode !== "full") {
      slot.state.mode = rawMode;
      if (window.OBP_SIM && typeof window.OBP_SIM.setMode === "function") {
        window.OBP_SIM.setMode(slot.id, rawMode);
      }
    }
    if (rawRev === "a" || rawRev === "b") {
      var revKey = SCENE_REVB_PARAM_MAP[slot.kind];
      if (revKey && window.OBP_SIM && typeof window.OBP_SIM.setParam === "function") {
        window.OBP_SIM.setParam(slot.id, revKey, rawRev === "b");
      }
    }
    if (rawExp != null && rawExp !== "") {
      var expPct = Math.max(0, Math.min(100, Number(rawExp)));
      if (Number.isFinite(expPct)) {
        slot.targetExplode = expPct / 100;
        slot.explode = expPct / 100;
        var er = document.getElementById(slot.id + "-exp");
        var ev = document.getElementById(slot.id + "-exp-val");
        if (er) er.value = String(Math.round(expPct));
        if (ev) ev.textContent = Math.round(expPct) + "%";
      }
    }
    if (rawPart) {
      slot.pendingFocusPart = rawPart.toLowerCase();
    }
    if (!slot.loaded && !slot.loading) {
      loadSlotModel(slot, true);
    } else if (slot.loaded) {
      if (rawPart) focusPartInSlot(slot, rawPart);
      else renderSlot(slot, performance.now() / 1000);
    }
    markInteraction();
    kickLoop();
    logPbrEvent("deep_link", slot.id, "mode=" + rawMode + " rev=" + rawRev + " exp=" + String(rawExp || "") + " part=" + rawPart);
    return true;
  }

  var pbrBooted = false;
  function bootOnce() {
    if (pbrBooted) return;
    pbrBooted = true;
    boot();
    applyDeepLinkFromUrl();
  }

  function wakeFullSlots() {
    bootOnce();
    window.setTimeout(function () {
      slots.forEach(function (s) {
        var r = s.canvas && s.canvas.getBoundingClientRect ? s.canvas.getBoundingClientRect() : null;
        if (r && r.width > 0 && r.height > 0 && r.bottom > -240 && r.top < (window.innerHeight || 900) + 240) {
          s.visible = true;
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
        }
      });
      refreshScrollTriggersDebounced();
      kickLoop();
    }, 80);
  }

  function initLazyOrBoot() {
    window.addEventListener("obp:viewmode-full", wakeFullSlots);
    try {
      var dlParams = new URLSearchParams(window.location.search || "");
      var dlMode = (dlParams.get("mode") || "").trim().toLowerCase();
      var isPinoutView = (dlParams.get("view") || "").trim().toLowerCase() === "pinout";
      var hasExplicit3dParam = dlParams.has("model") || dlParams.has("rev") || dlParams.has("explode") || (dlMode && dlMode !== "hr" && dlMode !== "full");
      if (hasExplicit3dParam || (dlParams.has("part") && !isPinoutView)) {
        bootOnce();
        return;
      }
    } catch (_dlErr) {}
    if (!isHrFastMode()) {
      var onFirstInteract = function () {
        window.removeEventListener("pointerdown", onFirstInteract, true);
        window.removeEventListener("click", onFirstInteract, true);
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
      window.addEventListener("click", onFirstInteract, { capture: true });
      window.addEventListener("keydown", onFirstInteract, { capture: true, passive: true });
      window.addEventListener("touchstart", onFirstInteract, { capture: true, passive: true });
      window.addEventListener("wheel", onFirstInteract, { capture: true, passive: true });
      window.addEventListener("scroll", onFirstScroll, { capture: true, passive: true });
      return;
    }

    // BUG-12 fix: in HR Fast Mode, capture-phase document listeners synchronously boot controls
    // BEFORE click/input dispatches so EVERY PBR control (including Ortho/Labels/Tone/Lighting/Section/BOM) works on first tap!
    var onHrControlPre = function (ev) {
      var t = ev && ev.target;
      if (t && typeof t.closest === "function" && t.closest(HR_CONTROL_SELECTOR)) {
        bootOnce();
      }
    };
    document.addEventListener("pointerdown", onHrControlPre, { capture: true });
    document.addEventListener("click", onHrControlPre, { capture: true });
    document.addEventListener("focusin", onHrControlPre, { capture: true });
    document.addEventListener("keydown", onHrControlPre, { capture: true });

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
    triggerScanSweep: function () {
      bootOnce();
      var cnt = 0;
      var now = performance.now();
      slots.forEach(function (s) {
        var r = s.canvas && s.canvas.getBoundingClientRect ? s.canvas.getBoundingClientRect() : null;
        if (r && r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < (window.innerHeight || 900)) {
          exitPhotoMode(s);
          s.visible = true;
          s.scanUntilMs = now + 1400;
          if (!s.loaded && !s.loading) loadSlotModel(s, true);
          cnt += 1;
        }
      });
      markInteraction();
      kickLoop();
      return cnt;
    },
    setExplode: function (id, pct) {
      slots.forEach(function (s) {
        if (s.id === id) {
          exitPhotoMode(s);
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
      s.lastAnimT = tFixed;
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
      exitPhotoMode(s);
      s.visible = isCanvasNearViewport(s.canvas);
      if (!s.loaded && !s.loading) loadSlotModel(s, true);
      else if (s.loaded && s.visible) renderSlot(s, performance.now() / 1000);
      kickLoop();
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
      var prevVis = s.visible;
      s.visible = true;
      s.forceScreenSync = true;
      renderSlot(s, performance.now() / 1000);
      s.visible = prevVis;
      var out = {
        id: s.id,
        kind: s.kind,
        mode: s.state.mode,
        projection: s.ortho ? "ortho" : "persp",
        toneMapping: globalToneMode === "neutral" ? "NeutralToneMapping" : "AgXToneMapping",
        lightingMode: globalLightingMode,
        clipPct: Number(s.clipPct || 0),
        drawCalls: Number(s.lastDrawCalls || 0),
        screenHashes: Object.assign({}, s.screenHashes || {}),
        nodes: {},
      };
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
          rz: Number(o.rotation.z.toFixed(4)),
          sx: Number(o.scale.x.toFixed(4)),
          sy: Number(o.scale.y.toFixed(4)),
          sz: Number(o.scale.z.toFixed(4)),
          em: em,
        };
      });
      return out;
    },
    auditViewCombo: function (id) {
      var s = slots.find(function (x) { return x.id === id; });
      if (!s || !s.loaded || !s.origMaterials) return { ok: false, reason: "not_loaded" };
      var prevVis = s.visible;
      s.visible = true;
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
      var clonesZero = (!s.xrayClones || s.xrayClones.size === 0) && (!s.highlightClones || s.highlightClones.size === 0);
      s.visible = prevVis;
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
          cadEdgesMode: s.cadEdgesMode || "subtle",
          ortho: Boolean(s.ortho),
          clipPct: Number(s.clipPct || 0),
          hasHousing: Boolean(s.housingMeshes && s.housingMeshes.size > 0),
        };
      });
      return {
        threeLoaded: Boolean(window.OBP_THREE && window.OBP_THREE.THREE),
        meshoptReady: Boolean(window.OBP_THREE && window.OBP_THREE.MeshoptDecoder && window.OBP_THREE.MeshoptDecoder.supported),
        gsapLoaded: false,
        rendererReady: Boolean(sharedRenderer),
        toneMapping: globalToneMode === "neutral" ? "NeutralToneMapping" : "AgXToneMapping",
        lightingMode: globalLightingMode,
        slotCount: slots.length,
        loadedSlots: slots.filter(function (s) { return s.loaded; }).length,
        renderedFrames: renderedFrames,
        glErrors: glErrorCount,
        perSlot: perSlot,
      };
    },
  };
})();
