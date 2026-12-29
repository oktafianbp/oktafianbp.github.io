/* 2.5D Isometric Vector Digital Twin Runtime (Simulation) */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  if (!byId("twin-scene-pdkb")) return;

  function isIdLang() {
    var lg = typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang;
    return String(lg || "en").toLowerCase().indexOf("id") === 0;
  }

  function syncFlowBtnLabel() {
    var b = byId("twin-flow-btn");
    if (!b) return;
    var paused = document.documentElement.classList.contains("motion-paused");
    var isId = isIdLang();
    b.setAttribute("aria-pressed", paused ? "true" : "false");
    b.textContent = paused ? (isId ? "Lanjutkan Aliran" : "Resume Flow") : (isId ? "Jeda Aliran" : "Pause Flow");
  }

  var twinSlotByScene = {
    pdkb: "twin-pbr-pdkb",
    solar: "twin-pbr-solar",
    paddy: "twin-pbr-paddy",
  };
  var twinState = {
    pdkb: { cur: 50, pf: 0.85, hr: 2.0, kwh: 2944.5 },
    solar: { hr: 12, pvW: 100, ledW: 0, soc: 93 },
    paddy: { moist: 72, water: 8.5, green: 0.46, cls: "LCC-4 Optimal Growth" },
  };
  function emitTwinState() {
    try {
      window.dispatchEvent(new CustomEvent("obp:twin-state", {
        detail: {
          activeScene: activeTwinScene,
          pdkb: Object.assign({}, twinState.pdkb),
          solar: Object.assign({}, twinState.solar),
          paddy: Object.assign({}, twinState.paddy),
        },
      }));
    } catch (_e) {}
  }

  if (byId("twin-flow-btn")) {
    byId("twin-flow-btn").addEventListener("click", function () {
      var paused = document.documentElement.classList.toggle("motion-paused");
      syncFlowBtnLabel();
      try {
        window.dispatchEvent(new CustomEvent("obp:twin-flow-pause", { detail: { paused: paused } }));
      } catch (_e) {}
    });
  }

  if (byId("twin-3d-tilt")) {
    byId("twin-3d-tilt").addEventListener("input", function () {
      var v = this.value;
      if (byId("twin-3d-tilt-lbl")) byId("twin-3d-tilt-lbl").textContent = v + " deg";
      this.setAttribute("aria-valuetext", v + " deg");
    });
  }

  var twinTabs = Array.from(document.querySelectorAll("[data-twin-scene]"));
  var activeTwinScene = "pdkb";
  function selectTwinTab(btn, moveFocus) {
    if (!btn) return;
    var target = btn.getAttribute("data-twin-scene") || "pdkb";
    activeTwinScene = target;
    twinTabs.forEach(function (b) {
      var active = b === btn;
      b.classList.toggle("is-active", active);
      b.setAttribute("aria-selected", active ? "true" : "false");
      b.tabIndex = active ? 0 : -1;
    });
    document.querySelectorAll("[data-twin-panel]").forEach(function (p) {
      p.hidden = p.id !== "twin-scene-" + target;
    });
    var slotId = twinSlotByScene[target];
    if (slotId && window.OBP3D_PBR && typeof window.OBP3D_PBR.loadSlotById === "function") {
      window.OBP3D_PBR.loadSlotById(slotId);
    }
    emitTwinState();
    if (moveFocus) btn.focus();
  }
  twinTabs.forEach(function (btn, idx) {
    btn.addEventListener("click", function () { selectTwinTab(btn, false); });
    btn.addEventListener("keydown", function (e) {
      var nextIdx = -1;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % twinTabs.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + twinTabs.length) % twinTabs.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = twinTabs.length - 1;
      if (nextIdx !== -1) {
        e.preventDefault();
        selectTwinTab(twinTabs[nextIdx], true);
      }
    });
  });

  function getLangLocale() {
    var lang = typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang;
    return lang === "id" ? "id-ID" : "en-US";
  }

  function updatePdkb() {
    var iEl = byId("tw-pdkb-i");
    var pfEl = byId("tw-pdkb-pf");
    var hrEl = byId("tw-pdkb-hr");
    var cur = Number((iEl && iEl.value) || 50);
    var pf = Number((pfEl && pfEl.value) || 0.85);
    var hr = Number((hrEl && hrEl.value) || 2.0);
    if (byId("tw-pdkb-i-lbl")) byId("tw-pdkb-i-lbl").textContent = cur.toFixed(1);
    if (byId("tw-pdkb-pf-lbl")) byId("tw-pdkb-pf-lbl").textContent = pf.toFixed(2);
    if (byId("tw-pdkb-hr-lbl")) byId("tw-pdkb-hr-lbl").textContent = hr.toFixed(1);
    if (iEl) iEl.setAttribute("aria-valuetext", cur.toFixed(1) + " A");
    if (pfEl) pfEl.setAttribute("aria-valuetext", "PF " + pf.toFixed(2));
    if (hrEl) hrEl.setAttribute("aria-valuetext", hr.toFixed(1) + " h");

    var pKw = (Math.sqrt(3) * 20.0 * cur * pf);
    var eKwh = pKw * hr;
    var isId = isIdLang();
    var loc = getLangLocale();
    if (byId("tw-pdkb-kwh")) byId("tw-pdkb-kwh").textContent = eKwh.toLocaleString(loc, { maximumFractionDigits: 1 }) + " kWh";
    if (byId("twin-pdkb-svg-txt")) {
      byId("twin-pdkb-svg-txt").textContent = (isId ? "[SIMULASI] 20 kV · " : "[SIMULATION] 20 kV · ") + cur.toFixed(1) + " A · PF " + pf.toFixed(2) + " · " + hr.toFixed(1) + (isId ? " jam = " : " h = ") + eKwh.toLocaleString(loc, { maximumFractionDigits: 1 }) + " kWh";
    }
    twinState.pdkb = { cur: cur, pf: pf, hr: hr, kwh: Number(eKwh.toFixed(1)) };
    emitTwinState();
  }
  ["tw-pdkb-i", "tw-pdkb-pf", "tw-pdkb-hr"].forEach(function (id) {
    if (byId(id)) byId(id).addEventListener("input", updatePdkb);
  });

  function updateSolar() {
    var hrEl = byId("tw-solar-hr");
    var hr = Number((hrEl && hrEl.value) || 12);
    var isId = isIdLang();
    if (byId("tw-solar-hr-lbl")) byId("tw-solar-hr-lbl").textContent = ("00" + hr).slice(-2);
    if (hrEl) hrEl.setAttribute("aria-valuetext", ("00" + hr).slice(-2) + ":00 WIB");
    var isDay = hr >= 6 && hr <= 17;
    var pvW = isDay ? Math.round(100 * Math.sin(((hr - 6) / 11) * Math.PI)) : 0;
    var ledW = isDay ? 0 : 30;
    var nightHr = hr >= 18 ? (hr - 17) : (hr + 7);
    var soc = isDay ? Math.min(100, 59 + Math.round((hr - 6) * 3.8)) : Math.max(59, Math.round(100 - nightHr * 3.2));
    if (byId("tw-solar-watts")) byId("tw-solar-watts").textContent = "+" + pvW + " W PV / " + ledW + " W LED (Sim)";
    if (byId("tw-solar-soc")) byId("tw-solar-soc").textContent = soc + "% (Sim)";
    if (byId("twin-solar-sky")) byId("twin-solar-sky").setAttribute("fill", isDay ? "#102136" : "#070B10");
    if (byId("twin-solar-sun")) byId("twin-solar-sun").setAttribute("fill", isDay ? "#FDE68A" : "#64748B");
    if (byId("twin-led-glow")) byId("twin-led-glow").setAttribute("fill", isDay ? "rgba(100,116,139,0.12)" : "rgba(253, 230, 138, 0.42)");
    if (byId("twin-solar-svg-txt")) {
      byId("twin-solar-svg-txt").textContent = (isId ? "[SIMULASI] " : "[SIMULATION] ") + ("00" + hr).slice(-2) + ":00 WIB · PV " + pvW + " W · LED " + (isDay ? (isId ? "MATI (0 W Siang)" : "OFF (0 W Day)") : (isId ? "MENYALA (" + ledW + " W Malam)" : "ON (" + ledW + " W Night)"));
    }
    twinState.solar = { hr: hr, pvW: pvW, ledW: ledW, soc: soc };
    emitTwinState();
  }
  if (byId("tw-solar-hr")) byId("tw-solar-hr").addEventListener("input", updateSolar);

  var CITATIONS = {
    ieee: 'H. N. P. Wisudawan, O. B. Prakosa et al., "Implementasi Penerangan Jalan Umum Berbasis Panel Surya untuk Optimalisasi Infrastruktur Desa," JUPAMU, vol. 1, no. 3, May 2026, doi: 10.66031/jupamu.v1i3.297.',
    bibtex: '@article{wisudawan2026jupamu,\n  author={Wisudawan, Hasbi Nur Prasetyo and Prakosa, Oktafian Bayu and others},\n  title={Implementasi Penerangan Jalan Umum Berbasis Panel Surya untuk Optimalisasi Infrastruktur Desa},\n  journal={JUPAMU},\n  volume={1},\n  number={3},\n  year={2026},\n  doi={10.66031/jupamu.v1i3.297}\n}',
    ris: 'TY  - JOUR\nAU  - Wisudawan, Hasbi Nur Prasetyo\nAU  - Prakosa, Oktafian Bayu\nTI  - Implementasi Penerangan Jalan Umum Berbasis Panel Surya untuk Optimalisasi Infrastruktur Desa\nJO  - JUPAMU\nVL  - 1\nIS  - 3\nPY  - 2026\nDO  - 10.66031/jupamu.v1i3.297\nER  -',
  };
  document.querySelectorAll("[data-copy-cite]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var fmt = btn.getAttribute("data-copy-cite");
      var txt = CITATIONS[fmt] || CITATIONS.ieee;
      if (typeof window.OBPCopyText === "function") window.OBPCopyText(txt, fmt.toUpperCase() + " citation copied.");
      else if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
  });

  function gaussLogLik(x, mu, sd) {
    var z = (x - mu) / sd;
    return -0.5 * z * z - Math.log(sd);
  }
  function updatePaddy() {
    var mEl = byId("tw-pad-moist");
    var wEl = byId("tw-pad-water");
    var gEl = byId("tw-pad-green");
    var isId = isIdLang();
    var moist = Number((mEl && mEl.value) || 72);
    var water = Number((wEl && wEl.value) || 8.5);
    var green = Number((gEl && gEl.value) || 0.46);
    if (byId("tw-pad-moist-lbl")) byId("tw-pad-moist-lbl").textContent = moist.toFixed(0);
    if (byId("tw-pad-water-lbl")) byId("tw-pad-water-lbl").textContent = water.toFixed(1);
    if (byId("tw-pad-green-lbl")) byId("tw-pad-green-lbl").textContent = green.toFixed(2);
    if (mEl) mEl.setAttribute("aria-valuetext", moist.toFixed(0) + "%");
    if (wEl) wEl.setAttribute("aria-valuetext", water.toFixed(1) + " cm");
    if (gEl) gEl.setAttribute("aria-valuetext", green.toFixed(2));

    var classes = [
      { name: isId ? "LCC-4 Pertumbuhan Optimal" : "LCC-4 Optimal Growth", m: [74, 10, 0.48], s: [12, 4.5, 0.06] },
      { name: isId ? "LCC-2 Defisit Nitrogen" : "LCC-2 Nitrogen Deficient", m: [66, 9, 0.31], s: [14, 5.0, 0.05] },
      { name: isId ? "Peringatan Irigasi / Genangan" : "Irrigation / Flood Alert", m: [42, 2.5, 0.38], s: [18, 3.0, 0.08] },
    ];
    if (water > 20.0) {
      if (byId("tw-pad-class")) byId("tw-pad-class").textContent = isId ? "PERINGATAN TINGGI AIR > 20 cm (Sim)" : "DEPTH > 20 cm ALERT (Sim)";
      if (byId("twin-paddy-svg-txt")) byId("twin-paddy-svg-txt").textContent = (isId ? "[SIM] TINGGI AIR > 20 cm (" : "[SIM] WATER LEVEL > 20 cm ALERT (") + water.toFixed(1) + " cm)";
      twinState.paddy = { moist: moist, water: water, green: green, cls: "DEPTH > 20 cm ALERT" };
      emitTwinState();
      return;
    }
    var logs = classes.map(function (c) {
      return gaussLogLik(moist, c.m[0], c.s[0]) + gaussLogLik(water, c.m[1], c.s[1]) + gaussLogLik(green, c.m[2], c.s[2]);
    });
    var mx = Math.max.apply(null, logs);
    var exps = logs.map(function (v) { return Math.exp(v - mx); });
    var sum = exps.reduce(function (a, b) { return a + b; }, 0);
    var bestIdx = 0;
    for (var i = 1; i < exps.length; i += 1) { if (exps[i] > exps[bestIdx]) bestIdx = i; }
    var probPct = Math.round((exps[bestIdx] / sum) * 100);
    if (byId("tw-pad-class")) byId("tw-pad-class").textContent = classes[bestIdx].name + " (" + probPct + "% Sim)";
    if (byId("twin-paddy-svg-txt")) byId("twin-paddy-svg-txt").textContent = "[SIM] GAUSSIAN NB: " + classes[bestIdx].name.toUpperCase() + " · " + probPct + "%";
    twinState.paddy = { moist: moist, water: water, green: green, cls: classes[bestIdx].name };
    emitTwinState();
  }
  ["tw-pad-moist", "tw-pad-water", "tw-pad-green"].forEach(function (id) {
    if (byId(id)) byId(id).addEventListener("input", updatePaddy);
  });

  if (byId("twin-export-json")) {
    byId("twin-export-json").addEventListener("click", function () {
      var snap = {
        exported_at: new Date().toISOString(),
        source: "https://oktafianbp.github.io/twin/",
        simulated: true,
        active_scene: activeTwinScene,
        scene_a_pdkb_20kv: {
          current_a: Number((byId("tw-pdkb-i") && byId("tw-pdkb-i").value) || 50),
          power_factor: Number((byId("tw-pdkb-pf") && byId("tw-pdkb-pf").value) || 0.85),
          duration_h: Number((byId("tw-pdkb-hr") && byId("tw-pdkb-hr").value) || 2.0),
          computed_load_label: byId("tw-pdkb-kwh") ? byId("tw-pdkb-kwh").textContent : "",
        },
        scene_b_solar_led: {
          wib_hour: Number((byId("tw-solar-hr") && byId("tw-solar-hr").value) || 12),
          dispatch_label: byId("tw-solar-watts") ? byId("tw-solar-watts").textContent : "",
          battery_soc_label: byId("tw-solar-soc") ? byId("tw-solar-soc").textContent : "",
        },
        scene_c_paddy_nb: {
          moisture_pct: Number((byId("tw-pad-moist") && byId("tw-pad-moist").value) || 72),
          water_depth_cm: Number((byId("tw-pad-water") && byId("tw-pad-water").value) || 8.5),
          green_ratio: Number((byId("tw-pad-green") && byId("tw-pad-green").value) || 0.46),
          predicted_class: byId("tw-pad-class") ? byId("tw-pad-class").textContent : "",
        },
      };
      var blob = new Blob([JSON.stringify(snap, null, 2) + "\n"], { type: "application/json;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "digital_twin_snapshot.json";
      a.click();
    });
  }

  window.addEventListener("obp:langchange", function () {
    syncFlowBtnLabel();
    updatePdkb();
    updateSolar();
    updatePaddy();
  });
  syncFlowBtnLabel();
  updatePdkb();
  updateSolar();
  updatePaddy();
})();
