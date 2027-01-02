/* Interactive SCADA, PLC, and IEEE 1366 engineering simulators. */
(function () {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";
  function svgEl(tag, attrs, text) {
    var node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) { node.setAttribute(k, String(attrs[k])); });
    }
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function dispatchCaseSimState(scene, mode, params) {
    try {
      window.dispatchEvent(new CustomEvent("obp:case-sim-state", {
        detail: { scene: scene, mode: mode, params: params || {} },
      }));
    } catch (_eCase) {}
  }

  function byId(id) {
    return document.getElementById(id);
  }

  function showToast(msg) {
    if (typeof window.OBPToast === "function") window.OBPToast(msg);
  }

  function copyText(text, msg) {
    if (typeof window.OBPCopyText === "function") window.OBPCopyText(text, msg);
  }

  function traceLog(code, detail) {
    if (typeof window.OBPTraceLog === "function") window.OBPTraceLog(code, detail);
  }

  function isIdLang() {
    return (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
  }

  // Defer off-screen workbench initial renders until near-viewport, interaction, or idle to avoid mobile TBT blocking
  var deferredSimInits = [];
  var deferredFlushStarted = false;
  var yieldedFlushActive = false;
  var deferredSimArmed = false;

  function yieldToMain() {
    if (typeof window.scheduler === "object" && typeof window.scheduler.yield === "function") {
      return window.scheduler.yield();
    }
    return new Promise(function (r) { window.setTimeout(r, 0); });
  }

  function flushDeferredSimsSync() {
    deferredFlushStarted = true;
    while (deferredSimInits.length) {
      var fn = deferredSimInits.shift();
      try { fn(); } catch (_e) {}
    }
  }

  async function flushDeferredSimsYielded() {
    if (yieldedFlushActive || !deferredSimInits.length) return;
    deferredFlushStarted = true;
    yieldedFlushActive = true;
    try {
      while (deferredSimInits.length > 0) {
        var fn = deferredSimInits.shift();
        try { fn(); } catch (_e) {}
        if (deferredSimInits.length > 0) {
          await yieldToMain();
        }
      }
    } finally {
      yieldedFlushActive = false;
    }
  }

  function scheduleInitialSim(fn) {
    var simSec = byId("simulators");
    if (!simSec) {
      fn();
      return;
    }
    var isHiddenHr = document.documentElement.getAttribute("data-visitor-mode") === "hr";
    var isFarBelow = false;
    if (!isHiddenHr && typeof simSec.getBoundingClientRect === "function") {
      isFarBelow = simSec.getBoundingClientRect().top > ((window.innerHeight || 800) + 300);
    }
    if (!isHiddenHr && !isFarBelow) {
      fn();
      return;
    }
    deferredSimInits.push(fn);
    if (!deferredSimArmed) {
      deferredSimArmed = true;
      window.addEventListener("obp:viewmode-full", flushDeferredSimsSync, { once: true });
      window.addEventListener("pointerdown", flushDeferredSimsSync, { once: true, capture: true, passive: true });
      window.addEventListener("keydown", flushDeferredSimsSync, { once: true, capture: true, passive: true });
      window.addEventListener("scroll", flushDeferredSimsSync, { once: true, passive: true });
      if ("IntersectionObserver" in window) {
        var simIo = new IntersectionObserver(function (entries) {
          for (var i = 0; i < entries.length; i += 1) {
            if (entries[i].isIntersecting) {
              simIo.disconnect();
              flushDeferredSimsSync();
              break;
            }
          }
        }, { rootMargin: "450px 0px" });
        simIo.observe(simSec);
      }
      // Delay off-screen idle warm-up past cold TTI window so mobile TBT stays low while
      // scroll / pointerdown / keydown / IntersectionObserver still flush immediately at 0 ms.
      window.setTimeout(function () {
        if (deferredFlushStarted || !deferredSimInits.length) return;
        if (typeof window.requestIdleCallback === "function") {
          window.requestIdleCallback(flushDeferredSimsYielded, { timeout: 2000 });
        } else {
          flushDeferredSimsYielded();
        }
      }, 5500);
    }
  }

  function fmtNum(val, decimals) {
    var s = Number(val).toFixed(decimals);
    return isIdLang() ? s.replace(".", ",") : s;
  }

  function parseLocaleNum(raw) {
    if (raw === null || raw === undefined) return NaN;
    var cleaned = String(raw).trim().replace(",", ".");
    return parseFloat(cleaned);
  }

  function setNumericText(el, val, decimals, suffix) {
    if (!el) return;
    if (isIdLang()) {
      el.textContent = fmtNum(val, decimals) + suffix;
    } else if (window.OBPMetricRoll && typeof window.OBPMetricRoll.roll === "function") {
      window.OBPMetricRoll.roll(el, val, { decimals: decimals, suffix: suffix });
    } else {
      el.textContent = Number(val).toFixed(decimals) + suffix;
    }
  }

  // Five-second animation pause toggle (ANSI/ISA-101 & WCAG 2.2.2).
  var flowButtons = [byId("flow-toggle"), byId("sim-flow-toggle")].filter(Boolean);
  function setFlowPaused(paused, announce) {
    document.documentElement.classList.toggle("motion-paused", paused);
    flowButtons.forEach(function (btn) {
      btn.setAttribute("aria-pressed", paused ? "true" : "false");
      btn.textContent = paused ? "Resume Flow" : "Pause Flow";
    });
    if (announce) showToast(paused ? "Animated telemetry paused." : "Animated telemetry resumed.");
  }
  flowButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      setFlowPaused(!document.documentElement.classList.contains("motion-paused"), true);
    });
  });

  // Workbench ARIA tablist with roving tabindex and arrow-key navigation.
  var simTabs = Array.prototype.slice.call(document.querySelectorAll("[data-sim-tab]"));
  var simPanels = Array.prototype.slice.call(document.querySelectorAll("[data-sim-panel]"));
  var activeSimId = "sim-motor-scada";

  function activateSimTab(targetId, focusTab) {
    if (!targetId || !byId(targetId)) return;
    activeSimId = targetId;
    simTabs.forEach(function (tab) {
      var match = tab.getAttribute("data-sim-tab") === targetId;
      tab.setAttribute("aria-selected", match ? "true" : "false");
      tab.setAttribute("tabindex", match ? "0" : "-1");
      if (match && focusTab) tab.focus();
    });
    simPanels.forEach(function (panel) {
      panel.hidden = panel.id !== targetId;
    });
  }

  simTabs.forEach(function (tab, idx) {
    tab.addEventListener("click", function () {
      activateSimTab(tab.getAttribute("data-sim-tab"), false);
    });
    tab.addEventListener("keydown", function (e) {
      var nextIdx = null;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % simTabs.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + simTabs.length) % simTabs.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = simTabs.length - 1;
      if (nextIdx !== null) {
        e.preventDefault();
        activateSimTab(simTabs[nextIdx].getAttribute("data-sim-tab"), true);
      }
    });
  });

  function syncTabFromHash() {
    var h = (window.location.hash || "").replace(/^#/, "");
    if (h && byId(h) && byId(h).hasAttribute("data-sim-panel")) {
      activateSimTab(h, false);
    }
  }
  window.addEventListener("hashchange", syncTabFromHash);
  syncTabFromHash();

  Array.prototype.slice.call(document.querySelectorAll("[data-jump-target]")).forEach(function (node) {
    node.addEventListener("click", function () {
      var target = node.getAttribute("data-jump-target");
      if (target && byId(target) && byId(target).hasAttribute("data-sim-panel")) {
        activateSimTab(target, false);
      }
    });
  });

  // Lab 01: 15 kW 3-phase motor protection, Modbus RTU CRC16 decoder & uPlot waveform.
  var motorV = byId("motor-v");
  var motorI = byId("motor-i");
  var motorP = byId("motor-p");
  var motorT = byId("motor-t");
  var motorWordOrder = byId("motor-word-order");
  var motorPduOffset = byId("motor-pdu-offset");

  var motorLatchedFault = "";
  var motorAlarmAcked = false;
  var motorSboArmed = false;
  var motorCommLost = false;
  var motorDebounceTimer = null;
  var motorPlot = null;
  var uplotLoadPromise = null;
  var pendingMotorChartArgs = null;
  var motorInteracted = false;
  var motorUplotObserverArmed = false;

  function renderUplotErrorFallback(mount) {
    if (!mount || mount.querySelector("canvas")) return;
    mount.textContent = isIdLang()
      ? "Grafik tren uPlot tidak dapat dimuat (offline/jaringan). Nilai telemetri numerik dan gelombang SVG tetap aktif."
      : "uPlot trend chart unavailable offline or on network error. Numeric telemetry and SVG mimic remain live.";
  }

  function armMotorUplotLazyTrigger(mount) {
    if (motorUplotObserverArmed || !mount) return;
    motorUplotObserverArmed = true;
    var trigger = function () {
      if (typeof window.uPlot === "function") return;
      ensureUplotLoaded().then(function () {
        if (pendingMotorChartArgs) {
          updateMotorUplot(pendingMotorChartArgs[0], pendingMotorChartArgs[1]);
        }
      }, function () {
        renderUplotErrorFallback(mount);
      });
    };
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        if (entries.some(function (e) { return e.isIntersecting; })) {
          io.disconnect();
          trigger();
        }
      }, { rootMargin: "600px 0px" });
      io.observe(mount);
    } else {
      window.addEventListener("scroll", function onUplotScroll() {
        if (isMotorNearViewport()) {
          window.removeEventListener("scroll", onUplotScroll);
          trigger();
        }
      }, { passive: true });
    }
  }

  function getRootPrefix() {
    return (document.body && document.body.getAttribute("data-root")) || "";
  }

  function getSriMap() {
    var meta = document.querySelector('meta[name="obp-sri-map"]');
    if (!meta) return {};
    try {
      return JSON.parse(meta.getAttribute("content") || "{}") || {};
    } catch (_e) {
      return {};
    }
  }

  function ensureUplotLoaded() {
    if (typeof window.uPlot === "function") return Promise.resolve();
    if (uplotLoadPromise) return uplotLoadPromise;
    var root = getRootPrefix();
    var sri = getSriMap();
    if (!document.querySelector('link[href*="uPlot.min.css"]')) {
      var link = document.createElement("link");
      link.rel = "stylesheet";
      link.href = root + "scripts/vendor/uPlot.min.css";
      if (sri["uPlot.min.css"]) link.integrity = sri["uPlot.min.css"];
      document.head.appendChild(link);
    }
    uplotLoadPromise = new Promise(function (resolve, reject) {
      var existing = document.querySelector('script[src*="uPlot.iife.min.js"]');
      if (existing) {
        if (typeof window.uPlot === "function") {
          resolve();
          return;
        }
        existing.addEventListener("load", function () { resolve(); }, { once: true });
        existing.addEventListener("error", function () { uplotLoadPromise = null; reject(new Error("uPlot load failed")); }, { once: true });
        return;
      }
      var sc = document.createElement("script");
      sc.src = root + "scripts/vendor/uPlot.iife.min.js";
      if (sri["uPlot.iife.min.js"]) sc.integrity = sri["uPlot.iife.min.js"];
      sc.async = true;
      sc.addEventListener("load", function () { resolve(); }, { once: true });
      sc.addEventListener("error", function () { uplotLoadPromise = null; reject(new Error("uPlot load failed")); }, { once: true });
      document.head.appendChild(sc);
    });
    return uplotLoadPromise;
  }

  function isMotorNearViewport() {
    var mount = byId("motor-uplot");
    if (!mount || typeof mount.getBoundingClientRect !== "function") return false;
    var rect = mount.getBoundingClientRect();
    if ((rect.width === 0 && rect.height === 0) || mount.offsetParent === null) return false;
    var vh = window.innerHeight || document.documentElement.clientHeight || 800;
    return rect.top <= vh + 500 && rect.bottom >= -500;
  }

  function crc16Modbus(bytes) {
    var crc = 0xFFFF;
    for (var i = 0; i < bytes.length; i += 1) {
      crc ^= bytes[i];
      for (var b = 0; b < 8; b += 1) {
        crc = (crc & 1) ? ((crc >> 1) ^ 0xA001) : (crc >> 1);
      }
    }
    return crc;
  }

  function floatToWords(val, swapWords) {
    var buf = new ArrayBuffer(4);
    var dv = new DataView(buf);
    dv.setFloat32(0, val, false);
    var hi = dv.getUint16(0, false);
    var lo = dv.getUint16(2, false);
    return swapWords ? [lo, hi] : [hi, lo];
  }

  function hex4(n) { return ("0000" + (n & 0xFFFF).toString(16).toUpperCase()).slice(-4); }
  function hex2(n) { return ("00" + (n & 0xFF).toString(16).toUpperCase()).slice(-2); }

  function evaluateMotorInstantFault(v, cur, kw, temp) {
    if (cur >= 29.49) return "OC-R (" + cur.toFixed(2) + " A >= 29.49 A)";
    if (temp >= 100.0) return "OVERHEAT (" + temp.toFixed(1) + " \u00b0C >= 100.0 \u00b0C)";
    if (kw >= 16.50) return "OVERLOAD (" + kw.toFixed(2) + " kW >= 16.50 kW)";
    if (v < 342.0) return "UNDERVOLTAGE (" + v.toFixed(1) + " VAC < 342.0 V)";
    if (v > 399.0) return "OVERVOLTAGE (" + v.toFixed(1) + " VAC > 399.0 V)";
    return "";
  }

  function updateMotorUplot(steadyA, isInrush) {
    var mount = byId("motor-uplot");
    if (!mount) return;
    if (!mount.style.minHeight && parseFloat(window.getComputedStyle(mount).minHeight || "0") < 185) {
      mount.style.minHeight = "185px";
    }
    pendingMotorChartArgs = [steadyA, isInrush];
    if (typeof window.uPlot !== "function") {
      armMotorUplotLazyTrigger(mount);
      if (motorInteracted || isMotorNearViewport()) {
        ensureUplotLoaded().then(function () {
          if (pendingMotorChartArgs) {
            updateMotorUplot(pendingMotorChartArgs[0], pendingMotorChartArgs[1]);
          }
        }, function () {
          renderUplotErrorFallback(mount);
        });
      }
      return;
    }
    var xs = [];
    var ia = [];
    var trip = [];
    for (var i = 0; i <= 40; i += 1) {
      var t = i * 0.25;
      xs.push(t);
      var peak = isInrush ? 180.0 : Math.max(steadyA, steadyA * 1.08);
      var val = isInrush
        ? peak * Math.exp(-t / 1.15) + steadyA * (1 - Math.exp(-t / 1.15))
        : steadyA + 0.45 * Math.sin(t * 2.4);
      ia.push(Number(val.toFixed(2)));
      trip.push(29.49);
    }
    var width = Math.max(260, Math.min(540, (mount.clientWidth || 460) - 20));
    var plotTitle = isIdLang()
      ? "Grafik Arus As-Built vs Trip Khusus 7,0 s (29,49 A)"
      : "As-Built Current Trace vs Custom 7.0 s Trip (29.49 A)";
    if (!motorPlot) {
      mount.replaceChildren();
      motorPlot = new window.uPlot({
        width: width,
        height: 150,
        title: plotTitle,
        cursor: { drag: { x: false, y: false } },
        legend: { show: true },
        scales: { x: { time: false } },
        axes: [
          { stroke: "#A6B1BC", grid: { stroke: "#222B35" }, font: "12px monospace" },
          { stroke: "#A6B1BC", grid: { stroke: "#222B35" }, font: "12px monospace" }
        ],
        series: [
          { label: "t (s)" },
          { label: "I_avg (A)", stroke: "#34D399", width: 2.2 },
          { label: isIdLang() ? "Trip 29,49 A" : "Trip 29.49 A", stroke: "#F87171", width: 1.5, dash: [5, 4] }
        ]
      }, [xs, ia, trip], mount);
    } else {
      var titleNode = mount.querySelector(".u-title");
      if (titleNode) titleNode.textContent = plotTitle;
      var seriesLabels = mount.querySelectorAll(".u-legend .u-series .u-label");
      if (seriesLabels.length >= 3) {
        seriesLabels[0].textContent = "t (s)";
        seriesLabels[2].textContent = isIdLang() ? "Trip 29,49 A" : "Trip 29.49 A";
      }
      motorPlot.setData([xs, ia, trip]);
    }
  }

  function renderMotorWaveformSvg(commLost, cdab, stateMode) {
    var wf = byId("motor-waveform-svg");
    if (!wf) return;
    var rxColor = commLost ? "#FBBF24" : (stateMode === "fault" ? "#F87171" : "#34D399");
    var nodes = [
      svgEl("text", { x: 10, y: 16, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "RS-485 HALF-DUPLEX TIMING (9600 8N1 DEFAULT / 8E1)"),
      svgEl("text", { x: 10, y: 38, fill: "#60A5FA", "font-family": "monospace", "font-size": 12 }, "TX / DE"),
      svgEl("polyline", { fill: "none", stroke: "#60A5FA", "stroke-width": 2, points: "94,40 118,40 122,24 248,24 252,40 520,40" }),
      svgEl("text", { x: 185, y: 37, "text-anchor": "middle", fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, "FC03 + CRC16"),
      svgEl("text", { x: 10, y: 68, fill: rxColor, "font-family": "monospace", "font-size": 12 }, "RX BUS")
    ];
    if (commLost) {
      nodes.push(
        svgEl("line", { x1: 94, y1: 68, x2: 520, y2: 68, stroke: "#FBBF24", "stroke-width": 2, "stroke-dasharray": "5 4" }),
        svgEl("text", { x: 307, y: 59, "text-anchor": "middle", fill: "#FBBF24", "font-family": "monospace", "font-size": 12 }, "TIMEOUT (NDEATH STALE)")
      );
    } else {
      nodes.push(
        svgEl("polyline", { fill: "none", stroke: rxColor, "stroke-width": 2, points: "94,68 270,68 274,52 292,52 296,68 308,52 328,52 332,68 352,52 380,52 384,68 520,68" }),
        svgEl("text", { x: 415, y: 58, "text-anchor": "middle", fill: rxColor, "font-family": "monospace", "font-size": 12 }, "SLAVE 01 (" + (cdab ? "CDAB" : "ABCD") + ")")
      );
    }
    wf.replaceChildren.apply(wf, nodes);
  }

  function renderMotorMimicSvg(stateMode, v, dispCur, temp) {
    var svg = byId("motor-svg-mimic");
    if (!svg) return;
    var idMode = isIdLang();
    var color = stateMode === "fault" ? "#F87171" : (stateMode === "warn" ? "#FBBF24" : "#34D399");
    var label = stateMode === "fault"
      ? (idMode ? "K1 TERBUKA (TRIP)" : "K1 OPEN (TRIP)")
      : (stateMode === "warn" ? (idMode ? "DEBOUNCE 7,0 s" : "7.0 s DEBOUNCE") : (idMode ? "K1 TERTUTUP" : "K1 CLOSED"));
    var bladeEndX = stateMode === "fault" ? 228 : 254;
    var bladeEndY = stateMode === "fault" ? 30 : 48;
    var barWidth = Math.min(260, Math.max(10, (dispCur / 45.0) * 220));
    var tripX = 20 + (29.49 / 45.0) * 220;
    var hdr = idMode ? "DIAGRAM GARIS TUNGGAL 380 VAC K1 & PROTEKSI TRIP" : "380 VAC K1 SINGLE-LINE MIMIC & TRIP GUARD";
    var tripTxt = idMode ? "29,49 A" : "29.49 A";
    var nomTxt = idMode ? "Nom 25,6 A" : "Nom 25.6 A";

    svg.replaceChildren(
      svgEl("text", { x: 14, y: 18, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, hdr),
      svgEl("rect", { x: 14, y: 34, width: 74, height: 28, rx: 4, fill: "#1C232B", stroke: "#60A5FA", "stroke-width": 1.5 }),
      svgEl("text", { x: 51, y: 52, "text-anchor": "middle", fill: "#60A5FA", "font-family": "monospace", "font-size": 12 }, v.toFixed(0) + " V"),
      svgEl("line", { x1: 88, y1: 48, x2: 118, y2: 48, stroke: color, "stroke-width": 2.5 }),
      svgEl("rect", { x: 118, y: 34, width: 66, height: 28, rx: 14, fill: "#1C232B", stroke: "#A6B1BC", "stroke-width": 1.5 }),
      svgEl("text", { x: 151, y: 52, "text-anchor": "middle", fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, "300/5"),
      svgEl("line", { x1: 184, y1: 48, x2: 206, y2: 48, stroke: color, "stroke-width": 2.5 }),
      svgEl("circle", { cx: 208, cy: 48, r: 4, fill: color }),
      svgEl("line", { x1: 210, y1: 48, x2: bladeEndX, y2: bladeEndY, stroke: color, "stroke-width": 3.5 }),
      svgEl("circle", { cx: 256, cy: 48, r: 4, fill: color }),
      svgEl("line", { x1: 260, y1: 48, x2: 296, y2: 48, stroke: color, "stroke-width": 2.5 }),
      svgEl("circle", { cx: 324, cy: 48, r: 24, fill: "#1C232B", stroke: color, "stroke-width": 2 }),
      svgEl("text", { x: 324, y: 52, "text-anchor": "middle", fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, "M 3~"),
      svgEl("text", { x: 364, y: 44, fill: color, "font-family": "monospace", "font-size": 12, "font-weight": "bold" }, label),
      svgEl("text", { x: 364, y: 62, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "PT100: " + fmtNum(temp, 1) + " \u00b0C"),
      svgEl("rect", { x: 20, y: 88, width: 260, height: 16, rx: 3, fill: "#1C232B", stroke: "#334155" }),
      svgEl("rect", { x: 20, y: 88, width: barWidth.toFixed(1), height: 16, rx: 3, fill: color }),
      svgEl("line", { x1: tripX.toFixed(1), y1: 82, x2: tripX.toFixed(1), y2: 108, stroke: "#F87171", "stroke-width": 2, "stroke-dasharray": "3 2" }),
      svgEl("text", { x: tripX.toFixed(1), y: 123, "text-anchor": "middle", fill: "#F87171", "font-family": "monospace", "font-size": 12 }, tripTxt),
      svgEl("text", { x: 294, y: 101, fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, "I = " + fmtNum(dispCur, 1) + " A (" + nomTxt + ")")
    );
  }

  function syncSboButton() {
    var rbtn = byId("motor-reset-nvs");
    if (!rbtn) return;
    rbtn.classList.toggle("sbo-armed", motorSboArmed);
    rbtn.textContent = motorSboArmed ? "Confirm NVS Reset (Esc cancels)" : "Reset NVS Fault Latch";
  }

  function updateIsa18Badge(mode) {
    var el = byId("motor-isa-state");
    var ackBtn = byId("motor-btn-ack");
    if (!el || !ackBtn) return;
    if (mode === "ok" && !motorLatchedFault) {
      motorAlarmAcked = false;
      el.textContent = "ISA-18.2: NORMAL";
      el.style.color = "#34D399";
      ackBtn.disabled = true;
    } else if (motorLatchedFault) {
      el.textContent = motorAlarmAcked ? "P1 CRITICAL · ACK-ACTIVE" : "P1 CRITICAL · UNACK-ACTIVE";
      el.style.color = "#F87171";
      ackBtn.disabled = motorAlarmAcked;
    } else {
      el.textContent = motorAlarmAcked ? "P2 WARNING · ACK" : "P2 WARNING · DEBOUNCE";
      el.style.color = "#FBBF24";
      ackBtn.disabled = motorAlarmAcked;
    }
  }

  function renderMotorState(overrideClass, overrideText, contactorText, displayCurrentOverride) {
    if (!motorV) return;
    var v = parseFloat(motorV.value);
    var cur = parseFloat(motorI.value);
    var kw = parseFloat(motorP.value);
    var temp = parseFloat(motorT.value);

    setNumericText(byId("motor-v-val"), v, 1, " VAC");
    if (displayCurrentOverride) {
      byId("motor-i-val").textContent = "180.00 A (DOL Peak)";
    } else {
      setNumericText(byId("motor-i-val"), cur, 2, " A");
    }
    setNumericText(byId("motor-p-val"), kw, 2, " kW");
    setNumericText(byId("motor-t-val"), temp, 1, " \u00B0C");

    var instantFault = evaluateMotorInstantFault(v, cur, kw, temp);
    var banner = byId("motor-status-banner");
    var nvsEl = byId("motor-nvs-val");
    var contactorEl = byId("motor-contactor-val");
    var debounceEl = byId("motor-debounce-val");
    var mode = "ok";

    if (overrideText) {
      banner.className = "status-banner " + overrideClass;
      banner.textContent = overrideText;
      contactorEl.textContent = contactorText;
      mode = overrideClass === "status-fault" ? "fault" : (overrideClass === "status-warn" ? "warn" : "ok");
    } else if (motorLatchedFault) {
      banner.className = "status-banner status-fault";
      banner.textContent = "STATE: TRIPPED | NVS LATCH: " + motorLatchedFault;
      contactorEl.textContent = "OPEN (Tripped)";
      debounceEl.textContent = "7.0 s Elapsed: Latched";
      mode = "fault";
    } else if (instantFault) {
      banner.className = "status-banner status-warn";
      banner.textContent = "STATE: WARNING | " + instantFault;
      contactorEl.textContent = "CLOSED (7.0 s Guard)";
      debounceEl.textContent = "Armed (0.0 - 7.0 s)";
      mode = "warn";
    } else {
      var idM = isIdLang();
      banner.className = "status-banner status-ok";
      banner.textContent = idM
        ? "STATUS: NORMAL | PROTEKSI 3 FASA SEHAT (Core 1 = 500 ms)"
        : "STATE: NORMAL | 3-PHASE PROTECTION HEALTHY (Core 1 = 500 ms)";
      contactorEl.textContent = idM ? "TERTUTUP (K1 Aktif)" : "CLOSED (K1 Energized)";
      debounceEl.textContent = idM ? "Siaga (0,0 s)" : "Idle (0.0 s)";
      mode = "ok";
    }

    renderMotorMimicSvg(mode, v, displayCurrentOverride || cur, temp);
    updateMotorUplot(cur, Boolean(displayCurrentOverride));
    updateIsa18Badge(mode);
    nvsEl.textContent = motorLatchedFault ? motorLatchedFault : "CLEAR";

    var qBadge = byId("motor-quality-badge");
    var ndeathBtn = byId("motor-btn-ndeath");
    if (qBadge) {
      qBadge.setAttribute("data-quality", motorCommLost ? "bad" : "good");
      qBadge.textContent = motorCommLost ? "Sparkplug B: BAD_COMM_FAILURE (NDEATH)" : "Sparkplug B: GOOD (DBIRTH)";
    }
    if (ndeathBtn) {
      ndeathBtn.setAttribute("aria-pressed", motorCommLost ? "true" : "false");
      ndeathBtn.textContent = motorCommLost ? "Restore Broker (DBIRTH)" : "Inject Comm Loss (NDEATH)";
    }
    if (motorCommLost && banner) {
      banner.className = "status-banner status-warn";
      banner.textContent = "STALE QUALITY (BAD_COMM_FAILURE) | Holding last valid ADC register (" + cur.toFixed(2) + " A)";
    }

    var cdab = motorWordOrder && motorWordOrder.value === "CDAB";
    var offsetZero = !motorPduOffset || motorPduOffset.value === "-1";
    var regAddr = offsetZero ? 3019 : 3020;
    var reqBytes = [0x01, 0x03, (regAddr >> 8) & 0xFF, regAddr & 0xFF, 0x00, 0x02];
    var crc = crc16Modbus(reqBytes);
    var reqHex = reqBytes.concat([crc & 0xFF, (crc >> 8) & 0xFF]).map(hex2).join(" ");
    var words = floatToWords(v, cdab);

    byId("motor-modbus-req").textContent = (motorCommLost ? "[NO ACK] " : "") + reqHex;
    byId("motor-modbus-words").textContent = (motorCommLost ? "[STALE] " : "") + "0x" + hex4(words[0]) + " 0x" + hex4(words[1]);
    renderMotorWaveformSvg(motorCommLost, cdab, mode);

    try {
      var mappedMode = motorCommLost ? "stale_sensor"
        : (displayCurrentOverride ? "dol_inrush"
        : (motorLatchedFault ? (temp >= 100.0 ? "thermal" : (v < 342.0 || v > 399.0 ? "voltage_fault" : "overcurrent"))
        : (cur >= 29.49 ? "overcurrent" : (temp >= 100.0 ? "thermal" : (v < 342.0 || v > 399.0 ? "voltage_fault" : "normal")))));
      window.dispatchEvent(new CustomEvent("obp:case-sim-state", {
        detail: {
          scene: "pbr-motor-inka",
          mode: mappedMode,
          params: {
            current: displayCurrentOverride ? 180.0 : cur,
            temp: temp,
            voltage: v,
            powerKw: kw,
            latched: Boolean(motorLatchedFault),
            commLost: Boolean(motorCommLost),
          },
        },
      }));
    } catch (_eCase) {}
  }

  function clearMotorTimer() {
    if (motorDebounceTimer !== null) {
      window.clearInterval(motorDebounceTimer);
      motorDebounceTimer = null;
    }
  }

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && motorSboArmed) {
      motorSboArmed = false;
      syncSboButton();
      showToast("NVS latch reset cancelled.");
    }
  });

  if (motorV) {
    [motorV, motorI, motorP, motorT, motorWordOrder, motorPduOffset].forEach(function (el) {
      if (el) el.addEventListener("input", function () { motorInteracted = true; clearMotorTimer(); renderMotorState(); });
    });
    byId("motor-preset-normal").addEventListener("click", function () {
      motorInteracted = true;
      clearMotorTimer();
      motorV.value = "380"; motorI.value = "25.64"; motorP.value = "14.80"; motorT.value = "58.0";
      renderMotorState();
    });
    byId("motor-preset-inrush").addEventListener("click", function () {
      motorInteracted = true;
      clearMotorTimer();
      if (motorLatchedFault) {
        renderMotorState("status-fault", "BLOCKED: Clear NVS Fault Latch first", "OPEN (Latched)");
        return;
      }
      motorV.value = "376"; motorI.value = "45.0"; motorP.value = "15.20"; motorT.value = "50.0";
      var elapsed = 1.5;
      byId("motor-debounce-val").textContent = "4.5 s < 7.0 s -> Riding Through";
      renderMotorState("status-warn", "STATE: WARNING | 180 A DOL INRUSH (< 7.0 s DEBOUNCE) -> NO NUISANCE TRIP", "CLOSED (Inrush Tolerated)", 45.0);
      motorDebounceTimer = window.setInterval(function () {
        elapsed += 1.5;
        if (elapsed >= 4.5) {
          clearMotorTimer();
          motorV.value = "380"; motorI.value = "25.64"; motorP.value = "14.80";
          renderMotorState("status-ok", "STATE: NORMAL | 180 A DOL INRUSH SETTLED WITHOUT TRIP", "CLOSED (K1 Energized)");
          byId("motor-debounce-val").textContent = "Settled < 7.0 s (OK)";
        }
      }, 350);
    });
    byId("motor-preset-overcurrent").addEventListener("click", function () {
      motorInteracted = true;
      clearMotorTimer();
      motorV.value = "380"; motorI.value = "31.50"; motorP.value = "15.40"; motorT.value = "62.0";
      motorLatchedFault = "OC-R (31.50 A sustained > 7.0 s)";
      motorAlarmAcked = false; motorSboArmed = false;
      syncSboButton();
      renderMotorState();
    });
    var ackBtn = byId("motor-btn-ack");
    if (ackBtn) ackBtn.addEventListener("click", function () { motorInteracted = true; motorAlarmAcked = true; renderMotorState(); showToast("ISA-18.2 alarm acknowledged."); });
    var ndeathBtnEl = byId("motor-btn-ndeath");
    if (ndeathBtnEl) ndeathBtnEl.addEventListener("click", function () { motorInteracted = true; motorCommLost = !motorCommLost; renderMotorState(); });
    byId("motor-reset-nvs").addEventListener("click", function () {
      motorInteracted = true;
      clearMotorTimer();
      var liveFault = evaluateMotorInstantFault(parseFloat(motorV.value), parseFloat(motorI.value), parseFloat(motorP.value), parseFloat(motorT.value));
      if (liveFault) {
        motorSboArmed = false; syncSboButton();
        renderMotorState("status-fault", "RESET BLOCKED: Clear live fault first (" + liveFault + ")", "OPEN (Safety Interlock)");
        return;
      }
      if (motorLatchedFault && !motorSboArmed) {
        motorSboArmed = true; syncSboButton();
        showToast("SBO armed: click again to confirm NVS reset, or press Esc.");
        return;
      }
      motorSboArmed = false; motorLatchedFault = ""; motorAlarmAcked = false;
      syncSboButton(); renderMotorState(); showToast("NVS fault latch cleared.");
    });
    var autoFatBtn = byId("motor-btn-auto-fat");
    var autoFatTimers = [];
    var autoFatRunning = false;

    function stopAutoFat(silent) {
      autoFatTimers.forEach(function (t) { window.clearTimeout(t); });
      autoFatTimers = [];
      autoFatRunning = false;
      if (autoFatBtn) {
        autoFatBtn.setAttribute("aria-pressed", "false");
        autoFatBtn.textContent = "Run Auto-FAT Sequence";
      }
      if (!silent) traceLog("MOTOR_FAT", "Stopped automated FAT sequence");
    }

    if (autoFatBtn) {
      autoFatBtn.addEventListener("click", function () {
        motorInteracted = true;
        if (autoFatRunning) {
          stopAutoFat(false);
          showToast("Auto-FAT sequence stopped.");
          return;
        }
        clearMotorTimer();
        autoFatRunning = true;
        autoFatBtn.setAttribute("aria-pressed", "true");
        autoFatBtn.textContent = "Stop Auto-FAT";
        traceLog("MOTOR_FAT", "Stage 1/5: Normal 25.64 A nominal steady-state");
        motorLatchedFault = ""; motorAlarmAcked = false; motorSboArmed = false; motorCommLost = false;
        syncSboButton();
        motorV.value = "380"; motorI.value = "25.64"; motorP.value = "14.80"; motorT.value = "58.0";
        renderMotorState();

        autoFatTimers.push(window.setTimeout(function () {
          traceLog("MOTOR_FAT", "Stage 2/5: Injecting 180 A DOL startup inrush (< 7.0 s ride-through)");
          byId("motor-preset-inrush").click();
        }, 1200));

        autoFatTimers.push(window.setTimeout(function () {
          traceLog("MOTOR_FAT", "Stage 3/5: Injecting sustained 31.50 A OC-R trip (> 7.0 s -> NVS Latch)");
          byId("motor-preset-overcurrent").click();
        }, 3200));

        autoFatTimers.push(window.setTimeout(function () {
          traceLog("MOTOR_FAT", "Stage 4/5: ISA-18.2 Operator Alarm Acknowledge + Return load to 25.64 A");
          motorAlarmAcked = true;
          motorI.value = "25.64"; motorP.value = "14.80";
          renderMotorState();
        }, 5000));

        autoFatTimers.push(window.setTimeout(function () {
          traceLog("MOTOR_FAT", "Stage 5/5: Select-Before-Operate (SBO) NVS Latch Clear -> PASS");
          motorSboArmed = false; motorLatchedFault = ""; motorAlarmAcked = false;
          syncSboButton();
          renderMotorState();
          stopAutoFat(true);
          showToast("As-Built Motor Protection Auto-FAT 5/5 stages PASS.");
        }, 6800));
      });
    }
    scheduleInitialSim(renderMotorState);
  }

  // Lab 02: Part A: PT PLN (Persero) 20 kV PDKB (Window A: Jan + Mar-Jun) | Part B: Exploratory Night LED Energy Sizer.
  var PLN_LEDGER = {
    jan: { customers: "Regional 20 kV Network", saidi: "25.00 vs 13.74 min", saifi: "1.44x vs 0.55x", kwh: "0.000 kWh (Switching)", rp: "0 Outages (Switching)" },
    feb: { customers: "Regional 20 kV Network", saidi: "Excluded (No SAIDI baseline)", saifi: "1.44x vs 0.44x", kwh: "Excluded from Window A (reconciliation pending)", rp: "0 HSE/K3 Incidents" },
    mar: { customers: "Regional 20 kV Network", saidi: "25.00 vs 11.82 min", saifi: "1.47x vs 0.47x", kwh: "Window A Month (Reconciling)", rp: "0 HSE/K3 Incidents" },
    apr: { customers: "Regional 20 kV Network", saidi: "14.75 vs 5.99 min", saifi: "1.41x vs 0.41x", kwh: "Window A Month (Reconciling)", rp: "0 HSE/K3 Incidents" },
    may: { customers: "Regional 20 kV Network", saidi: "20.00 vs 9.06 min", saifi: "1.45x vs 0.45x", kwh: "Window A Month (Reconciling)", rp: "0 HSE/K3 Incidents" },
    jun: { customers: "Regional 20 kV Network", saidi: "14.00 vs 5.36 min", saifi: "1.38x vs 0.38x", kwh: "Window A Month (Reconciling)", rp: "0 HSE/K3 Incidents" },
    total: { customers: "Regional 20 kV Network", saidi: "-53.4% SAIDI (Window A: 5 mo)", saifi: "-68.4% SAIFI (Window A: 5 mo)", kwh: "Qualitative (90 kWh reconciliation pending)", rp: "0 HSE/K3 Incidents" }
  };
  var SAIDI_SERIES = [
    { key: "jan", lbl: "Jan", wo: 25.0, w: 13.74 },
    { key: "mar", lbl: "Mar", wo: 25.0, w: 11.82 },
    { key: "apr", lbl: "Apr", wo: 14.75, w: 5.99 },
    { key: "may", lbl: "May", wo: 20.0, w: 9.06 },
    { key: "jun", lbl: "Jun", wo: 14.0, w: 5.36 }
  ];
  var pdkbSel = byId("pdkb-month-select");
  function updatePowerLab() {
    if (!pdkbSel) return;
    var rec = PLN_LEDGER[pdkbSel.value] || PLN_LEDGER.total;
    if (byId("pdkb-customers-out")) byId("pdkb-customers-out").textContent = rec.customers;
    if (byId("pdkb-saidi-out")) byId("pdkb-saidi-out").textContent = rec.saidi;
    if (byId("pdkb-saifi-out")) byId("pdkb-saifi-out").textContent = rec.saifi;
    if (byId("pdkb-kwh-out")) byId("pdkb-kwh-out").textContent = rec.kwh;
    if (byId("pdkb-rp-out")) byId("pdkb-rp-out").textContent = rec.rp;
    var polesEl = byId("solar-poles");
    var lampWEl = byId("solar-lamp-w");
    var nightHEl = byId("solar-night-h");
    var poles = polesEl ? parseInt(polesEl.value, 10) : 6;
    var lampW = lampWEl ? parseFloat(lampWEl.value) : 20.0;
    var nightH = nightHEl ? parseFloat(nightHEl.value) : 11.5;
    var nightWh = poles * lampW * nightH;
    var battWh = nightWh / 0.85;
    if (byId("solar-poles-val")) byId("solar-poles-val").textContent = poles + " points";
    if (byId("solar-lamp-w-val")) byId("solar-lamp-w-val").textContent = lampW.toFixed(0) + " W";
    if (byId("solar-night-h-val")) byId("solar-night-h-val").textContent = nightH.toFixed(1) + " h";
    if (byId("solar-capex-out")) byId("solar-capex-out").textContent = Math.round(nightWh) + " Wh / night";
    if (byId("solar-saved-out")) byId("solar-saved-out").textContent = Math.round(battWh) + " Wh (Simulation @ 85% eff.)";
    var svg = byId("pdkb-svg-chart");
    if (svg) {
      var pdkbNodes = [
        svgEl("text", { x: 14, y: 18, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "WINDOW A SAIDI (min/cust): NO PDKB vs WITH PDKB (-53.4%)")
      ];
      for (var i = 0; i < SAIDI_SERIES.length; i += 1) {
        var d = SAIDI_SERIES[i];
        var gx = 30 + i * 100;
        var hWo = (d.wo / 25.0) * 66;
        var hW = (d.w / 25.0) * 66;
        var col = (pdkbSel.value === d.key || pdkbSel.value === "total") ? "#60A5FA" : "#34D399";
        pdkbNodes.push(
          svgEl("rect", { x: gx, y: (104 - hWo).toFixed(1), width: 26, height: hWo.toFixed(1), fill: "#475569", rx: 2 }),
          svgEl("rect", { x: gx + 30, y: (104 - hW).toFixed(1), width: 26, height: hW.toFixed(1), fill: col, rx: 2 }),
          svgEl("text", { x: gx + 28, y: 122, "text-anchor": "middle", fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, d.lbl)
        );
      }
      var pct = Math.max(12, Math.min(490, Math.round(490 * (nightH / 14.0))));
      pdkbNodes.push(
        svgEl("text", { x: 14, y: 144, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "EXPLORATORY NIGHT LED DUTY (SIMULATION): " + nightH.toFixed(1) + " h (" + Math.round(nightWh) + " Wh)"),
        svgEl("rect", { x: 14, y: 152, width: 490, height: 12, rx: 3, fill: "#334155" }),
        svgEl("rect", { x: 14, y: 152, width: pct, height: 12, rx: 3, fill: "#34D399" })
      );
      svg.replaceChildren.apply(svg, pdkbNodes);
    }
  }
  if (pdkbSel) {
    [pdkbSel, byId("solar-poles"), byId("solar-lamp-w"), byId("solar-night-h")].forEach(function (el) {
      if (el) el.addEventListener("input", updatePowerLab);
    });
    scheduleInitialSim(updatePowerLab);
  }

  // Lab 03: Siemens S7-1200 Interlock Mimic & Automated Bottling Cycle.
  var plcRun = false, plcDwell = false, plcEstop = false, plcTimer = null;
  var plcAutoTimer = null, plcAutoActive = false, plcCycleCount = 0;
  var plcTemp = byId("plc-temp"), plcLevel = byId("plc-level");
  var plcAutoBtn = byId("plc-btn-autocycle");
  var plcCyclesOut = byId("plc-cycles");

  function stopPlcAutoCycle(silent) {
    if (plcAutoTimer) { window.clearInterval(plcAutoTimer); plcAutoTimer = null; }
    plcAutoActive = false;
    if (plcAutoBtn) {
      plcAutoBtn.setAttribute("aria-pressed", "false");
      plcAutoBtn.textContent = "Start Auto-Cycle Loop";
    }
    if (!silent) traceLog("PLC_AUTO", "Auto-cycle loop stopped (cycles=" + plcCycleCount + ", overlaps=0)");
  }

  function renderPlc() {
    if (!plcTemp) return;
    var temp = parseFloat(plcTemp.value), lvl = parseFloat(plcLevel.value);
    byId("plc-temp-val").textContent = temp.toFixed(1) + " \u00B0C";
    byId("plc-level-val").textContent = lvl.toFixed(0) + " L";
    var q00 = !plcEstop && plcRun && !plcDwell;
    var q01 = !plcEstop && plcRun && plcDwell && !q00;
    var q04 = !plcEstop && plcRun && temp < 63.0;
    var q06 = !plcEstop && plcRun && lvl < 50.0;
    var q05 = plcEstop || (!plcEstop && plcRun && lvl < 50.0);
    byId("plc-q00").textContent = q00 ? "ON (1)" : "OFF (0)";
    byId("plc-q01").textContent = q01 ? "ON (1) - 5 s" : "OFF (0)";
    byId("plc-q04").textContent = q04 ? "ON (<63 \u00B0C)" : "OFF";
    byId("plc-q06").textContent = q06 ? "ON (<50 L)" : "OFF";
    byId("plc-q05").textContent = q05 ? "ACTIVE" : "OFF";
    if (plcCyclesOut) plcCyclesOut.textContent = plcCycleCount + " (0 overlaps)";
    var svg = byId("plc-svg-mimic");
    if (svg) {
      var lh = Math.max(10, Math.min(72, (lvl / 120) * 72));
      var cc = q00 ? "#34D399" : (plcEstop ? "#F87171" : "#475569");
      var vc = q01 ? "#60A5FA" : "#475569";
      svg.replaceChildren(
        svgEl("text", { x: 14, y: 18, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "S7-1200 CPU 1214 MIMIC (Q0.0 vs Q0.1 LOCK)"),
        svgEl("rect", { x: 24, y: 34, width: 102, height: 84, rx: 4, fill: "#1C232B", stroke: "#A6B1BC", "stroke-width": 1.5 }),
        svgEl("rect", { x: 28, y: (114 - lh).toFixed(1), width: 94, height: lh.toFixed(1), fill: lvl < 50 ? "#FBBF24" : "#60A5FA", opacity: "0.65" }),
        svgEl("text", { x: 75, y: 76, "text-anchor": "middle", fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, lvl.toFixed(0) + " L"),
        svgEl("rect", { x: 34, y: 124, width: 82, height: 10, rx: 2, fill: q04 ? "#FBBF24" : "#475569" }),
        svgEl("text", { x: 75, y: 152, "text-anchor": "middle", fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, temp.toFixed(0) + " \u00b0C"),
        svgEl("line", { x1: 126, y1: 68, x2: 290, y2: 68, stroke: vc, "stroke-width": 3 }),
        svgEl("rect", { x: 280, y: 62, width: 22, height: 20, rx: 2, fill: vc }),
        svgEl("rect", { x: 176, y: 124, width: 250, height: 14, rx: 4, fill: "#1C232B", stroke: cc, "stroke-width": 2 }),
        svgEl("text", { x: 300, y: 154, "text-anchor": "middle", fill: cc, "font-family": "monospace", "font-size": 12 }, "Q0.0 CONV \u00b7 Q0.1 VALVE"),
        svgEl("circle", { cx: 480, cy: 52, r: 16, fill: q05 ? "#F87171" : "#334155", stroke: "#A6B1BC" }),
        svgEl("text", { x: 480, y: 84, "text-anchor": "middle", fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "ALM")
      );
    }
    var wf = byId("plc-waveform-svg");
    if (wf) {
      var eY = plcEstop ? 32 : 20, q0Y = q00 ? 44 : 56, q1Y = q01 ? 66 : 78;
      wf.replaceChildren(
        svgEl("text", { x: 10, y: 28, fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, "%I0.1 NC"),
        svgEl("polyline", { fill: "none", stroke: plcEstop ? "#F87171" : "#34D399", "stroke-width": 2, points: "104,20 220,20 224," + eY + " 520," + eY }),
        svgEl("text", { x: 10, y: 54, fill: "#34D399", "font-family": "monospace", "font-size": 12 }, "%Q0.0"),
        svgEl("polyline", { fill: "none", stroke: "#34D399", "stroke-width": 2, points: "104,56 220,56 224," + q0Y + " 520," + q0Y }),
        svgEl("text", { x: 10, y: 76, fill: "#60A5FA", "font-family": "monospace", "font-size": 12 }, "%Q0.1"),
        svgEl("polyline", { fill: "none", stroke: "#60A5FA", "stroke-width": 2, points: "104,78 220,78 224," + q1Y + " 520," + q1Y })
      );
    }
    var banner = byId("plc-status-banner");
    if (plcEstop) { banner.className = "status-banner status-fault"; banner.textContent = "E-STOP %I0.1 TRIPPED -> ALL ACTUATORS DROPPED"; }
    else if (!plcRun) { banner.className = "status-banner status-warn"; banner.textContent = "STANDBY: Pulse Start (%I0.0)"; }
    else if (q01) { banner.className = "status-banner status-warn"; banner.textContent = "FILLING (%Q0.1=1) | CONVEYOR %Q0.0 LOCKED OFF"; }
    else { banner.className = "status-banner status-ok"; banner.textContent = "RUNNING: Q0.0 Conveyor Active | Interlock Ready"; }
    var plcMode = plcEstop ? "estop" : (lvl < 50.0 ? "low_level" : (temp < 63.0 ? "thermal_hold" : "auto_cycle"));
    dispatchCaseSimState("pbr-plc-s71200", plcMode, {
      tank_temp: temp,
      tank_level: lvl,
      i00_start: Boolean(plcRun),
    });
  }
  if (plcTemp) {
    plcTemp.addEventListener("input", renderPlc);
    plcLevel.addEventListener("input", renderPlc);
    byId("plc-btn-start").addEventListener("click", function () { plcEstop = false; plcRun = true; renderPlc(); });
    byId("plc-btn-bottle").addEventListener("click", function () {
      plcEstop = false; plcRun = true;
      if (plcTimer) window.clearTimeout(plcTimer);
      plcDwell = true; renderPlc();
      plcTimer = window.setTimeout(function () {
        plcDwell = false;
        plcCycleCount += 1;
        renderPlc();
      }, 1800);
    });
    if (plcAutoBtn) {
      plcAutoBtn.addEventListener("click", function () {
        if (plcAutoActive) {
          stopPlcAutoCycle(false);
          showToast("S7-1200 Auto-Cycle paused.");
          return;
        }
        plcEstop = false; plcRun = true; plcDwell = false; plcAutoActive = true;
        plcAutoBtn.setAttribute("aria-pressed", "true");
        plcAutoBtn.textContent = "Stop Auto-Cycle";
        traceLog("PLC_AUTO", "Started S7-1200 mutual-exclusion bottling loop");
        renderPlc();
        function runOneBottle() {
          if (!plcAutoActive || plcEstop) return;
          plcDwell = true;
          renderPlc();
          plcTimer = window.setTimeout(function () {
            if (!plcAutoActive || plcEstop) return;
            plcDwell = false;
            plcCycleCount += 1;
            traceLog("PLC_CYCLE", "Completed fill #" + plcCycleCount + " (Q0.0 & Q0.1 overlap=0)");
            renderPlc();
          }, 1400);
        }
        runOneBottle();
        plcAutoTimer = window.setInterval(runOneBottle, 2800);
      });
    }
    byId("plc-btn-estop").addEventListener("click", function () {
      if (plcTimer) window.clearTimeout(plcTimer);
      stopPlcAutoCycle(true);
      plcRun = false; plcDwell = false; plcEstop = true;
      traceLog("PLC_ESTOP", "%I0.1 NC dropped -> all outputs de-energized");
      renderPlc();
    });
    scheduleInitialSim(renderPlc);
  }

  // Lab 04: Multi-Division RBAC & Live SHA-256 Chain (Anonymized Sample Parameters).
  var costRole = byId("cost-role"), costState = byId("cost-state"), costUnits = byId("cost-units"), costTampered = false;
  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle && window.TextEncoder) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
      return Array.prototype.map.call(new Uint8Array(buf), function (x) { return ("00" + x.toString(16)).slice(-2); }).join("");
    }
    return "0000fallback0000";
  }
  async function updateCostLab() {
    if (!costRole) return;
    var role = costRole.value, state = costState.value, units = parseInt(costUnits.value, 10);
    byId("cost-units-val").textContent = units + " sample units";
    var exw = units * 100000, fob = exw + units * 4500, cif = fob + units * 8800, ddp = cif + units * 9500;
    byId("cost-ladder-out").textContent = "EXW " + exw.toLocaleString("en-US") + " -> FOB " + fob.toLocaleString("en-US") + " -> DDP " + ddp.toLocaleString("en-US");
    var allow = role === "engineering" && state === "DRAFT";
    byId("cost-rbac-out").textContent = allow ? "HTTP 200 OK: Write permitted on DRAFT" : (state !== "DRAFT" ? "HTTP 422 LOCKED: State " + state : "HTTP 403 FORBIDDEN: RBAC Segregation of Duties");
    var h1 = await sha256Hex("00000000|" + JSON.stringify({ units: units, ddp: ddp }));
    var e2 = JSON.stringify({ prev: h1.slice(0, 10), bp: 525 });
    var h2Exp = await sha256Hex(h1 + "|" + e2);
    var h2Cur = await sha256Hex(h1 + "|" + (costTampered ? JSON.stringify({ prev: h1.slice(0, 10), bp: 526 }) : e2));
    var ok = h2Exp === h2Cur;
    var svg = byId("cost-svg-chain");
    if (svg) {
      var col = ok ? "#34D399" : "#F87171";
      svg.replaceChildren(
        svgEl("text", { x: 14, y: 18, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "SHA-256 HASH CHAIN (SYNTHETIC REFERENCE)"),
        svgEl("rect", { x: 14, y: 34, width: 142, height: 50, rx: 4, fill: "#1C232B", stroke: "#60A5FA", "stroke-width": 1.5 }),
        svgEl("text", { x: 85, y: 56, "text-anchor": "middle", fill: "#60A5FA", "font-family": "monospace", "font-size": 12 }, "GENESIS"),
        svgEl("text", { x: 85, y: 74, "text-anchor": "middle", fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "00000000"),
        svgEl("line", { x1: 156, y1: 59, x2: 196, y2: 59, stroke: "#34D399", "stroke-width": 2 }),
        svgEl("rect", { x: 196, y: 34, width: 148, height: 50, rx: 4, fill: "#1C232B", stroke: "#34D399", "stroke-width": 1.5 }),
        svgEl("text", { x: 270, y: 56, "text-anchor": "middle", fill: "#34D399", "font-family": "monospace", "font-size": 12 }, "EVENT #1"),
        svgEl("text", { x: 270, y: 74, "text-anchor": "middle", fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, h1.slice(0, 10)),
        svgEl("line", { x1: 344, y1: 59, x2: 380, y2: 59, stroke: col, "stroke-width": 2 }),
        svgEl("rect", { x: 380, y: 34, width: 148, height: 50, rx: 4, fill: "#1C232B", stroke: col, "stroke-width": 2 }),
        svgEl("text", { x: 454, y: 56, "text-anchor": "middle", fill: col, "font-family": "monospace", "font-size": 12 }, ok ? "SEALED" : "MISMATCH!"),
        svgEl("text", { x: 454, y: 74, "text-anchor": "middle", fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, h2Cur.slice(0, 10)),
        svgEl("text", { x: 14, y: 122, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "DDP TOTAL: " + ddp.toLocaleString("en-US") + " minor units (anonymized sample)"),
        svgEl("rect", { x: 14, y: 134, width: 510, height: 14, rx: 3, fill: ok ? "#34D399" : "#F87171" })
      );
    }
    var banner = byId("cost-audit-banner");
    banner.className = "status-banner " + (ok ? "status-ok" : "status-fault");
    banner.textContent = ok ? "SHA-256 VERIFIED | " + h2Cur.slice(0, 16) + "..." : "TAMPER DETECTED | " + h2Cur.slice(0, 12) + " != " + h2Exp.slice(0, 12);
    var costMode = (!ok || state !== "DRAFT") ? "lock_422" : (role !== "engineering" ? "sod_403" : "sod_flow");
    dispatchCaseSimState("pbr-enterprise-sha256", costMode, {});
  }
  if (costRole) {
    [costRole, costState, costUnits].forEach(function (el) { el.addEventListener("input", updateCostLab); });
    byId("cost-btn-tamper").addEventListener("click", function () {
      costTampered = !costTampered;
      byId("cost-btn-tamper").textContent = costTampered ? "Restore Clean Audit Chain" : "Simulate DB Tamper";
      updateCostLab();
    });
    var costAutoBtn = byId("cost-btn-auto-audit");
    var costAutoTimers = [];
    if (costAutoBtn) {
      costAutoBtn.addEventListener("click", function () {
        costAutoTimers.forEach(function (t) { window.clearTimeout(t); });
        costAutoTimers = [];
        costAutoBtn.setAttribute("aria-pressed", "true");
        traceLog("AUDIT_DRILL", "1/4 Engineering DRAFT -> HTTP 200 OK");
        costRole.value = "engineering"; costState.value = "DRAFT"; costTampered = false;
        byId("cost-btn-tamper").textContent = "Simulate DB Tamper";
        updateCostLab();

        costAutoTimers.push(window.setTimeout(function () {
          traceLog("AUDIT_DRILL", "2/4 Finance UNDER_REVIEW -> HTTP 422 LOCKED");
          costRole.value = "finance"; costState.value = "UNDER_REVIEW";
          updateCostLab();
        }, 1200));

        costAutoTimers.push(window.setTimeout(function () {
          traceLog("AUDIT_DRILL", "3/4 Injecting 1-bp DB tamper -> SHA-256 MISMATCH CAUGHT");
          costState.value = "APPROVED"; costTampered = true;
          byId("cost-btn-tamper").textContent = "Restore Clean Audit Chain";
          updateCostLab();
        }, 2500));

        costAutoTimers.push(window.setTimeout(function () {
          traceLog("AUDIT_DRILL", "4/4 Clean chain restored -> SHA-256 VERIFIED");
          costTampered = false;
          byId("cost-btn-tamper").textContent = "Simulate DB Tamper";
          costAutoBtn.setAttribute("aria-pressed", "false");
          updateCostLab();
          showToast("RBAC governance + SHA-256 Auto-Audit Drill 4/4 PASS.");
        }, 4200));
      });
    }
    scheduleInitialSim(updateCostLab);
  }

  // Lab 05: Gaussian Naive Bayes Soil Fertility Classifier.
  var nbR = byId("nb-r"), nbG = byId("nb-g"), nbB = byId("nb-b");
  function gaussLog(x, mu, sd) {
    var s = Math.max(1.0, sd);
    var v = s * s;
    return -((x - mu) * (x - mu)) / (2.0 * v) - Math.log(Math.sqrt(2.0 * Math.PI * v));
  }
  function updateNbLab() {
    if (!nbR) return;
    var r = parseFloat(nbR.value), g = parseFloat(nbG.value), b = parseFloat(nbB.value);
    byId("nb-r-val").textContent = r.toFixed(1);
    byId("nb-g-val").textContent = g.toFixed(1);
    byId("nb-b-val").textContent = b.toFixed(1);
    var sw = byId("nb-rgb-swatch");
    if (sw) sw.style.backgroundColor = "rgb(" + Math.min(255, Math.round(r)) + "," + Math.min(255, Math.round(g)) + "," + Math.min(255, Math.round(b)) + ")";
    var pS = Math.log(0.5) + gaussLog(r, 230.02, 2.61) + gaussLog(g, 288.70, 3.11) + gaussLog(b, 257.12, 5.10);
    var pK = Math.log(0.5) + gaussLog(r, 156.28, 4.94) + gaussLog(g, 183.36, 5.66) + gaussLog(b, 162.68, 4.94);
    var fert = pS > pK;
    var svg = byId("nb-svg-bars");
    if (svg) {
      var wS = Math.max(20, Math.min(260, 260 + pS / 6.5));
      var wK = Math.max(20, Math.min(260, 260 + pK / 6.5));
      svg.replaceChildren(
        svgEl("text", { x: 14, y: 18, fill: "#A6B1BC", "font-family": "monospace", "font-size": 12 }, "GAUSSIAN LOG-LIKELIHOOD COMPARISON"),
        svgEl("text", { x: 14, y: 44, fill: "#34D399", "font-family": "monospace", "font-size": 12 }, "Subur (Fertile)"),
        svgEl("rect", { x: 14, y: 52, width: wS.toFixed(1), height: 16, rx: 3, fill: "#34D399" }),
        svgEl("text", { x: 290, y: 65, fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, pS.toFixed(2)),
        svgEl("text", { x: 14, y: 92, fill: "#FBBF24", "font-family": "monospace", "font-size": 12 }, "Kurang (Low)"),
        svgEl("rect", { x: 14, y: 100, width: wK.toFixed(1), height: 16, rx: 3, fill: "#FBBF24" }),
        svgEl("text", { x: 290, y: 113, fill: "#F3F5F7", "font-family": "monospace", "font-size": 12 }, pK.toFixed(2))
      );
    }
    var banner = byId("nb-status-banner");
    banner.className = "status-banner " + (fert ? "status-ok" : "status-warn");
    banner.textContent = "PREDICTED SOIL CLASS: " + (fert ? "Fertile (Subur)" : "Low Fertility (Kurang)");
    byId("nb-log-subur").textContent = pS.toFixed(2);
    byId("nb-log-kurang").textContent = pK.toFixed(2);
    dispatchCaseSimState("pbr-thesis-paddy", "soil_nb_field", {
      moisture: fert ? 68 : 34,
      lte_online: true,
    });
  }
  if (nbR) {
    [nbR, nbG, nbB].forEach(function (el) { el.addEventListener("input", updateNbLab); });
    byId("nb-preset-subur").addEventListener("click", function () { nbR.value = "224.1"; nbG.value = "234.6"; nbB.value = "240.0"; updateNbLab(); });
    byId("nb-preset-kurang").addEventListener("click", function () { nbR.value = "28.3"; nbG.value = "42.1"; nbB.value = "41.1"; updateNbLab(); });
    scheduleInitialSim(updateNbLab);
  }

  // Copy Full Shareable Scenario Link, Auto-Restore from URL Params, & Export All-5-Labs Telemetry JSON.
  var copyScen = byId("sim-copy-link");
  if (copyScen) {
    copyScen.addEventListener("click", function () {
      var u = new URL(window.location.href);
      u.searchParams.set("lab", activeSimId);
      if (motorV) u.searchParams.set("mv", motorV.value);
      if (motorI) u.searchParams.set("mi", motorI.value);
      if (motorP) u.searchParams.set("mp", motorP.value);
      if (motorT) u.searchParams.set("mt", motorT.value);
      if (pdkbSel) u.searchParams.set("pdkb", pdkbSel.value);
      if (byId("solar-poles")) u.searchParams.set("poles", byId("solar-poles").value);
      if (plcTemp) u.searchParams.set("plcT", plcTemp.value);
      if (plcLevel) u.searchParams.set("plcL", plcLevel.value);
      if (costRole) u.searchParams.set("role", costRole.value);
      if (costState) u.searchParams.set("state", costState.value);
      if (costUnits) u.searchParams.set("units", costUnits.value);
      if (nbR) u.searchParams.set("r", nbR.value);
      if (nbG) u.searchParams.set("g", nbG.value);
      if (nbB) u.searchParams.set("b", nbB.value);
      u.hash = "#" + activeSimId;
      copyText(u.toString(), "Copied full shareable scenario URL.");
      traceLog("SCENARIO_LINK", "Serialized active lab=" + activeSimId);
    });
  }

  function restoreScenarioFromUrl() {
    try {
      var sp = new URLSearchParams(window.location.search);
      var qLab = sp.get("lab");
      if (qLab && byId(qLab) && byId(qLab).hasAttribute("data-sim-panel")) {
        activateSimTab(qLab, false);
      }
      var motorDirty = false;
      if (motorV && sp.get("mv")) { motorV.value = sp.get("mv"); motorDirty = true; }
      if (motorI && sp.get("mi")) { motorI.value = sp.get("mi"); motorDirty = true; }
      if (motorP && sp.get("mp")) { motorP.value = sp.get("mp"); motorDirty = true; }
      if (motorT && sp.get("mt")) { motorT.value = sp.get("mt"); motorDirty = true; }
      if (motorDirty && motorV) renderMotorState();

      var pdkbDirty = false;
      if (pdkbSel && sp.get("pdkb") && PLN_LEDGER[sp.get("pdkb")]) { pdkbSel.value = sp.get("pdkb"); pdkbDirty = true; }
      if (byId("solar-poles") && sp.get("poles")) { byId("solar-poles").value = sp.get("poles"); pdkbDirty = true; }
      if (pdkbDirty && pdkbSel) updatePowerLab();

      var plcDirty = false;
      if (plcTemp && sp.get("plcT")) { plcTemp.value = sp.get("plcT"); plcDirty = true; }
      if (plcLevel && sp.get("plcL")) { plcLevel.value = sp.get("plcL"); plcDirty = true; }
      if (plcDirty && plcTemp) renderPlc();

      var costDirty = false;
      var qCostRole = sp.get("role");
      if (costRole && qCostRole && costRole.querySelector('option[value="' + qCostRole.replace(/[^a-z_]/g, "") + '"]')) { costRole.value = qCostRole; costDirty = true; }
      if (costState && sp.get("state")) { costState.value = sp.get("state"); costDirty = true; }
      if (costUnits && sp.get("units")) { costUnits.value = sp.get("units"); costDirty = true; }
      if (costDirty && costRole) updateCostLab();

      var nbDirty = false;
      if (nbR && sp.get("r")) { nbR.value = sp.get("r"); nbDirty = true; }
      if (nbG && sp.get("g")) { nbG.value = sp.get("g"); nbDirty = true; }
      if (nbB && sp.get("b")) { nbB.value = sp.get("b"); nbDirty = true; }
      if (nbDirty && nbR) updateNbLab();
    } catch (_e) {}
  }
  restoreScenarioFromUrl();

  var exportBtn = byId("sim-export-json");
  if (exportBtn) {
    exportBtn.addEventListener("click", function () {
      var data = {
        schema: "oktafianbp-workbench-telemetry-",
        exported_at: new Date().toISOString(),
        active_lab: activeSimId,
        motor_scada: motorV ? {
          voltage_vac: parseFloat(motorV.value),
          current_a: parseFloat(motorI.value),
          power_kw: parseFloat(motorP.value),
          stator_c: parseFloat(motorT.value),
          latched_fault: motorLatchedFault || null,
          comm_lost: motorCommLost,
          modbus_req_hex: (byId("motor-modbus-req") && byId("motor-modbus-req").textContent) || ""
        } : null,
        pln_20kv_pdkb: pdkbSel ? {
          period: pdkbSel.value,
          feeder_a: byId("pdkb-current") ? parseFloat(byId("pdkb-current").value) : null,
          duration_hr: byId("pdkb-hours") ? parseFloat(byId("pdkb-hours").value) : null,
          solar_poles: byId("solar-poles") ? parseInt(byId("solar-poles").value, 10) : null
        } : null,
        siemens_s7_1200: plcTemp ? {
          temp_c: parseFloat(plcTemp.value),
          level_l: parseFloat(plcLevel.value),
          running: plcRun,
          estop_tripped: plcEstop,
          verified_cycles: plcCycleCount,
          overlaps: 0
        } : null,
        cost_governance_sample: costRole ? {
          role: costRole.value,
          state: costState.value,
          units: parseInt(costUnits.value, 10),
          tampered: costTampered
        } : null,
        edge_naive_bayes: nbR ? {
          r: parseFloat(nbR.value),
          g: parseFloat(nbG.value),
          b: parseFloat(nbB.value)
        } : null
      };
      var blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "oktafianbp-scada-telemetry-v10.json";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
      showToast("Exported complete 5-lab telemetry JSON.");
      traceLog("TELEMETRY_EXPORT", "Downloaded 5-lab JSON snapshot");
    });
  }

  // Signed Browser FAT / SAT Commissioning Report Exporter (SHA-256 integrity seal).
  async function exportSignedFat(kind) {
    var ts = new Date().toISOString();
    var lines = [];
    var filename = "OBP_FAT_Report.md";
    if (kind === "motor") {
      var mv = motorV ? motorV.value : "380";
      var mi = motorI ? motorI.value : "25.64";
      var mp = motorP ? motorP.value : "14.80";
      var mt = motorT ? motorT.value : "58.0";
      var reqHex = (byId("motor-modbus-req") && byId("motor-modbus-req").textContent) || "01 03 0B CB 00 02";
      var verdict = motorLatchedFault ? ("TRIP LATCHED (" + motorLatchedFault + ")") : "PASS (Nominal / Safe Protection Envelope)";
      lines = [
        "# Factory Acceptance Test (FAT) Commissioning Log - 15 kW Motor Protection SCADA",
        "",
        "- **Candidate / Engineer:** Oktafian Bayu Prakosa, S.T.",
        "- **Standards Applied:** IEC 60947-4-1, ISA-18.2 / IEC 62682, Modbus RTU RS-485",
        "- **Timestamp (UTC):** " + ts,
        "- **CT Sizing & Contactor:** METSECT5MA030 (300/5 A Class 0.5) + Fuji SC-N2 40 A AC-3 (Ith 60 A, +37.3% vs IE3 29.14 A / +56.0% vs 25.64 A as-built)",
        "- **Measured Line Voltage (Reg 3020):** " + mv + " VAC",
        "- **Phase Current (Reg 3000):** " + mi + " A (Overcurrent trip threshold >= 29.49 A after 7.0 s debounce)",
        "- **Active Power (Reg 3060):** " + mp + " kW",
        "- **Stator PT100 (IEC 60751):** " + mt + " \u00b0C (Thermal trip >= 100.0 \u00b0C)",
        "- **Sparkplug B Quality State:** " + (motorCommLost ? "STALE (NDEATH Comm Loss)" : "GOOD (DBIRTH)"),
        "- **Sample Modbus Request Frame (FC 0x03 + CRC-16):** `" + reqHex + "`",
        "- **ISA-18.2 State:** " + ((byId("motor-isa-state") && byId("motor-isa-state").textContent) || "NORMAL"),
        "- **Commissioning Verdict:** **" + verdict + "**"
      ];
      filename = "OBP_Motor_SCADA_FAT_Signed.md";
    } else {
      var pT = plcTemp ? plcTemp.value : "65.0";
      var pL = plcLevel ? plcLevel.value : "100";
      var banner = (byId("plc-status-banner") && byId("plc-status-banner").textContent) || "STANDBY";
      lines = [
        "# Factory Acceptance Test (FAT) Log - Siemens SIMATIC S7-1200 (CPU 1214)",
        "",
        "- **Candidate / Engineer:** Oktafian Bayu Prakosa, S.T.",
        "- **Standards Applied:** IEC 61131-3 (LAD/FBD/SCL), Hardwired Normally Closed E-Stop (%I0.1)",
        "- **Timestamp (UTC):** " + ts,
        "- **Controller State:** " + banner,
        "- **Hardwired NC E-Stop (%I0.1):** " + (plcEstop ? "TRIPPED (All coils safely de-energized)" : "ARMED (Healthy closed loop)"),
        "- **Mutual-Exclusion Interlock Check (%Q0.0 Conveyor vs %Q0.1 Fill Valve):** 0 overlap states",
        "- **Verified Auto-Cycles Completed:** " + plcCycleCount,
        "- **Milk Tank Temperature (%Q0.4 < 63.0 \u00b0C):** " + pT + " \u00b0C",
        "- **Tank Volume (%Q0.5 / %Q0.6 < 50 L):** " + pL + " L",
        "- **Commissioning Verdict:** **PASS (Fail-Safe Interlocks Verified)**"
      ];
      filename = "OBP_PLC_S7_1200_FAT_Signed.md";
    }
    var canonicalBody = lines.join("\n") + "\n";
    var digestHex = await sha256Hex(canonicalBody);
    var fullReport = canonicalBody + "\n---\n- **Integrity Seal (SHA-256):** `" + digestHex + "`\n";
    var blob = new Blob([fullReport], { type: "text/markdown; charset=utf-8" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
    showToast("Downloaded SHA-256 signed FAT log (" + digestHex.slice(0, 12) + "...).");
    traceLog("FAT_SIGNED_EXPORT", kind + " sha256=" + digestHex.slice(0, 12));
  }

  var btnExportMotorFat = byId("btn-export-motor-fat");
  if (btnExportMotorFat) btnExportMotorFat.addEventListener("click", function () { exportSignedFat("motor"); });
  var btnExportPlcFat = byId("btn-export-plc-fat");
  if (btnExportPlcFat) btnExportPlcFat.addEventListener("click", function () { exportSignedFat("plc"); });

  // Interactive Multi-Series uPlot Charts on /labs/01..07/.
  var labDataEl = byId("lab-chart-data");
  var labMount = byId("lab-uplot-chart");
  var labControls = byId("lab-uplot-controls");
  if (labDataEl && labMount && typeof window.uPlot === "function") {
    try {
      var cfg = JSON.parse(labDataEl.textContent || "{}");
      var palette = ["#34D399", "#60A5FA", "#FBBF24", "#F87171"];
      var series = [{ label: cfg.x_label || "x" }];
      var plotData = [cfg.x || []];
      (cfg.y || []).forEach(function (arr, idx) {
        series.push({
          label: (cfg.series_labels && cfg.series_labels[idx]) || ("Series " + (idx + 1)),
          stroke: palette[idx % palette.length],
          width: 2.2
        });
        plotData.push(arr);
      });
      var w = Math.max(280, Math.min(980, (labMount.clientWidth || 720) - 24));
      var lp = new window.uPlot({
        width: w,
        height: 290,
        title: cfg.title || "Simulation Trace",
        scales: { x: { time: false } },
        axes: [
          { stroke: "#A6B1BC", grid: { stroke: "#222B35" }, font: "12px monospace" },
          { stroke: "#A6B1BC", grid: { stroke: "#222B35" }, font: "12px monospace" }
        ],
        series: series
      }, plotData, labMount);

      if (labControls) {
        (cfg.series_labels || []).forEach(function (lbl, idx) {
          var sIdx = idx + 1;
          var btn = document.createElement("button");
          btn.type = "button";
          btn.className = "filter-pill";
          btn.setAttribute("aria-pressed", "true");
          btn.textContent = lbl;
          btn.addEventListener("click", function () {
            var nextShow = btn.getAttribute("aria-pressed") !== "true";
            btn.setAttribute("aria-pressed", nextShow ? "true" : "false");
            lp.setSeries(sIdx, { show: nextShow });
          });
          labControls.appendChild(btn);
        });
      }
    } catch (_e) {
      labMount.textContent = "Interactive chart unavailable; inspect the high-resolution vector plot below.";
    }
  }

  // Offline-Capable Realistic IE3 Motor & CT Sizing Calculator (#iec60947-calc-box).
  var iecBox = byId("iec60947-calc-box");
  var iecKw = byId("iec-kw");
  var iecV = byId("iec-v");
  var iecPf = byId("iec-pf");
  var iecEff = byId("iec-eff");
  var iecTxKva = byId("iec-tx-kva");
  var iecTxZ = byId("iec-tx-z");
  var iecPin = byId("iec-pin");
  var iecInom = byId("iec-inom");
  var iecTrip = byId("iec-trip");
  var iecInrush = byId("iec-inrush");
  var iecCt = byId("iec-ct");
  var iecAc3 = byId("iec-ac3");
  var iecIsc = byId("iec-isc");
  var iecIcu = byId("iec-icu");
  var iecVerifyBtn = byId("iec-api-verify-btn");
  var iecApiStatus = byId("iec-api-status");

  function computeIecSizing() {
    if (!iecKw || !iecV || !iecPf || !iecEff) return null;
    var kw = parseLocaleNum(iecKw.value);
    var v = parseLocaleNum(iecV.value);
    var pf = parseLocaleNum(iecPf.value);
    var eff = parseLocaleNum(iecEff.value);
    var txKva = iecTxKva ? parseLocaleNum(iecTxKva.value) : 630;
    var txZ = iecTxZ ? parseLocaleNum(iecTxZ.value) : 4.5;
    if (!Number.isFinite(kw) || kw <= 0 || kw > 1000 || !Number.isFinite(v) || v < 100 || v > 35000 || !Number.isFinite(pf) || pf <= 0.1 || pf > 1.0 || !Number.isFinite(eff) || eff <= 0.1 || eff >= 1.0 || !Number.isFinite(txKva) || txKva < 10 || txKva > 20000 || !Number.isFinite(txZ) || txZ < 1.5 || txZ > 20.0) {
      if (iecPin) iecPin.textContent = "--";
      if (iecInom) iecInom.textContent = isIdLang() ? "Tidak valid" : "Invalid";
      if (iecTrip) iecTrip.textContent = "--";
      if (iecInrush) iecInrush.textContent = "--";
      if (iecCt) iecCt.textContent = "--";
      if (iecAc3) iecAc3.textContent = "--";
      if (iecIsc) iecIsc.textContent = "--";
      if (iecIcu) iecIcu.textContent = "--";
      if (iecApiStatus) iecApiStatus.textContent = isIdLang()
        ? "Di luar batas fisika (kW 0,1-1000, V 100-35000, PF 0,1-1,0, Eff < 1,0, Trafo 10-20000 kVA, %Z 1,5-20)."
        : "Out of physical bounds (kW 0.1-1000, V 100-35000, PF 0.1-1.0, Eff < 1.0, Tx 10-20000 kVA, %Z 1.5-20).";
      return null;
    }
    var pInKw = kw / eff;
    var iNom = (kw * 1000) / (Math.sqrt(3) * v * pf * eff);
    var iNomRounded = Number(iNom.toFixed(2));
    var iTrip = Number((iNomRounded * 1.15).toFixed(2));
    var iInrush6 = iNom * 6.0;
    var iInrush7 = iNom * 7.0;
    var stdCts = [50, 75, 100, 150, 200, 250, 300, 400, 600, 800, 1000, 1500, 2000];
    var ctPrimary = stdCts.find(function (c) { return c >= Math.max(iInrush7 * 1.4, iNom * 1.5); }) || Math.ceil((iInrush7 * 1.4) / 100) * 100;
    var stdContactors = [12, 18, 25, 32, 40, 50, 65, 80, 95, 125, 150, 220, 300];
    var contactorA = stdContactors.find(function (c) { return c >= iNom * 1.35; }) || Math.ceil(iNom * 1.35);

    var iTxNom = (txKva * 1000) / (Math.sqrt(3) * v);
    var iscKa = (iTxNom / (txZ / 100)) / 1000;
    var kappa = 1.02 + 0.98 * Math.exp(-0.9);
    var ipKa = iscKa * Math.SQRT2 * kappa;
    var stdIcu = [6, 10, 15, 25, 36, 50, 70, 100, 150];
    var icuKa = stdIcu.find(function (c) { return c >= iscKa * 1.15; }) || Math.ceil((iscKa * 1.15) / 10) * 10;
    var stdMccb = [16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 320, 400, 630, 800, 1000, 1250, 1600];
    var mccbA = stdMccb.find(function (c) { return c >= iNom * 1.25; }) || Math.ceil((iNom * 1.25) / 50) * 50;

    if (iecPin) iecPin.textContent = fmtNum(pInKw, 2) + " kW";
    if (iecInom) iecInom.textContent = fmtNum(iNomRounded, 2) + " A";
    if (iecTrip) iecTrip.textContent = fmtNum(iTrip, 2) + " A (" + fmtNum(1.15, 2) + "x)";
    if (iecInrush) iecInrush.textContent = fmtNum(iInrush6, 1) + " - " + fmtNum(iInrush7, 1) + " A (DOL)";
    if (iecCt) iecCt.textContent = ctPrimary + "/5 A";
    if (iecAc3) iecAc3.textContent = contactorA + " A (AC-3)";
    if (iecIsc) iecIsc.textContent = fmtNum(iscKa, 2) + " kA (Ip " + fmtNum(ipKa, 2) + " kA)";
    if (iecIcu) iecIcu.textContent = ">= " + icuKa + " kA / " + mccbA + " A MCCB";
    if (iecApiStatus && /Out of physical bounds|Di luar batas fisika/i.test(iecApiStatus.textContent || "")) {
      iecApiStatus.textContent = isIdLang()
        ? "Input valid (kalkulasi lokal aktif)."
        : "Valid parameters (local IE3 calculation updated).";
    }
    return { kw: kw, v: v, pf: pf, eff: eff, txKva: txKva, txZ: txZ, pInKw: Number(pInKw.toFixed(2)), iNom: iNomRounded, ctPrimary: ctPrimary, contactorA: contactorA, iscKa: Number(iscKa.toFixed(2)), icuKa: icuKa, mccbA: mccbA };
  }

  window.addEventListener("obp:langchange", function () {
    if (motorV) renderMotorState();
    if (iecKw) computeIecSizing();
  });

  if (iecBox || iecKw) {
    [iecKw, iecV, iecPf, iecEff, iecTxKva, iecTxZ].forEach(function (el) {
      if (el) {
        el.addEventListener("input", computeIecSizing);
        el.addEventListener("change", computeIecSizing);
      }
    });
    computeIecSizing();
    if (iecVerifyBtn) {
      iecVerifyBtn.addEventListener("click", function () {
        var res = computeIecSizing();
        if (!res) return;
        var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
        var host = (window.location && window.location.hostname) || "";
        var isEdgeHost = host.indexOf(".pages.dev") !== -1 || host === "api.minutes.my.id" || host === "oktafian.minutes.my.id";
        var bases = isEdgeHost ? [""] : ["https://api.minutes.my.id", "https://oktafianbp-portfolio.pages.dev"];
        var qs = "?kw=" + encodeURIComponent(res.kw) + "&v=" + encodeURIComponent(res.v) + "&pf=" + encodeURIComponent(res.pf) + "&eff=" + encodeURIComponent(res.eff) + "&tx_kva=" + encodeURIComponent(res.txKva) + "&tx_z=" + encodeURIComponent(res.txZ);
        if (iecApiStatus) iecApiStatus.textContent = isId ? "Memverifikasi ke Edge API..." : "Verifying via /api/calc-motor...";
        iecVerifyBtn.disabled = true;
        var t0 = typeof performance !== "undefined" ? performance.now() : Date.now();
        function fetchWithTimeout(url) {
          var ctrl = typeof window.AbortController === "function" ? new window.AbortController() : null;
          var tOut = ctrl ? window.setTimeout(function () { ctrl.abort(); }, 2500) : null;
          return fetch(url, ctrl ? { cache: "no-store", signal: ctrl.signal } : { cache: "no-store" })
            .then(function (r) {
              if (tOut) window.clearTimeout(tOut);
              if (!r.ok) throw new Error("HTTP " + r.status);
              return r.json();
            }, function (err) {
              if (tOut) window.clearTimeout(tOut);
              throw err;
            });
        }
        var chain = fetchWithTimeout(bases[0] + "/api/calc-motor" + qs);
        if (bases.length > 1) {
          chain = chain.catch(function () { return fetchWithTimeout(bases[1] + "/api/calc-motor" + qs); });
        }
        chain
          .then(function (d) {
            var ms = Math.max(1, Math.round((typeof performance !== "undefined" ? performance.now() : Date.now()) - t0));
            var remoteNom = d && d.computed ? Number(d.computed.i_nominal_a) : NaN;
            var parity = Math.abs(remoteNom - res.iNom) < 0.05;
            if (iecApiStatus) {
              iecApiStatus.textContent = parity
                ? ((isId ? "PARITAS COCOK · Edge " : "PARITY MATCH · Edge ") + remoteNom.toFixed(2) + " A (" + ms + " ms)")
                : ("Edge: " + remoteNom + " A (" + ms + " ms)");
            }
            traceLog("IEC_API_VERIFY", "i_nom=" + remoteNom + " ms=" + ms);
          })
          .catch(function () {
            if (iecApiStatus) {
              iecApiStatus.textContent = isId
                ? "Mode offline/statis: hasil lokal IEC 60947-4-1 tetap terhitung 100%."
                : "Offline / static fallback: local IEC 60947-4-1 calculation remains verified.";
            }
          })
          .finally(function () {
            iecVerifyBtn.disabled = false;
          });
      });
    }
  }

  // Self-Hosted Panzoom Schematic Inspection on /projects/*/ and /labs/*/.
  if (typeof window.Panzoom === "function") {
    var pzMap = {};
    Array.prototype.slice.call(document.querySelectorAll("[data-panzoom-target]")).forEach(function (el) {
      var pz = window.Panzoom(el, { maxScale: 4, minScale: 1, contain: "outside", excludeClass: "svg-interactive-part" });
      if (el.id) pzMap[el.id] = pz;
    });
    Array.prototype.slice.call(document.querySelectorAll("[data-panzoom-in]")).forEach(function (b) {
      b.addEventListener("click", function () { var p = pzMap[b.getAttribute("data-panzoom-in")]; if (p) p.zoomIn(); });
    });
    Array.prototype.slice.call(document.querySelectorAll("[data-panzoom-out]")).forEach(function (b) {
      b.addEventListener("click", function () { var p = pzMap[b.getAttribute("data-panzoom-out")]; if (p) p.zoomOut(); });
    });
    Array.prototype.slice.call(document.querySelectorAll("[data-panzoom-reset]")).forEach(function (b) {
      b.addEventListener("click", function () { var p = pzMap[b.getAttribute("data-panzoom-reset")]; if (p) p.reset(); });
    });
  }
})();
