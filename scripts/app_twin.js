/* 3D PBR Engineering Digital Twin Runtime (Simulation) */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  if (!byId("twin-scene-pdkb")) return;

  function isIdLang() {
    var lg = typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang;
    return String(lg || "en").toLowerCase().indexOf("id") === 0;
  }

  function syncFlowBtnLabel() {
    var isId = isIdLang();
    var b = byId("twin-flow-btn");
    if (b) {
      var paused = document.documentElement.classList.contains("motion-paused");
      b.setAttribute("aria-pressed", paused ? "true" : "false");
      b.textContent = paused ? (isId ? "Lanjutkan Aliran" : "Resume Flow") : (isId ? "Jeda Aliran" : "Pause Flow");
    }
    var expBtn = byId("twin-export-json");
    if (expBtn) {
      expBtn.textContent = isId ? "Ekspor Snapshot (.json)" : "Export Snapshot (.json)";
    }
  }

  var twinSlotByScene = {
    pdkb: "twin-pbr-pdkb",
    solar: "twin-pbr-solar",
    paddy: "twin-pbr-paddy",
  };
  var twinState = {
    pdkb: { cur: 50, pf: 0.85, hr: 2.0, kwh: 2944.5 },
    solar: { hour: 12, hr: 12, overcast: false, pvW: 100, ledW: 0, soc: 93 },
    paddy: { moisture: 68, moist: 68, rgb: 0.46, green: 0.46, pvV: 20.60, slaV: 12.39, lteOnline: true, nbClass: "Tanah Sangat Subur", nbFertile: true, cls: "Tanah Sangat Subur" },
  };
  function emitTwinState() {
    try {
      window.dispatchEvent(new CustomEvent("obp:twin-state", {
        detail: {
          activeTab: activeTwinScene,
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
    var cur = (iEl && iEl.value !== "" && iEl.value != null) ? Number(iEl.value) : 50;
    var pf = (pfEl && pfEl.value !== "" && pfEl.value != null) ? Number(pfEl.value) : 0.85;
    var hr = (hrEl && hrEl.value !== "" && hrEl.value != null) ? Number(hrEl.value) : 2.0;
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
    var ovEl = byId("tw-solar-overcast");
    var hr = (hrEl && hrEl.value !== "" && hrEl.value != null) ? Number(hrEl.value) : 12;
    var overcast = Boolean(ovEl && ovEl.checked);
    var isId = isIdLang();
    if (byId("tw-solar-hr-lbl")) byId("tw-solar-hr-lbl").textContent = ("00" + hr).slice(-2);
    if (hrEl) hrEl.setAttribute("aria-valuetext", ("00" + hr).slice(-2) + ":00 WIB");
    var isDay = hr >= 6 && hr <= 17;
    var pvPeak = overcast ? 35 : 100;
    var pvW = isDay ? Math.round(pvPeak * Math.sin(((hr - 6) / 11) * Math.PI)) : 0;
    var ledW = isDay ? 0 : 30;
    var nightStep = hr >= 18 ? (hr - 18) : (hr + 6);
    var soc = isDay
      ? Math.min(96, 58 + Math.round((hr - 6) * (overcast ? 1.8 : 3.45)))
      : Math.max(58, Math.round(92 - nightStep * (overcast ? 3.5 : 3.09)));
    if (byId("tw-solar-watts")) byId("tw-solar-watts").textContent = "+" + pvW + " W PV / " + ledW + " W LED (Sim)";
    if (byId("tw-solar-soc")) byId("tw-solar-soc").textContent = soc + "% (Sim)";
    if (byId("twin-solar-sky")) byId("twin-solar-sky").setAttribute("fill", isDay ? (overcast ? "#16202C" : "#102136") : "#070B10");
    if (byId("twin-solar-sun")) byId("twin-solar-sun").setAttribute("fill", isDay ? (overcast ? "#94A3B8" : "#FDE68A") : "#64748B");
    if (byId("twin-led-glow")) byId("twin-led-glow").setAttribute("fill", isDay ? "rgba(100,116,139,0.12)" : "rgba(253, 230, 138, 0.42)");
    if (byId("twin-solar-svg-txt")) {
      byId("twin-solar-svg-txt").textContent = (isId ? "[SIMULASI] " : "[SIMULATION] ") + ("00" + hr).slice(-2) + ":00 WIB · PV " + pvW + " W · LED " + (isDay ? (isId ? "MATI (0 W Siang)" : "OFF (0 W Day)") : (isId ? "MENYALA (" + ledW + " W Malam)" : "ON (" + ledW + " W Night)"));
    }
    twinState.solar = { hour: hr, hr: hr, overcast: overcast, pvW: pvW, ledW: ledW, soc: soc };
    emitTwinState();
  }
  if (byId("tw-solar-hr")) byId("tw-solar-hr").addEventListener("input", updateSolar);
  if (byId("tw-solar-overcast")) byId("tw-solar-overcast").addEventListener("change", updateSolar);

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
    var gEl = byId("tw-pad-rgb") || byId("tw-pad-green");
    var pvEl = byId("tw-pad-pv") || byId("tw-pad-irrad");
    var lteEl = byId("tw-pad-lte");
    var isId = isIdLang();

    var moist = (mEl && mEl.value !== "" && mEl.value != null) ? Number(mEl.value) : 68;
    if (!Number.isFinite(moist)) moist = 68;
    var rawRgb = (gEl && gEl.value !== "" && gEl.value != null) ? Number(gEl.value) : 0.46;
    if (!Number.isFinite(rawRgb)) rawRgb = 0.46;
    var rgbRatio = rawRgb > 1 ? Math.max(0, Math.min(1, rawRgb / 255)) : Math.max(0, Math.min(1, rawRgb));

    var pvIrrad = 80;
    var pvV = 20.60;
    if (pvEl) {
      var rawPv = Number(pvEl.value);
      if (Number.isFinite(rawPv)) {
        if (rawPv >= 12 && rawPv <= 25 && Number(pvEl.max || 100) <= 25) {
          pvV = rawPv;
          pvIrrad = Math.max(0, Math.min(100, Math.round(((pvV - 17.36) / (21.41 - 17.36)) * 100)));
        } else {
          pvIrrad = Math.max(0, Math.min(100, rawPv));
          pvV = 17.36 + (pvIrrad / 100) * (21.41 - 17.36);
        }
      }
    }
    var slaV = 11.56 + (pvIrrad / 100) * (12.60 - 11.56);
    var lteOnline = lteEl ? Boolean(lteEl.checked) : true;

    if (byId("tw-pad-moist-lbl")) byId("tw-pad-moist-lbl").textContent = moist.toFixed(0);
    if (byId("tw-pad-green-lbl")) byId("tw-pad-green-lbl").textContent = isId ? rgbRatio.toFixed(2).replace(".", ",") : rgbRatio.toFixed(2);
    if (byId("tw-pad-rgb-lbl")) byId("tw-pad-rgb-lbl").textContent = isId ? rgbRatio.toFixed(2).replace(".", ",") : rgbRatio.toFixed(2);
    if (byId("tw-pad-pv-lbl")) byId("tw-pad-pv-lbl").textContent = isId ? pvV.toFixed(2).replace(".", ",") : pvV.toFixed(2);
    if (mEl) mEl.setAttribute("aria-valuetext", moist.toFixed(0) + "%");
    if (gEl) gEl.setAttribute("aria-valuetext", rgbRatio.toFixed(2));
    if (pvEl) pvEl.setAttribute("aria-valuetext", pvV.toFixed(2) + " V");

    // Verified Thesis 2-Class Q10 Naive Bayes (NB_NUM_CLASSES=2, 56 B RAM, FC-28 93.34% n=50, TCS3200 RGB)
    var fertile = moist >= 45 && moist <= 80 && rgbRatio >= 0.34;
    var logFertile = gaussLogLik(moist, 64, 13) + gaussLogLik(rgbRatio, 0.46, 0.08);
    var logLess = gaussLogLik(moist, moist > 80 ? 90 : 32, 16) + gaussLogLik(rgbRatio, 0.28, 0.10);
    var mx = Math.max(logFertile, logLess);
    var pFertile = Math.exp(logFertile - mx);
    var pLess = Math.exp(logLess - mx);
    var confPct = Math.round((fertile ? Math.max(pFertile, pLess) : Math.max(pLess, 0.55 * (pFertile + pLess))) / (pFertile + pLess) * 100);
    confPct = Math.max(52, Math.min(99, confPct));

    var nbClass = fertile ? "Tanah Sangat Subur" : "Tanah Kurang Subur";
    var nbLabel = fertile
      ? (isId ? "Tanah Sangat Subur" : "Tanah Sangat Subur (Fertile)")
      : (isId ? "Tanah Kurang Subur" : "Tanah Kurang Subur (Less Fertile)");
    var linkTxt = lteOnline
      ? "SIM7000E 4G LTE"
      : (isId ? "MicroSD SPI (Cadangan 30 s)" : "MicroSD SPI (30 s Failover)");
    var accStr = isId ? "93,34%" : "93.34%";

    if (byId("tw-pad-class")) {
      byId("tw-pad-class").textContent = nbLabel + " · Q10 NB (" + confPct + "% Sim · FC-28 " + accStr + ")";
    }
    if (byId("tw-pad-link")) {
      byId("tw-pad-link").textContent = linkTxt;
    }
    if (byId("twin-paddy-svg-txt")) {
      byId("twin-paddy-svg-txt").textContent = "[SIM] Q10 2-CLASS NB: " + nbClass.toUpperCase() + " · " + linkTxt;
    }
    twinState.paddy = {
      moisture: moist,
      moist: moist,
      rgb: Number(rgbRatio.toFixed(2)),
      green: Number(rgbRatio.toFixed(2)),
      pvV: Number(pvV.toFixed(2)),
      slaV: Number(slaV.toFixed(2)),
      lteOnline: lteOnline,
      nbClass: nbClass,
      nbFertile: fertile,
      cls: nbClass,
    };
    emitTwinState();
  }
  ["tw-pad-moist", "tw-pad-rgb", "tw-pad-green", "tw-pad-pv", "tw-pad-irrad"].forEach(function (id) {
    if (byId(id)) byId(id).addEventListener("input", updatePaddy);
  });
  if (byId("tw-pad-lte")) byId("tw-pad-lte").addEventListener("change", updatePaddy);

  if (byId("twin-export-json")) {
    byId("twin-export-json").addEventListener("click", function () {
      var snap = {
        exported_at: new Date().toISOString(),
        source: "https://oktafianbp.github.io/twin/",
        simulated: true,
        active_scene: activeTwinScene,
        scene_a_pdkb_20kv: {
          current_a: twinState.pdkb.cur,
          power_factor: twinState.pdkb.pf,
          duration_h: twinState.pdkb.hr,
          computed_load_label: byId("tw-pdkb-kwh") ? byId("tw-pdkb-kwh").textContent : "",
        },
        scene_b_solar_led: {
          wib_hour: twinState.solar.hour,
          overcast: twinState.solar.overcast,
          pv_w: twinState.solar.pvW,
          soc_pct: twinState.solar.soc,
          dispatch_label: byId("tw-solar-watts") ? byId("tw-solar-watts").textContent : "",
          battery_soc_label: byId("tw-solar-soc") ? byId("tw-solar-soc").textContent : "",
        },
        scene_c_paddy_nb: {
          model: "Q10 2-Class Naive Bayes (FC-28 93.34%, n=50, TCS3200 RGB)",
          moisture_pct: twinState.paddy.moisture,
          tcs3200_rgb_ratio: twinState.paddy.rgb,
          pv_voltage_v: twinState.paddy.pvV,
          sla_voltage_v: twinState.paddy.slaV,
          lte_online: twinState.paddy.lteOnline,
          failover_mode: twinState.paddy.lteOnline ? "SIM7000E 4G LTE" : "MicroSD SPI 30 s",
          predicted_class: twinState.paddy.nbClass,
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
