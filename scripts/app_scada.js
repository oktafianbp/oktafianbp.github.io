/* ISA-101 control room, SBO faceplates, and ISA-18.2 alarm matrix controller. */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  var shell = byId("scada-app-shell");
  if (!shell) return;

  var state = {
    pmtClosed: true,
    lbsClosed: true,
    km1Closed: true,
    iAvg: 25.64,
    vLine: 380.0,
    tempC: 62.4,
    debounceSec: 0.0,
    nvsLatched: false,
    shortCircuitFault: false,
    ndeath: false,
    shelveRemainingSec: 0,
    sboTimeoutSec: 0,
    selectedDevice: "KM1",
    sboArmed: false,
    audioEnabled: false,
    inrushActive: false,
    inrushTimer: null,
    plot: null,
  };

  function isIdLang() {
    var lg = typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang;
    return String(lg || "en").toLowerCase().indexOf("id") === 0;
  }

  function syncToolbarLabels() {
    var isId = isIdLang();
    var flowBtn = byId("scada-flow-btn");
    if (flowBtn) {
      var paused = document.documentElement.classList.contains("motion-paused");
      flowBtn.setAttribute("aria-pressed", paused ? "true" : "false");
      flowBtn.textContent = paused
        ? (isId ? "Lanjutkan Aliran" : "Resume Flow")
        : (isId ? "Jeda Aliran" : "Pause Flow");
    }
    var audioBtn = byId("scada-audio-btn");
    if (audioBtn) {
      audioBtn.setAttribute("aria-pressed", state.audioEnabled ? "true" : "false");
      audioBtn.textContent = state.audioEnabled
        ? (isId ? "Suara: Aktif (Nada)" : "Sound: On (Chime)")
        : (isId ? "Suara: Bisu" : "Sound: Muted");
    }
  }

  var sharedAudioCtx = null;

  var alarms = [
    { id: "ALM_SC", prio: "P1 CRIT", tag: "BUS_ISC_20KA", desc: "3-Ph Bus Short-Circuit Isc >= 20.21 kA (IEC 60947-2 Icu >= 25 kA)", state: "Normal" },
    { id: "ALM_OC", prio: "P1 CRIT", tag: "I_AVG_OC", desc: "Motor Overcurrent >= 29.49 A (> 7.0 s)", state: "Normal" },
    { id: "ALM_TH", prio: "P1 CRIT", tag: "TT_101_HI", desc: "Stator / Bearing Temp >= 100.0 \u00b0C", state: "Normal" },
    { id: "ALM_SG", prio: "P2 WARN", tag: "V_BUS_SAG", desc: "Bus Undervoltage < 342.0 VAC", state: "Normal" },
    { id: "ALM_CM", prio: "P3 INFO", tag: "SPB_NDEATH", desc: "Sparkplug B RTU Heartbeat Stale", state: "Normal" },
  ];

  var soeRows = [];
  function pushSoe(tag, evt, sev) {
    soeRows.unshift({
      ts: new Date().toISOString().replace("T", " ").slice(0, 19) + "Z",
      tag: tag,
      evt: evt,
      sev: sev,
    });
    if (soeRows.length > 24) soeRows.pop();
    renderSoe();
  }

  function playChime(freq) {
    if (!state.audioEnabled) return;
    try {
      var Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      if (!sharedAudioCtx) sharedAudioCtx = new Ctx();
      if (sharedAudioCtx.state === "suspended") sharedAudioCtx.resume().catch(function () {});
      var ctx = sharedAudioCtx;
      var osc = ctx.createOscillator();
      var gain = ctx.createGain();
      osc.type = "triangle";
      osc.frequency.value = freq || 660;
      gain.gain.setValueAtTime(0.06, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.16);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.16);
    } catch (_e) {
      /* Ignore blocked autoplay contexts cleanly */
    }
  }

  function badgeClassFor(st) {
    if (st === "Unack-Active") return "alarm-unack-active";
    if (st === "Ack-Active") return "alarm-ack-active";
    if (st === "RTN-Unack") return "alarm-rtn-unack";
    if (st === "Latched") return "alarm-latched";
    if (st === "Shelved") return "alarm-shelved";
    if (st === "Suppressed/OOS") return "alarm-suppressed";
    return "alarm-normal";
  }

  function recomputeAlarms() {
    var suppressed = !state.pmtClosed && !state.shortCircuitFault;
    var conds = {
      ALM_SC: state.shortCircuitFault,
      ALM_OC: state.iAvg >= 29.49 && state.km1Closed && !state.inrushActive,
      ALM_TH: state.tempC >= 100.0,
      ALM_SG: state.vLine < 342.0,
      ALM_CM: state.ndeath,
    };

    if (conds.ALM_SC) {
      state.nvsLatched = true;
      state.km1Closed = false;
      state.pmtClosed = false;
    } else if (conds.ALM_OC || conds.ALM_TH) {
      state.nvsLatched = true;
      state.km1Closed = false;
    }

    var newP1Msgs = [];
    alarms.forEach(function (a) {
      if (suppressed && a.id !== "ALM_CM" && a.id !== "ALM_SC") {
        a.state = "Suppressed/OOS";
        return;
      }
      if (state.shelveRemainingSec > 0 && a.id === "ALM_SG") {
        a.state = "Shelved";
        return;
      }
      var active = Boolean(conds[a.id]);
      if ((a.id === "ALM_OC" || a.id === "ALM_TH" || a.id === "ALM_SC") && state.nvsLatched && !active && (a.state === "Unack-Active" || a.state === "Ack-Active" || a.state === "Latched")) {
        a.state = "Latched";
      } else if (active) {
        if (a.state === "Normal" || a.state === "RTN-Unack" || a.state === "Suppressed/OOS") {
          a.state = "Unack-Active";
          playChime(a.prio === "P1 CRIT" ? 880 : 587);
          if (a.prio === "P1 CRIT") newP1Msgs.push(a.tag + ": " + a.desc);
        }
      } else if (a.state === "Unack-Active") {
        a.state = "RTN-Unack";
      } else if (a.state === "Ack-Active" || a.state === "Suppressed/OOS") {
        a.state = "Normal";
      }
    });
    if (newP1Msgs.length && byId("scada-live-alert")) {
      byId("scada-live-alert").textContent = "CRITICAL ALARM TRIP: " + newP1Msgs.join("; ");
    }
  }

  function renderSoe() {
    var tb = byId("scada-soe-tbody");
    if (!tb) return;
    tb.replaceChildren();
    soeRows.forEach(function (r) {
      var tr = document.createElement("tr");
      [r.ts, r.tag, r.evt, r.sev].forEach(function (v) {
        var td = document.createElement("td");
        td.textContent = v;
        tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
    updateAlarmKpi();
  }

  function updateAlarmKpi() {
    var kpiEl = byId("scada-alarm-kpi");
    if (!kpiEl) return;
    var activeCnt = alarms.filter(function (x) { return x.state === "Unack-Active" || x.state === "Ack-Active" || x.state === "Latched"; }).length;
    var unackCnt = alarms.filter(function (x) { return x.state === "Unack-Active" || x.state === "RTN-Unack"; }).length;
    var shelvedCnt = alarms.filter(function (x) { return x.state === "Shelved"; }).length;
    var statusTxt = unackCnt === 0
      ? "EEMUA 191 OK (<= 1/10 min target)"
      : (unackCnt <= 2 ? "EEMUA 191 Manageable (<= 2/10 min max)" : "EEMUA 191 Burst Alert (flood > 10/10 min)");
    kpiEl.textContent = "Active: " + activeCnt + " · Unack: " + unackCnt + " · Shelved: " + shelvedCnt + " · " + statusTxt;
  }

  function renderAlarms() {
    var tb = byId("scada-alarm-tbody");
    if (!tb) return;
    tb.replaceChildren();
    alarms.forEach(function (a) {
      var tr = document.createElement("tr");
      var tdP = document.createElement("td");
      tdP.className = "mono";
      tdP.textContent = (a.prio.indexOf("P1") === 0 ? "[<>] " : a.prio.indexOf("P2") === 0 ? "[/\\] " : "[o] ") + a.prio;
      var tdT = document.createElement("td");
      tdT.className = "mono";
      tdT.textContent = a.tag;
      var tdD = document.createElement("td");
      tdD.textContent = a.desc;
      var tdS = document.createElement("td");
      var sp = document.createElement("span");
      sp.className = "alarm-badge " + badgeClassFor(a.state);
      sp.textContent = a.state;
      tdS.appendChild(sp);
      tr.appendChild(tdP);
      tr.appendChild(tdT);
      tr.appendChild(tdD);
      tr.appendChild(tdS);
      tb.appendChild(tr);
    });
    updateAlarmKpi();
  }

  function renderUplot() {
    var mount = byId("scada-uplot-box");
    if (!mount || typeof window.uPlot !== "function") return;
    var xs = [];
    var ia = [];
    var trip = [];
    var energizedPlot = state.pmtClosed && state.lbsClosed && state.km1Closed && !state.nvsLatched;
    for (var k = 0; k <= 36; k += 1) {
      var t = k * 0.25;
      xs.push(t);
      var amp = (energizedPlot && state.iAvg >= 100)
        ? state.iAvg * Math.exp(-t / 1.2) + 25.64 * (1 - Math.exp(-t / 1.2))
        : (energizedPlot ? state.iAvg + 0.4 * Math.sin(t * 2.5) : 0);
      ia.push(Number(amp.toFixed(2)));
      trip.push(29.49);
    }
    var w = Math.max(280, Math.min(720, (mount.clientWidth || 560) - 24));
    if (!state.plot) {
      mount.replaceChildren();
      state.plot = new window.uPlot({
        width: w,
        height: 220,
        title: "Real-Time 3-Phase Current vs Custom 7.0 s Trip (29.49 A)",
        scales: { x: { time: false } },
        axes: [
          { stroke: "#A6B1BC", grid: { stroke: "#222B35" }, font: "12px monospace" },
          { stroke: "#A6B1BC", grid: { stroke: "#222B35" }, font: "12px monospace" },
        ],
        series: [
          { label: "t (s)" },
          { label: "I_avg (A)", stroke: "#34D399", width: 2.2 },
          { label: (document.documentElement.lang === "id") ? "Trip 29,49 A" : "Trip 29.49 A", stroke: "#FDA4AF", width: 1.5, dash: [5, 4] },
        ],
      }, [xs, ia, trip], mount);
    } else {
      var sLabels = mount.querySelectorAll(".u-legend .u-series .u-label");
      if (sLabels.length >= 3) {
        sLabels[0].textContent = "t (s)";
        sLabels[2].textContent = (document.documentElement.lang === "id") ? "Trip 29,49 A" : "Trip 29.49 A";
      }
      state.plot.setData([xs, ia, trip]);
    }
  }

  function syncUi() {
    recomputeAlarms();
    renderAlarms();

    var pmtState = state.pmtClosed ? "CLOSED" : "OPEN";
    var pmtTxt = byId("sld-pmt-txt");
    if (pmtTxt) pmtTxt.textContent = pmtState;
    var pmtNode = byId("sld-pmt");
    if (pmtNode) pmtNode.setAttribute("aria-label", "PMT-201 " + pmtState + " - 20 kV Circuit Breaker. Click to open SBO faceplate");
    var lbsBlade = byId("sld-lbs-blade");
    if (lbsBlade) {
      lbsBlade.setAttribute("x2", state.lbsClosed ? "170" : "188");
      lbsBlade.setAttribute("y2", state.lbsClosed ? "178" : "172");
    }
    var km1State = state.nvsLatched ? "TRIPPED" : (state.km1Closed && state.pmtClosed && state.lbsClosed ? "RUN" : "OPEN");
    var km1Txt = byId("sld-km1-txt");
    if (km1Txt) km1Txt.textContent = km1State;
    var km1Node = byId("sld-km1");
    if (km1Node) km1Node.setAttribute("aria-label", "KM1 " + km1State + " - Fuji SC-N2 40 A AC-3 (Ith 60 A) Contactor. Click for Select-Before-Operate");

    var energized = state.pmtClosed && state.lbsClosed && state.km1Closed && !state.nvsLatched;
    var rotor = byId("sld-rotor-glyph");
    if (rotor) rotor.style.animationPlayState = energized ? "running" : "paused";

    var tel = byId("sld-telemetry-txt");
    if (tel) {
      tel.textContent = state.ndeath
        ? "STALE (NDEATH) · COMM_ERR · --- \u00b0C"
        : ((energized ? state.iAvg.toFixed(2) : "0.00") + " A · " + state.vLine.toFixed(1) + " V · " + state.tempC.toFixed(1) + " \u00b0C");
    }

    var sysBadge = byId("scada-sys-badge");
    if (sysBadge) {
      if (state.nvsLatched) {
        sysBadge.className = "alarm-badge alarm-latched mono";
        sysBadge.textContent = "NVS LATCHED TRIP · KM1 OPEN";
      } else if (state.ndeath) {
        sysBadge.className = "alarm-badge alarm-unack-active mono";
        sysBadge.textContent = "BAD_COMM_FAILURE (NDEATH)";
      } else {
        sysBadge.className = "alarm-badge alarm-normal mono";
        sysBadge.textContent = "SYS NORMAL · " + (energized ? state.iAvg.toFixed(2) : "0.00") + " A (As-Built)";
      }
    }

    if (byId("scada-k-i")) byId("scada-k-i").textContent = (energized ? state.iAvg.toFixed(2) : "0.00") + " A";
    if (byId("scada-k-v")) byId("scada-k-v").textContent = state.vLine.toFixed(1) + " V";
    if (byId("scada-k-t")) byId("scada-k-t").textContent = state.tempC.toFixed(1) + " \u00b0C";

    var unsBox = byId("scada-uns-box");
    var unsQ = byId("scada-uns-quality");
    if (unsBox && unsQ) {
      unsBox.classList.toggle("uns-stale", state.ndeath);
      unsQ.className = "alarm-badge mono " + (state.ndeath ? "alarm-unack-active" : "alarm-normal");
      unsQ.textContent = state.ndeath ? "NDEATH OFFLINE · QUALITY=BAD_COMM_FAILURE" : "DBIRTH ONLINE · CRC_ERR=0 · QUALITY=GOOD (192)";
    }

    var sboMap = {
      PMT: { title: "PMT-201 · 20 kV Breaker", st: state.pmtClosed ? "CLOSED (ENERGIZED)" : "OPEN (CASCADE SUPPRESS)" },
      LBS: { title: "LBS-202 · Load Break Switch", st: state.lbsClosed ? "CLOSED" : "OPEN (ISOLATED)" },
      KM1: { title: "KM1 · Fuji SC-N2 40 A AC-3 (Ith 60 A)", st: state.nvsLatched ? "NVS FAULT LATCHED" : (state.km1Closed ? "CLOSED / RUN" : "OPEN / IDLE") },
    };
    var info = sboMap[state.selectedDevice] || sboMap.KM1;
    if (byId("sbo-device-id")) byId("sbo-device-id").textContent = info.title;
    if (byId("sbo-state-txt")) byId("sbo-state-txt").textContent = info.st;
    if (byId("scada-shelve-cd")) {
      byId("scada-shelve-cd").textContent = state.shelveRemainingSec > 0 ? state.shelveRemainingSec + " s" : "Inactive";
    }
    if (byId("sbo-arm-countdown")) {
      byId("sbo-arm-countdown").textContent = state.sboArmed
        ? ("SBOw ARMED (" + state.selectedDevice + ") · Auto-cancel in " + state.sboTimeoutSec + " s (Esc to cancel)")
        : "SBOw Idle (15 s auto-cancel timeout · Hotkeys: A/R/1-5/Esc)";
    }
    try {
      var rawI = Number(state.iAvg || 0);
      window.dispatchEvent(new CustomEvent("obp:scada-state", {
        detail: {
          energized: Boolean(energized),
          pmtClosed: Boolean(state.pmtClosed),
          lbsClosed: Boolean(state.lbsClosed),
          km1Closed: Boolean(state.km1Closed),
          mode: (state.nvsLatched || state.shortCircuitFault) ? "fault" : (state.inrushActive ? "dol_inrush" : (energized ? "auto" : "open")),
          iAvg: energized ? rawI : 0,
          faultIscA: state.shortCircuitFault ? rawI : 0,
          vLine: state.vLine,
          tempC: state.tempC,
          debounceSec: Number((state.debounceSec || 0).toFixed(1)),
          nvsLatched: Boolean(state.nvsLatched),
          inrushActive: Boolean(state.inrushActive),
          shortCircuitFault: Boolean(state.shortCircuitFault),
          ndeath: Boolean(state.ndeath),
        },
      }));
    } catch (_e) {}
    renderUplot();
  }

  /* View tabs with WAI-ARIA 1.2 roving tabindex & vertical arrow keys */
  var viewHeadings = {
    "l2-sld": "L2 · 20 kV / 400 V Substation & 15 kW Motor Protection SLD",
    "l1-kpi": "L1 · Plant KPI Overview (20 kV Distribution + 15 kW Compressor)",
    "l3-diag": "L3 · uPlot 60fps Protection Curve Diagnostics",
    "soe-log": "SOE · Sequence of Events Millisecond Ledger",
    "uns-tree": "UNS · ISA-95 MQTT Sparkplug B Telemetry Quality",
  };
  var scadaTabs = Array.from(document.querySelectorAll("[data-scada-view]"));
  function activateScadaView(btn, moveFocus) {
    if (!btn) return;
    var target = btn.getAttribute("data-scada-view");
    scadaTabs.forEach(function (b) {
      var isAct = b === btn;
      b.setAttribute("aria-selected", isAct ? "true" : "false");
      b.tabIndex = isAct ? 0 : -1;
    });
    document.querySelectorAll("[data-scada-panel]").forEach(function (p) {
      p.hidden = p.id !== "scada-view-" + target;
    });
    if (byId("scada-view-heading") && viewHeadings[target]) {
      byId("scada-view-heading").textContent = viewHeadings[target];
    }
    if (target === "l3-diag") renderUplot();
    if (moveFocus) btn.focus();
  }
  scadaTabs.forEach(function (btn, idx) {
    btn.addEventListener("click", function () { activateScadaView(btn, false); });
    btn.addEventListener("keydown", function (e) {
      var nextIdx = -1;
      if (e.key === "ArrowDown" || e.key === "ArrowRight") nextIdx = (idx + 1) % scadaTabs.length;
      else if (e.key === "ArrowUp" || e.key === "ArrowLeft") nextIdx = (idx - 1 + scadaTabs.length) % scadaTabs.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = scadaTabs.length - 1;
      if (nextIdx !== -1) {
        e.preventDefault();
        activateScadaView(scadaTabs[nextIdx], true);
      }
    });
  });

  if (byId("scada-rail-toggle")) {
    byId("scada-rail-toggle").addEventListener("click", function () {
      var collapsed = shell.classList.toggle("is-rail-collapsed");
      this.setAttribute("aria-expanded", collapsed ? "false" : "true");
    });
  }

  /* SLD device selection -> SBO drawer */
  function selectDev(dev) {
    state.selectedDevice = dev;
    state.sboArmed = false;
    if (byId("sbo-exec-btn")) byId("sbo-exec-btn").disabled = true;
    syncUi();
  }
  [["sld-pmt", "PMT"], ["sld-lbs", "LBS"], ["sld-km1", "KM1"], ["sld-motor", "KM1"]].forEach(function (pair) {
    var el = byId(pair[0]);
    if (!el) return;
    el.addEventListener("click", function () { selectDev(pair[1]); });
    el.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); selectDev(pair[1]); }
    });
  });

  function disarmSbo() {
    state.sboArmed = false;
    state.sboTimeoutSec = 0;
    if (byId("sbo-exec-btn")) byId("sbo-exec-btn").disabled = true;
  }

  if (byId("sbo-arm-btn")) {
    byId("sbo-arm-btn").addEventListener("click", function () {
      state.sboArmed = true;
      state.sboTimeoutSec = 15;
      if (byId("sbo-exec-btn")) byId("sbo-exec-btn").disabled = false;
      pushSoe(state.selectedDevice, "SBOw Select-Arm staged (15 s auto-cancel timeout)", "ADVISORY");
      syncUi();
    });
  }
  if (byId("sbo-cancel-btn")) {
    byId("sbo-cancel-btn").addEventListener("click", function () {
      disarmSbo();
      syncUi();
    });
  }
  document.addEventListener("keydown", function (e) {
    var tag = e.target && e.target.tagName ? e.target.tagName.toUpperCase() : "";
    if (e.key === "Escape" && state.sboArmed) {
      disarmSbo();
      syncUi();
      return;
    }
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || e.ctrlKey || e.metaKey || e.altKey) return;
    var k = String(e.key || "").toLowerCase();
    if (k === "a" && byId("scada-ack-all")) { e.preventDefault(); byId("scada-ack-all").click(); }
    else if (k === "r" && byId("scada-reset-latch")) { e.preventDefault(); byId("scada-reset-latch").click(); }
    else if (k >= "1" && k <= "5" && scadaTabs[Number(k) - 1]) { e.preventDefault(); activateScadaView(scadaTabs[Number(k) - 1], false); }
  });
  if (byId("sbo-exec-btn")) {
    byId("sbo-exec-btn").addEventListener("click", function () {
      if (!state.sboArmed) return;
      disarmSbo();
      if (state.selectedDevice === "PMT") state.pmtClosed = !state.pmtClosed;
      else if (state.selectedDevice === "LBS") state.lbsClosed = !state.lbsClosed;
      else if (!state.nvsLatched) state.km1Closed = !state.km1Closed;
      pushSoe(state.selectedDevice, "SBO Executed state toggle", "OPERATOR");
      syncUi();
    });
  }

  /* Chaos injection buttons */
  document.querySelectorAll("[data-chaos]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll("[data-chaos]").forEach(function (b) {
        var isAct = b === btn;
        b.classList.toggle("is-active", isAct);
        b.setAttribute("aria-pressed", isAct ? "true" : "false");
      });
      if (state.inrushTimer) {
        window.clearInterval(state.inrushTimer);
        state.inrushTimer = null;
      }
      state.inrushActive = false;
      state.shortCircuitFault = false;
      var mode = btn.getAttribute("data-chaos");
      if (mode === "nominal") {
        state.iAvg = 25.64; state.vLine = 380.0; state.tempC = 62.4; state.debounceSec = 0.0; state.ndeath = false; state.pmtClosed = true; state.lbsClosed = true; state.km1Closed = true; state.nvsLatched = false;
        pushSoe("SYS", "Chaos reset: Nominal 25.64 A", "INFO");
      } else if (mode === "inrush") {
        state.inrushActive = true;
        state.debounceSec = 0.0;
        state.iAvg = 180.0; state.vLine = 376.0; state.tempC = 64.0; state.ndeath = false; state.pmtClosed = true; state.lbsClosed = true; state.km1Closed = true; state.nvsLatched = false;
        pushSoe("M1", "DOL 180 A transient active (7.0 s debounce ride-through)", "WARN");
        var elapsedMs = 0;
        state.inrushTimer = window.setInterval(function () {
          elapsedMs += 500;
          if (elapsedMs >= 7000) {
            window.clearInterval(state.inrushTimer);
            state.inrushTimer = null;
            state.inrushActive = false;
            state.debounceSec = 0.0;
            state.iAvg = 25.64;
            state.vLine = 380.0;
            pushSoe("M1", "DOL 7.0 s debounce cleared: settled at 25.64 A nominal", "INFO");
          } else {
            var frac = elapsedMs / 7000;
            state.debounceSec = Number((elapsedMs / 1000).toFixed(1));
            state.iAvg = Number((25.64 + (180.0 - 25.64) * Math.exp(-frac * 3.4)).toFixed(2));
          }
          syncUi();
        }, 500);
      } else if (mode === "overcurrent") {
        state.iAvg = 34.80; state.debounceSec = 7.0; state.km1Closed = true;
        pushSoe("I_AVG_OC", "Sustained 34.80 A >= 29.49 A trip latched to NVS", "P1 CRIT");
      } else if (mode === "pt100") {
        state.tempC = 108.0; state.debounceSec = 0.0; state.km1Closed = true;
        pushSoe("TT_101", "Bearing overheat 108.0 \u00b0C >= 100.0 \u00b0C latched", "P1 CRIT");
      } else if (mode === "sag") {
        state.vLine = 332.0; state.debounceSec = 0.0;
        pushSoe("V_BUS_SAG", "Undervoltage bus sag 332.0 VAC < 342.0 V", "P2 WARN");
      } else if (mode === "shortcircuit") {
        state.shortCircuitFault = true;
        state.debounceSec = 0.0;
        state.iAvg = 20210.0;
        state.vLine = 112.0;
        pushSoe("BUS_ISC_20KA", "3-Ph Bus Fault Isc 20.21 kA (Ip 40.54 kA) cleared by Icu >= 25 kA breaker; PMT-201 & KM1 tripped", "P1 CRIT");
      } else if (mode === "ndeath") {
        state.ndeath = true;
        pushSoe("SPB_NDEATH", "MQTT Sparkplug B NDEATH comms lost", "WARN");
      }
      syncUi();
    });
  });

  if (byId("scada-ack-all")) {
    byId("scada-ack-all").addEventListener("click", function () {
      alarms.forEach(function (a) {
        if (a.state === "Unack-Active") a.state = "Ack-Active";
        else if (a.state === "RTN-Unack") a.state = "Normal";
      });
      pushSoe("ISA-18.2", "Operator acknowledged active/RTN alarms", "OPERATOR");
      syncUi();
    });
  }
  if (byId("scada-shelve-btn")) {
    byId("scada-shelve-btn").addEventListener("click", function () {
      state.shelveRemainingSec = 60;
      pushSoe("ISA-18.2", "Shelved P2 V_BUS_SAG for 60 s countdown", "OPERATOR");
      syncUi();
    });
  }
  if (byId("scada-reset-latch")) {
    byId("scada-reset-latch").addEventListener("click", function () {
      if (state.inrushTimer) {
        window.clearInterval(state.inrushTimer);
        state.inrushTimer = null;
      }
      state.inrushActive = false;
      state.nvsLatched = false; state.shortCircuitFault = false; state.debounceSec = 0.0; state.iAvg = 25.64; state.vLine = 380.0; state.tempC = 62.4; state.pmtClosed = true; state.lbsClosed = true; state.km1Closed = true;
      alarms.forEach(function (a) { if (a.state === "Latched" || a.state === "Unack-Active" || a.state === "Ack-Active") a.state = "Normal"; });
      pushSoe("NVS_RESET", "Manual fault latch reset verified", "OPERATOR");
      syncUi();
    });
  }

  window.setInterval(function () {
    var changed = false;
    if (state.shelveRemainingSec > 0) {
      state.shelveRemainingSec -= 1;
      changed = true;
    }
    if (state.sboArmed && state.sboTimeoutSec > 0) {
      state.sboTimeoutSec -= 1;
      if (state.sboTimeoutSec <= 0) {
        disarmSbo();
        pushSoe(state.selectedDevice, "SBOw Select-Arm auto-cancelled after 15 s timeout", "ADVISORY");
      }
      changed = true;
    }
    if (changed) syncUi();
  }, 1000);

  if (byId("scada-flow-btn")) {
    byId("scada-flow-btn").addEventListener("click", function () {
      document.documentElement.classList.toggle("motion-paused");
      syncToolbarLabels();
    });
  }
  if (byId("scada-audio-btn")) {
    byId("scada-audio-btn").addEventListener("click", function () {
      state.audioEnabled = !state.audioEnabled;
      syncToolbarLabels();
      if (state.audioEnabled) playChime(660);
    });
  }
  if (byId("scada-export-soe")) {
    byId("scada-export-soe").addEventListener("click", function () {
      var lines = ["timestamp_utc,tag,event,severity"].concat(soeRows.map(function (r) {
        return [r.ts, r.tag, '"' + r.evt.replace(/"/g, '""') + '"', r.sev].join(",");
      }));
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "scada_soe_log.csv";
      a.click();
    });
  }
  if (byId("scada-export-fat")) {
    byId("scada-export-fat").addEventListener("click", async function () {
      var payload = [
        "# Signed SCADA FAT Snapshot [SIMULATED / CLEAN-ROOM]",
        "Timestamp: " + new Date().toISOString(),
        "PMT-201: " + (state.pmtClosed ? "CLOSED" : "OPEN") + " | LBS-202: " + (state.lbsClosed ? "CLOSED" : "OPEN") + " | KM1: " + (state.km1Closed ? "CLOSED" : "OPEN"),
        "I_avg: " + state.iAvg.toFixed(2) + " A | V_LL: " + state.vLine.toFixed(1) + " VAC | TT-101: " + state.tempC.toFixed(1) + " \u00b0C",
        "IEC 60947-2 Coordination Ref: 630 kVA / 400 V / 4.5% Z -> Isc 20.21 kA, Ip 40.54 kA, Breaker Icu >= 25 kA, MCCB 40 A",
        "NVS Latch: " + (state.nvsLatched ? "TRIPPED" : "CLEAR") + " | Sparkplug NDEATH: " + (state.ndeath ? "BAD_COMM_FAILURE" : "GOOD"),
      ].join("\n");
      var hex = "webcrypto-unavailable";
      if (window.crypto && window.crypto.subtle && window.TextEncoder) {
        var digest = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(payload));
        hex = Array.from(new Uint8Array(digest)).map(function (b) { return ("00" + b.toString(16)).slice(-2); }).join("");
      }
      var md = payload + "\nSHA-256 Digest: " + hex + "\n";
      var blob = new Blob([md], { type: "text/markdown;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "signed_scada_fat_report.md";
      a.click();
    });
  }

  window.addEventListener("obp:langchange", function () {
    syncToolbarLabels();
    renderUplot();
  });

  pushSoe("SYS_BOOT", "ISA-101 Control Room initialized (Nominal 25.64 A)", "INFO");
  syncToolbarLabels();
  syncUi();
})();
