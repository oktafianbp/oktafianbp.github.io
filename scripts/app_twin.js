/* Oktafian Bayu Prakosa v21.0 - /twin/ 2.5D Isometric Vector Digital Twin (Simulation) */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  if (!byId("twin-scene-pdkb")) return;

  if (byId("twin-flow-btn")) {
    byId("twin-flow-btn").addEventListener("click", function () {
      var paused = document.documentElement.classList.toggle("motion-paused");
      this.setAttribute("aria-pressed", paused ? "true" : "false");
      this.textContent = paused ? "Resume Flow" : "Pause Flow";
    });
  }

  document.querySelectorAll("[data-twin-scene]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.getAttribute("data-twin-scene");
      document.querySelectorAll("[data-twin-scene]").forEach(function (b) {
        var active = b === btn;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-selected", active ? "true" : "false");
      });
      document.querySelectorAll("[data-twin-panel]").forEach(function (p) {
        p.hidden = p.id !== "twin-scene-" + target;
      });
    });
  });

  function updatePdkb() {
    var cur = Number((byId("tw-pdkb-i") && byId("tw-pdkb-i").value) || 50);
    var pf = Number((byId("tw-pdkb-pf") && byId("tw-pdkb-pf").value) || 0.85);
    var hr = Number((byId("tw-pdkb-hr") && byId("tw-pdkb-hr").value) || 2.0);
    if (byId("tw-pdkb-i-lbl")) byId("tw-pdkb-i-lbl").textContent = cur.toFixed(1);
    if (byId("tw-pdkb-pf-lbl")) byId("tw-pdkb-pf-lbl").textContent = pf.toFixed(2);
    if (byId("tw-pdkb-hr-lbl")) byId("tw-pdkb-hr-lbl").textContent = hr.toFixed(1);

    var pKw = (Math.sqrt(3) * 20.0 * cur * pf);
    var eKwh = pKw * hr;
    if (byId("tw-pdkb-kwh")) byId("tw-pdkb-kwh").textContent = eKwh.toLocaleString("en-US", { maximumFractionDigits: 1 }) + " kWh";
    if (byId("twin-pdkb-svg-txt")) {
      byId("twin-pdkb-svg-txt").textContent = "[SIMULATION] 20 kV · " + cur.toFixed(1) + " A · PF " + pf.toFixed(2) + " · " + hr.toFixed(1) + " h = " + eKwh.toFixed(1) + " kWh";
    }
  }
  ["tw-pdkb-i", "tw-pdkb-pf", "tw-pdkb-hr"].forEach(function (id) {
    if (byId(id)) byId(id).addEventListener("input", updatePdkb);
  });

  function updateSolar() {
    var hr = Number((byId("tw-solar-hr") && byId("tw-solar-hr").value) || 12);
    if (byId("tw-solar-hr-lbl")) byId("tw-solar-hr-lbl").textContent = ("00" + hr).slice(-2);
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
      byId("twin-solar-svg-txt").textContent = "[SIMULATION] " + ("00" + hr).slice(-2) + ":00 WIB · PV " + pvW + " W · LED " + (isDay ? "OFF (0 W Day)" : "ON (" + ledW + " W Night)");
    }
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
    var moist = Number((byId("tw-pad-moist") && byId("tw-pad-moist").value) || 72);
    var water = Number((byId("tw-pad-water") && byId("tw-pad-water").value) || 8.5);
    var green = Number((byId("tw-pad-green") && byId("tw-pad-green").value) || 0.46);
    if (byId("tw-pad-moist-lbl")) byId("tw-pad-moist-lbl").textContent = moist.toFixed(0);
    if (byId("tw-pad-water-lbl")) byId("tw-pad-water-lbl").textContent = water.toFixed(1);
    if (byId("tw-pad-green-lbl")) byId("tw-pad-green-lbl").textContent = green.toFixed(2);

    var classes = [
      { name: "LCC-4 Optimal Growth", m: [74, 10, 0.48], s: [12, 4.5, 0.06] },
      { name: "LCC-2 Nitrogen Deficient", m: [66, 9, 0.31], s: [14, 5.0, 0.05] },
      { name: "Irrigation / Flood Alert", m: [42, 2.5, 0.38], s: [18, 3.0, 0.08] },
    ];
    if (water > 20.0) {
      if (byId("tw-pad-class")) byId("tw-pad-class").textContent = "DEPTH > 20 cm ALERT (Sim)";
      if (byId("twin-paddy-svg-txt")) byId("twin-paddy-svg-txt").textContent = "[SIM] WATER LEVEL > 20 cm ALERT (" + water.toFixed(1) + " cm)";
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
  }
  ["tw-pad-moist", "tw-pad-water", "tw-pad-green"].forEach(function (id) {
    if (byId(id)) byId(id).addEventListener("input", updatePaddy);
  });

  updatePdkb();
  updateSolar();
  updatePaddy();
})();
