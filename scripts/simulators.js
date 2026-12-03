(function () {
  "use strict";

  function byId(id) {
    return document.getElementById(id);
  }

  /* ======================== AUDIENCE FILTERING ======================== */
  var filterButtons = Array.prototype.slice.call(document.querySelectorAll("[data-filter-btn]"));
  var workItems = Array.prototype.slice.call(document.querySelectorAll("[data-work-cats]"));
  var filterStatusEl = byId("filter-status-text");

  function applyAudienceFilter(cat) {
    var visibleCount = 0;
    workItems.forEach(function (el) {
      var cats = (el.getAttribute("data-work-cats") || "").split(/\s+/);
      var show = cat === "all" || cats.indexOf(cat) !== -1;
      el.hidden = !show;
      if (show) visibleCount += 1;
    });
    filterButtons.forEach(function (btn) {
      var active = btn.getAttribute("data-filter-btn") === cat;
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
    if (filterStatusEl) {
      filterStatusEl.textContent = "Showing " + visibleCount + " of " + workItems.length + " verified engineering works.";
    }
  }

  filterButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyAudienceFilter(btn.getAttribute("data-filter-btn") || "all");
    });
  });

  /* ======================== WORKBENCH TAB SWITCHING ======================== */
  var simTabs = Array.prototype.slice.call(document.querySelectorAll("[data-sim-tab]"));
  var simPanels = Array.prototype.slice.call(document.querySelectorAll("[data-sim-panel]"));

  function activateSimTab(targetId) {
    simTabs.forEach(function (tab) {
      var match = tab.getAttribute("data-sim-tab") === targetId;
      tab.setAttribute("aria-selected", match ? "true" : "false");
      tab.setAttribute("aria-pressed", match ? "true" : "false");
    });
    simPanels.forEach(function (panel) {
      panel.hidden = panel.id !== targetId;
    });
  }

  simTabs.forEach(function (tab) {
    tab.addEventListener("click", function () {
      activateSimTab(tab.getAttribute("data-sim-tab"));
    });
  });

  function syncTabFromHash() {
    var h = (window.location.hash || "").replace(/^#/, "");
    if (h && byId(h) && byId(h).hasAttribute("data-sim-panel")) {
      activateSimTab(h);
    }
  }
  window.addEventListener("hashchange", syncTabFromHash);
  syncTabFromHash();

  /* ======================== LAB 1: 15 kW MOTOR PROTECTION & MODBUS ======================== */
  var motorV = byId("motor-v");
  var motorI = byId("motor-i");
  var motorP = byId("motor-p");
  var motorT = byId("motor-t");
  var motorWordOrder = byId("motor-word-order");
  var motorPduOffset = byId("motor-pdu-offset");

  var motorLatchedFault = "";
  var motorDebounceTimer = null;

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
    new DataView(buf).setFloat32(0, val, false);
    var dv = new DataView(buf);
    var hi = dv.getUint16(0, false);
    var lo = dv.getUint16(2, false);
    return swapWords ? [lo, hi] : [hi, lo];
  }

  function hex4(n) {
    return ("0000" + (n & 0xFFFF).toString(16).toUpperCase()).slice(-4);
  }

  function hex2(n) {
    return ("00" + (n & 0xFF).toString(16).toUpperCase()).slice(-2);
  }

  function evaluateMotorInstantFault(v, cur, kw, temp) {
    if (cur >= 29.49) return "OC-R (" + cur.toFixed(2) + " A >= 29.49 A)";
    if (temp >= 100.0) return "OVERHEAT (" + temp.toFixed(1) + " C >= 100.0 C)";
    if (kw >= 16.50) return "OVERLOAD (" + kw.toFixed(2) + " kW >= 16.50 kW)";
    if (v < 342.0) return "UNDERVOLTAGE (" + v.toFixed(1) + " VAC < 342.0 V)";
    if (v > 399.0) return "OVERVOLTAGE (" + v.toFixed(1) + " VAC > 399.0 V)";
    return "";
  }

  function renderMotorState(overrideBannerClass, overrideBannerText, contactorText) {
    if (!motorV) return;
    var v = parseFloat(motorV.value);
    var cur = parseFloat(motorI.value);
    var kw = parseFloat(motorP.value);
    var temp = parseFloat(motorT.value);

    byId("motor-v-val").textContent = v.toFixed(1) + " VAC";
    byId("motor-i-val").textContent = cur.toFixed(2) + " A";
    byId("motor-p-val").textContent = kw.toFixed(2) + " kW";
    byId("motor-t-val").textContent = temp.toFixed(1) + " C";

    var instantFault = evaluateMotorInstantFault(v, cur, kw, temp);
    var banner = byId("motor-status-banner");
    var nvsEl = byId("motor-nvs-val");
    var contactorEl = byId("motor-contactor-val");
    var debounceEl = byId("motor-debounce-val");

    if (overrideBannerText) {
      banner.className = "status-banner " + overrideBannerClass;
      banner.textContent = overrideBannerText;
      contactorEl.textContent = contactorText;
    } else if (motorLatchedFault) {
      banner.className = "status-banner status-fault";
      banner.textContent = "STATE: TRIPPED | NVS LATCH ACTIVE: " + motorLatchedFault;
      contactorEl.textContent = "OPEN (Tripped)";
      debounceEl.textContent = "7.0 s Elapsed -> Latched";
    } else if (instantFault) {
      banner.className = "status-banner status-warn";
      banner.textContent = "STATE: WARNING | THRESHOLD CROSSED (" + instantFault + ")";
      contactorEl.textContent = "CLOSED (7.0 s Debounce Guard)";
      debounceEl.textContent = "Armed (0.0 - 7.0 s)";
    } else {
      banner.className = "status-banner status-ok";
      banner.textContent = "STATE: NORMAL | 3-PHASE PROTECTION HEALTHY (Core 1 = 500 ms)";
      contactorEl.textContent = "CLOSED (K1 Energized)";
      debounceEl.textContent = "Idle (0.0 s)";
    }

    nvsEl.textContent = motorLatchedFault ? motorLatchedFault : "CLEAR (No Active Latch)";

    var cdab = motorWordOrder && motorWordOrder.value === "CDAB";
    var offsetZeroBased = !motorPduOffset || motorPduOffset.value === "-1";
    var regAddr = offsetZeroBased ? 3019 : 3020;
    var reqBytes = [0x01, 0x03, (regAddr >> 8) & 0xFF, regAddr & 0xFF, 0x00, 0x02];
    var crc = crc16Modbus(reqBytes);
    var reqHex = reqBytes.concat([crc & 0xFF, (crc >> 8) & 0xFF]).map(hex2).join(" ");
    var words = floatToWords(v, cdab);

    byId("motor-modbus-req").textContent = reqHex + " (Reg 3020 @ offset " + (offsetZeroBased ? "-1" : "0") + ")";
    byId("motor-modbus-words").textContent = "0x" + hex4(words[0]) + " 0x" + hex4(words[1]) + " (" + (cdab ? "CDAB" : "ABCD") + " -> " + v.toFixed(1) + " V)";
  }

  function clearMotorTimer() {
    if (motorDebounceTimer !== null) {
      window.clearInterval(motorDebounceTimer);
      motorDebounceTimer = null;
    }
  }

  if (motorV) {
    [motorV, motorI, motorP, motorT, motorWordOrder, motorPduOffset].forEach(function (el) {
      if (el) el.addEventListener("input", function () {
        clearMotorTimer();
        renderMotorState();
      });
    });

    byId("motor-preset-normal").addEventListener("click", function () {
      clearMotorTimer();
      motorV.value = "380";
      motorI.value = "25.64";
      motorP.value = "14.80";
      motorT.value = "58.0";
      renderMotorState();
    });

    byId("motor-preset-inrush").addEventListener("click", function () {
      clearMotorTimer();
      if (motorLatchedFault) {
        renderMotorState("status-fault", "BLOCKED: Clear NVS Fault Latch (" + motorLatchedFault + ") before DOL startup", "OPEN (Latched)");
        return;
      }
      motorV.value = "376";
      motorI.value = "45.0";
      motorP.value = "15.20";
      motorT.value = "50.0";
      var elapsed = 1.5;
      byId("motor-i-val").textContent = "180.00 A (DOL Inrush Peak)";
      byId("motor-debounce-val").textContent = "4.5 s < 7.0 s -> Riding Through";
      renderMotorState("status-warn", "STATE: WARNING | 180 A DOL INRUSH AT 4.5 s (< 7.0 s DEBOUNCE) -> NO NUISANCE TRIP", "CLOSED (Inrush Tolerated)");
      motorDebounceTimer = window.setInterval(function () {
        elapsed += 1.5;
        if (elapsed >= 4.5) {
          clearMotorTimer();
          motorV.value = "380";
          motorI.value = "25.64";
          motorP.value = "14.80";
          renderMotorState("status-ok", "STATE: NORMAL | 180 A DOL INRUSH SETTLED IN 4.5 s WITHOUT TRIP", "CLOSED (K1 Energized)");
          byId("motor-debounce-val").textContent = "Settled < 7.0 s (OK)";
        }
      }, 350);
    });

    byId("motor-preset-overcurrent").addEventListener("click", function () {
      clearMotorTimer();
      motorV.value = "380";
      motorI.value = "31.50";
      motorP.value = "15.40";
      motorT.value = "62.0";
      motorLatchedFault = "OC-R (31.50 A sustained > 7.0 s)";
      renderMotorState();
    });

    byId("motor-reset-nvs").addEventListener("click", function () {
      clearMotorTimer();
      var v = parseFloat(motorV.value);
      var cur = parseFloat(motorI.value);
      var kw = parseFloat(motorP.value);
      var temp = parseFloat(motorT.value);
      var liveFault = evaluateMotorInstantFault(v, cur, kw, temp);
      if (liveFault) {
        renderMotorState("status-fault", "RESET BLOCKED: Clear live fault first (" + liveFault + ")", "OPEN (Safety Interlock)");
        return;
      }
      motorLatchedFault = "";
      renderMotorState();
    });

    renderMotorState();
  }

  /* ======================== LAB 2: PT PLN PDKB & 600W SOLAR ======================== */
  var PLN_LEDGER = {
    jan: { label: "January 2024", customers: "895,550", saidiWo: "25.00 min", saidiW: "13.74 min (-45.0%)", saifiWo: "1.44x", saifiW: "0.55x (-61.8%)", kwh: "0.000 kWh", rp: "Rp 0 (Switching/Jumper)" },
    feb: { label: "February 2024", customers: "895,550", saidiWo: "N/A", saidiW: "56 PDKB points", saifiWo: "1.44x", saifiW: "0.44x (-69.4%)", kwh: "2,797.180 kWh", rp: "Rp 3,152,422" },
    mar: { label: "March 2024", customers: "900,703", saidiWo: "25.00 min", saidiW: "11.82 min (-52.7%)", saifiWo: "1.47x", saifiW: "0.47x (-68.0%)", kwh: "1,354.424 kWh", rp: "Rp 1,527,790" },
    apr: { label: "April 2024", customers: "903,743", saidiWo: "14.75 min", saidiW: "5.99 min (-59.4%)", saifiWo: "1.41x", saifiW: "0.41x (-70.9%)", kwh: "4,659.513 kWh", rp: "Rp 5,251,271" },
    may: { label: "May 2024", customers: "905,879", saidiWo: "20.00 min", saidiW: "9.06 min (-54.7%)", saifiWo: "1.45x", saifiW: "0.45x (-69.0%)", kwh: "4,004.384 kWh", rp: "Rp 4,512,941" },
    jun: { label: "June 2024 (Peak)", customers: "908,834", saidiWo: "14.00 min", saidiW: "5.36 min (-61.7%)", saifiWo: "1.38x", saifiW: "0.38x (-72.5%)", kwh: "5,417.696 kWh", rp: "Rp 6,121,996.48" },
    total: { label: "6-Month Signed Total (347 PDKB Points)", customers: "908,834", saidiWo: ">55% SAIDI cut", saidiW: "Peak 5.36 min", saifiWo: "68% SAIFI cut", saifiW: "Peak 0.38x", kwh: "18,143.197 kWh", rp: "Rp 20,566,420.53" }
  };

  var pdkbMonthSel = byId("pdkb-month-select");
  var feederI = byId("pdkb-current");
  var feederH = byId("pdkb-hours");
  var solarPoles = byId("solar-poles");

  function formatIdr(n) {
    return "Rp " + Math.round(n).toLocaleString("en-US");
  }

  function updatePowerSolarLab() {
    if (!pdkbMonthSel) return;
    var rec = PLN_LEDGER[pdkbMonthSel.value] || PLN_LEDGER.total;
    byId("pdkb-customers-out").textContent = rec.customers;
    byId("pdkb-saidi-out").textContent = rec.saidiWo + " vs " + rec.saidiW;
    byId("pdkb-saifi-out").textContent = rec.saifiWo + " vs " + rec.saifiW;
    byId("pdkb-kwh-out").textContent = rec.kwh;
    byId("pdkb-rp-out").textContent = rec.rp;

    var cur = parseFloat(feederI.value);
    var hrs = parseFloat(feederH.value);
    var eSafe = Math.sqrt(3) * 20.0 * cur * 0.85 * hrs;
    byId("pdkb-current-val").textContent = cur.toFixed(0) + " A";
    byId("pdkb-hours-val").textContent = hrs.toFixed(1) + " hr";
    byId("pdkb-esafe-out").textContent = eSafe.toFixed(2) + " kWh";

    var poles = parseInt(solarPoles.value, 10);
    var solarTotal = poles * 253000;
    var gridTotal = poles * 2036000;
    var savedTotal = gridTotal - solarTotal;
    byId("solar-poles-val").textContent = poles + " poles (" + (poles * 100) + " Wp)";
    byId("solar-capex-out").textContent = formatIdr(solarTotal) + " vs " + formatIdr(gridTotal);
    byId("solar-saved-out").textContent = formatIdr(savedTotal) + " (87.6% cut)";
  }

  if (pdkbMonthSel) {
    [pdkbMonthSel, feederI, feederH, solarPoles].forEach(function (el) {
      if (el) el.addEventListener("input", updatePowerSolarLab);
    });
    updatePowerSolarLab();
  }

  /* ======================== LAB 3: SIEMENS S7-1200 MILK-FILLING PLC ======================== */
  var plcRunLatch = false;
  var plcDwell = false;
  var plcEstopFault = false;
  var plcFillTimer = null;

  var plcTempSlider = byId("plc-temp");
  var plcLevelSlider = byId("plc-level");

  function renderPlcOutputs() {
    if (!plcTempSlider) return;
    var temp = parseFloat(plcTempSlider.value);
    var level = parseFloat(plcLevelSlider.value);
    byId("plc-temp-val").textContent = temp.toFixed(1) + " C";
    byId("plc-level-val").textContent = level.toFixed(0) + " L";

    var q00 = !plcEstopFault && plcRunLatch && !plcDwell;
    var q01 = !plcEstopFault && plcRunLatch && plcDwell && !q00;
    var q04 = !plcEstopFault && plcRunLatch && temp < 63.0;
    var q06 = !plcEstopFault && plcRunLatch && level < 50.0;
    var q05 = plcEstopFault || (!plcEstopFault && plcRunLatch && level < 50.0);

    byId("plc-q00").textContent = q00 ? "ON (1)" : "OFF (0)";
    byId("plc-q01").textContent = q01 ? "ON (1) - 5s Fill" : "OFF (0)";
    byId("plc-q04").textContent = q04 ? "ON (<63 C)" : "OFF";
    byId("plc-q06").textContent = q06 ? "ON (<50 L)" : "OFF";
    byId("plc-q05").textContent = q05 ? "ACTIVE" : "OFF";

    var banner = byId("plc-status-banner");
    if (plcEstopFault) {
      banner.className = "status-banner status-fault";
      banner.textContent = "E-STOP %I0.1 TRIPPED -> ALL ACTUATORS DROPPED (Q0.0=0, Q0.1=0, Q0.4=0, Q0.6=0, Q0.5 ALARM)";
    } else if (!plcRunLatch) {
      banner.className = "status-banner status-warn";
      banner.textContent = "STANDBY: Press Start (%I0.0) to energize line sequence";
    } else if (q01) {
      banner.className = "status-banner status-warn";
      banner.textContent = "BOTTLE INDEXED (%I0.2) -> Q0.0 CONVEYOR HALTED | Q0.1 FILL VALVE OPEN (MUTUAL EXCLUSION)";
    } else {
      banner.className = "status-banner status-ok";
      banner.textContent = "RUNNING: Q0.0 Conveyor Indexing | Mutual-Exclusion Interlock Active";
    }
  }

  if (plcTempSlider) {
    plcTempSlider.addEventListener("input", renderPlcOutputs);
    plcLevelSlider.addEventListener("input", renderPlcOutputs);

    byId("plc-btn-start").addEventListener("click", function () {
      if (plcEstopFault) plcEstopFault = false;
      plcRunLatch = true;
      renderPlcOutputs();
    });

    byId("plc-btn-bottle").addEventListener("click", function () {
      if (plcEstopFault || !plcRunLatch) {
        plcRunLatch = true;
        plcEstopFault = false;
      }
      if (plcFillTimer) window.clearTimeout(plcFillTimer);
      plcDwell = true;
      renderPlcOutputs();
      plcFillTimer = window.setTimeout(function () {
        plcDwell = false;
        renderPlcOutputs();
      }, 2200);
    });

    byId("plc-btn-estop").addEventListener("click", function () {
      if (plcFillTimer) window.clearTimeout(plcFillTimer);
      plcRunLatch = false;
      plcDwell = false;
      plcEstopFault = true;
      renderPlcOutputs();
    });

    renderPlcOutputs();
  }

  /* ======================== LAB 4: DUMMY INCOTERMS + SHA-256 AUDIT CHAIN ======================== */
  var costRole = byId("cost-role");
  var costState = byId("cost-state");
  var costUnits = byId("cost-units");
  var costTampered = false;

  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle && window.TextEncoder) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
      return Array.prototype.map.call(new Uint8Array(buf), function (x) {
        return ("00" + x.toString(16)).slice(-2);
      }).join("");
    }
    return "fallback-sha256-unavailable";
  }

  async function updateCostGovernanceLab() {
    if (!costRole) return;
    var role = costRole.value;
    var state = costState.value;
    var units = parseInt(costUnits.value, 10);
    byId("cost-units-val").textContent = units + " dummy units";

    var exw = units * 100000;
    var fob = exw + units * 4500;
    var cfr = fob + units * 7000;
    var cif = cfr + units * 1800;
    var ddp = cif + units * 9500;
    byId("cost-ladder-out").textContent =
      "EXW " + exw.toLocaleString("en-US") + " -> FOB " + fob.toLocaleString("en-US") + " -> DDP " + ddp.toLocaleString("en-US");

    var writeAllowed = role === "engineering" && state === "DRAFT";
    byId("cost-rbac-out").textContent = writeAllowed
      ? "HTTP 200 OK: Engineering write permitted on DRAFT BOM"
      : (state !== "DRAFT"
        ? "HTTP 422 LOCKED: State " + state + " blocks upstream division writes"
        : "HTTP 403 FORBIDDEN: " + role + " cannot mutate Engineering BOM (ISO 37001 SoD)");

    var e1Payload = JSON.stringify({ event: "SUBMIT", units: units, ddp: ddp });
    var h1 = await sha256Hex("0000000000000000|" + e1Payload);
    var e2Original = JSON.stringify({ event: "FINANCE_REVIEW", prev: h1.slice(0, 12), rate_bp: 525 });
    var h2Expected = await sha256Hex(h1 + "|" + e2Original);
    var e2Stored = costTampered
      ? JSON.stringify({ event: "FINANCE_REVIEW", prev: h1.slice(0, 12), rate_bp: 526 })
      : e2Original;
    var h2Check = await sha256Hex(h1 + "|" + e2Stored);
    var valid = h2Expected === h2Check;

    var banner = byId("cost-audit-banner");
    banner.className = "status-banner " + (valid ? "status-ok" : "status-fault");
    banner.textContent = valid
      ? "SHA-256 AUDIT CHAIN VERIFIED | chain_hash=" + h2Check.slice(0, 16) + "... (Immutable)"
      : "TAMPER DETECTED! Stored Event #2 recomputed as " + h2Check.slice(0, 16) + "... != " + h2Expected.slice(0, 16) + "...";
  }

  if (costRole) {
    [costRole, costState, costUnits].forEach(function (el) {
      el.addEventListener("input", function () {
        updateCostGovernanceLab();
      });
    });
    byId("cost-btn-tamper").addEventListener("click", function () {
      costTampered = !costTampered;
      byId("cost-btn-tamper").textContent = costTampered ? "Restore Clean Audit Chain" : "Simulate DB Tamper";
      updateCostGovernanceLab();
    });
    updateCostGovernanceLab();
  }

  /* ======================== LAB 5: GAUSSIAN NAIVE BAYES SOIL CLASSIFIER ======================== */
  var nbR = byId("nb-r");
  var nbG = byId("nb-g");
  var nbB = byId("nb-b");

  function gaussLogProb(x, mean, std) {
    var s = Math.max(1.0, std);
    var variance = s * s;
    var exp = -Math.pow(x - mean, 2) / (2.0 * variance);
    return exp - Math.log(Math.sqrt(2.0 * Math.PI * variance));
  }

  function updateNaiveBayesLab() {
    if (!nbR) return;
    var r = parseFloat(nbR.value);
    var g = parseFloat(nbG.value);
    var b = parseFloat(nbB.value);
    byId("nb-r-val").textContent = r.toFixed(1);
    byId("nb-g-val").textContent = g.toFixed(1);
    byId("nb-b-val").textContent = b.toFixed(1);

    var pSubur = Math.log(0.5) + gaussLogProb(r, 230.02, 2.61) + gaussLogProb(g, 288.70, 3.11) + gaussLogProb(b, 257.12, 5.10);
    var pKurang = Math.log(0.5) + gaussLogProb(r, 156.28, 4.94) + gaussLogProb(g, 183.36, 5.66) + gaussLogProb(b, 162.68, 4.94);
    var fertile = pSubur > pKurang;

    var banner = byId("nb-status-banner");
    banner.className = "status-banner " + (fertile ? "status-ok" : "status-warn");
    banner.textContent = "PREDICTED SOIL CLASS: " + (fertile ? "Tanah Sangat Subur (Fertile)" : "Tanah Kurang Subur (Low Fertility)");
    byId("nb-log-subur").textContent = pSubur.toFixed(2);
    byId("nb-log-kurang").textContent = pKurang.toFixed(2);
  }

  if (nbR) {
    [nbR, nbG, nbB].forEach(function (el) {
      el.addEventListener("input", updateNaiveBayesLab);
    });
    byId("nb-preset-subur").addEventListener("click", function () {
      nbR.value = "224.1";
      nbG.value = "234.6";
      nbB.value = "240.0";
      updateNaiveBayesLab();
    });
    byId("nb-preset-kurang").addEventListener("click", function () {
      nbR.value = "28.3";
      nbG.value = "42.1";
      nbB.value = "41.1";
      updateNaiveBayesLab();
    });
    updateNaiveBayesLab();
  }
})();
