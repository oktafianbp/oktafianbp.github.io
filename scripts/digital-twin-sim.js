/* Deterministic 10-Model Real-Machine Digital Twin Engine, Control Deck & Live Telemetry HUD.
 * - Zero innerHTML on dynamic data (100% createElement / textContent, strict CSP-safe).
 * - Zero setInterval (single delta-time dt rAF loop paused offscreen via IntersectionObserver + visibilitychange).
 * - Full BIPM SI boundary sanity (min / nominal / max / 0) & bilingual EN/ID decimal formatting.
 * - Emits CustomEvents: obp:3d-sim-state, obp:3d-focus-node; syncs 2-way with pbr-viewer.js & reactive-schematic.js.
 */
(function () {
  "use strict";

  var instances = {};
  var instanceList = [];
  var rafId = null;
  var lastTickMs = 0;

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
        { id: "thermal", en: "PT100 >= 100.0 \u00b0C", idLbl: "PT100 >= 100,0 \u00b0C" },
        { id: "voltage_fault", en: "Undervoltage < 342 VAC", idLbl: "Tegangan < 342 VAC" }
      ],
      sliders: [
        { key: "current", min: 0, max: 180, step: 0.5, def: 25.64, dec: 2, unit: "A", en: "Phase Current (CT 300/5 A)", idLbl: "Arus Fasa (CT 300/5 A)" },
        { key: "temp", min: 25, max: 115, step: 0.5, def: 68.4, dec: 1, unit: "\u00b0C", en: "Stator Temp (PT100)", idLbl: "Suhu Stator (PT100)" }
      ],
      toggles: [],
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
      sliders: [],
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
      actions: []
    },
    "pbr-plc-s71200": {
      defaultMode: "auto_cycle",
      modes: [
        { id: "auto_cycle", en: "Auto Cycle", idLbl: "Siklus Otomatis" },
        { id: "thermal_hold", en: "Thermal < 63.0 \u00b0C", idLbl: "Pemanas < 63,0 \u00b0C" },
        { id: "low_level", en: "Low Level < 50 L", idLbl: "Level Rendah < 50 L" },
        { id: "estop", en: "NC E-Stop %I0.1", idLbl: "E-Stop NC %I0.1" }
      ],
      sliders: [
        { key: "tank_temp", min: 20, max: 75, step: 0.5, def: 64.5, dec: 1, unit: "\u00b0C", en: "Tank Temp (%IW64)", idLbl: "Suhu Tangki (%IW64)" },
        { key: "tank_level", min: 0, max: 100, step: 1, def: 82, dec: 0, unit: "L", en: "Tank Level (%IW66)", idLbl: "Level Tangki (%IW66)" }
      ],
      toggles: [],
      actions: []
    },
    "pbr-enterprise-sha256": {
      defaultMode: "sod_flow",
      modes: [
        { id: "sod_flow", en: "6-Div SoD Flow", idLbl: "Alur SoD 6 Divisi" },
        { id: "occ_409", en: "HTTP 409 OCC", idLbl: "Konflik HTTP 409 OCC" },
        { id: "lock_422", en: "HTTP 422 + SHA-256", idLbl: "Kunci HTTP 422 + SHA-256" },
        { id: "etag_304", en: "HTTP 304 ETag (-85%)", idLbl: "ETag HTTP 304 (-85%)" }
      ],
      sliders: [],
      toggles: [],
      actions: []
    },
    "pbr-thesis-paddy": {
      defaultMode: "lte_uplink",
      modes: [
        { id: "lte_uplink", en: "4G SIM7000E Uplink", idLbl: "Uplink 4G SIM7000E" },
        { id: "soil_nb_field", en: "Field Soil NB (UNO)", idLbl: "NB Tanah Lapangan" },
        { id: "sd_offline", en: "Offline MicroSD SPI", idLbl: "Offline MicroSD SPI" },
        { id: "solar_charge", en: "Solar SLA Charge", idLbl: "Pengisian SLA Surya" }
      ],
      sliders: [
        { key: "moisture", min: 0, max: 100, step: 1, def: 68, dec: 0, unit: "%", en: "Soil Moisture (FC-28)", idLbl: "Kelembapan Tanah (FC-28)" },
        { key: "pv_irrad", min: 0, max: 100, step: 5, def: 80, dec: 0, unit: "%", en: "PV Irradiance", idLbl: "Intensitas PV" }
      ],
      toggles: [{ key: "lte_online", def: true, en: "4G SIM7000E Online", idLbl: "4G SIM7000E Online" }],
      actions: []
    },
    "pbr-java-career-map": {
      defaultMode: "inka",
      modes: [
        { id: "malang", en: "Malang (SMK Telkom)", idLbl: "Malang (SMK Telkom)" },
        { id: "uii", en: "Yogyakarta (UII)", idLbl: "Yogyakarta (UII)" },
        { id: "kkn", en: "Gunung Kidul (KKN)", idLbl: "Gunung Kidul (KKN)" },
        { id: "pln", en: "Sukoharjo (PT PLN)", idLbl: "Sukoharjo (PT PLN)" },
        { id: "inka", en: "Madiun (PT INKA)", idLbl: "Madiun (PT INKA)" }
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
        { id: "stage2_bahaya", en: "Stage 2 Bahaya (>=2/3)", idLbl: "Tahap 2 Bahaya (>=2/3)" }
      ],
      sliders: [
        { key: "dht_temp", min: 22, max: 55, step: 0.5, def: 28.5, dec: 1, unit: "\u00b0C", en: "DHT11 Temp (>= 30.0 \u00b0C)", idLbl: "Suhu DHT11 (>= 30,0 \u00b0C)" }
      ],
      toggles: [
        { key: "ir_flame", def: false, en: "IR Flame (< 2000)", idLbl: "Api IR (< 2000)" },
        { key: "mq135_gas", def: true, en: "MQ-135 Gas (> 1800)", idLbl: "Gas MQ-135 (> 1800)" }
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
        { key: "rev_b_cutoff", def: false, en: "Rev B 1k/2k + Optional Pump Cutoff", idLbl: "Rev B 1k/2k + Cutoff Pompa Opsional" }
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
        { key: "shock_trig", def: false, en: "SW-420 Shock (D7 -> D11/D12)", idLbl: "Getar SW-420 (D7 -> D11/D12)" }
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
      inst.sim.inrushClock = 0;
      if (mode === "normal") {
        inst.params.current = 25.64;
        inst.params.temp = 68.4;
        inst.sim.nvsLatched = false;
        inst.sim.debounceSec = 0;
        inst.sim.tripReason = "";
      } else if (mode === "dol_inrush") {
        inst.params.current = 180.0;
        inst.params.temp = 71.5;
        inst.sim.nvsLatched = false;
        inst.sim.debounceSec = 0;
        inst.sim.tripReason = "";
      } else if (mode === "overcurrent") {
        inst.params.current = 31.5;
        inst.params.temp = 76.0;
        inst.sim.nvsLatched = false;
        inst.sim.debounceSec = 0;
        inst.sim.tripReason = "";
      } else if (mode === "thermal") {
        inst.params.current = 25.64;
        inst.params.temp = 104.0;
        inst.sim.nvsLatched = true;
        inst.sim.tripReason = "PT100";
      } else if (mode === "voltage_fault") {
        inst.params.current = 25.64;
        inst.params.temp = 68.4;
        inst.sim.nvsLatched = true;
        inst.sim.tripReason = "UNDERVOLT";
      } else if (mode === "trip" || mode === "simtrip" || mode === "estop") {
        inst.mode = "overcurrent";
        inst.params.current = 31.5;
        inst.sim.nvsLatched = true;
        inst.sim.debounceSec = 7.0;
        inst.sim.tripReason = "OVERCURRENT";
      }
    } else if (s === "pbr-pln-pdkb") {
      inst.params.lbs_closed = mode !== "outage";
    } else if (s === "pbr-kkn-cingkrang") {
      if (mode === "night_ldr") { inst.params.hour = 21; inst.params.overcast = false; }
      else if (mode === "day_charge") { inst.params.hour = 12; inst.params.overcast = false; }
      else if (mode === "overcast") { inst.params.hour = 15; inst.params.overcast = true; }
    } else if (s === "pbr-plc-s71200") {
      if (mode === "auto_cycle") { inst.params.tank_temp = 64.5; inst.params.tank_level = 82; }
      else if (mode === "thermal_hold") { inst.params.tank_temp = 58.0; inst.params.tank_level = 80; }
      else if (mode === "low_level") { inst.params.tank_temp = 64.0; inst.params.tank_level = 38; }
      else if (mode === "estop") { inst.sim.tonSec = 0; }
    } else if (s === "pbr-thesis-paddy") {
      if (mode === "lte_uplink") { inst.params.lte_online = true; inst.params.pv_irrad = 80; }
      else if (mode === "soil_nb_field") { inst.params.lte_online = true; inst.params.moisture = 62; }
      else if (mode === "sd_offline") { inst.params.lte_online = false; }
      else if (mode === "solar_charge") { inst.params.lte_online = true; inst.params.pv_irrad = 100; }
    } else if (s === "pbr-java-career-map") {
      inst.sim.activePin = mode;
      inst.sim.routePlaying = false;
    } else if (s === "pbr-fire-ews") {
      if (mode === "stage0_normal") { inst.params.ir_flame = false; inst.params.mq135_gas = false; inst.params.dht_temp = 26.5; }
      else if (mode === "stage1_waspada") { inst.params.ir_flame = false; inst.params.mq135_gas = true; inst.params.dht_temp = 28.5; }
      else if (mode === "stage2_bahaya") { inst.params.ir_flame = true; inst.params.mq135_gas = true; inst.params.dht_temp = 38.0; }
    } else if (s === "pbr-hydroponic") {
      if (mode === "water_ok") { inst.params.distance_cm = 14.0; }
      else if (mode === "water_low") { inst.params.distance_cm = 24.5; }
      else if (mode === "http_mysql") { inst.params.distance_cm = 15.5; }
    } else if (s === "pbr-smart-parking") {
      if (mode === "bay_clear") { inst.params.car_present = false; inst.params.temp_high = false; inst.params.ldr_dark = false; inst.params.shock_trig = false; }
      else if (mode === "bay_occupied") { inst.params.car_present = true; inst.params.temp_high = false; inst.params.ldr_dark = false; inst.params.shock_trig = false; }
      else if (mode === "thermal_alert") { inst.params.car_present = true; inst.params.temp_high = true; inst.params.ldr_dark = false; inst.params.shock_trig = false; }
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
      var cur = clamp(p.current, 0, 180);
      var temp = clamp(p.temp, 25, 115);
      var volt = inst.mode === "voltage_fault" ? 330.0 : 380.0;
      if (inst.mode === "dol_inrush" && !sim.manualCurrent && !sim.nvsLatched) {
        sim.inrushClock += dt;
        // Simulated 6x DOL starting transient decays below 29.49 A at ~2.6 s (clears well inside 7.0 s debounce)
        cur = sim.inrushClock < 3.4
          ? 25.64 + (180.0 - 25.64) * Math.exp(-sim.inrushClock * 1.15)
          : 25.64;
        p.current = Math.round(cur * 2) / 2;
      }
      if (temp >= 100.0) {
        sim.nvsLatched = true;
        sim.tripReason = "PT100";
      } else if (volt < 342.0) {
        sim.nvsLatched = true;
        sim.tripReason = "UNDERVOLT";
      } else if (cur >= 29.49 && !sim.nvsLatched) {
        sim.debounceSec = Math.min(7.0, sim.debounceSec + dt);
        if (sim.debounceSec >= 7.0) {
          sim.nvsLatched = true;
          sim.tripReason = "OVERCURRENT";
        }
      } else if (!sim.nvsLatched) {
        sim.debounceSec = Math.max(0, sim.debounceSec - dt * 2.5);
      }
      var standby = !sim.nvsLatched && cur <= 0.1;
      var k1Closed = !sim.nvsLatched && !standby;
      var rpm = k1Closed ? Math.round(clamp(1465 * (cur / 25.64), 400, 1485)) : 0;
      var statusCode = sim.nvsLatched ? "TRIP" : (cur >= 29.49 ? "DEBOUNCE" : (standby ? "STANDBY" : "RUN"));
      inst.telemetry = {
        statusCode: statusCode,
        currentA: cur,
        tempC: temp,
        voltageV: volt,
        debounceSec: sim.debounceSec,
        nvsLatched: sim.nvsLatched,
        tripReason: sim.tripReason,
        k1Closed: k1Closed,
        rpm: rpm,
        activeLayers: sim.nvsLatched ? ["safety", "control"] : (cur >= 29.49 ? ["power", "safety", "signal"] : ["power", "control", "signal"]),
        activeParts: sim.nvsLatched ? ["contactor_scn2", "el817_barrier", "esp32_core1"] : ["motor_15kw", "ct_300_5", "pm2230", "contactor_scn2"],
        chips: [
          { lbl: "K1 SC-N2", val: k1Closed ? txt("CLOSED", "TERTUTUP") : txt("OPEN", "TERBUKA"), tone: sim.nvsLatched ? "err" : (k1Closed ? "ok" : "muted") },
          { lbl: txt("Current", "Arus"), val: fmtNum(cur, 2) + " A" + (cur > 35 ? " (Sim)" : ""), tone: cur >= 29.49 ? "warn" : "ok" },
          { lbl: "PT100", val: fmtNum(temp, 1) + " \u00b0C", tone: temp >= 100.0 ? "err" : "ok" },
          { lbl: "Debounce", val: fmtNum(sim.debounceSec, 1) + " / " + fmtNum(7.0, 1) + " s", tone: sim.debounceSec > 0 ? "warn" : "muted" },
          { lbl: "NVS Latch", val: sim.nvsLatched ? ("LOCKED (" + (sim.tripReason || "TRIP") + ")") : txt("CLEAR", "AMAN"), tone: sim.nvsLatched ? "err" : "ok" },
          { lbl: "RPM", val: String(rpm), tone: rpm > 0 ? "ok" : "muted" }
        ]
      };
      return;
    }

    if (s === "pbr-pln-pdkb") {
      var closed = Boolean(p.lbs_closed) && inst.mode !== "outage";
      var energized = closed || inst.mode === "pdkb_live" || inst.mode === "lbs_switch" || inst.mode === "k3_trafo";
      if (!p.lbs_closed && inst.mode === "pdkb_live") energized = false;
      var statusPln = !energized ? "OUTAGE" : (inst.mode === "lbs_switch" ? "TRANSFER" : (inst.mode === "k3_trafo" ? "K3_INSPECT" : "PDKB_LIVE"));
      inst.telemetry = {
        statusCode: statusPln,
        lbsClosed: closed,
        energized: energized,
        voltageKv: energized ? 20.0 : 0.0,
        activeLayers: !energized ? ["safety"] : (inst.mode === "lbs_switch" ? ["power", "control"] : ["power", "safety"]),
        activeParts: !energized ? ["pmt_lbs"] : ["feeder_20kv", "pdkb_bypass", "pmt_lbs"],
        chips: [
          { lbl: txt("Feeder", "Penyulang"), val: fmtNum(energized ? 20.0 : 0.0, 1) + " kV", tone: energized ? "ok" : "err" },
          { lbl: "LBS / PMT", val: closed ? txt("CLOSED", "TERTUTUP") : txt("OPEN", "TERBUKA"), tone: closed ? "ok" : "warn" },
          { lbl: "SAIDI (Win A)", val: txt("-53.4% (98.75 -> 45.97)", "-53,4% (98,75 -> 45,97)"), tone: "ok" },
          { lbl: "SAIFI (Win A)", val: txt("-68.4% (7.15 -> 2.26)", "-68,4% (7,15 -> 2,26)"), tone: "ok" },
          { lbl: "HSE / K3", val: txt("0 Incidents", "0 Insiden"), tone: "ok" }
        ]
      };
      return;
    }

    if (s === "pbr-kkn-cingkrang") {
      var hr = Math.round(clamp(p.hour, 0, 23));
      var ov = Boolean(p.overcast);
      var isNight = hr < 6 || hr >= 18;
      var sunCurve = isNight ? 0 : Math.sin(((hr - 6) / 12) * Math.PI);
      var pvPct = Math.round(sunCurve * (ov ? 35 : 100));
      var lampsOn = isNight;
      var runtimeLbl = ov ? txt("Shorter (overcast)", "Lebih singkat (mendung)") : txt("~11-12 h/night (~1 wk)", "~11-12 jam/malam (~1 pkn)");
      inst.telemetry = {
        statusCode: lampsOn ? "NIGHT_ON" : (ov ? "OVERCAST_CHG" : "DAY_CHG"),
        hour: hr,
        overcast: ov,
        isNight: isNight,
        lampsOn: lampsOn,
        pvPct: pvPct,
        activeLayers: lampsOn ? ["power", "control"] : ["power", "signal"],
        activeParts: lampsOn ? ["led_luminaires", "ldr_sensor", "battery_pack"] : ["pv_module", "battery_pack"],
        chips: [
          { lbl: txt("Time", "Waktu"), val: String(hr).padStart(2, "0") + ":00 WIB", tone: "ok" },
          { lbl: txt("Weather", "Cuaca"), val: ov ? txt("Overcast", "Mendung") : txt("Clear", "Cerah"), tone: ov ? "warn" : "ok" },
          { lbl: "PV Input", val: pvPct + "%", tone: pvPct > 30 ? "ok" : "muted" },
          { lbl: "6 LED (LDR)", val: lampsOn ? txt("ON (6/6)", "NYALA (6/6)") : txt("OFF (Charge)", "MATI (Isi)"), tone: lampsOn ? "warn" : "ok" },
          { lbl: txt("Runtime", "Durasi"), val: runtimeLbl, tone: ov ? "warn" : "ok" }
        ]
      };
      return;
    }

    if (s === "pbr-plc-s71200") {
      var tC = clamp(p.tank_temp, 20, 75);
      var lvl = clamp(p.tank_level, 0, 100);
      var iStopNC = inst.mode !== "estop";
      var lowLvl = lvl < 50.0;
      var qHeater = iStopNC && tC < 63.0;
      var qRefill = iStopNC && lowLvl;
      var qAlarm = (!iStopNC) || lowLvl;
      var canRun = iStopNC && !lowLvl;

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

      inst.telemetry = {
        statusCode: !iStopNC ? "ESTOP" : (lowLvl ? "LOW_LEVEL" : (qFillValve ? "FILLING" : "CONVEYING")),
        iStopNC: iStopNC,
        i02Sensor: i02Sensor,
        qConveyor: qConveyor,
        qFillValve: qFillValve,
        qHeater: qHeater,
        qAlarm: qAlarm,
        qRefill: qRefill,
        mutexSafe: mutexSafe,
        tonSec: sim.tonSec,
        bottleX: sim.bottleX,
        fillFrac: fillFrac,
        tankTempC: tC,
        tankLevelL: lvl,
        activeLayers: !iStopNC ? ["safety"] : (qFillValve ? ["control", "signal"] : ["power", "control", "signal"]),
        activeParts: !iStopNC ? ["estop_i01", "plc_cpu1214c"] : (qFillValve ? ["solenoid_q01", "sensor_i02", "plc_cpu1214c"] : ["conveyor_q00", "heater_q04", "plc_cpu1214c"]),
        chips: [
          { lbl: "%I0.1 NC", val: iStopNC ? "1 (OK)" : "0 (STOP)", tone: iStopNC ? "ok" : "err" },
          { lbl: "%I0.2", val: i02Sensor ? "1" : "0", tone: i02Sensor ? "warn" : "muted" },
          { lbl: "%Q0.0 Conv", val: qConveyor ? "1" : "0", tone: qConveyor ? "ok" : "muted" },
          { lbl: "%Q0.1 Fill", val: qFillValve ? ("1 (" + fmtNum(sim.tonSec, 1) + "/5" + (isIdLang() ? ",0" : ".0") + " s)") : "0", tone: qFillValve ? "warn" : "muted" },
          { lbl: "%Q0.4 Heat", val: qHeater ? ("1 (" + fmtNum(tC, 1) + " \u00b0C)") : "0", tone: qHeater ? "warn" : "ok" },
          { lbl: "%Q0.5/%Q0.6", val: (qAlarm ? "ALM" : "OK") + "/" + (qRefill ? "REF" : "0"), tone: qAlarm ? "err" : "ok" },
          { lbl: "Mutex", val: mutexSafe ? "Q0.0&Q0.1=0" : "ERR", tone: mutexSafe ? "ok" : "err" }
        ]
      };
      return;
    }

    if (s === "pbr-enterprise-sha256") {
      var activeDiv = (Math.floor(sim.elapsed * 1.2) % 6) + 1;
      var m5 = inst.mode || "sod_flow";
      var httpCode = m5 === "occ_409" ? "HTTP 409 OCC" : (m5 === "lock_422" ? "HTTP 422 LOCK" : (m5 === "etag_304" ? "HTTP 304 ETag" : "HTTP 200 SoD"));
      var note5 = m5 === "occ_409" ? txt("Stale write blocked", "Tulis usang ditolak")
        : (m5 === "lock_422" ? txt("SHA-256 sealed (Rev B: KMS/WORM)", "Segel SHA-256 (Rev B: KMS/WORM)")
        : (m5 === "etag_304" ? txt("-85% payload", "-85% payload") : ("Div " + activeDiv + "/6 RBAC")));
      inst.telemetry = {
        statusCode: m5.toUpperCase(),
        activeDiv: activeDiv,
        httpCode: httpCode,
        activeLayers: m5 === "lock_422" || m5 === "occ_409" ? ["safety", "control"] : ["control", "signal"],
        activeParts: ["sha256_vault", "rbac_divisions", "etag_ring"],
        chips: [
          { lbl: "HTTP", val: httpCode, tone: m5 === "occ_409" ? "warn" : (m5 === "lock_422" ? "err" : "ok") },
          { lbl: txt("State", "Status"), val: note5, tone: "ok" },
          { lbl: "Tests", val: txt("394 (> 6,255 asserts)", "394 (> 6.255 asersi)"), tone: "ok" },
          { lbl: "Scope", val: txt("Anonymized NDA-Safe", "Anonim Aman NDA"), tone: "muted" }
        ]
      };
      return;
    }

    if (s === "pbr-thesis-paddy") {
      var moist = clamp(p.moisture, 0, 100);
      var pv = clamp(p.pv_irrad, 0, 100);
      var lte = Boolean(p.lte_online);
      var nbClass = moist < 40 ? txt("Dry", "Kering") : (moist <= 75 ? txt("Optimal", "Optimal") : txt("Wet", "Basah"));
      var slaV = 11.56 + (pv / 100) * (12.60 - 11.56);
      inst.telemetry = {
        statusCode: lte ? "LTE_ONLINE" : "SD_OFFLINE",
        moisture: moist,
        pvIrrad: pv,
        lteOnline: lte,
        slaV: slaV,
        nbClass: nbClass,
        activeLayers: lte ? ["power", "signal"] : ["power", "control"],
        activeParts: lte ? ["sim7000e_4g", "fc28_probe", "sla_power"] : ["microsd_spi", "fc28_probe", "sla_power"],
        chips: [
          { lbl: "FC-28", val: fmtNum(moist, 0) + "% (" + nbClass + ")", tone: "ok" },
          { lbl: "SLA / XL4015", val: fmtNum(slaV, 2) + " V -> 5" + (isIdLang() ? ",0" : ".0") + " V", tone: pv >= 25 ? "ok" : "warn" },
          { lbl: txt("Link", "Tautan"), val: lte ? "SIM7000E 4G" : "MicroSD SPI (D10-D13)", tone: lte ? "ok" : "warn" },
          { lbl: "Field Acc", val: txt("93.34% (n=50)", "93,34% (n=50)"), tone: "ok" }
        ]
      };
      return;
    }

    if (s === "pbr-java-career-map") {
      var order = ["malang", "uii", "kkn", "pln", "inka"];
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
        malang: { en: "SMK Telkom Malang (2018-2021 · UKK SRK/479)", id: "SMK Telkom Malang (2018-2021 · UKK SRK/479)" },
        uii: { en: "UII Yogyakarta (B.Eng. IABEE · GPA 3.20 · TOEFL 590)", id: "UII Yogyakarta (S.T. IABEE · IPK 3,20 · TOEFL 590)" },
        kkn: { en: "KKN RTH Cingkrang (6 Solar LED · JUPAMU DOI)", id: "KKN RTH Cingkrang (6 PJU LED Surya · DOI JUPAMU)" },
        pln: { en: "PT PLN Sukoharjo (20 kV PDKB · SAIDI -53.4% · 0 K3)", id: "PT PLN Sukoharjo (PDKB 20 kV · SAIDI -53,4% · 0 K3)" },
        inka: { en: "PT INKA Madiun (15 kW SCADA + 394-Test Cost API)", id: "PT INKA Madiun (SCADA 15 kW + API Biaya 394 Tes)" }
      }[pin] || { en: "PT INKA Madiun", id: "PT INKA Madiun" };
      inst.telemetry = {
        statusCode: pin.toUpperCase(),
        activePin: pin,
        routePlaying: Boolean(sim.routePlaying),
        activeLayers: ["signal"],
        activeParts: ["pin_" + pin],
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
      var fHot = fTemp >= 30.0;
      var votes = (fIr ? 1 : 0) + (fGas ? 1 : 0) + (fHot ? 1 : 0);
      var stage = votes >= 2 ? 2 : (votes === 1 ? 1 : 0);
      var derivedMode = stage === 2 ? "stage2_bahaya" : (stage === 1 ? "stage1_waspada" : "stage0_normal");
      inst.mode = derivedMode;
      var stageTxt = votes === 3
        ? "STAGE 2 BAHAYA (3/3 STROBE)"
        : (stage === 2 ? "STAGE 2 BAHAYA" : (stage === 1 ? "STAGE 1 WASPADA" : "STAGE 0 NORMAL"));
      var bzTxt = votes === 3
        ? txt("1 kHz STROBE (G23)", "1 kHz STROBE (G23)")
        : (stage === 2 ? txt("500 ms PULSE (G23)", "PULSA 500 ms (G23)") : (stage === 1 ? txt("200 ms BEEP (G23)", "BIP 200 ms (G23)") : "OFF"));
      var oledLine = "OLED SSD1306 | " + stageTxt + " | V:" + votes + "/3 T:" + fmtNum(fTemp, 1) + " \u00b0C | BZ:" + bzTxt;
      inst.telemetry = {
        statusCode: derivedMode.toUpperCase(),
        votes: votes,
        stage: stage,
        buzzerOn: stage >= 1,
        dhtTemp: fTemp,
        oledText: oledLine,
        activeLayers: stage === 2 ? ["safety", "signal"] : (stage === 1 ? ["signal", "control"] : ["signal"]),
        activeParts: stage === 2 ? ["active_piezo_buzzer", "led_stage2_bahaya", "esp32_oled_revb_pcb"] : (stage === 1 ? ["led_stage1_waspada", "esp32_oled_revb_pcb"] : ["led_stage0_normal", "sensor_fusion_cluster"]),
        chips: [
          { lbl: "Voting", val: votes + "/3", tone: stage === 2 ? "err" : (stage === 1 ? "warn" : "ok") },
          { lbl: txt("Stage", "Tahap"), val: stageTxt, tone: stage === 2 ? "err" : (stage === 1 ? "warn" : "ok") },
          { lbl: "GPIO 23", val: bzTxt, tone: stage === 2 ? "err" : (stage === 1 ? "warn" : "muted") },
          { lbl: "OLED", val: oledLine, tone: stage === 2 ? "err" : "ok" }
        ]
      };
      return;
    }

    if (s === "pbr-hydroponic") {
      var dist = clamp(p.distance_cm, 5, 35);
      var airT = clamp(p.air_temp, 18, 40);
      var revB = Boolean(p.rev_b_cutoff);
      var isLow = dist >= 20.0;
      var fillRatio = clamp((35.0 - dist) / 30.0, 0.12, 1.0);
      if (inst.mode !== "http_mysql") {
        inst.mode = isLow ? "water_low" : "water_ok";
      }
      inst.telemetry = {
        statusCode: isLow ? "WATER_LOW" : (inst.mode === "http_mysql" ? "HTTP_MYSQL" : "WATER_OK"),
        distanceCm: dist,
        airTempC: airT,
        isLow: isLow,
        revBCutoff: revB,
        fillRatio: fillRatio,
        activeLayers: isLow ? ["safety", "signal"] : ["signal", "control"],
        activeParts: isLow ? ["hcsr04_sonar_cone", "led2_water_low", "revb_echo_divider_relay"] : ["hcsr04_sonar_cone", "led1_water_ok", "esp32_telemetry_controller"],
        chips: [
          { lbl: "HC-SR04", val: fmtNum(dist, 1) + " cm", tone: isLow ? "err" : "ok" },
          { lbl: "LED (G12/G14)", val: isLow ? "LED2 KURANG (G14)" : "LED1 CUKUP (G12)", tone: isLow ? "err" : "ok" },
          { lbl: "DHT22", val: fmtNum(airT, 1) + " \u00b0C", tone: "ok" },
          { lbl: txt("Revision", "Revisi"), val: revB ? (isLow ? txt("Rev B Cutoff: PUMP OFF", "Rev B Cutoff: POMPA MATI") : txt("Rev B 1k/2k Armed", "Rev B 1k/2k Siaga")) : txt("As-Built Monitoring Only", "Monitoring As-Built Saja"), tone: revB && isLow ? "warn" : "muted" }
        ]
      };
      return;
    }

    if (s === "pbr-smart-parking") {
      var occ = Boolean(p.car_present);
      var hot = Boolean(p.temp_high);
      var dark = Boolean(p.ldr_dark);
      var shock = Boolean(p.shock_trig);
      var tcrtAdc = occ ? 420 : 940;
      inst.mode = shock ? "shock_alarm" : (hot ? "thermal_alert" : (dark ? "night_lamp" : (occ ? "bay_occupied" : "bay_clear")));
      inst.telemetry = {
        statusCode: inst.mode.toUpperCase(),
        carPresent: occ,
        tempHigh: hot,
        ldrDark: dark,
        shockTrig: shock,
        tcrtAdc: tcrtAdc,
        activeLayers: shock || hot ? ["safety", "signal"] : ["control", "signal"],
        activeParts: ["smart_parking_deck", "revb_uart_level_shifter", "dual_mcu_enclosure"],
        chips: [
          { lbl: "TCRT5000 A1->D10", val: occ ? (tcrtAdc + " <= 850 (" + txt("OCC", "TERISI") + ")") : (tcrtAdc + " > 850 (" + txt("CLEAR", "KOSONG") + ")"), tone: occ ? "warn" : "ok" },
          { lbl: "UART", val: txt("9,600 bps (25.0 ms)", "9.600 bps (25,0 ms)"), tone: "ok" },
          { lbl: "LDR D9 / DHT D8", val: (dark ? "LAMP ON" : "LAMP OFF") + " · " + (hot ? ">= 32 \u00b0C" : "OK"), tone: hot ? "warn" : "ok" },
          { lbl: "SW-420 D11/D12", val: shock ? txt("LED+BUZZER ALARM", "ALARM LED+BUZZER") : "QUIET", tone: shock ? "err" : "muted" },
          { lbl: txt("Barrier", "Palang"), val: txt("Static (Non-Actuated)", "Statis (Non-Aktuator)"), tone: "muted" }
        ]
      };
    }
  }

  function emitState(inst) {
    try {
      window.dispatchEvent(new CustomEvent("obp:3d-sim-state", {
        detail: {
          slotId: inst.slotId,
          scene: inst.scene,
          rawScene: inst.rawScene,
          mode: inst.mode,
          params: Object.assign({}, inst.params),
          telemetry: inst.telemetry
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
        var pill = document.createElement("span");
        pill.className = "sim-hud-chip is-" + (ch.tone || "muted");
        var k = document.createElement("span");
        k.className = "sim-hud-k";
        k.textContent = ch.lbl;
        var v = document.createElement("strong");
        v.className = "sim-hud-v mono";
        v.textContent = ch.val;
        pill.appendChild(k);
        pill.appendChild(v);
        hud.appendChild(pill);
      });
    } else {
      for (var i = 0; i < list.length; i += 1) {
        var ch2 = list[i];
        var pill2 = existing[i];
        var wantCls = "sim-hud-chip is-" + (ch2.tone || "muted");
        if (pill2.className !== wantCls) pill2.className = wantCls;
        var kEl = pill2.firstChild;
        var vEl = pill2.lastChild;
        if (kEl && kEl.textContent !== ch2.lbl) kEl.textContent = ch2.lbl;
        if (vEl && vEl.textContent !== ch2.val) vEl.textContent = ch2.val;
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
    renderHud(inst);
  }

  function buildDeck(inst) {
    var deck = inst.deckEl;
    var spec = MODEL_SPECS[inst.scene];
    if (!deck || !spec) return;
    while (deck.firstChild) deck.removeChild(deck.firstChild);

    // Compact mode for hero quick deck: single-row quick modes + 4-chip HUD (fits <= 768px ATF)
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
          thermal: txt("Thermal 100 \u00b0C", "Termal 100 \u00b0C")
        };
        btn.textContent = isCompact ? (compactMap[m.id] || lbl.split(" ")[0]) : lbl;
        btn.title = lbl;
        btn.addEventListener("click", function () {
          inst.sim.manualCurrent = false;
          applyModePreset(inst, m.id);
          stepPhysics(inst, 0);
          syncDeckUi(inst);
          emitState(inst);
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
          emitState(inst);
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
              inst.mode = cb.checked ? "pdkb_live" : "outage";
            }
            if (inst.scene === "pbr-thesis-paddy" && tg.key === "lte_online") {
              inst.mode = cb.checked ? "lte_uplink" : "sd_offline";
            }
            stepPhysics(inst, 0);
            syncDeckUi(inst);
            emitState(inst);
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
              inst.sim.tripReason = "";
              inst.sim.manualCurrent = false;
              if (inst.params.current >= 29.49 || inst.params.temp >= 100.0 || inst.mode === "voltage_fault") {
                applyModePreset(inst, "normal");
              }
            } else if (ac.id === "play_career_route") {
              inst.sim.routePlaying = !inst.sim.routePlaying;
              inst.sim.routeClock = 0;
              btn.classList.toggle("is-active", inst.sim.routePlaying);
              btn.setAttribute("aria-pressed", inst.sim.routePlaying ? "true" : "false");
            }
            stepPhysics(inst, 0);
            syncDeckUi(inst);
            emitState(inst);
            kickClock();
          });
          actWrap.appendChild(btn);
        });
        paramsWrap.appendChild(actWrap);
      }

      deck.appendChild(paramsWrap);
    }

    var hud = document.createElement("div");
    hud.className = "sim-hud-strip";
    hud.setAttribute("data-pbr-sim-hud", inst.slotId);
    inst.hudEl = hud;
    deck.appendChild(hud);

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
        (inst.scene === "pbr-motor-inka" && (inst.params.current >= 29.49 || inst.mode === "dol_inrush") && !inst.sim.nvsLatched) ||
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
        nvsLatched: false,
        tripReason: "",
        manualCurrent: false,
        tonSec: 0,
        bottleX: -1.35,
        filling: false,
        bottleFilled: false,
        activePin: "inka",
        routePlaying: false,
        routeClock: 0
      },
      telemetry: null,
      deckEl: deckEl,
      hudEl: null,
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
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (ent) {
          inst.inView = ent.isIntersecting;
          if (inst.inView) kickClock();
        });
      }, { rootMargin: "80px 0px" });
      io.observe(deckEl);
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
      // Switch to 3D tab if currently on Pinout or Photo tab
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
    emitState(heroInst);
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
    emitState(inst);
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
        params: Object.assign({}, inst.params),
        telemetry: inst.telemetry
      };
    },
    setMode: function (slotId, mode) {
      var inst = instances[slotId];
      if (!inst) return null;
      inst.sim.manualCurrent = false;
      applyModePreset(inst, mode);
      stepPhysics(inst, 0);
      syncDeckUi(inst);
      emitState(inst);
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
      stepPhysics(inst, 0);
      syncDeckUi(inst);
      emitState(inst);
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
        inst.sim.tripReason = "";
        inst.sim.manualCurrent = false;
        applyModePreset(inst, "normal");
      } else if (actionId === "play_career_route") {
        inst.sim.routePlaying = !inst.sim.routePlaying;
        inst.sim.routeClock = 0;
      }
      stepPhysics(inst, 0);
      syncDeckUi(inst);
      emitState(inst);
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
