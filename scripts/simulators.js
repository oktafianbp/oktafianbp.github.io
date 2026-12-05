(function () {
  "use strict";

  function byId(id) {
    return document.getElementById(id);
  }

  /* ======================== AUDIENCE FILTERING (TOP PILLS + RIGHT COLLECTIONS) ======================== */
  var filterButtons = Array.prototype.slice.call(document.querySelectorAll("[data-filter-btn]"));
  var collectionFilterButtons = Array.prototype.slice.call(document.querySelectorAll("[data-collection-filter]"));
  var workItems = Array.prototype.slice.call(document.querySelectorAll("[data-work-cats]"));
  var filterStatusEl = byId("filter-status-text");

  function applyAudienceFilter(cat, scrollToWorks) {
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
    collectionFilterButtons.forEach(function (btn) {
      var active = btn.getAttribute("data-collection-filter") === cat;
      btn.setAttribute("aria-current", active ? "true" : "false");
    });
    if (filterStatusEl) {
      filterStatusEl.textContent = "Showing " + visibleCount + " of " + workItems.length + " verified engineering works.";
    }
    if (scrollToWorks && byId("work")) {
      byId("work").scrollIntoView({ behavior: "smooth" });
    }
  }

  filterButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyAudienceFilter(btn.getAttribute("data-filter-btn") || "all", false);
    });
  });

  collectionFilterButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyAudienceFilter(btn.getAttribute("data-collection-filter") || "all", true);
    });
  });

  /* ======================== DOCK ACTIVE INDICATOR ======================== */
  var dockLinks = Array.prototype.slice.call(document.querySelectorAll(".dock-link[href^='#']"));
  dockLinks.forEach(function (lnk) {
    lnk.addEventListener("click", function () {
      dockLinks.forEach(function (item) {
        item.setAttribute("data-active", item === lnk ? "true" : "false");
      });
    });
  });

  /* ======================== WORKBENCH TAB SWITCHING ======================== */
  var simTabs = Array.prototype.slice.call(document.querySelectorAll("[data-sim-tab]"));
  var simPanels = Array.prototype.slice.call(document.querySelectorAll("[data-sim-panel]"));

  function activateSimTab(targetId) {
    simTabs.forEach(function (tab) {
      var match = tab.getAttribute("data-sim-tab") === targetId;
      tab.setAttribute("aria-selected", match ? "true" : "false");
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

  /* Interactive Topology Nodes & Quick-Jump Controls */
  Array.prototype.slice.call(document.querySelectorAll("[data-jump-target]")).forEach(function (node) {
    function go() {
      var target = node.getAttribute("data-jump-target");
      if (!target) return;
      if (byId(target) && byId(target).hasAttribute("data-sim-panel")) {
        activateSimTab(target);
        var workbench = byId("simulators");
        if (workbench) workbench.scrollIntoView({ behavior: "smooth" });
      } else if (byId(target)) {
        byId(target).scrollIntoView({ behavior: "smooth" });
      }
    }
    node.addEventListener("click", go);
    if (node.tagName !== "BUTTON" && node.tagName !== "A") {
      node.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          go();
        }
      });
    }
  });

  /* ======================== LIGHTBOX DIAGRAM & PHOTO INSPECTOR ======================== */
  var lbModal = byId("lightbox-modal");
  var lbImg = byId("lightbox-img");
  var lbTitle = byId("lightbox-title");
  var lbClose = byId("lightbox-close");
  var lastFocusedBeforeLb = null;

  function openLightbox(src, alt) {
    if (!lbModal || !lbImg) return;
    lastFocusedBeforeLb = document.activeElement;
    lbImg.src = src;
    lbImg.alt = alt || "Engineering schematic";
    if (lbTitle) lbTitle.textContent = alt || "Technical Plate";
    lbModal.hidden = false;
    if (lbClose) lbClose.focus();
  }

  function closeLightbox() {
    if (!lbModal) return;
    lbModal.hidden = true;
    if (lbImg) lbImg.src = "assets/favicon.svg";
    if (lastFocusedBeforeLb && typeof lastFocusedBeforeLb.focus === "function") {
      lastFocusedBeforeLb.focus();
    }
  }

  Array.prototype.slice.call(document.querySelectorAll(".zoom-trigger")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      var img = btn.querySelector("img");
      if (img) openLightbox(img.src, img.alt);
    });
  });

  if (lbClose) lbClose.addEventListener("click", closeLightbox);
  if (lbModal) {
    lbModal.addEventListener("click", function (e) {
      if (e.target === lbModal) closeLightbox();
    });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && lbModal && !lbModal.hidden) closeLightbox();
  });

  /* ======================== LAB 1: 15 kW MOTOR PROTECTION + LIVE SVG MIMIC ======================== */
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

  function renderMotorMimicSvg(stateMode, v, dispCur, temp) {
    var svg = byId("motor-svg-mimic");
    if (!svg) return;
    var color = stateMode === "fault" ? "#F87171" : (stateMode === "warn" ? "#FBBF24" : "#34D399");
    var label = stateMode === "fault" ? "K1 TRIPPED (OPEN)" : (stateMode === "warn" ? "7.0s DEBOUNCE GUARD" : "K1 ENERGIZED");
    var bladeEndX = stateMode === "fault" ? 216 : 240;
    var bladeEndY = stateMode === "fault" ? 30 : 44;
    var barWidth = Math.min(250, Math.max(8, (dispCur / 45.0) * 210));
    var tripX = 24 + (29.49 / 45.0) * 210;
    var tempPct = Math.min(100, Math.max(10, ((temp - 20) / 100) * 100));

    svg.innerHTML =
      '<text x="16" y="18" fill="#CBD5E1" font-family="monospace" font-size="11">SINGLE-LINE 380VAC K1 MIMIC &amp; CURRENT TRIP GUARD</text>' +
      '<rect x="16" y="34" width="64" height="22" rx="3" fill="#1E293B" stroke="#38BDF8" stroke-width="1.5"/>' +
      '<text x="48" y="49" text-anchor="middle" fill="#38BDF8" font-family="monospace" font-size="11">' + v.toFixed(0) + 'V BUS</text>' +
      '<line x1="80" y1="44" x2="108" y2="44" stroke="' + color + '" stroke-width="2.5"/>' +
      '<circle cx="128" cy="44" r="19" fill="#1E293B" stroke="#CBD5E1" stroke-width="1.5"/>' +
      '<text x="128" y="48" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="8.5">300/5A</text>' +
      '<line x1="147" y1="44" x2="190" y2="44" stroke="' + color + '" stroke-width="2.5"/>' +
      '<circle cx="192" cy="44" r="4" fill="' + color + '"/>' +
      '<line x1="194" y1="44" x2="' + bladeEndX + '" y2="' + bladeEndY + '" stroke="' + color + '" stroke-width="3.5"/>' +
      '<circle cx="242" cy="44" r="4" fill="' + color + '"/>' +
      '<line x1="246" y1="44" x2="296" y2="44" stroke="' + color + '" stroke-width="2.5"/>' +
      '<circle cx="322" cy="44" r="22" fill="#1E293B" stroke="' + color + '" stroke-width="2"/>' +
      '<text x="322" y="43" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="11">M 3~</text>' +
      '<text x="322" y="55" text-anchor="middle" fill="' + color + '" font-family="monospace" font-size="9">15 kW</text>' +
      '<text x="364" y="42" fill="' + color + '" font-family="monospace" font-size="11" font-weight="bold">' + label + '</text>' +
      '<text x="364" y="58" fill="#CBD5E1" font-family="monospace" font-size="10">PT100: ' + temp.toFixed(1) + ' C (' + tempPct.toFixed(0) + '%)</text>' +
      '<rect x="24" y="84" width="250" height="14" rx="3" fill="#1E293B" stroke="#334155"/>' +
      '<rect x="24" y="84" width="' + barWidth.toFixed(1) + '" height="14" rx="3" fill="' + color + '"/>' +
      '<line x1="' + tripX.toFixed(1) + '" y1="78" x2="' + tripX.toFixed(1) + '" y2="104" stroke="#F87171" stroke-width="2" stroke-dasharray="3 2"/>' +
      '<text x="' + tripX.toFixed(1) + '" y="116" text-anchor="middle" fill="#F87171" font-family="monospace" font-size="9">TRIP 29.49A</text>' +
      '<text x="286" y="95" fill="#F8FAFC" font-family="monospace" font-size="11">I = ' + dispCur.toFixed(1) + ' A (Nom 25.64A)</text>';
  }

  function renderMotorState(overrideBannerClass, overrideBannerText, contactorText, displayCurrentOverride) {
    if (!motorV) return;
    var v = parseFloat(motorV.value);
    var cur = parseFloat(motorI.value);
    var kw = parseFloat(motorP.value);
    var temp = parseFloat(motorT.value);

    byId("motor-v-val").textContent = v.toFixed(1) + " VAC";
    byId("motor-i-val").textContent = displayCurrentOverride ? "180.00 A (DOL Peak)" : cur.toFixed(2) + " A";
    byId("motor-p-val").textContent = kw.toFixed(2) + " kW";
    byId("motor-t-val").textContent = temp.toFixed(1) + " C";

    var instantFault = evaluateMotorInstantFault(v, cur, kw, temp);
    var banner = byId("motor-status-banner");
    var nvsEl = byId("motor-nvs-val");
    var contactorEl = byId("motor-contactor-val");
    var debounceEl = byId("motor-debounce-val");
    var mode = "ok";

    if (overrideBannerText) {
      banner.className = "status-banner " + overrideBannerClass;
      banner.textContent = overrideBannerText;
      contactorEl.textContent = contactorText;
      mode = overrideBannerClass === "status-fault" ? "fault" : (overrideBannerClass === "status-warn" ? "warn" : "ok");
    } else if (motorLatchedFault) {
      banner.className = "status-banner status-fault";
      banner.textContent = "STATE: TRIPPED | NVS LATCH ACTIVE: " + motorLatchedFault;
      contactorEl.textContent = "OPEN (Tripped)";
      debounceEl.textContent = "7.0s Elapsed: Latched";
      mode = "fault";
    } else if (instantFault) {
      banner.className = "status-banner status-warn";
      banner.textContent = "STATE: WARNING | THRESHOLD CROSSED (" + instantFault + ")";
      contactorEl.textContent = "CLOSED (7.0 s Debounce Guard)";
      debounceEl.textContent = "Armed (0.0 - 7.0 s)";
      mode = "warn";
    } else {
      banner.className = "status-banner status-ok";
      banner.textContent = "STATE: NORMAL | 3-PHASE PROTECTION HEALTHY (Core 1 = 500 ms)";
      contactorEl.textContent = "CLOSED (K1 Energized)";
      debounceEl.textContent = "Idle (0.0 s)";
      mode = "ok";
    }

    renderMotorMimicSvg(mode, v, displayCurrentOverride || cur, temp);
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
      byId("motor-debounce-val").textContent = "4.5 s < 7.0 s -> Riding Through";
      renderMotorState("status-warn", "STATE: WARNING | 180 A DOL INRUSH AT 4.5 s (< 7.0 s DEBOUNCE) -> NO NUISANCE TRIP", "CLOSED (Inrush Tolerated)", 45.0);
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

  /* ======================== LAB 2: PT PLN PDKB & 600W SOLAR + DYNAMIC SVG CHARTS ======================== */
  var PLN_LEDGER = {
    jan: { label: "Jan", customers: "895,550", saidiWo: "25.00 min", saidiW: "13.74 min (-45.0%)", saifiWo: "1.44x", saifiW: "0.55x (-61.8%)", kwh: "0.000 kWh", rp: "Rp 0 (Switching)" },
    feb: { label: "Feb", customers: "895,550", saidiWo: "56 Outages", saidiW: "Avoided (PDKB)", saifiWo: "1.44x", saifiW: "0.44x (-69.4%)", kwh: "2,797.180 kWh", rp: "Rp 3,152,422" },
    mar: { label: "Mar", customers: "900,703", saidiWo: "25.00 min", saidiW: "11.82 min (-52.7%)", saifiWo: "1.47x", saifiW: "0.47x (-68.0%)", kwh: "1,354.424 kWh", rp: "Rp 1,527,790" },
    apr: { label: "Apr", customers: "903,743", saidiWo: "14.75 min", saidiW: "5.99 min (-59.4%)", saifiWo: "1.41x", saifiW: "0.41x (-70.9%)", kwh: "4,659.513 kWh", rp: "Rp 5,251,271" },
    may: { label: "May", customers: "905,879", saidiWo: "20.00 min", saidiW: "9.06 min (-54.7%)", saifiWo: "1.45x", saifiW: "0.45x (-69.0%)", kwh: "4,004.384 kWh", rp: "Rp 4,512,941" },
    jun: { label: "Jun", customers: "908,834", saidiWo: "14.00 min", saidiW: "5.36 min (-61.7%)", saifiWo: "1.38x", saifiW: "0.38x (-72.5%)", kwh: "5,417.696 kWh", rp: "Rp 6,121,996.48" },
    total: { label: "6-Mo Total", customers: "908,834", saidiWo: ">55% SAIDI cut", saidiW: "Peak 5.36 min", saifiWo: "68% SAIFI cut", saifiW: "Peak 0.38x", kwh: "18,143.197 kWh", rp: "Rp 20,566,420.53" }
  };

  var SAIDI_SERIES = [
    { key: "jan", lbl: "Jan", wo: 25.00, w: 13.74 },
    { key: "mar", lbl: "Mar", wo: 25.00, w: 11.82 },
    { key: "apr", lbl: "Apr", wo: 14.75, w: 5.99 },
    { key: "may", lbl: "May", wo: 20.00, w: 9.06 },
    { key: "jun", lbl: "Jun", wo: 14.00, w: 5.36 }
  ];

  var pdkbMonthSel = byId("pdkb-month-select");
  var feederI = byId("pdkb-current");
  var feederH = byId("pdkb-hours");
  var solarPoles = byId("solar-poles");

  function formatIdr(n) {
    return "Rp " + Math.round(n).toLocaleString("en-US");
  }

  function renderPdkbChart(activeKey, solarTotal, gridTotal) {
    var svg = byId("pdkb-svg-chart");
    if (!svg) return;
    var out = '<text x="14" y="16" fill="#CBD5E1" font-family="monospace" font-size="11">SAIDI (min/cust): WITHOUT PDKB (SLATE) vs WITH PDKB (SKY/AMBER ACTIVE)</text>';
    var baseX = 34;
    var step = 92;
    for (var i = 0; i < SAIDI_SERIES.length; i += 1) {
      var d = SAIDI_SERIES[i];
      var gx = baseX + i * step;
      var hWo = (d.wo / 25.0) * 68;
      var hW = (d.w / 25.0) * 68;
      var highlight = activeKey === d.key || activeKey === "total";
      var withColor = highlight ? "#38BDF8" : "#34D399";
      var labelColor = activeKey === d.key ? "#FBBF24" : "#CBD5E1";
      out += '<rect x="' + gx + '" y="' + (96 - hWo).toFixed(1) + '" width="22" height="' + hWo.toFixed(1) + '" fill="#475569" rx="2"/>';
      out += '<rect x="' + (gx + 26) + '" y="' + (96 - hW).toFixed(1) + '" width="22" height="' + hW.toFixed(1) + '" fill="' + withColor + '" rx="2"/>';
      out += '<text x="' + (gx + 11) + '" y="' + (92 - hWo).toFixed(1) + '" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="9">' + d.wo.toFixed(1) + '</text>';
      out += '<text x="' + (gx + 37) + '" y="' + (92 - hW).toFixed(1) + '" text-anchor="middle" fill="' + labelColor + '" font-family="monospace" font-size="9">' + d.w.toFixed(1) + '</text>';
      out += '<text x="' + (gx + 24) + '" y="110" text-anchor="middle" fill="' + labelColor + '" font-family="monospace" font-size="10">' + d.lbl + '</text>';
    }
    var ratioPct = Math.round((solarTotal / gridTotal) * 100);
    out += '<line x1="14" y1="120" x2="486" y2="120" stroke="#334155"/>';
    out += '<text x="14" y="135" fill="#CBD5E1" font-family="monospace" font-size="10">JUPAMU CAPEX: Off-Grid Solar (' + formatIdr(solarTotal) + ') vs Grid Wiring (' + formatIdr(gridTotal) + ')</text>';
    out += '<rect x="14" y="142" width="460" height="10" rx="2" fill="#334155"/>';
    out += '<rect x="14" y="142" width="' + Math.max(12, Math.round(460 * ratioPct / 100)) + '" height="10" rx="2" fill="#34D399"/>';
    svg.innerHTML = out;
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
    renderPdkbChart(pdkbMonthSel.value, solarTotal, gridTotal);
  }

  if (pdkbMonthSel) {
    [pdkbMonthSel, feederI, feederH, solarPoles].forEach(function (el) {
      if (el) el.addEventListener("input", updatePowerSolarLab);
    });
    updatePowerSolarLab();
  }

  /* ======================== LAB 3: SIEMENS S7-1200 MILK-FILLING + INTERACTIVE MIMIC ======================== */
  var plcRunLatch = false;
  var plcDwell = false;
  var plcEstopFault = false;
  var plcFillTimer = null;

  var plcTempSlider = byId("plc-temp");
  var plcLevelSlider = byId("plc-level");

  function renderPlcMimicSvg(q00, q01, q04, q06, q05, temp, level) {
    var svg = byId("plc-svg-mimic");
    if (!svg) return;
    var levelH = Math.max(8, Math.min(72, (level / 120) * 72));
    var tankColor = level < 50 ? "#FBBF24" : "#38BDF8";
    var heaterColor = q04 ? "#FB923C" : "#475569";
    var refillColor = q06 ? "#34D399" : "#475569";
    var convColor = q00 ? "#34D399" : (plcEstopFault ? "#F87171" : "#475569");
    var valveColor = q01 ? "#38BDF8" : "#475569";
    var alarmColor = q05 ? "#F87171" : "#334155";
    var bottleX = q01 ? 268 : (q00 ? 320 : 210);

    svg.innerHTML =
      '<text x="14" y="16" fill="#CBD5E1" font-family="monospace" font-size="11">S7-1200 CPU 1214 PROCESS MIMIC (MUTUAL EXCLUSION Q0.0 vs Q0.1)</text>' +
      '<rect x="24" y="34" width="94" height="84" rx="4" fill="#1E293B" stroke="#CBD5E1" stroke-width="1.5"/>' +
      '<rect x="28" y="' + (114 - levelH).toFixed(1) + '" width="86" height="' + levelH.toFixed(1) + '" fill="' + tankColor + '" opacity="0.65"/>' +
      '<line x1="20" y1="' + (114 - (50 / 120) * 72).toFixed(1) + '" x2="122" y2="' + (114 - (50 / 120) * 72).toFixed(1) + '" stroke="#F87171" stroke-dasharray="3 2"/>' +
      '<text x="71" y="72" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="10">' + level.toFixed(0) + 'L / ' + temp.toFixed(1) + 'C</text>' +
      '<rect x="34" y="122" width="74" height="10" rx="2" fill="' + heaterColor + '"/>' +
      '<text x="71" y="144" text-anchor="middle" fill="' + heaterColor + '" font-family="monospace" font-size="9">Q0.4 HEAT</text>' +
      '<line x1="71" y1="22" x2="71" y2="34" stroke="' + refillColor + '" stroke-width="4"/>' +
      '<text x="128" y="32" fill="' + refillColor + '" font-family="monospace" font-size="9">Q0.6 REFILL</text>' +
      '<line x1="118" y1="68" x2="278" y2="68" stroke="' + valveColor + '" stroke-width="3"/>' +
      '<rect x="268" y="64" width="20" height="18" rx="2" fill="' + valveColor + '"/>' +
      (q01 ? '<line x1="278" y1="82" x2="278" y2="108" stroke="#38BDF8" stroke-width="3" stroke-dasharray="3 2"/>' : '') +
      '<rect x="' + bottleX + '" y="96" width="20" height="28" rx="3" fill="#0F172A" stroke="#F8FAFC" stroke-width="1.5"/>' +
      '<rect x="160" y="124" width="260" height="12" rx="4" fill="#1E293B" stroke="' + convColor + '" stroke-width="2"/>' +
      '<text x="290" y="150" text-anchor="middle" fill="' + convColor + '" font-family="monospace" font-size="10">Q0.0 CONVEYOR · Q0.1 SOLENOID</text>' +
      '<circle cx="456" cy="46" r="14" fill="' + alarmColor + '" stroke="#CBD5E1"/>' +
      '<text x="456" y="72" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="9">Q0.5 ALM</text>';
  }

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

    renderPlcMimicSvg(q00, q01, q04, q06, q05, temp, level);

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

  /* ======================== LAB 4: DUMMY INCOTERMS + VISUAL SHA-256 BLOCK CHAIN ======================== */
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
    return "0000fallback0000";
  }

  function renderCostSvgChain(h1, h2Expected, h2Check, valid, exw, fob, cif, ddp) {
    var svg = byId("cost-svg-chain");
    if (!svg) return;
    var b2Color = valid ? "#34D399" : "#F87171";
    var wExw = Math.round((exw / ddp) * 260);
    var wFob = Math.round((fob / ddp) * 260);
    var wCif = Math.round((cif / ddp) * 260);

    svg.innerHTML =
      '<text x="14" y="16" fill="#CBD5E1" font-family="monospace" font-size="11">IMMUTABLE SHA-256 AUDIT CHAIN &amp; MONOTONIC INCOTERMS WATERFALL [DUMMY]</text>' +
      '<rect x="14" y="28" width="122" height="44" rx="4" fill="#1E293B" stroke="#38BDF8" stroke-width="1.5"/>' +
      '<text x="75" y="46" text-anchor="middle" fill="#38BDF8" font-family="monospace" font-size="10">GENESIS SEED</text>' +
      '<text x="75" y="61" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="9">00000000...</text>' +
      '<line x1="136" y1="50" x2="176" y2="50" stroke="#34D399" stroke-width="2"/>' +
      '<rect x="176" y="28" width="136" height="44" rx="4" fill="#1E293B" stroke="#34D399" stroke-width="1.5"/>' +
      '<text x="244" y="46" text-anchor="middle" fill="#34D399" font-family="monospace" font-size="10">EVENT #1 SUBMIT</text>' +
      '<text x="244" y="61" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="9">' + h1.slice(0, 12) + '</text>' +
      '<line x1="312" y1="50" x2="352" y2="50" stroke="' + b2Color + '" stroke-width="2"' + (valid ? '' : ' stroke-dasharray="4 3"') + '/>' +
      '<rect x="352" y="28" width="136" height="44" rx="4" fill="#1E293B" stroke="' + b2Color + '" stroke-width="2"/>' +
      '<text x="420" y="46" text-anchor="middle" fill="' + b2Color + '" font-family="monospace" font-size="10">' + (valid ? 'EVENT #2 SEALED' : 'CHAIN MISMATCH!') + '</text>' +
      '<text x="420" y="61" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="9">' + h2Check.slice(0, 12) + '</text>' +
      '<text x="14" y="96" fill="#CBD5E1" font-family="monospace" font-size="9">EXW</text><rect x="52" y="87" width="' + wExw + '" height="10" fill="#475569" rx="2"/>' +
      '<text x="14" y="112" fill="#CBD5E1" font-family="monospace" font-size="9">FOB</text><rect x="52" y="103" width="' + wFob + '" height="10" fill="#38BDF8" rx="2"/>' +
      '<text x="14" y="128" fill="#CBD5E1" font-family="monospace" font-size="9">CIF</text><rect x="52" y="119" width="' + wCif + '" height="10" fill="#FBBF24" rx="2"/>' +
      '<text x="14" y="144" fill="#CBD5E1" font-family="monospace" font-size="9">DDP</text><rect x="52" y="135" width="260" height="10" fill="#34D399" rx="2"/>' +
      '<text x="322" y="144" fill="#F8FAFC" font-family="monospace" font-size="10">' + ddp.toLocaleString("en-US") + ' minor units</text>';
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

    renderCostSvgChain(h1, h2Expected, h2Check, valid, exw, fob, cif, ddp);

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

  /* ======================== LAB 5: GAUSSIAN NAIVE BAYES + POSTERIOR SVG BARS ======================== */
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

    var swatch = byId("nb-rgb-swatch");
    if (swatch) {
      swatch.style.backgroundColor = "rgb(" + Math.min(255, Math.round(r)) + "," + Math.min(255, Math.round(g)) + "," + Math.min(255, Math.round(b)) + ")";
    }

    var pSubur = Math.log(0.5) + gaussLogProb(r, 230.02, 2.61) + gaussLogProb(g, 288.70, 3.11) + gaussLogProb(b, 257.12, 5.10);
    var pKurang = Math.log(0.5) + gaussLogProb(r, 156.28, 4.94) + gaussLogProb(g, 183.36, 5.66) + gaussLogProb(b, 162.68, 4.94);
    var fertile = pSubur > pKurang;

    var wSubur = Math.max(20, Math.min(260, 260 + (pSubur / 6.5)));
    var wKurang = Math.max(20, Math.min(260, 260 + (pKurang / 6.5)));
    var svg = byId("nb-svg-bars");
    if (svg) {
      svg.innerHTML =
        '<text x="14" y="16" fill="#CBD5E1" font-family="monospace" font-size="11">GAUSSIAN LOG-LIKELIHOOD COMPARISON (LONGER BAR = HIGHER SCORE)</text>' +
        '<text x="14" y="42" fill="#34D399" font-family="monospace" font-size="11">Subur (mu=230,289,257)</text>' +
        '<rect x="14" y="50" width="' + wSubur.toFixed(1) + '" height="16" rx="3" fill="#34D399"/>' +
        '<text x="286" y="62" fill="#F8FAFC" font-family="monospace" font-size="11">' + pSubur.toFixed(2) + '</text>' +
        '<text x="14" y="90" fill="#FBBF24" font-family="monospace" font-size="11">Kurang (mu=156,183,163)</text>' +
        '<rect x="14" y="98" width="' + wKurang.toFixed(1) + '" height="16" rx="3" fill="#FBBF24"/>' +
        '<text x="286" y="110" fill="#F8FAFC" font-family="monospace" font-size="11">' + pKurang.toFixed(2) + '</text>';
    }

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
