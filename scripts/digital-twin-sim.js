/* Deterministic 10-Model Real-Machine Digital Twin Engine, Control Deck & Live Telemetry HUD.
 * - Zero innerHTML on dynamic data (100% createElement / textContent, strict CSP-safe).
 * - Zero setInterval (single delta-time dt rAF loop paused offscreen via card-level IntersectionObserver + visibilitychange).
 * - ANSI/ISA-101 shape+color telemetry chips, ISO 23247 4-domain signal-chain trace strip, and Rev A vs Rev B layer honesty.
 * - Full BIPM SI boundary sanity (min / nominal / max / 0) & bilingual EN/ID decimal formatting.
 * - Emits CustomEvents: obp:3d-sim-state, obp:3d-focus-node; syncs 2-way with pbr-viewer.js, simulators.js & reactive-schematic.js.
 */
(function () {
  "use strict";

  var instances = {};
  var instanceList = [];
  var rafId = null;
  var lastTickMs = 0;

  var TONE_SYM = {
    ok: "\u25CF",
    warn: "\u25B2",
    err: "\u25A0",
    muted: "\u25CB"
  };

  function isIdLang() {
    var l = typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
    return String(l).toLowerCase().indexOf("id") === 0;
  }

  function fmtNum(val, decimals) {
    var n = Number(val);
    if (!Number.isFinite(n)) n = 0;
    var s = decimals != null ? n.toFixed(decimals) : String(n);
    return isIdLang() ? s.replace(".", ",") : s;
  }

  function clamp(v, lo, hi) {
    var n = Number(v);
    if (!Number.isFinite(n)) return lo;
    return Math.max(lo, Math.min(hi, n));
  }

  function txt(en, id) {
    return isIdLang() ? id : en;
  }

  function normalizeScene(scene) {
    return scene === "pbr-hero-motor" ? "pbr-motor-inka" : scene;
  }

  var MODEL_SPECS = {
    "pbr-motor-inka": {
      defaultMode: "normal",
      modes: [
        { id: "normal", en: "Normal 25.64 A", idLbl: "Normal 25,64 A" },
        { id: "dol_inrush", en: "6x DOL Inrush (Sim)", idLbl: "Inrush DOL 6x (Sim)" },
        { id: "overcurrent", en: "Overcurrent >= 29.49 A", idLbl: "Arus Lebih >= 29,49 A" },
        { id: "overload_16kw", en: "Overload >= 16.50 kW", idLbl: "Beban >= 16,50 kW" },
        { id: "thermal", en: "PT100 >= 100.0 \u00b0C", idLbl: "PT100 >= 100,0 \u00b0C" },
        { id: "voltage_fault", en: "Undervolt < 342 VAC", idLbl: "Tegangan < 342 VAC" },
        { id: "overvoltage", en: "Overvolt > 399 VAC", idLbl: "Tegangan > 399 VAC" },
        { id: "stale_sensor", en: "Stale > 2,500 ms", idLbl: "Sensor Macet > 2.500 ms" }
      ],
      sliders: [
        { key: "current", min: 0, max: 180, step: 0.02, def: 25.64, dec: 2, unit: "A", en: "Phase Current (CT 300/5 A)", idLbl: "Arus Fasa (CT 300/5 A)" },
        { key: "temp", min: 25, max: 115, step: 0.1, def: 68.4, dec: 1, unit: "\u00b0C", en: "Stator Temp (PT100)", idLbl: "Suhu Stator (PT100)" },
        { key: "voltage", min: 300, max: 430, step: 0.5, def: 380.0, dec: 1, unit: "VAC", en: "Line Voltage (PM2230)", idLbl: "Tegangan Fasa (PM2230)" }
      ],
      toggles: [
        { key: "rev_b", def: false, en: "[Rev B Proposed] IE3 + MCB/E-Stop/24 VDC", idLbl: "[Rev B Usulan] IE3 + MCB/E-Stop/24 VDC" }
      ],
      actions: [{ id: "reset_nvs_latch", en: "Reset NVS Latch", idLbl: "Reset Pengunci NVS" }]
    },
    "pbr-pln-pdkb": {
      defaultMode: "pdkb_live",
      modes: [
        { id: "pdkb_live", en: "PDKB Live (0 Outage)", idLbl: "PDKB Aktif (0 Padam)" },
        { id: "lbs_switch", en: "LBS/PMT Transfer", idLbl: "Transfer LBS/PMT" },
        { id: "k3_trafo", en: "K3 Trafo Inspect", idLbl: "Inspeksi K3 Trafo" },
        { id: "outage", en: "No PDKB (Outage)", idLbl: "Gangguan Padam" }
      ],
      sliders: [
        { key: "load_current", min: 50, max: 400, step: 5, def: 120, dec: 0, unit: "A", en: "Feeder Load Current", idLbl: "Arus Beban Penyulang" },
        { key: "power_factor", min: 0.70, max: 1.00, step: 0.01, def: 0.90, dec: 2, unit: "PF", en: "Power Factor cos(phi)", idLbl: "Faktor Daya cos(phi)" }
      ],
      toggles: [{ key: "lbs_closed", def: true, en: "LBS / Vacuum PMT Closed", idLbl: "Sakelar LBS / PMT Tertutup" }],
      actions: []
    },
    "pbr-kkn-cingkrang": {
      defaultMode: "night_ldr",
      modes: [
        { id: "night_ldr", en: "Night LDR Auto-On", idLbl: "Malam LDR Otomatis" },
        { id: "day_charge", en: "Day PV Charge", idLbl: "Isi PV Siang" },
        { id: "overcast", en: "Overcast Reserve", idLbl: "Cadangan Mendung" }
      ],
      sliders: [
        { key: "hour", min: 0, max: 23, step: 1, def: 21, dec: 0, unit: ":00 WIB", en: "Local Time (WIB)", idLbl: "Jam Lokal (WIB)" }
      ],
      toggles: [{ key: "overcast", def: false, en: "Overcast Weather", idLbl: "Cuaca Mendung" }],
      actions: [
        { id: "focus_panggung", en: "Focus Stage", idLbl: "Fokus Panggung" },
        { id: "focus_taman", en: "Focus Garden", idLbl: "Fokus Taman" },
        { id: "focus_parkir", en: "Focus Parking", idLbl: "Fokus Parkir" }
      ]
    },
    "pbr-plc-s71200": {
      defaultMode: "auto_cycle",
      modes: [
        { id: "auto_cycle", en: "Auto Cycle", idLbl: "Siklus Otomatis" },
        { id: "thermal_hold", en: "Thermal < 63.0 \u00b0C", idLbl: "Pemanas < 63,0 \u00b0C" },
        { id: "low_level", en: "Low Level < 50 L", idLbl: "Level Rendah < 50 L" },
        { id: "wire_break", en: "4-20 mA Break (< 3.6 mA)", idLbl: "Putus 4-20 mA (< 3,6 mA)" },
        { id: "estop", en: "NC E-Stop %I0.1", idLbl: "E-Stop NC %I0.1" }
      ],
      sliders: [
        { key: "tank_temp", min: 20, max: 75, step: 0.5, def: 64.5, dec: 1, unit: "\u00b0C", en: "Tank Temp (%IW64)", idLbl: "Suhu Tangki (%IW64)" },
        { key: "tank_level", min: 0, max: 100, step: 1, def: 82, dec: 0, unit: "L", en: "Tank Level (%IW66)", idLbl: "Level Tangki (%IW66)" }
      ],
      toggles: [
        { key: "i00_start", def: true, en: "%I0.0 Start PB Latch", idLbl: "%I0.0 Tombol Start" },
        { key: "rev_b_plc", def: false, en: "[Rev B Proposed] Deadband + Dry-Run + Cat.3 PLd", idLbl: "[Rev B Usulan] Histeresis + Dry-Run + Cat.3 PLd" }
      ],
      actions: []
    },
    "pbr-enterprise-sha256": {
      defaultMode: "sod_flow",
      modes: [
        { id: "sod_flow", en: "6-Div SoD Flow", idLbl: "Alur SoD 6 Divisi" },
        { id: "sod_403", en: "HTTP 403 SoD Breach", idLbl: "HTTP 403 Tolak SoD" },
        { id: "occ_409", en: "HTTP 409 OCC", idLbl: "Konflik HTTP 409 OCC" },
        { id: "lock_422", en: "HTTP 422 + SHA-256", idLbl: "Kunci HTTP 422 + SHA-256" },
        { id: "etag_304", en: "HTTP 304 ETag (-85%)", idLbl: "ETag HTTP 304 (-85%)" }
      ],
      sliders: [],
      toggles: [
        { key: "rev_b_kms", def: false, en: "[Rev B Proposed] KMS HMAC + WORM Anchor", idLbl: "[Rev B Usulan] KMS HMAC + Jangkar WORM" }
      ],
      actions: []
    },
    "pbr-thesis-paddy": {
      defaultMode: "lte_uplink",
      modes: [
        { id: "lte_uplink", en: "4G SIM7000E Uplink", idLbl: "Uplink 4G SIM7000E" },
        { id: "soil_nb_field", en: "Field Soil NB (UNO Q10)", idLbl: "NB Tanah UNO Q10" },
        { id: "sd_offline", en: "Offline MicroSD SPI", idLbl: "Offline MicroSD SPI" },
        { id: "solar_charge", en: "Solar SLA Charge", idLbl: "Pengisian SLA Surya" }
      ],
      sliders: [
        { key: "moisture", min: 0, max: 100, step: 1, def: 68, dec: 0, unit: "%", en: "Soil Moisture (FC-28)", idLbl: "Kelembapan Tanah (FC-28)" },
        { key: "pv_irrad", min: 0, max: 100, step: 5, def: 80, dec: 0, unit: "%", en: "PV Irradiance", idLbl: "Intensitas PV" }
      ],
      toggles: [
        { key: "lte_online", def: true, en: "4G SIM7000E Online", idLbl: "4G SIM7000E Online" },
        { key: "rev_b_cap", def: false, en: "[Rev B Proposed] Capacitive Probe + MOSFET Sleep", idLbl: "[Rev B Usulan] Probe Kapasitif + Tidur MOSFET" }
      ],
      actions: []
    },
    "pbr-java-career-map": {
      defaultMode: "inka",
      modes: [
        { id: "malang", en: "2018 Malang (SMK Telkom)", idLbl: "2018 Malang (SMK Telkom)" },
        { id: "uii", en: "2021 Yogyakarta (UII)", idLbl: "2021 Yogyakarta (UII)" },
        { id: "pln", en: "2024 Sukoharjo (PT PLN)", idLbl: "2024 Sukoharjo (PT PLN)" },
        { id: "kkn", en: "2025 Gunung Kidul (KKN)", idLbl: "2025 Gunung Kidul (KKN)" },
        { id: "inka", en: "2026 Madiun (PT INKA)", idLbl: "2026 Madiun (PT INKA)" }
      ],
      sliders: [],
      toggles: [],
      actions: [{ id: "play_career_route", en: "Play Career Route", idLbl: "Putar Rute Karier" }]
    },
    "pbr-fire-ews": {
      defaultMode: "stage1_waspada",
      modes: [
        { id: "stage0_normal", en: "Stage 0 Normal (0/3)", idLbl: "Tahap 0 Normal (0/3)" },
        { id: "stage1_waspada", en: "Stage 1 Waspada (1/3)", idLbl: "Tahap 1 Waspada (1/3)" },
        { id: "stage2_bahaya", en: "Stage 2 Bahaya (2/3)", idLbl: "Tahap 2 Bahaya (2/3)" },
        { id: "stage2_strobe3", en: "Stage 2 Strobe (3/3)", idLbl: "Tahap 2 Strobe (3/3)" }
      ],
      sliders: [
        { key: "dht_temp", min: 22, max: 55, step: 0.5, def: 28.5, dec: 1, unit: "\u00b0C", en: "DHT11 Temp (>= 30.0 \u00b0C)", idLbl: "Suhu DHT11 (>= 30,0 \u00b0C)" }
      ],
      toggles: [
        { key: "ir_flame", def: false, en: "IR Flame (< 2000 ADC)", idLbl: "Api IR (< 2000 ADC)" },
        { key: "mq135_gas", def: true, en: "MQ-135 Gas (> 1800 ADC)", idLbl: "Gas MQ-135 (> 1800 ADC)" },
        { key: "rev_b_adc", def: false, en: "[Rev B Proposed] 10k/18k Divider (3.21 V <= 3.3 V)", idLbl: "[Rev B Usulan] Pembagi 10k/18k (3,21 V <= 3,3 V)" }
      ],
      actions: []
    },
    "pbr-hydroponic": {
      defaultMode: "water_ok",
      modes: [
        { id: "water_ok", en: "Level OK (< 20.0 cm)", idLbl: "Level Cukup (< 20,0 cm)" },
        { id: "water_low", en: "Low Alert (>= 20.0 cm)", idLbl: "Peringatan (>= 20,0 cm)" },
        { id: "http_mysql", en: "HTTP MySQL POST", idLbl: "POST HTTP MySQL" }
      ],
      sliders: [
        { key: "distance_cm", min: 5, max: 35, step: 0.5, def: 14.0, dec: 1, unit: "cm", en: "HC-SR04 Clearance", idLbl: "Jarak HC-SR04" },
        { key: "air_temp", min: 18, max: 40, step: 0.5, def: 26.5, dec: 1, unit: "\u00b0C", en: "DHT22 Air Temp", idLbl: "Suhu Udara DHT22" }
      ],
      toggles: [
        { key: "rev_b_cutoff", def: false, en: "[Rev B Proposed] 1k/2k + Hysteresis + Pump Cutoff", idLbl: "[Rev B Usulan] 1k/2k + Histeresis + Cutoff Pompa" }
      ],
      actions: []
    },
    "pbr-smart-parking": {
      defaultMode: "bay_occupied",
      modes: [
        { id: "bay_clear", en: "Bay Clear (> 850)", idLbl: "Slot Kosong (> 850)" },
        { id: "bay_occupied", en: "Bay Occupied (<= 850)", idLbl: "Slot Terisi (<= 850)" },
        { id: "thermal_alert", en: "Thermal >= 32.0 \u00b0C", idLbl: "Termal >= 32,0 \u00b0C" },
        { id: "night_lamp", en: "Night LDR Lamp", idLbl: "Lampu Malam LDR" },
        { id: "shock_alarm", en: "SW-420 Shock D11/D12", idLbl: "Getar SW-420 D11/D12" }
      ],
      sliders: [],
      toggles: [
        { key: "car_present", def: true, en: "Car In Bay (TCRT5000 A1)", idLbl: "Mobil di Slot (TCRT5000 A1)" },
        { key: "temp_high", def: false, en: "DHT22 >= 32.0 \u00b0C (D8)", idLbl: "DHT22 >= 32,0 \u00b0C (D8)" },
        { key: "ldr_dark", def: false, en: "Dark LDR (A0 -> D9)", idLbl: "Gelap LDR (A0 -> D9)" },
        { key: "shock_trig", def: false, en: "SW-420 Shock (D7 -> D11/D12)", idLbl: "Getar SW-420 (D7 -> D11/D12)" },
        { key: "rev_b_uart", def: false, en: "[Rev B Proposed] V0 <= 999 Clamp + 1k/2k UART", idLbl: "[Rev B Usulan] Clamp V0 <= 999 + UART 1k/2k" }
      ],
      actions: []
    }
  };

  function createInitialParams(scene) {
    var spec = MODEL_SPECS[scene];
    var p = {};
    if (!spec) return p;
    spec.sliders.forEach(function (s) { p[s.key] = s.def; });
    spec.toggles.forEach(function (t) { p[t.key] = t.def; });
    return p;
  }

  function applyModePreset(inst, mode) {
    var s = inst.scene;
    inst.mode = mode;
    if (s === "pbr-motor-inka") {
      var revB = Boolean(inst.params.rev_b);
      var nomA = revB ? 29.14 : 25.64;
      var ocA = revB ? 35.50 : 31.50;
      inst.sim.inrushClock = 0;
      inst.sim.staleMs = 0;
      if (mode === "normal") {
        inst.params.current = nomA;
        inst.params.temp = 68.4;
        inst.params.voltage = 380.0;
        inst.sim.nvsLatched = false;
        inst.sim.debounceSec = 0;
        inst.sim.tripReason = "";
      } else if (mode === "dol_inrush") {
        inst.params.current = 180.0;
        inst.params.temp = 71.5;
        inst.params.voltage = 380.0;
        inst.sim.nvsLatched = false;
        inst.sim.debounceSec = 0;
        inst.sim.tripReason = "";
      } else if (mode === "overcurrent") {
        inst.params.current = ocA;
        inst.params.temp = 76.0;
        inst.params.voltage = 380.0;
        inst.sim.nvsLatched = false;
        inst.sim.debounceSec = 0;
        inst.sim.tripReason = "";
      } else if (mode === "overload_16kw") {
        inst.params.current = revB ? 32.80 : 28.90;
        inst.params.temp = 82.0;
        inst.params.voltage = 388.0;
        inst.sim.nvsLatched = false;
        inst.sim.debounceSec = 0;
        inst.sim.tripReason = "";
      } else if (mode === "thermal") {
        inst.params.current = nomA;
        inst.params.temp = 104.0;
        inst.params.voltage = 380.0;
        inst.sim.debounceSec = 0;
        inst.sim.nvsLatched = true;
        inst.sim.tripReason = "PT100";
      } else if (mode === "voltage_fault") {
        inst.params.current = nomA;
        inst.params.temp = 68.4;
        inst.params.voltage = 330.0;
        inst.sim.debounceSec = 0;
        inst.sim.nvsLatched = true;
        inst.sim.tripReason = "UNDERVOLT";
      } else if (mode === "overvoltage") {
        inst.params.current = nomA;
        inst.params.temp = 68.4;
        inst.params.voltage = 408.0;
        inst.sim.debounceSec = 0;
        inst.sim.nvsLatched = true;
        inst.sim.tripReason = "OVERVOLT";
      } else if (mode === "stale_sensor") {
        inst.params.current = nomA;
        inst.params.temp = 68.4;
        inst.params.voltage = 380.0;
        inst.sim.debounceSec = 0;
        inst.sim.staleMs = 2600;
        inst.sim.nvsLatched = true;
        inst.sim.tripReason = "STALE_SENSOR";
      } else if (mode === "trip" || mode === "simtrip" || mode === "estop") {
        inst.mode = "overcurrent";
        inst.params.current = ocA;
        inst.params.voltage = 380.0;
        inst.sim.nvsLatched = true;
        inst.sim.debounceSec = 7.0;
        inst.sim.tripReason = "OVERCURRENT";
      }
    } else if (s === "pbr-pln-pdkb") {
      inst.params.lbs_closed = mode !== "outage" && mode !== "lbs_switch";
      if (mode === "pdkb_live" || mode === "k3_trafo") inst.params.lbs_closed = true;
    } else if (s === "pbr-kkn-cingkrang") {
      if (mode === "night_ldr" || mode === "night") { inst.mode = "night_ldr"; inst.params.hour = 21; inst.params.overcast = false; }
      else if (mode === "day_charge" || mode === "day") { inst.mode = "day_charge"; inst.params.hour = 12; inst.params.overcast = false; }
      else if (mode === "overcast") { inst.params.hour = 15; inst.params.overcast = true; }
    } else if (s === "pbr-plc-s71200") {
      if (mode === "auto_cycle" || mode === "run") { inst.mode = "auto_cycle"; inst.params.tank_temp = 64.5; inst.params.tank_level = 82; inst.params.i00_start = true; }
      else if (mode === "thermal_hold") { inst.params.tank_temp = 58.0; inst.params.tank_level = 80; inst.params.i00_start = true; }
      else if (mode === "low_level") { inst.params.tank_temp = 64.0; inst.params.tank_level = 38; inst.params.i00_start = true; }
      else if (mode === "wire_break") { inst.params.rev_b_plc = true; inst.params.i00_start = true; }
      else if (mode === "estop") { inst.sim.tonSec = 0; }
    } else if (s === "pbr-enterprise-sha256") {
      if (mode === "approve") inst.mode = "sod_flow";
      else if (mode === "etag") inst.mode = "etag_304";
    } else if (s === "pbr-thesis-paddy") {
      if (mode === "lte_uplink" || mode === "uplink") { inst.mode = "lte_uplink"; inst.params.lte_online = true; inst.params.pv_irrad = 80; }
      else if (mode === "soil_nb_field" || mode === "scan") { inst.mode = "soil_nb_field"; inst.params.lte_online = true; inst.params.moisture = 62; }
      else if (mode === "sd_offline") { inst.params.lte_online = false; }
      else if (mode === "solar_charge") { inst.params.lte_online = true; inst.params.pv_irrad = 100; }
    } else if (s === "pbr-java-career-map") {
      inst.sim.activePin = mode;
      inst.sim.routePlaying = false;
    } else if (s === "pbr-fire-ews") {
      if (mode === "stage0_normal" || mode === "safe") { inst.mode = "stage0_normal"; inst.params.ir_flame = false; inst.params.mq135_gas = false; inst.params.dht_temp = 26.5; }
      else if (mode === "stage1_waspada" || mode === "stage2") { inst.mode = "stage1_waspada"; inst.params.ir_flame = false; inst.params.mq135_gas = true; inst.params.dht_temp = 28.5; }
      else if (mode === "stage2_bahaya" || mode === "siren") { inst.mode = "stage2_bahaya"; inst.params.ir_flame = true; inst.params.mq135_gas = true; inst.params.dht_temp = 28.5; }
      else if (mode === "stage2_strobe3") { inst.params.ir_flame = true; inst.params.mq135_gas = true; inst.params.dht_temp = 38.0; }
    } else if (s === "pbr-hydroponic") {
      if (mode === "water_ok" || mode === "ok") { inst.mode = "water_ok"; inst.params.distance_cm = 14.0; }
      else if (mode === "water_low" || mode === "low") { inst.mode = "water_low"; inst.params.distance_cm = 24.5; }
      else if (mode === "http_mysql") { inst.params.distance_cm = 15.5; }
    } else if (s === "pbr-smart-parking") {
      if (mode === "bay_clear" || mode === "free") { inst.mode = "bay_clear"; inst.params.car_present = false; inst.params.temp_high = false; inst.params.ldr_dark = false; inst.params.shock_trig = false; }
      else if (mode === "bay_occupied" || mode === "occupied") { inst.mode = "bay_occupied"; inst.params.car_present = true; inst.params.temp_high = false; inst.params.ldr_dark = false; inst.params.shock_trig = false; }
      else if (mode === "thermal_alert" || mode === "thermal") { inst.mode = "thermal_alert"; inst.params.car_present = true; inst.params.temp_high = true; inst.params.ldr_dark = false; inst.params.shock_trig = false; }
      else if (mode === "night_lamp") { inst.params.car_present = true; inst.params.temp_high = false; inst.params.ldr_dark = true; inst.params.shock_trig = false; }
      else if (mode === "shock_alarm") { inst.params.car_present = true; inst.params.temp_high = false; inst.params.ldr_dark = false; inst.params.shock_trig = true; }
    }
  }

  function stepPhysics(inst, dt) {
    var s = inst.scene;
    var p = inst.params;
    var sim = inst.sim;
    dt = Math.max(0, Math.min(0.25, Number(dt) || 0));
    sim.elapsed += dt;

    if (s === "pbr-motor-inka") {
      var revB = Boolean(p.rev_b);
      var ratedA = revB ? 29.14 : 25.64;
      var ocTripA = revB ? 33.51 : 29.49;
      var olTripKw = revB ? 18.75 : 16.50;
      var cur = clamp(p.current, 0, 180);
      var temp = clamp(p.temp, 25, 115);
      var volt = clamp(p.voltage != null ? p.voltage : (inst.mode === "voltage_fault" ? 330.0 : (inst.mode === "overvoltage" ? 408.0 : 380.0)), 300, 430);

      if (inst.mode === "dol_inrush" && !sim.manualCurrent && !sim.nvsLatched) {
        sim.inrushClock += dt;
        cur = sim.inrushClock < 3.4
          ? ratedA + (180.0 - ratedA) * Math.exp(-sim.inrushClock * 1.15)
          : ratedA;
        p.current = Math.round(cur * 50) / 50;
      }

      var powerKw = (1.73205 * volt * cur * 0.89) / 1000.0;
      var isStale = inst.mode === "stale_sensor" || (sim.staleMs > 2500);
      var isUnderV = volt < 342.0;
      var isOverV = volt > 399.0;
      var isOverload = powerKw >= olTripKw && inst.mode !== "dol_inrush";
      var isOc = cur >= ocTripA;

      if (isStale) {
        sim.nvsLatched = true;
        sim.tripReason = "STALE_SENSOR";
      } else if (temp >= 100.0) {
        sim.nvsLatched = true;
        sim.tripReason = "PT100";
      } else if (isUnderV) {
        sim.nvsLatched = true;
        sim.tripReason = "UNDERVOLT";
      } else if (isOverV) {
        sim.nvsLatched = true;
        sim.tripReason = "OVERVOLT";
      } else if ((isOc || isOverload) && !sim.nvsLatched) {
        sim.debounceSec = Math.min(7.0, sim.debounceSec + dt);
        if (sim.debounceSec >= 7.0) {
          sim.nvsLatched = true;
          sim.tripReason = isOc ? "OVERCURRENT" : "OVERLOAD";
        }
      } else if (!sim.nvsLatched) {
        sim.debounceSec = Math.max(0, sim.debounceSec - dt * 2.5);
      }

      var standby = !sim.nvsLatched && cur <= 0.1;
      var k1Closed = !sim.nvsLatched && !standby;
      var rpm = 0;
      if (k1Closed) {
        if (cur <= ratedA) {
          rpm = Math.round(clamp(1465 - Math.max(0, (ratedA - cur) * 0.8), 1400, 1465));
        } else {
          rpm = Math.round(clamp(1465 - (cur - ratedA) * 3.2, 1280, 1465));
        }
      }
      var buzzerOn = sim.nvsLatched && ((sim.elapsed % 10.0) < 5.0);
      var lcdPage = sim.nvsLatched ? 2 : (Math.floor(sim.elapsed / 2.5) % 2);
      var statusCode = sim.nvsLatched
        ? "TRIP"
        : (isOc ? "DEBOUNCE" : (isOverload ? "WARN_OVERLOAD" : (standby ? "STANDBY" : "RUN")));
      var sigTone = sim.nvsLatched ? "err" : ((isOc || isOverload) ? "warn" : "ok");
      var nvsLatchedHint = sim.nvsLatched
        ? txt("NVS LATCHED - Click Reset", "NVS TERKUNCI - Klik Reset")
        : "";
      var activePartsM = sim.nvsLatched
        ? ["contactor_fuji_scn2", "el817_5kv_barrier", "esp32_core1_ot_led", "active_buzzer_5v", "pilot_lamps_220v"]
        : ["motor_15kw_stator", "ct_metsect5ma030_bank", "scada_lv_bay", "contactor_fuji_scn2", "lcd_16x2_display"];
      if (revB) activePartsM.push("revb_hardened_hardware");

      var motorChips = [
        { lbl: "K1 SC-N2", val: k1Closed ? txt("CLOSED", "TERTUTUP") : txt("OPEN", "TERBUKA"), tone: sim.nvsLatched ? "err" : (k1Closed ? "ok" : "muted") },
        { lbl: txt("Current", "Arus"), val: fmtNum(cur, 2) + " A" + (cur > 35 ? " (Sim)" : ""), tone: isOc ? "warn" : "ok" },
        { lbl: txt("Power / V", "Daya / V"), val: fmtNum(powerKw, 2) + " kW · " + fmtNum(volt, 0) + " V", tone: (isUnderV || isOverV) ? "err" : (isOverload ? "warn" : "ok") },
        { lbl: "PT100", val: fmtNum(temp, 1) + " \u00b0C", tone: temp >= 100.0 ? "err" : "ok" },
        { lbl: "Debounce", val: fmtNum(sim.debounceSec, 1) + " / " + fmtNum(7.0, 1) + " s", tone: sim.debounceSec > 0 ? "warn" : "muted" },
        { lbl: "NVS / RPM", val: sim.nvsLatched ? ("LOCK (" + (sim.tripReason || "TRIP") + ")") : (rpm + " RPM"), tone: sim.nvsLatched ? "err" : "ok" }
      ];
      if (sim.nvsLatched) {
        motorChips.push({ lbl: "NVS", val: nvsLatchedHint, tone: "warn" });
      }

      inst.telemetry = {
        statusCode: statusCode,
        revLayer: revB ? "rev_b" : "rev_a",
        revB: revB,
        currentA: cur,
        ratedA: ratedA,
        ocTripA: ocTripA,
        powerKw: powerKw,
        olTripKw: olTripKw,
        tempC: temp,
        voltageV: volt,
        debounceSec: sim.debounceSec,
        staleMs: isStale ? 2600 : 0,
        nvsLatched: sim.nvsLatched,
        nvsLatchedHint: nvsLatchedHint,
        tripReason: sim.tripReason,
        k1Closed: k1Closed,
        rpm: rpm,
        buzzerOn: buzzerOn,
        lcdPage: lcdPage,
        activeLayers: sim.nvsLatched ? ["safety", "control"] : ((isOc || isOverload) ? ["power", "safety", "signal"] : ["power", "control", "signal"]),
        activeParts: activePartsM,
        signalChain: {
          tone: sigTone,
          steps: [
            { lbl: "CT/PM2230/PT100", state: isStale || temp >= 100.0 ? "err" : (isOc || isOverload ? "warn" : "ok") },
            { lbl: "ESP32 Core 1 (500 ms)", state: sim.nvsLatched ? "err" : (sim.debounceSec > 0 ? "warn" : "ok") },
            { lbl: "EL817 -> K1 SC-N2", state: sim.nvsLatched ? "err" : (k1Closed ? "ok" : "muted") },
            { lbl: "3D + LCD + SVG", state: sigTone }
          ]
        },
        chips: motorChips
      };
      return;
    }

    if (s === "pbr-pln-pdkb") {
      var m2 = inst.mode || "pdkb_live";
      var closed = Boolean(p.lbs_closed) && m2 !== "outage";
      var isLbsTransfer = m2 === "lbs_switch" || (!closed && m2 !== "outage");
      var energized = m2 !== "outage";
      var isK3 = m2 === "k3_trafo";
      var statusPln = !energized ? "OUTAGE" : (isLbsTransfer ? "TRANSFER" : (isK3 ? "K3_INSPECT" : "PDKB_LIVE"));
      var loadA = clamp(p.load_current != null ? p.load_current : 120, 50, 400);
      var pf2 = clamp(p.power_factor != null ? p.power_factor : 0.90, 0.70, 1.00);
      var transferScale = isLbsTransfer ? 0.92 : 1.0;
      var rawKva = 1.73205 * 20.0 * loadA;
      var loadKva = energized ? Number((rawKva * transferScale).toFixed(0)) : 0;
      var loadKw = energized ? Number((rawKva * pf2 * transferScale).toFixed(0)) : 0;
      var loadMw = energized ? Number((loadKw / 1000.0).toFixed(2)) : 0.0;
      var sinPhi = Math.sqrt(Math.max(0, 1.0 - pf2 * pf2));
      var vDropPct = energized ? Number((((1.73205 * loadA * 3.0 * (0.32 * pf2 + 0.35 * sinPhi)) / 20000.0) * 100.0).toFixed(2)) : 0.0;
      var vDropTone = !energized ? "err" : (vDropPct >= 5.0 ? "err" : (vDropPct >= 3.0 ? "warn" : "ok"));
      var plnTone = !energized ? "err" : ((isLbsTransfer || vDropPct >= 3.0) ? "warn" : "ok");
      inst.telemetry = {
        statusCode: statusPln,
        revLayer: "field_topology",
        lbsClosed: closed,
        energized: energized,
        fcoOpen: !energized,
        voltageKv: energized ? 20.0 : 0.0,
        loadCurrentA: loadA,
        powerFactor: pf2,
        loadKva: loadKva,
        loadKw: loadKw,
        loadMw: loadMw,
        vDropPct: vDropPct,
        splnBand: "18.0-21.0 kV",
        activeLayers: !energized ? ["safety"] : (isLbsTransfer ? ["power", "control"] : ["power", "safety"]),
        activeParts: !energized
          ? ["pmt_lbs_ds_switchgear", "fco_expulsion_cutout", "ocr_gfr_relay_panel"]
          : (isK3 ? ["trafo_20kv_400v", "la_surge_arrester", "fco_expulsion_cutout", "pdkb_bucket_hotstick"]
            : ["wires_20kv_sutm", "pdkb_bypass_jumper", "pmt_lbs_ds_switchgear", "ocr_gfr_relay_panel"]),
        signalChain: {
          tone: plnTone,
          steps: [
            { lbl: "20 kV SUTM Feeder", state: energized ? "ok" : "err" },
            { lbl: "OCR/GFR Relay", state: !energized ? "err" : (isLbsTransfer ? "warn" : "ok") },
            { lbl: isLbsTransfer ? "LBS/PMT Transfer" : "PDKB Bypass", state: plnTone },
            { lbl: "3D + Relay + SVG", state: plnTone }
          ]
        },
        chips: [
          { lbl: txt("Feeder", "Penyulang"), val: fmtNum(energized ? 20.0 : 0.0, 1) + " kV · " + fmtNum(loadA, 0) + " A (" + fmtNum(loadMw, 2) + " MW Sim)", tone: energized ? "ok" : "err" },
          { lbl: txt("kVA / kW / dV", "kVA / kW / dV"), val: fmtNum(loadKva, 0) + " kVA · " + fmtNum(loadKw, 0) + " kW · -" + fmtNum(vDropPct, 2) + "% (Est.)", tone: vDropTone },
          { lbl: "LBS / PMT", val: !energized ? txt("OUTAGE IMPACT", "DAMPAK PADAM") : (isLbsTransfer ? txt("LBS/PMT TRANSFER", "TRANSFER LBS/PMT") : txt("CLOSED (PDKB)", "TERTUTUP (PDKB)")), tone: plnTone },
          { lbl: "PF / SAIDI", val: "PF " + fmtNum(pf2, 2) + " · " + txt("-53.4% SAIDI", "SAIDI -53,4%"), tone: "ok" },
          { lbl: txt("SAIFI (Win A)", "SAIFI (Jendela A)"), val: txt("-68.4% (7.15 -> 2.26)", "-68,4% (7,15 -> 2,26)"), tone: "ok" },
          { lbl: "SPLN / K3", val: txt("18-21 kV · 0 Incidents", "18-21 kV · 0 Insiden"), tone: "ok" }
        ]
      };
      return;
    }

    if (s === "pbr-kkn-cingkrang") {
      var hr = Math.round(clamp(p.hour, 0, 23));
      var ov = Boolean(p.overcast);
      var isNight = hr < 6 || hr >= 18;
      // BUG-19 fix: sync hour slider & overcast toggle back to inst.mode so active mode button always matches
      inst.mode = isNight ? "night_ldr" : (ov ? "overcast" : "day_charge");
      var sunCurve = isNight ? 0 : Math.sin(((hr - 6) / 12) * Math.PI);
      var pvPct = Math.round(sunCurve * (ov ? 35 : 100));
      var nightStep = hr >= 18 ? (hr - 18) : (hr + 6);
      var socPct = isNight
        ? Math.round(clamp(92 - nightStep * (ov ? 3.5 : 3.09), 52, 92))
        : Math.round(clamp(58 + (hr - 6) * (ov ? 1.8 : 3.45), 58, 96));
      var lampsOn = isNight;
      var runtimeLbl = ov ? txt("Shorter (overcast)", "Lebih singkat (mendung)") : txt("~11-12 h/night (~1 wk)", "~11-12 jam/malam (~1 pkn)");
      var kknTone = lampsOn ? "warn" : (ov ? "warn" : "ok");
      var zoneKey = sim.focusZone || "";
      var zoneName = zoneKey === "panggung"
        ? txt("STAGE", "PANGGUNG")
        : (zoneKey === "taman" ? txt("GARDEN", "TAMAN")
          : (zoneKey === "parkir" ? txt("PARKING", "PARKIR") : txt("ALL (6 PTS)", "SEMUA (6 TITIK)")));
      inst.telemetry = {
        statusCode: lampsOn ? "NIGHT_ON" : (ov ? "OVERCAST_CHG" : "DAY_CHG"),
        revLayer: "field_layout",
        hour: hr,
        overcast: ov,
        isNight: isNight,
        lampsOn: lampsOn,
        pvPct: pvPct,
        pvW: pvPct,
        socPct: socPct,
        focusZone: zoneKey,
        energyWhPt: 202.94,
        activeLayers: lampsOn ? ["power", "control"] : ["power", "signal"],
        activeParts: lampsOn ? ["led_lamps_all", "ldr_twilight_sensors", "ip65_battery_controllers"] : ["lamps_all", "ip65_battery_controllers", "site_base"],
        signalChain: {
          tone: kknTone,
          steps: [
            { lbl: txt("Solar PV + LDR", "PV Surya + LDR"), state: lampsOn ? "warn" : "ok" },
            { lbl: txt("Analog Controller", "Kontroler Analog"), state: "ok" },
            { lbl: txt("6x IP65 LED Points", "6 Titik LED IP65"), state: lampsOn ? "warn" : "muted" },
            { lbl: txt("3D + Site Layout", "3D + Peta Lokasi"), state: kknTone }
          ]
        },
        chips: [
          { lbl: txt("Time", "Waktu"), val: String(hr).padStart(2, "0") + ":00 WIB · SOC " + socPct + "%", tone: socPct < 65 ? "warn" : "ok" },
          { lbl: txt("PV / Yield", "PV / Hasil"), val: pvPct + "% · " + fmtNum(202.94, 2) + " Wh/pt (Sim)", tone: pvPct > 30 ? "ok" : "muted" },
          { lbl: "6 LED (LDR)", val: lampsOn ? txt("ON (6/6)", "NYALA (6/6)") : txt("OFF (Charge)", "MATI (Isi)"), tone: lampsOn ? "warn" : "ok" },
          { lbl: txt("Zone", "Zona"), val: zoneName, tone: zoneKey ? "ok" : "muted" },
          { lbl: txt("Runtime", "Durasi"), val: runtimeLbl, tone: ov ? "warn" : "ok" }
        ]
      };
      return;
    }

    if (s === "pbr-plc-s71200") {
      var tC = clamp(p.tank_temp, 20, 75);
      var lvl = clamp(p.tank_level, 0, 100);
      var iStopNC = inst.mode !== "estop";
      var iStartPB = p.i00_start !== false;
      var revBPlc = Boolean(p.rev_b_plc);
      var wireBreak = revBPlc && inst.mode === "wire_break";
      var statRunLatch = iStopNC && iStartPB && !wireBreak;

      var lowLvl;
      var qHeater;
      var qRefill;
      if (!revBPlc) {
        // Exact as-built FB_MilkFillingLine.scl:59-65 parity
        lowLvl = lvl < 50.0;
        qHeater = statRunLatch && tC < 63.0;
        qRefill = statRunLatch && lowLvl;
      } else {
        // Rev B Proposed: 63.0/65.0 C thermal deadband + 50.0/55.0 L level deadband + dry-run cutoff (<15 L)
        if (lvl < 50.0) sim.plcRefillLatch = true;
        else if (lvl >= 55.0) sim.plcRefillLatch = false;
        lowLvl = lvl < 50.0 || Boolean(sim.plcRefillLatch && lvl < 55.0);

        if (tC < 63.0) sim.plcHeatLatch = true;
        else if (tC >= 65.0) sim.plcHeatLatch = false;
        qHeater = statRunLatch && Boolean(sim.plcHeatLatch) && lvl >= 15.0;
        qRefill = statRunLatch && lowLvl;
      }

      var pasteurizeHold = revBPlc && statRunLatch && tC < 63.0;
      var qAlarm = (!iStopNC) || lowLvl || wireBreak;
      // As-built does NOT inhibit conveyor/fill on low level; Rev B DOES inhibit on low level / pasteurize hold / wire-break
      var canRun = revBPlc ? (statRunLatch && !lowLvl && !pasteurizeHold) : statRunLatch;

      if (!canRun) {
        sim.filling = false;
        sim.tonSec = 0;
      } else if (sim.filling) {
        sim.tonSec = Math.min(5.0, sim.tonSec + dt);
        if (sim.tonSec >= 5.0) {
          sim.filling = false;
          sim.tonSec = 0;
          sim.bottleFilled = true;
          sim.bottleX = 0.08;
        }
      } else {
        sim.bottleX += dt * 0.72;
        if (!sim.bottleFilled && sim.bottleX >= -0.02 && sim.bottleX <= 0.10) {
          sim.bottleX = 0.0;
          sim.filling = true;
          sim.tonSec = 0;
        }
        if (sim.bottleX > 1.75) {
          sim.bottleX = -1.65;
          sim.bottleFilled = false;
        }
      }

      var i02Sensor = Math.abs(sim.bottleX) < 0.08;
      var qFillValve = Boolean(canRun && sim.filling);
      // Hard invariant from FB_MilkFillingLine.scl: strict mutual exclusion Q0.0 AND Q0.1 == FALSE
      var qConveyor = Boolean(canRun && !qFillValve);
      var mutexSafe = !(qConveyor && qFillValve);
      var fillFrac = sim.bottleFilled ? 1.0 : (qFillValve ? (0.12 + (sim.tonSec / 5.0) * 0.88) : 0.12);
      var iw64Raw = wireBreak ? 0 : Math.round(clamp((tC / 100.0) * 27648, 0, 27648));
      var iw66Raw = wireBreak ? 0 : Math.round(clamp((lvl / 100.0) * 27648, 0, 27648));
      var statusPlc = !iStopNC ? "ESTOP" : (wireBreak ? "WIRE_BREAK" : (lowLvl ? "LOW_LEVEL" : (pasteurizeHold ? "PASTEURIZE_HOLD" : (qFillValve ? "FILLING" : (canRun ? "CONVEYING" : "STOPPED")))));
      var plcTone = (!iStopNC || wireBreak) ? "err" : ((lowLvl || pasteurizeHold) ? "warn" : "ok");

      inst.telemetry = {
        statusCode: statusPlc,
        revLayer: revBPlc ? "rev_b" : "as_built",
        revB: revBPlc,
        wireBreak: wireBreak,
        iStartPB: iStartPB,
        iStopNC: iStopNC,
        i02Sensor: i02Sensor,
        qConveyor: qConveyor,
        qFillValve: qFillValve,
        qHeater: qHeater,
        qAlarm: qAlarm,
        qRefill: qRefill,
        pasteurizeHold: pasteurizeHold,
        mutexSafe: mutexSafe,
        tonSec: sim.tonSec,
        bottleX: sim.bottleX,
        fillFrac: fillFrac,
        tankTempC: tC,
        tankLevelL: lvl,
        iw64Raw: iw64Raw,
        iw66Raw: iw66Raw,
        activeLayers: !iStopNC || wireBreak ? ["safety"] : (qFillValve ? ["control", "signal"] : ["power", "control", "signal"]),
        activeParts: !iStopNC ? ["estop_i01_iso13850", "plc_s71200_rack", "stack_light_q05"]
          : ((lowLvl || pasteurizeHold || wireBreak) ? ["tank_thermal_level_loop", "copper_heater_coil_q04", "refill_solenoid_q06", "ktp400_basic_hmi"]
            : (qFillValve ? ["nozzle_q01_filling_solenoid", "sensor_i02_photoelectric", "plc_s71200_rack", "ktp400_basic_hmi"]
              : ["conveyor_drive_q00", "plc_s71200_rack", "ktp400_basic_hmi"])),
        signalChain: {
          tone: plcTone,
          steps: [
            { lbl: "%I0.1/%I0.2/%IW64-66", state: (!iStopNC || wireBreak) ? "err" : (lowLvl ? "warn" : "ok") },
            { lbl: "CPU 1214C OB1", state: !iStopNC ? "err" : "ok" },
            { lbl: qFillValve ? "%Q0.1 Fill Valve" : "%Q0.0/%Q0.4/%Q0.6", state: plcTone },
            { lbl: "3D + KTP400 + SVG", state: plcTone }
          ]
        },
        chips: [
          { lbl: "%I0.1 NC", val: iStopNC ? (revBPlc ? "1 (Cat.3 PLd)" : "1 (OK)") : "0 (STOP)", tone: iStopNC ? "ok" : "err" },
          { lbl: "%Q0.0 / %Q0.1", val: (qConveyor ? "CONV=1" : "CONV=0") + " · " + (qFillValve ? ("FILL " + fmtNum(sim.tonSec, 1) + " s") : "FILL=0"), tone: qFillValve ? "warn" : (qConveyor ? "ok" : "muted") },
          { lbl: "%IW64 / %Q0.4", val: wireBreak ? txt("< 3.6 mA FAULT", "GANGGUAN < 3,6 mA") : (iw64Raw + " (" + fmtNum(tC, 1) + " \u00b0C · H=" + (qHeater ? "1" : "0") + ")"), tone: wireBreak ? "err" : (qHeater ? "warn" : "ok") },
          { lbl: "%IW66 / %Q0.6", val: iw66Raw + " (" + fmtNum(lvl, 0) + " L · R=" + (qRefill ? "1" : "0") + ")", tone: lowLvl ? "err" : "ok" },
          { lbl: "Mutex", val: mutexSafe ? "Q0.0&Q0.1=0" : "ERR", tone: mutexSafe ? "ok" : "err" }
        ]
      };
      return;
    }

    if (s === "pbr-enterprise-sha256") {
      var activeDiv = (Math.floor(sim.elapsed * 1.2) % 6) + 1;
      var m5 = inst.mode || "sod_flow";
      var revBKms = Boolean(p.rev_b_kms);
      var httpCode = m5 === "sod_403" ? "HTTP 403 SoD"
        : (m5 === "occ_409" ? "HTTP 409 OCC"
        : (m5 === "lock_422" ? "HTTP 422 LOCK"
        : (m5 === "etag_304" ? "HTTP 304 ETag" : "HTTP 200 SoD")));
      var incoterms = ["EXW", "FCA", "FOB", "CIF", "DAP", "DDP"][(activeDiv - 1) % 6];
      var note5 = m5 === "sod_403" ? txt("Cross-division SoD blocked", "Pelanggaran SoD diblokir")
        : (m5 === "occ_409" ? txt("Stale write blocked", "Tulis usang ditolak")
        : (m5 === "lock_422" ? (revBKms ? txt("KMS HMAC + WORM anchored", "KMS HMAC + Jangkar WORM") : txt("SHA-256 6-field sealed", "Segel 6-field SHA-256"))
        : (m5 === "etag_304" ? txt("-85% payload", "-85% payload") : ("Div " + activeDiv + "/6 · " + incoterms))));
      var vTone = (m5 === "lock_422" || m5 === "sod_403") ? "err" : (m5 === "occ_409" ? "warn" : "ok");
      inst.telemetry = {
        statusCode: m5.toUpperCase(),
        revLayer: revBKms ? "rev_b" : "as_built",
        revB: revBKms,
        activeDiv: activeDiv,
        incoterms: incoterms,
        httpCode: httpCode,
        activeLayers: (m5 === "lock_422" || m5 === "occ_409" || m5 === "sod_403") ? ["safety", "control"] : ["control", "signal"],
        activeParts: m5 === "occ_409" ? ["occ_409_guard_gate", "sha256_audit_vault"]
          : (m5 === "lock_422" ? ["approved_422_lock_clamp", "sha256_hash_core_revb", "sha256_audit_vault"]
            : (m5 === "etag_304" ? ["http_304_etag_ring", "sha256_audit_vault"] : ["sha256_audit_vault", "sod_div_engineering", "sod_div_procurement", "sod_div_finance"])),
        signalChain: {
          tone: vTone,
          steps: [
            { lbl: "6-Div RBAC Req", state: m5 === "sod_403" ? "err" : "ok" },
            { lbl: "OCC/SoD Policy", state: (m5 === "occ_409" || m5 === "sod_403") ? "warn" : "ok" },
            { lbl: revBKms ? "KMS HMAC + WORM" : "SHA-256 Ledger", state: m5 === "lock_422" ? "err" : "ok" },
            { lbl: "3D + Ledger + SVG", state: vTone }
          ]
        },
        chips: [
          { lbl: "HTTP", val: httpCode, tone: vTone },
          { lbl: txt("State", "Status"), val: note5, tone: vTone === "err" ? "err" : "ok" },
          { lbl: "Incoterms", val: incoterms + " · 6-Field Hash", tone: "ok" },
          { lbl: txt("Tests", "Tes"), val: txt("394 (> 6,255 asserts)", "394 (> 6.255 asersi)"), tone: "ok" },
          { lbl: txt("Scope", "Lingkup"), val: txt("Anonymized NDA-Safe", "Anonim Aman NDA"), tone: "muted" }
        ]
      };
      return;
    }

    if (s === "pbr-thesis-paddy") {
      var moist = clamp(p.moisture, 0, 100);
      var pv = clamp(p.pv_irrad, 0, 100);
      var lte = Boolean(p.lte_online);
      var revBCap = Boolean(p.rev_b_cap);
      // Deployed Arduino UNO Q10 Naive Bayes uses NB_NUM_CLASSES=2 (56 B RAM): Sangat Subur vs Kurang Subur
      var nbFertile = moist >= 45 && moist <= 80;
      var nbClass = nbFertile ? "Tanah Sangat Subur (Q10)" : "Tanah Kurang Subur (Q10)";
      var pvV = 17.36 + (pv / 100) * (21.41 - 17.36);
      var slaV = 11.56 + (pv / 100) * (12.60 - 11.56);
      var pTone = !lte ? "warn" : (pv < 25 ? "warn" : "ok");
      inst.telemetry = {
        statusCode: lte ? "LTE_ONLINE" : "SD_OFFLINE",
        revLayer: revBCap ? "rev_b" : "as_built",
        revB: revBCap,
        moisture: moist,
        pvIrrad: pv,
        pvV: pvV,
        lteOnline: lte,
        slaV: slaV,
        nbClass: nbClass,
        nbFertile: nbFertile,
        activeLayers: lte ? ["power", "signal"] : ["power", "control"],
        activeParts: lte ? ["sim7000e_rf_uplink", "fc28_tcs3200_soil_pod", "pwm_scc_xl4015_rail"]
          : ["microsd_spi_logger", "fc28_tcs3200_soil_pod", "pwm_scc_xl4015_rail"],
        signalChain: {
          tone: pTone,
          steps: [
            { lbl: revBCap ? "Capacitive+TCS3200" : "FC-28+TCS3200", state: "ok" },
            { lbl: "UNO Q10 NB (Sim 56 B)", state: nbFertile ? "ok" : "warn" },
            { lbl: lte ? "SIM7000E 4G LTE" : "MicroSD SPI (30 s)", state: lte ? "ok" : "warn" },
            { lbl: "3D + Dual-Rail + SVG", state: pTone }
          ]
        },
        chips: [
          { lbl: "UNO Q10 (2-Cls)", val: fmtNum(moist, 0) + "% · " + nbClass, tone: nbFertile ? "ok" : "warn" },
          { lbl: "PV -> SLA -> 5 V", val: fmtNum(pvV, 2) + " V -> " + fmtNum(slaV, 2) + " V -> 5" + (isIdLang() ? ",0" : ".0") + " V", tone: pv >= 25 ? "ok" : "warn" },
          { lbl: txt("Link", "Tautan"), val: lte ? "SIM7000E 4G LTE" : txt("MicroSD SPI (30 s Failover)", "MicroSD SPI (Cadangan 30 s)"), tone: lte ? "ok" : "warn" },
          { lbl: txt("FC-28 Acc", "Akurasi FC-28"), val: txt("93.34% (n=50)", "93,34% (n=50)"), tone: "ok" }
        ]
      };
      return;
    }

    if (s === "pbr-java-career-map") {
      // Verified chronological order: 2018 Malang -> 2021 UII -> Oct-Nov 2024 PLN -> Jan-Feb 2025 KKN -> Aug 2026 INKA
      var order = ["malang", "uii", "pln", "kkn", "inka"];
      if (sim.routePlaying) {
        sim.routeClock += dt;
        if (sim.routeClock >= 2.6) {
          sim.routeClock = 0;
          var nextIdx = (order.indexOf(sim.activePin || "inka") + 1) % order.length;
          sim.activePin = order[nextIdx];
          inst.mode = sim.activePin;
        }
      }
      var pin = sim.activePin || inst.mode || "inka";
      var stopMeta = {
        malang: { en: "SMK Telkom Malang (2018-2021 · UKK SRK/479)", id: "SMK Telkom Malang (2018-2021 · UKK SRK/479)", az: 112 },
        uii: { en: "UII Yogyakarta (2021-2025 · B.Eng. IABEE · GPA 3.20 · TOEFL 590)", id: "UII Yogyakarta (2021-2025 · S.T. IABEE · IPK 3,20 · TOEFL 590)", az: 245 },
        pln: { en: "PT PLN Sukoharjo (Oct-Nov 2024 · 20 kV PDKB · SAIDI -53.4% · 0 K3)", id: "PT PLN Sukoharjo (Okt-Nov 2024 · PDKB 20 kV · SAIDI -53,4% · 0 K3)", az: 28 },
        kkn: { en: "KKN RTH Cingkrang (Jan-Feb 2025 · 6 Solar LED · JUPAMU DOI)", id: "KKN RTH Cingkrang (Jan-Feb 2025 · 6 PJU LED Surya · DOI JUPAMU)", az: 168 },
        inka: { en: "PT INKA Madiun (Aug 2026 - Present · 15 kW SCADA + 394-Test API)", id: "PT INKA Madiun (Agu 2026 - Kini · SCADA 15 kW + API 394 Tes)", az: 78 }
      }[pin] || { en: "PT INKA Madiun", id: "PT INKA Madiun", az: 78 };
      inst.telemetry = {
        statusCode: pin.toUpperCase(),
        revLayer: "career_milestone",
        activePin: pin,
        azimuthDeg: stopMeta.az,
        routePlaying: Boolean(sim.routePlaying),
        activeLayers: ["signal"],
        activeParts: ["beacon_" + pin, "route_conduit_network", "compass_rose_azimuth"],
        signalChain: {
          tone: "ok",
          steps: [
            { lbl: "2018 Malang", state: pin === "malang" ? "warn" : "ok" },
            { lbl: "2021 UII -> 2024 PLN", state: (pin === "uii" || pin === "pln") ? "warn" : "ok" },
            { lbl: "2025 KKN -> 2026 INKA", state: (pin === "kkn" || pin === "inka") ? "warn" : "ok" },
            { lbl: txt("3D Relief + Azimuth", "Relief 3D + Azimut"), state: "ok" }
          ]
        },
        chips: [
          { lbl: txt("Site", "Lokasi"), val: pin.toUpperCase(), tone: "ok" },
          { lbl: txt("Record", "Rekam Jejak"), val: txt(stopMeta.en, stopMeta.id), tone: "ok" },
          { lbl: txt("Tour", "Rute"), val: sim.routePlaying ? txt("Playing", "Berjalan") : txt("Manual", "Manual"), tone: sim.routePlaying ? "warn" : "muted" }
        ]
      };
      return;
    }

    if (s === "pbr-fire-ews") {
      var fIr = Boolean(p.ir_flame);
      var fGas = Boolean(p.mq135_gas);
      var fTemp = clamp(p.dht_temp, 22, 55);
      var revBAdc = Boolean(p.rev_b_adc);
      var fHot = fTemp >= 30.0;
      var votes = (fIr ? 1 : 0) + (fGas ? 1 : 0) + (fHot ? 1 : 0);
      var stage = votes >= 2 ? 2 : (votes === 1 ? 1 : 0);
      var derivedMode = votes === 3 ? "stage2_strobe3" : (stage === 2 ? "stage2_bahaya" : (stage === 1 ? "stage1_waspada" : "stage0_normal"));
      inst.mode = derivedMode;
      var irAdc = fIr ? 840 : 3820;
      var mqAdc = fGas ? 2640 : 620;
      var mqPinV = revBAdc ? 3.21 : 4.55;
      var buzzerActive = votes >= 2;
      var stageTxt = votes === 3
        ? "STAGE 2 BAHAYA (3/3 STROBE)"
        : (stage === 2 ? "STAGE 2 BAHAYA" : (stage === 1 ? "STAGE 1 WASPADA" : "STAGE 0 NORMAL"));
      var bzTxt = votes === 3
        ? txt("1 kHz STROBE (G23)", "1 kHz STROBO (G23)")
        : (stage === 2 ? txt("500 ms PULSE (G23)", "PULSA 500 ms (G23)") : (stage === 1 ? txt("SILENT (1/3 WASPADA)", "SENYAP (1/3 WASPADA)") : txt("OFF", "MATI")));
      var oledLine = "SSD1306 | " + stageTxt + " | V:" + votes + "/3 T:" + fmtNum(fTemp, 1) + " \u00b0C | BZ:" + bzTxt;
      var fTone = stage === 2 ? "err" : (stage === 1 ? "warn" : "ok");
      inst.telemetry = {
        statusCode: derivedMode.toUpperCase(),
        revLayer: revBAdc ? "rev_b" : "as_built",
        revB: revBAdc,
        votes: votes,
        stage: stage,
        irFlame: fIr,
        mqGas: fGas,
        irAdc: irAdc,
        mqAdc: mqAdc,
        mqPinV: mqPinV,
        buzzerOn: buzzerActive,
        dhtTemp: fTemp,
        oledText: oledLine,
        activeLayers: stage === 2 ? ["safety", "signal"] : (stage === 1 ? ["signal", "control"] : ["signal"]),
        activeParts: stage === 2 ? ["active_piezo_buzzer", "led_stage2_bahaya", "esp32_oled_revb_pcb", "ir_flame_sensor_g34"]
          : (stage === 1 ? ["led_stage1_waspada", "mq135_gas_sensor_g32", "esp32_oled_revb_pcb"] : ["led_stage0_normal", "sensor_fusion_cluster"]),
        signalChain: {
          tone: fTone,
          steps: [
            { lbl: "IR/MQ-135/DHT11", state: fTone },
            { lbl: revBAdc ? "10k/18k <= 3.3 V" : "ESP32 12-bit ADC", state: revBAdc ? "ok" : (fGas ? "warn" : "ok") },
            { lbl: "2-of-3 Voting + G23", state: fTone },
            { lbl: "3D + SSD1306 + SVG", state: fTone }
          ]
        },
        chips: [
          { lbl: "Voting", val: votes + "/3 (" + stageTxt + ")", tone: fTone },
          { lbl: "12-bit ADC", val: "IR:" + irAdc + " · MQ:" + mqAdc, tone: fTone },
          { lbl: "GPIO 23", val: bzTxt, tone: stage === 2 ? "err" : (stage === 1 ? "warn" : "muted") },
          { lbl: "MQ Pin V", val: fmtNum(mqPinV, 2) + " V (" + (revBAdc ? "Rev B <= 3.3 V" : "As-Built") + ")", tone: revBAdc ? "ok" : "warn" }
        ]
      };
      return;
    }

    if (s === "pbr-hydroponic") {
      var dist = clamp(p.distance_cm, 5, 35);
      var airT = clamp(p.air_temp, 18, 40);
      var revB = Boolean(p.rev_b_cutoff);
      var cSound = 331.3 + 0.606 * airT;
      var driftCm = ((cSound / 343.0) - 1.0) * dist;
      var isLow;
      if (revB) {
        // Rev B hysteresis 20.0 / 18.0 cm + 5-sample median
        if (dist >= 20.0) sim.hydroLowLatch = true;
        else if (dist <= 18.0) sim.hydroLowLatch = false;
        isLow = Boolean(sim.hydroLowLatch) || dist >= 20.0;
      } else {
        sim.hydroLowLatch = false;
        isLow = dist >= 20.0;
      }
      var pumpRunning = !(revB && isLow);
      var fillRatio = clamp((35.0 - dist) / 30.0, 0.12, 1.0);
      if (inst.mode !== "http_mysql") {
        inst.mode = isLow ? "water_low" : "water_ok";
      }
      var hTone = isLow ? "err" : "ok";
      inst.telemetry = {
        statusCode: isLow ? "WATER_LOW" : (inst.mode === "http_mysql" ? "HTTP_MYSQL" : "WATER_OK"),
        revLayer: revB ? "rev_b" : "as_built",
        revB: revB,
        distanceCm: dist,
        airTempC: airT,
        cSoundMs: cSound,
        driftCm: driftCm,
        isLow: isLow,
        revBCutoff: revB,
        pumpRunning: pumpRunning,
        fillRatio: fillRatio,
        activeLayers: isLow ? ["safety", "signal"] : ["signal", "control"],
        activeParts: isLow ? ["hcsr04_sonar_cone", "led2_water_low", "revb_echo_divider_relay", "submersible_pump_riser"]
          : ["hcsr04_sonar_cone", "led1_water_ok", "esp32_telemetry_controller", "nft_6cup_channels"],
        signalChain: {
          tone: hTone,
          steps: [
            { lbl: "HC-SR04 + DHT22", state: isLow ? "err" : "ok" },
            { lbl: revB ? "1k/2k + Median-5" : "ESP32 Prepared-SQL", state: "ok" },
            { lbl: pumpRunning ? txt("NFT Pump ON", "Pompa NFT NYALA") : txt("Rev B Cutoff OFF", "Cutoff Rev B MATI"), state: pumpRunning ? "ok" : "warn" },
            { lbl: "3D + MySQL + SVG", state: hTone }
          ]
        },
        chips: [
          { lbl: "HC-SR04", val: fmtNum(dist, 1) + " cm (" + txt("drift ", "geser ") + fmtNum(driftCm, 2) + " cm)", tone: isLow ? "err" : "ok" },
          { lbl: "LED (G12/G14)", val: isLow ? "LED2 KURANG (G14)" : "LED1 CUKUP (G12)", tone: isLow ? "err" : "ok" },
          { lbl: "DHT22 / c", val: fmtNum(airT, 1) + " \u00b0C · " + fmtNum(cSound, 1) + " m/s", tone: "ok" },
          { lbl: txt("Revision", "Revisi"), val: revB ? (pumpRunning ? txt("Rev B 1k/2k Armed", "Rev B 1k/2k Siaga") : txt("Rev B Cutoff: PUMP OFF", "Rev B Cutoff: POMPA MATI")) : txt("As-Built Monitoring Only", "Monitoring As-Built Saja"), tone: revB && !pumpRunning ? "warn" : "muted" }
        ]
      };
      return;
    }

    if (s === "pbr-smart-parking") {
      var occ = Boolean(p.car_present);
      var hot = Boolean(p.temp_high);
      var dark = Boolean(p.ldr_dark);
      var shock = Boolean(p.shock_trig);
      var revBUart = Boolean(p.rev_b_uart);
      var tcrtAdc = occ ? 420 : 940;
      var ldrRaw = dark ? (revBUart ? 999 : 1023) : 280;
      // Firmware smart-parking-arduino-uno.ino:60,78,92,106 exact offsets (+1000, +2000, +200, +300)
      var v0Frame = 1000 + ldrRaw;
      var v1Frame = 2000 + tcrtAdc;
      var v2Frame = 200 + (hot ? 35 : 27);
      var v3Frame = 300 + (shock ? 1 : 0);
      var ldrCollision = !revBUart && v0Frame >= 2000;

      inst.mode = shock ? "shock_alarm" : (hot ? "thermal_alert" : (dark ? "night_lamp" : (occ ? "bay_occupied" : "bay_clear")));
      var spTone = shock ? "err" : ((hot || ldrCollision) ? "warn" : "ok");
      inst.telemetry = {
        statusCode: inst.mode.toUpperCase(),
        revLayer: revBUart ? "rev_b" : "as_built",
        revB: revBUart,
        carPresent: occ,
        tempHigh: hot,
        ldrDark: dark,
        shockTrig: shock,
        tcrtAdc: tcrtAdc,
        uartFrames: { v0: v0Frame, v1: v1Frame, v2: v2Frame, v3: v3Frame, collision: ldrCollision },
        activeLayers: shock || hot ? ["safety", "signal"] : ["control", "signal"],
        activeParts: shock ? ["sw420_vibration_d7", "led_shock_warn_d11", "d12_piezo_buzzer", "revb_uart_level_shifter"]
          : (hot ? ["dht22_thermal_d6", "led_thermal_warn_d8", "dual_mcu_enclosure"]
            : (dark ? ["ldr_streetlight_d9", "dual_mcu_enclosure"] : ["tcrt5000_floor_pod_a1", "led_bay_occupied_d10", "revb_uart_level_shifter", "dual_mcu_enclosure"])),
        signalChain: {
          tone: spTone,
          steps: [
            { lbl: "TCRT/LDR/DHT/SW-420", state: spTone },
            { lbl: "UNO 4-Ch Offset", state: ldrCollision ? "warn" : "ok" },
            { lbl: revBUart ? txt("1k/2k UART 9,600", "1k/2k UART 9.600") : txt("UART 9,600 bps", "UART 9.600 bps"), state: ldrCollision ? "warn" : "ok" },
            { lbl: txt("4 LEDs + D12 Buzzer", "4 LED + Buzzer D12"), state: spTone }
          ]
        },
        chips: [
          { lbl: "TCRT5000 A1->D10", val: occ ? (tcrtAdc + " <= 850 (" + txt("OCC", "TERISI") + ")") : (tcrtAdc + " > 850 (" + txt("CLEAR", "KOSONG") + ")"), tone: occ ? "warn" : "ok" },
          { lbl: "UART V0..V3", val: "V0:" + v0Frame + (ldrCollision ? " (V1 COLLIDE!)" : "") + " · V1:" + v1Frame + " · V2:" + v2Frame + " · V3:" + v3Frame, tone: ldrCollision ? "warn" : "ok" },
          { lbl: "LDR D9 / DHT D8", val: (dark ? txt("LAMP ON", "LAMPU NYALA") : txt("LAMP OFF", "LAMPU MATI")) + " · " + (hot ? ">= 32 \u00b0C" : "OK"), tone: hot ? "warn" : "ok" },
          { lbl: "SW-420 D11/D12", val: shock ? txt("LED+BUZZER ALARM", "ALARM LED+BUZZER") : txt("QUIET", "SENYAP"), tone: shock ? "err" : "muted" },
          { lbl: txt("Barrier", "Palang"), val: txt("Static (Non-Actuated)", "Statis (Non-Aktuator)"), tone: "muted" }
        ]
      };
    }
  }

  function emitState(inst, userInitiated) {
    try {
      window.dispatchEvent(new CustomEvent("obp:3d-sim-state", {
        detail: {
          slotId: inst.slotId,
          scene: inst.scene,
          rawScene: inst.rawScene,
          mode: inst.mode,
          userInitiated: Boolean(userInitiated),
          revLayer: (inst.telemetry && inst.telemetry.revLayer) || "as_built",
          params: Object.assign({}, inst.params),
          telemetry: inst.telemetry,
          signalChain: (inst.telemetry && inst.telemetry.signalChain) || null
        }
      }));
    } catch (_e) {}
  }

  function renderHud(inst) {
    var hud = inst.hudEl;
    if (!hud || !inst.telemetry || !inst.telemetry.chips) return;
    var isCompact = inst.deckEl && inst.deckEl.getAttribute("data-sim-compact") === "1";
    var list = isCompact ? inst.telemetry.chips.slice(0, 4) : inst.telemetry.chips;
    var existing = hud.children;
    if (existing.length !== list.length) {
      while (hud.firstChild) hud.removeChild(hud.firstChild);
      list.forEach(function (ch) {
        var tone = ch.tone || "muted";
        var pill = document.createElement("span");
        pill.className = "sim-hud-chip is-" + tone;
        var sym = document.createElement("span");
        sym.className = "sim-hud-sym";
        sym.setAttribute("aria-hidden", "true");
        sym.textContent = TONE_SYM[tone] || TONE_SYM.muted;
        var k = document.createElement("span");
        k.className = "sim-hud-k";
        k.textContent = ch.lbl;
        var v = document.createElement("strong");
        v.className = "sim-hud-v mono";
        v.textContent = ch.val;
        pill.appendChild(sym);
        pill.appendChild(k);
        pill.appendChild(v);
        hud.appendChild(pill);
      });
    } else {
      for (var i = 0; i < list.length; i += 1) {
        var ch2 = list[i];
        var tone2 = ch2.tone || "muted";
        var pill2 = existing[i];
        var wantCls = "sim-hud-chip is-" + tone2;
        if (pill2.className !== wantCls) pill2.className = wantCls;
        var symEl = pill2.children[0];
        var kEl = pill2.children[1];
        var vEl = pill2.children[2];
        var wantSym = TONE_SYM[tone2] || TONE_SYM.muted;
        if (symEl && symEl.textContent !== wantSym) symEl.textContent = wantSym;
        if (kEl && kEl.textContent !== ch2.lbl) kEl.textContent = ch2.lbl;
        if (vEl && vEl.textContent !== ch2.val) vEl.textContent = ch2.val;
      }
    }

    // Update ISO 23247 4-domain Signal-Chain Trace strip
    var chainEl = inst.chainEl;
    var sc = inst.telemetry && inst.telemetry.signalChain;
    if (chainEl && sc && Array.isArray(sc.steps)) {
      if (chainEl.children.length !== sc.steps.length) {
        while (chainEl.firstChild) chainEl.removeChild(chainEl.firstChild);
        sc.steps.forEach(function (st) {
          var stepNode = document.createElement("span");
          stepNode.className = "sim-chain-step is-" + (st.state || "muted");
          stepNode.textContent = st.lbl;
          chainEl.appendChild(stepNode);
        });
      } else {
        for (var j = 0; j < sc.steps.length; j += 1) {
          var st2 = sc.steps[j];
          var sn = chainEl.children[j];
          var wantS = "sim-chain-step is-" + (st2.state || "muted");
          if (sn.className !== wantS) sn.className = wantS;
          if (sn.textContent !== st2.lbl) sn.textContent = st2.lbl;
        }
      }
    }

    var statusNow = String(inst.telemetry.statusCode || "");
    if (inst.announceEl && statusNow && statusNow !== inst.lastAnnouncedStatus) {
      inst.lastAnnouncedStatus = statusNow;
      var firstChip = list[0];
      inst.announceEl.textContent = firstChip ? (statusNow + ": " + firstChip.lbl + " " + firstChip.val) : statusNow;
    }
  }

  function syncDeckUi(inst) {
    var deck = inst.deckEl;
    if (!deck) return;
    deck.querySelectorAll("[data-sim-mode]").forEach(function (b) {
      var on = b.getAttribute("data-sim-mode") === inst.mode;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
    var spec = MODEL_SPECS[inst.scene];
    if (!spec) return;
    spec.sliders.forEach(function (sl) {
      var inp = deck.querySelector('input[data-sim-slider="' + sl.key + '"]');
      var out = deck.querySelector('[data-sim-slider-val="' + sl.key + '"]');
      var val = inst.params[sl.key];
      var formatted = fmtNum(val, sl.dec) + (sl.unit.charAt(0) === ":" ? sl.unit : (" " + sl.unit));
      if (inp) {
        if (document.activeElement !== inp) inp.value = String(val);
        inp.setAttribute("aria-valuetext", formatted);
      }
      if (out) out.textContent = formatted;
    });
    spec.toggles.forEach(function (tg) {
      var cb = deck.querySelector('input[data-sim-toggle="' + tg.key + '"]');
      if (cb) cb.checked = Boolean(inst.params[tg.key]);
    });
    if (inst.scene === "pbr-motor-inka") {
      var resetBtn = deck.querySelector('[data-sim-action="reset_nvs_latch"]');
      if (resetBtn) {
        var isLatched = Boolean(inst.sim.nvsLatched);
        resetBtn.classList.toggle("is-active", isLatched);
        resetBtn.setAttribute("aria-pressed", isLatched ? "true" : "false");
      }
    }
    if (inst.scene === "pbr-kkn-cingkrang") {
      var fz = inst.sim.focusZone || "";
      ["panggung", "taman", "parkir"].forEach(function (zk) {
        var zb = deck.querySelector('[data-sim-action="focus_' + zk + '"]');
        if (zb) {
          var on = fz === zk;
          zb.classList.toggle("is-active", on);
          zb.setAttribute("aria-pressed", on ? "true" : "false");
        }
      });
    }
    renderHud(inst);
  }

  function buildDeck(inst) {
    var deck = inst.deckEl;
    var spec = MODEL_SPECS[inst.scene];
    if (!deck || !spec) return;
    while (deck.firstChild) deck.removeChild(deck.firstChild);

    var isCompact = deck.getAttribute("data-sim-compact") === "1";

    if (!isCompact) {
      var head = document.createElement("div");
      head.className = "sim-deck-head";
      var title = document.createElement("span");
      title.className = "sim-deck-title mono";
      title.textContent = txt("LIVE MACHINE CONTROLS & TELEMETRY", "KONTROL SIMULASI ALAT NYATA & TELEMETRI");
      head.appendChild(title);

      var wakeBtn = document.createElement("button");
      wakeBtn.type = "button";
      wakeBtn.className = "webgl-ctrl-btn sim-wake-3d-btn";
      wakeBtn.setAttribute("data-pbr-wake-3d", inst.slotId);
      wakeBtn.textContent = txt("Activate 3D WebGL", "Aktifkan 3D WebGL");
      wakeBtn.addEventListener("click", function () {
        if (document.documentElement.getAttribute("data-3d-mode") === "eco") {
          document.documentElement.setAttribute("data-3d-mode", "full");
          try { window.dispatchEvent(new CustomEvent("obp:3dmode", { detail: { mode: "full" } })); } catch (_e) {}
        }
        if (window.OBP3D_PBR && typeof window.OBP3D_PBR.loadSlotById === "function") {
          window.OBP3D_PBR.loadSlotById(inst.slotId);
        }
      });
      head.appendChild(wakeBtn);
      deck.appendChild(head);
    }

    if (spec.modes.length) {
      var modeRow = document.createElement("div");
      modeRow.className = "sim-mode-row";
      modeRow.setAttribute("role", "group");
      modeRow.setAttribute("aria-label", txt("Operating modes", "Mode operasi alat"));
      var modeList = isCompact ? spec.modes.slice(0, 4) : spec.modes;
      modeList.forEach(function (m) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "webgl-ctrl-btn sim-mode-btn";
        btn.setAttribute("data-sim-mode", m.id);
        btn.setAttribute("aria-pressed", m.id === inst.mode ? "true" : "false");
        var lbl = txt(m.en, m.idLbl);
        var compactMap = {
          normal: txt("Normal", "Normal"),
          dol_inrush: txt("Inrush DOL", "Inrush DOL"),
          overcurrent: txt("Overcurrent", "Arus Lebih"),
          overload_16kw: txt("Overload", "Beban"),
          thermal: txt("Thermal 100 \u00b0C", "Termal 100 \u00b0C")
        };
        btn.textContent = isCompact ? (compactMap[m.id] || lbl.split(" ")[0]) : lbl;
        btn.title = lbl;
        btn.addEventListener("click", function () {
          inst.sim.manualCurrent = false;
          var wasLatchedMotor = inst.scene === "pbr-motor-inka" && Boolean(inst.sim.nvsLatched);
          var prevTripReason = inst.sim.tripReason || "";
          applyModePreset(inst, m.id);
          if (wasLatchedMotor && m.id !== "normal" && !inst.sim.nvsLatched) {
            inst.sim.nvsLatched = true;
            inst.sim.tripReason = prevTripReason || "LATCHED";
          }
          stepPhysics(inst, 0);
          syncDeckUi(inst);
          emitState(inst, true);
          if (window.OBP3D_PBR && typeof window.OBP3D_PBR.loadSlotById === "function" && !isCompact) {
            window.OBP3D_PBR.loadSlotById(inst.slotId);
          }
          kickClock();
        });
        modeRow.appendChild(btn);
      });
      deck.appendChild(modeRow);
    }

    if (!isCompact && (spec.sliders.length || spec.toggles.length || spec.actions.length)) {
      var paramsWrap = document.createElement("div");
      paramsWrap.className = "sim-params-grid";

      spec.sliders.forEach(function (sl) {
        var row = document.createElement("div");
        row.className = "sim-slider-field";
        var idStr = inst.slotId + "-sim-" + sl.key;
        var lblRow = document.createElement("div");
        lblRow.className = "sim-slider-lbl-row";
        var lbl = document.createElement("label");
        lbl.setAttribute("for", idStr);
        lbl.textContent = txt(sl.en, sl.idLbl);
        var valOut = document.createElement("strong");
        valOut.className = "mono";
        valOut.setAttribute("data-sim-slider-val", sl.key);
        lblRow.appendChild(lbl);
        lblRow.appendChild(valOut);

        var inp = document.createElement("input");
        inp.type = "range";
        inp.id = idStr;
        inp.className = "sim-range-input";
        inp.min = String(sl.min);
        inp.max = String(sl.max);
        inp.step = String(sl.step);
        inp.value = String(inst.params[sl.key]);
        inp.setAttribute("data-sim-slider", sl.key);
        inp.addEventListener("input", function () {
          var nv = clamp(inp.value, sl.min, sl.max);
          inst.params[sl.key] = nv;
          if (inst.scene === "pbr-motor-inka" && sl.key === "current") {
            inst.sim.manualCurrent = true;
          }
          stepPhysics(inst, 0);
          syncDeckUi(inst);
          emitState(inst, true);
          kickClock();
        });
        row.appendChild(lblRow);
        row.appendChild(inp);
        paramsWrap.appendChild(row);
      });

      if (spec.toggles.length) {
        var togWrap = document.createElement("div");
        togWrap.className = "sim-toggle-row";
        spec.toggles.forEach(function (tg) {
          var lbl = document.createElement("label");
          lbl.className = "sim-toggle-label";
          var cb = document.createElement("input");
          cb.type = "checkbox";
          cb.setAttribute("switch", "");
          cb.setAttribute("role", "switch");
          cb.checked = Boolean(inst.params[tg.key]);
          cb.setAttribute("data-sim-toggle", tg.key);
          cb.addEventListener("change", function () {
            inst.params[tg.key] = Boolean(cb.checked);
            if (inst.scene === "pbr-pln-pdkb" && tg.key === "lbs_closed") {
              inst.mode = cb.checked ? "pdkb_live" : "lbs_switch";
            }
            if (inst.scene === "pbr-thesis-paddy" && tg.key === "lte_online") {
              inst.mode = cb.checked ? "lte_uplink" : "sd_offline";
            }
            if (inst.scene === "pbr-motor-inka" && tg.key === "rev_b" && inst.mode === "normal") {
              inst.params.current = cb.checked ? 29.14 : 25.64;
            }
            stepPhysics(inst, 0);
            syncDeckUi(inst);
            emitState(inst, true);
            kickClock();
          });
          var span = document.createElement("span");
          span.textContent = txt(tg.en, tg.idLbl);
          lbl.appendChild(cb);
          lbl.appendChild(span);
          togWrap.appendChild(lbl);
        });
        paramsWrap.appendChild(togWrap);
      }

      if (spec.actions.length) {
        var actWrap = document.createElement("div");
        actWrap.className = "sim-action-row";
        spec.actions.forEach(function (ac) {
          var btn = document.createElement("button");
          btn.type = "button";
          btn.className = "webgl-ctrl-btn sim-action-btn";
          btn.setAttribute("data-sim-action", ac.id);
          btn.textContent = txt(ac.en, ac.idLbl);
          btn.addEventListener("click", function () {
            if (ac.id === "reset_nvs_latch") {
              inst.sim.nvsLatched = false;
              inst.sim.debounceSec = 0;
              inst.sim.staleMs = 0;
              inst.sim.tripReason = "";
              inst.sim.manualCurrent = false;
              applyModePreset(inst, "normal");
            } else if (ac.id === "play_career_route") {
              inst.sim.routePlaying = !inst.sim.routePlaying;
              inst.sim.routeClock = 0;
              btn.classList.toggle("is-active", inst.sim.routePlaying);
              btn.setAttribute("aria-pressed", inst.sim.routePlaying ? "true" : "false");
            } else if (ac.id === "focus_panggung" || ac.id === "focus_taman" || ac.id === "focus_parkir") {
              var zoneKey = ac.id === "focus_panggung" ? "panggung" : (ac.id === "focus_taman" ? "taman" : "parkir");
              var zonePart = "zone_" + zoneKey;
              inst.sim.focusZone = zoneKey;
              stepPhysics(inst, 0);
              syncDeckUi(inst);
              emitState(inst, true);
              try {
                window.dispatchEvent(new CustomEvent("obp:3d-focus-node", {
                  detail: { slotId: inst.slotId, partId: zonePart, source: "kkn_zone_action" }
                }));
              } catch (_eZone) {}
              return;
            }
            stepPhysics(inst, 0);
            syncDeckUi(inst);
            emitState(inst, true);
            kickClock();
          });
          actWrap.appendChild(btn);
        });
        paramsWrap.appendChild(actWrap);
      }

      deck.appendChild(paramsWrap);
    }

    if (!isCompact) {
      var chain = document.createElement("div");
      chain.className = "sim-signal-chain mono";
      chain.setAttribute("data-pbr-signal-chain", inst.slotId);
      chain.setAttribute("aria-label", txt("ISO 23247 signal chain", "Rantai sinyal ISO 23247"));
      inst.chainEl = chain;
      deck.appendChild(chain);
    } else {
      inst.chainEl = null;
    }

    var hud = document.createElement("div");
    hud.className = "sim-hud-strip";
    hud.setAttribute("data-pbr-sim-hud", inst.slotId);
    inst.hudEl = hud;

    // Option W1 (BUG-2): mount telemetry into always-visible external mount under viewport when present,
    // clearing previous children first so obp:langchange never stacks duplicate HUD strips.
    var extHud = document.querySelector('[data-pbr-sim-hud-mount="' + inst.slotId + '"]');
    if (extHud) {
      while (extHud.firstChild) extHud.removeChild(extHud.firstChild);
      extHud.appendChild(hud);
    } else {
      deck.appendChild(hud);
    }

    var announce = document.createElement("span");
    announce.className = "sr-only sim-live-announce";
    announce.setAttribute("role", "status");
    announce.setAttribute("aria-live", "polite");
    inst.announceEl = announce;
    deck.appendChild(announce);

    syncDeckUi(inst);
  }

  function prefersReducedMotion() {
    try {
      return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    } catch (_e) {
      return false;
    }
  }

  function tickClock(nowMs) {
    rafId = null;
    if (document.hidden || prefersReducedMotion()) {
      lastTickMs = 0;
      return;
    }
    var dt = lastTickMs > 0 ? Math.min(0.1, (nowMs - lastTickMs) / 1000) : 0.016;
    lastTickMs = nowMs;
    var anyActive = false;

    for (var i = 0; i < instanceList.length; i += 1) {
      var inst = instanceList[i];
      if (!inst.inView || inst.paused) continue;
      var needsTime =
        inst.scene === "pbr-plc-s71200" ||
        inst.scene === "pbr-motor-inka" ||
        inst.scene === "pbr-enterprise-sha256" ||
        (inst.scene === "pbr-java-career-map" && inst.sim.routePlaying);
      if (needsTime) {
        anyActive = true;
        stepPhysics(inst, dt);
        if ((nowMs - inst.lastUiMs) >= 120) {
          inst.lastUiMs = nowMs;
          syncDeckUi(inst);
          emitState(inst);
        }
      }
    }

    if (anyActive) {
      rafId = window.requestAnimationFrame(tickClock);
    } else {
      lastTickMs = 0;
    }
  }

  function kickClock() {
    if (document.hidden || prefersReducedMotion()) return;
    if (!rafId) rafId = window.requestAnimationFrame(tickClock);
  }

  function registerDeck(deckEl) {
    if (!deckEl || deckEl.dataset.simBound === "1") return;
    var slotId = deckEl.getAttribute("data-pbr-sim-deck") || "";
    var rawScene = deckEl.getAttribute("data-pbr-sim-scene") || "";
    if (!slotId || !rawScene) return;
    var scene = normalizeScene(rawScene);
    if (!MODEL_SPECS[scene]) return;
    deckEl.dataset.simBound = "1";

    var initMode = deckEl.getAttribute("data-pbr-sim-mode") || MODEL_SPECS[scene].defaultMode;
    var inst = {
      slotId: slotId,
      rawScene: rawScene,
      scene: scene,
      mode: initMode,
      params: createInitialParams(scene),
      sim: {
        elapsed: 0,
        debounceSec: 0,
        inrushClock: 0,
        staleMs: 0,
        nvsLatched: false,
        tripReason: "",
        manualCurrent: false,
        tonSec: 0,
        bottleX: -1.35,
        filling: false,
        bottleFilled: false,
        plcHeatLatch: false,
        plcRefillLatch: false,
        hydroLowLatch: false,
        focusZone: "",
        activePin: "inka",
        routePlaying: false,
        routeClock: 0
      },
      telemetry: null,
      deckEl: deckEl,
      hudEl: null,
      chainEl: null,
      announceEl: null,
      lastAnnouncedStatus: "",
      paused: false,
      inView: true,
      lastUiMs: 0
    };

    applyModePreset(inst, initMode);
    stepPhysics(inst, 0);
    buildDeck(inst);

    instances[slotId] = inst;
    instanceList.push(inst);

    if (typeof IntersectionObserver === "function") {
      // BUG-17 fix: observe card/stage container so hidden Simulate tabpanel never halts live physics
      var ioTarget = deckEl.closest(".studio-3d-card, .webgl-stage-shell, .case-sim-card") || deckEl;
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (ent) {
          inst.inView = ent.isIntersecting;
          if (inst.inView) kickClock();
        });
      }, { rootMargin: "80px 0px" });
      io.observe(ioTarget);
    }
    emitState(inst);
  }

  function bindFocusButtons() {
    if (document.documentElement.dataset.obpFocusBound === "1") return;
    document.documentElement.dataset.obpFocusBound = "1";
    document.addEventListener("click", function (ev) {
      var btn = ev.target && ev.target.closest ? ev.target.closest("[data-focus-node]") : null;
      if (!btn) return;
      var nodeKey = btn.getAttribute("data-focus-node") || "";
      var slotId = btn.getAttribute("data-focus-slot") || "project-pbr-canvas";
      if (!nodeKey) return;
      var tab3d = document.getElementById("tab-view-3d");
      if (tab3d && tab3d.getAttribute("aria-selected") !== "true") {
        tab3d.click();
      }
      var targetCanvas = document.getElementById(slotId);
      if (targetCanvas && typeof targetCanvas.scrollIntoView === "function") {
        targetCanvas.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "center" });
      }
      if (window.OBP3D_PBR && typeof window.OBP3D_PBR.loadSlotById === "function") {
        window.OBP3D_PBR.loadSlotById(slotId);
      }
      try {
        window.dispatchEvent(new CustomEvent("obp:3d-focus-node", {
          detail: { slotId: slotId, partId: nodeKey, source: "bom_or_schematic" }
        }));
      } catch (_e) {}
    });
  }

  function bootAll() {
    Array.prototype.slice.call(document.querySelectorAll("[data-pbr-sim-deck]")).forEach(registerDeck);
    bindFocusButtons();
    kickClock();
  }

  document.addEventListener("visibilitychange", function () {
    if (!document.hidden) kickClock();
  });

  window.addEventListener("obp:langchange", function () {
    instanceList.forEach(function (inst) {
      stepPhysics(inst, 0);
      buildDeck(inst);
      emitState(inst);
    });
  });

  // Sync Homepage Case Simulator (simulators.js -> obp:case-sim-state) into matching 3D twin slots
  window.addEventListener("obp:case-sim-state", function (ev) {
    var det = ev && ev.detail;
    if (!det || !det.scene) return;
    var norm = normalizeScene(det.scene);
    instanceList.forEach(function (inst) {
      if (inst.scene !== norm) return;
      if (det.mode) applyModePreset(inst, det.mode);
      if (det.params && typeof det.params === "object") {
        Object.keys(det.params).forEach(function (k) {
          if (k in inst.params) inst.params[k] = det.params[k];
        });
      }
      stepPhysics(inst, 0);
      syncDeckUi(inst);
      emitState(inst, true);
      kickClock();
    });
  });

  // Sync legacy Hero bus buttons ([data-bus-mode]) into hero-3d-canvas simulator
  document.addEventListener("click", function (ev) {
    var b = ev.target && ev.target.closest ? ev.target.closest("[data-bus-mode]") : null;
    if (!b) return;
    var heroInst = instances["hero-3d-canvas"];
    if (!heroInst) return;
    var bm = b.getAttribute("data-bus-mode") || "auto";
    var mapped = bm === "auto" ? "normal" : (bm === "fault" ? "overcurrent" : "simtrip");
    applyModePreset(heroInst, mapped);
    stepPhysics(heroInst, 0);
    syncDeckUi(heroInst);
    emitState(heroInst, true);
    kickClock();
  });

  // Sync legacy Gallery mode buttons ([data-pbr-target][data-pbr-set-mode]) into simulator state
  document.addEventListener("click", function (ev) {
    var b = ev.target && ev.target.closest ? ev.target.closest("[data-pbr-target][data-pbr-set-mode]") : null;
    if (!b) return;
    var tid = b.getAttribute("data-pbr-target");
    var md = b.getAttribute("data-pbr-set-mode");
    var inst = instances[tid];
    if (!inst || !md) return;
    applyModePreset(inst, md);
    stepPhysics(inst, 0);
    syncDeckUi(inst);
    emitState(inst, true);
    kickClock();
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bootAll);
  } else {
    bootAll();
  }

  window.OBP_SIM = {
    boot: bootAll,
    getSlotIds: function () { return Object.keys(instances); },
    getState: function (slotId) {
      var inst = instances[slotId];
      if (!inst) return null;
      return {
        slotId: inst.slotId,
        scene: inst.scene,
        mode: inst.mode,
        revLayer: (inst.telemetry && inst.telemetry.revLayer) || "as_built",
        params: Object.assign({}, inst.params),
        telemetry: inst.telemetry
      };
    },
    setMode: function (slotId, mode) {
      var inst = instances[slotId];
      if (!inst) return null;
      inst.sim.manualCurrent = false;
      var wasLatchedMotor = inst.scene === "pbr-motor-inka" && Boolean(inst.sim.nvsLatched);
      var prevTripReason = inst.sim.tripReason || "";
      applyModePreset(inst, mode);
      if (wasLatchedMotor && mode !== "normal" && !inst.sim.nvsLatched) {
        inst.sim.nvsLatched = true;
        inst.sim.tripReason = prevTripReason || "LATCHED";
      }
      stepPhysics(inst, 0);
      syncDeckUi(inst);
      emitState(inst, true);
      kickClock();
      return this.getState(slotId);
    },
    setParam: function (slotId, key, val) {
      var inst = instances[slotId];
      if (!inst || !(key in inst.params)) return null;
      var spec = MODEL_SPECS[inst.scene];
      var sl = spec && spec.sliders.find(function (x) { return x.key === key; });
      inst.params[key] = sl ? clamp(val, sl.min, sl.max) : Boolean(val);
      if (inst.scene === "pbr-motor-inka" && key === "current") inst.sim.manualCurrent = true;
      if (inst.scene === "pbr-motor-inka" && key === "rev_b" && inst.mode === "normal") {
        inst.params.current = Boolean(val) ? 29.14 : 25.64;
      }
      if (inst.scene === "pbr-pln-pdkb" && key === "lbs_closed") {
        inst.mode = Boolean(val) ? "pdkb_live" : "lbs_switch";
      }
      if (inst.scene === "pbr-thesis-paddy" && key === "lte_online") {
        inst.mode = Boolean(val) ? "lte_uplink" : "sd_offline";
      }
      stepPhysics(inst, 0);
      syncDeckUi(inst);
      emitState(inst, true);
      kickClock();
      return this.getState(slotId);
    },
    stepDt: function (slotId, dtSec) {
      var inst = instances[slotId];
      if (!inst) return null;
      var remaining = Math.max(0, Number(dtSec) || 0);
      while (remaining > 0.0001) {
        var chunk = Math.min(0.2, remaining);
        stepPhysics(inst, chunk);
        remaining -= chunk;
      }
      syncDeckUi(inst);
      emitState(inst);
      return this.getState(slotId);
    },
    triggerAction: function (slotId, actionId) {
      var inst = instances[slotId];
      if (!inst) return null;
      if (actionId === "reset_nvs_latch") {
        inst.sim.nvsLatched = false;
        inst.sim.debounceSec = 0;
        inst.sim.staleMs = 0;
        inst.sim.tripReason = "";
        inst.sim.manualCurrent = false;
        applyModePreset(inst, "normal");
      } else if (actionId === "play_career_route") {
        inst.sim.routePlaying = !inst.sim.routePlaying;
        inst.sim.routeClock = 0;
      } else if (actionId === "focus_panggung" || actionId === "focus_taman" || actionId === "focus_parkir") {
        var zKey = actionId.replace("focus_", "");
        inst.sim.focusZone = zKey;
        stepPhysics(inst, 0);
        syncDeckUi(inst);
        emitState(inst, true);
        try {
          window.dispatchEvent(new CustomEvent("obp:3d-focus-node", {
            detail: { slotId: inst.slotId, partId: "zone_" + zKey, source: "kkn_zone_action" }
          }));
        } catch (_eZoneApi) {}
        return this.getState(slotId);
      }
      stepPhysics(inst, 0);
      syncDeckUi(inst);
      emitState(inst, true);
      kickClock();
      return this.getState(slotId);
    },
    setPaused: function (slotId, paused) {
      var inst = instances[slotId];
      if (!inst) return null;
      inst.paused = Boolean(paused);
      if (!inst.paused) kickClock();
      return this.getState(slotId);
    },
    focusNode: function (slotId, partId) {
      try {
        window.dispatchEvent(new CustomEvent("obp:3d-focus-node", {
          detail: { slotId: slotId, partId: partId, source: "api" }
        }));
      } catch (_e) {}
    }
  };
})();
