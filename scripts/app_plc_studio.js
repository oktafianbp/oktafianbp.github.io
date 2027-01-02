/* Siemens S7-1200 Ladder/SCL simulator and Modbus RTU frame decoder. */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  if (!byId("plc-ladder-svg")) return;

  var prefersReduced = Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  var scanCount = 1;
  var running = !prefersReduced;
  var q00 = false;
  var q01 = false;
  var q04Heat = false;
  var q06Refill = false;
  var m01 = false;
  var tonElapsed = 0.0;
  var fillProgress = 0.0;

  if (prefersReduced) {
    if (byId("plc-mode-run")) { byId("plc-mode-run").classList.remove("is-active"); byId("plc-mode-run").setAttribute("aria-pressed", "false"); }
    if (byId("plc-mode-pause")) { byId("plc-mode-pause").classList.add("is-active"); byId("plc-mode-pause").setAttribute("aria-pressed", "true"); }
  }

  function readAnalogInputs() {
    var curEl = byId("plc-in-current");
    var iRms = (curEl && curEl.value !== "" && curEl.value != null) ? Number(curEl.value) : 25.64;
    if (!Number.isFinite(iRms)) iRms = 25.64;
    if (byId("plc-cur-readout")) byId("plc-cur-readout").textContent = iRms.toFixed(2);
    if (curEl) curEl.setAttribute("aria-valuetext", iRms.toFixed(2) + " A");

    var tempEl = byId("plc-in-temp");
    var tankTempC = (tempEl && tempEl.value !== "" && tempEl.value != null) ? Number(tempEl.value) : 64.5;
    if (!Number.isFinite(tankTempC)) tankTempC = 64.5;
    if (byId("plc-temp-readout")) byId("plc-temp-readout").textContent = tankTempC.toFixed(1);
    if (tempEl) tempEl.setAttribute("aria-valuetext", tankTempC.toFixed(1) + " \u00b0C");

    var lvlEl = byId("plc-in-level");
    var tankLevelL = (lvlEl && lvlEl.value !== "" && lvlEl.value != null) ? Number(lvlEl.value) : 82.0;
    if (!Number.isFinite(tankLevelL)) tankLevelL = 82.0;
    if (byId("plc-level-readout")) byId("plc-level-readout").textContent = tankLevelL.toFixed(0);
    if (lvlEl) lvlEl.setAttribute("aria-valuetext", tankLevelL.toFixed(0) + " L");

    return { iRms: iRms, tankTempC: tankTempC, tankLevelL: tankLevelL, hasThermalDom: Boolean(tempEl || lvlEl) };
  }

  function stepPlcScan(advanceTimers) {
    var doAdvance = advanceTimers !== false;
    if (doAdvance) scanCount += 1;
    var iStart = Boolean(byId("plc-in-start") && byId("plc-in-start").checked);
    var iEstop = Boolean(byId("plc-in-estop") && byId("plc-in-estop").checked);
    var iStop = Boolean(byId("plc-in-stop") && byId("plc-in-stop").checked);
    var iBottle = Boolean(byId("plc-in-bottle") && byId("plc-in-bottle").checked);
    var iReset = Boolean(byId("plc-in-reset") && byId("plc-in-reset").checked);
    var analog = readAnalogInputs();
    var iRms = analog.iRms;
    var tankTempC = analog.tankTempC;
    var tankLevelL = analog.tankLevelL;

    // IEC 61131-3 TON timer: increments +0.1 s per 100 ms scan while IN=TRUE; resets immediately to 0.0 s when IN=FALSE.
    if (doAdvance) {
      if (iRms >= 29.49) {
        tonElapsed = Number(Math.min(7.0, tonElapsed + 0.1).toFixed(1));
        if (tonElapsed >= 7.0) m01 = true;
      } else {
        tonElapsed = 0.0;
      }
    } else if (iRms < 29.49) {
      tonElapsed = 0.0;
    }
    if (iReset && iRms < 29.49) m01 = false;

    var safe = iEstop && iStop && !m01;
    q01 = safe && iBottle;
    q00 = safe && (iStart || q00) && !q01;
    q04Heat = safe && tankTempC < 63.0;
    q06Refill = safe && tankLevelL < 50.0;

    // Dedicated bottle fill progression (0..1 over 5.0 s while %Q0.1 open; resets on bottle exit or unsafe/E-Stop)
    if (!safe || !iBottle) {
      fillProgress = 0.0;
    } else if (q01 && doAdvance) {
      fillProgress = Number(Math.min(1.0, fillProgress + 0.02).toFixed(3));
    }

    if (byId("plc-scan-counter")) byId("plc-scan-counter").textContent = "SCAN #" + ("0000" + scanCount).slice(-4);
    if (byId("plc-ton-box")) byId("plc-ton-box").textContent = "TON ET: " + tonElapsed.toFixed(1) + " s";

    function paintCoil(id, active, strokeHot) {
      var el = byId(id);
      if (!el) return;
      el.setAttribute("fill", active ? "#14332D" : "#18212A");
      el.setAttribute("stroke", active ? (strokeHot || "#34D399") : "#64748B");
    }
    paintCoil("coil-q00", q00, "#34D399");
    paintCoil("coil-q01", q01, "#60A5FA");
    paintCoil("coil-m01", m01, "#FDA4AF");
    paintCoil("coil-q05", m01, "#FDA4AF");

    if (byId("rung-1-wire")) byId("rung-1-wire").setAttribute("stroke", safe && q00 ? "#34D399" : "#64748B");
    if (byId("rung-2-wire")) byId("rung-2-wire").setAttribute("stroke", q01 ? "#60A5FA" : "#64748B");
    if (byId("rung-3-wire")) byId("rung-3-wire").setAttribute("stroke", iRms >= 29.49 ? "#FDE68A" : "#64748B");
    if (byId("rung-4-wire")) byId("rung-4-wire").setAttribute("stroke", m01 ? "#FDA4AF" : "#64748B");

    var mapHot = [
      ["scl-l1", safe, "watch-safe", safe ? "TRUE" : "FALSE"],
      ["scl-l2", iRms >= 29.49, "watch-et", tonElapsed.toFixed(1) + " s"],
      ["scl-l3", m01, "watch-latch", m01 ? "TRUE" : "FALSE"],
      ["scl-l4", q01, "watch-q01", q01 ? "TRUE" : "FALSE"],
      ["scl-l5", q00, "watch-q00", q00 ? "TRUE" : "FALSE"],
      ["scl-l6", iReset && !m01, "watch-irms", iRms.toFixed(2) + " A"],
    ];
    mapHot.forEach(function (row) {
      var ln = byId(row[0]);
      var wt = byId(row[2]);
      if (ln) ln.classList.toggle("is-hot", Boolean(row[1]));
      if (wt) wt.textContent = row[3];
    });

    var ib = byId("plc-interlock-badge");
    if (ib) {
      ib.textContent = (q00 && q01) ? "OVERLAP DETECTED" : "MUTUAL EXCLUSION: 0 OVERLAPS";
    }
    var phases = [
      "1. Read Process Image (%I0.0..%I0.4)",
      "2. Execute OB1 LAD/SCL Logic & TON",
      "3. Write Outputs (%Q0.0, %Q0.1, %Q0.5)",
    ];
    if (byId("plc-ob1-phase")) byId("plc-ob1-phase").textContent = phases[scanCount % 3];
    if (byId("plc-ob1-watchdog")) {
      var cycMs = (1.1 + ((scanCount * 7) % 6) * 0.1).toFixed(1);
      byId("plc-ob1-watchdog").textContent = cycMs + " ms (< 150 ms WDT)";
    }
    if (byId("plc-io-force-row")) {
      byId("plc-io-force-row").textContent =
        "%I0.0=" + (iStart ? 1 : 0) + " %I0.1=" + (iEstop ? 1 : 0) + " %I0.2=" + (iBottle ? 1 : 0) +
        " | %Q0.0=" + (q00 ? 1 : 0) + " %Q0.1=" + (q01 ? 1 : 0) + " %M0.1=" + (m01 ? 1 : 0) +
        (analog.hasThermalDom ? (" %Q0.4=" + (q04Heat ? 1 : 0) + " %Q0.6=" + (q06Refill ? 1 : 0)) : "");
    }
    if (byId("plc-io-ton-row")) {
      byId("plc-io-ton-row").textContent = "ET " + tonElapsed.toFixed(1) + " s / 7.0 s PT (" + iRms.toFixed(2) + " A)";
    }
    try {
      window.dispatchEvent(new CustomEvent("obp:plc-state", {
        detail: {
          q00: q00,
          q01: q01,
          q04Heat: q04Heat,
          q06Refill: q06Refill,
          m01: m01,
          estopOk: iEstop,
          iStop: iStop,
          iBottle: iBottle,
          tonElapsed: tonElapsed,
          fillProgress: fillProgress,
          tankTempC: tankTempC,
          tankLevelL: tankLevelL,
          iCurrentA: iRms,
          iRms: iRms,
          scanCount: scanCount,
        },
      }));
    } catch (_e) {}
  }

  ["plc-in-current", "plc-in-temp", "plc-in-level"].forEach(function (id) {
    var el = byId(id);
    if (el) el.addEventListener("input", function () { stepPlcScan(false); });
  });
  ["plc-in-start", "plc-in-estop", "plc-in-stop", "plc-in-bottle", "plc-in-reset"].forEach(function (id) {
    var el = byId(id);
    if (el) el.addEventListener("change", function () { stepPlcScan(false); });
  });

  window.setInterval(function () {
    if (running) stepPlcScan(true);
  }, 100);

  if (byId("plc-mode-run")) {
    byId("plc-mode-run").addEventListener("click", function () {
      running = true;
      this.classList.add("is-active");
      this.setAttribute("aria-pressed", "true");
      if (byId("plc-mode-pause")) { byId("plc-mode-pause").classList.remove("is-active"); byId("plc-mode-pause").setAttribute("aria-pressed", "false"); }
    });
  }
  if (byId("plc-mode-pause")) {
    byId("plc-mode-pause").addEventListener("click", function () {
      running = false;
      this.classList.add("is-active");
      this.setAttribute("aria-pressed", "true");
      if (byId("plc-mode-run")) { byId("plc-mode-run").classList.remove("is-active"); byId("plc-mode-run").setAttribute("aria-pressed", "false"); }
    });
  }
  if (byId("plc-step-btn")) {
    byId("plc-step-btn").addEventListener("click", function () {
      running = false;
      if (byId("plc-mode-run")) { byId("plc-mode-run").classList.remove("is-active"); byId("plc-mode-run").setAttribute("aria-pressed", "false"); }
      if (byId("plc-mode-pause")) { byId("plc-mode-pause").classList.add("is-active"); byId("plc-mode-pause").setAttribute("aria-pressed", "true"); }
      stepPlcScan();
    });
  }
  if (byId("plc-export-scl")) {
    byId("plc-export-scl").addEventListener("click", function () {
      var sclSrc = [
        "(* IEC 61131-3 Structured Control Language (SCL) - Siemens S7-1200 CPU 1214C *)",
        "(* Exported from oktafianbp.github.io/plc-studio/ *)",
        "FUNCTION_BLOCK \"FB_MotorAndConveyorSafety\"",
        "VAR_INPUT",
        "  I_StartPB   : Bool; (* %I0.0 *)",
        "  I_EStopNC   : Bool; (* %I0.1 Fail-Safe NC *)",
        "  I_BottleSen : Bool; (* %I0.2 *)",
        "  I_ResetBtn  : Bool; (* %I0.3 *)",
        "  I_StopNC    : Bool; (* %I0.4 Fail-Safe NC *)",
        "  I_RmsAmp    : Real; (* PM2230 Float32 ABCD *)",
        "END_VAR",
        "VAR_OUTPUT",
        "  Q_Conveyor  : Bool; (* %Q0.0 *)",
        "  Q_FillValve : Bool; (* %Q0.1 *)",
        "  Q_TripLamp  : Bool; (* %Q0.5 *)",
        "END_VAR",
        "VAR",
        "  M_FaultLatch : Bool;",
        "  TonOvercurrent : TON_TIME;",
        "  SafeEnable : Bool;",
        "END_VAR",
        "BEGIN",
        "  #SafeEnable := #I_EStopNC AND #I_StopNC AND NOT #M_FaultLatch;",
        "  #TonOvercurrent(IN := (#I_RmsAmp >= 29.49), PT := T#7s);",
        "  IF #TonOvercurrent.Q THEN #M_FaultLatch := TRUE; END_IF;",
        "  IF #I_ResetBtn AND (#I_RmsAmp < 29.49) THEN #M_FaultLatch := FALSE; END_IF;",
        "  #Q_FillValve := #SafeEnable AND #I_BottleSen;",
        "  #Q_Conveyor  := #SafeEnable AND (#I_StartPB OR #Q_Conveyor) AND NOT #Q_FillValve;",
        "  #Q_TripLamp  := #M_FaultLatch;",
        "END_FUNCTION_BLOCK",
        ""
      ].join("\n");
      var blob = new Blob([sclSrc], { type: "text/plain;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "FB_MotorAndConveyorSafety.scl";
      a.click();
    });
  }

  /* Modbus RTU CRC-16 Decoder */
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

  function decodeModbusFrame() {
    var raw = (byId("mb-hex-input").value || "").replace(/[^0-9a-fA-F]/g, "").toUpperCase();
    var crcBadge = byId("modbus-crc-badge");
    if (raw.length < 10 || raw.length % 2 !== 0) {
      if (crcBadge) {
        crcBadge.className = "alarm-badge alarm-unack-active mono";
        crcBadge.textContent = "FRAME TOO SHORT / ODD HEX";
      }
      return;
    }
    var bytes = [];
    for (var i = 0; i < raw.length; i += 2) bytes.push(parseInt(raw.slice(i, i + 2), 16));
    var payload = bytes.slice(0, -2);
    var rxLo = bytes[bytes.length - 2];
    var rxHi = bytes[bytes.length - 1];
    var calc = crc16Modbus(payload);
    var cLo = calc & 0xFF;
    var cHi = (calc >> 8) & 0xFF;
    var ok = (rxLo === cLo && rxHi === cHi);

    var hx = function (n) { return ("00" + n.toString(16).toUpperCase()).slice(-2); };
    if (byId("mb-meta-val")) byId("mb-meta-val").textContent = "Addr 0x" + hx(bytes[0]) + " · FC 0x" + hx(bytes[1]) + " · Len " + bytes[2];
    if (byId("mb-crc-val")) {
      byId("mb-crc-val").textContent = ok
        ? "VALID (" + hx(cLo) + hx(cHi) + ")"
        : "ERR RX=" + hx(rxLo) + hx(rxHi) + " EXP=" + hx(cLo) + hx(cHi);
    }
    if (crcBadge) {
      crcBadge.className = "alarm-badge mono " + (ok ? "alarm-normal" : "alarm-unack-active");
      crcBadge.textContent = ok ? "CRC-16 VALID" : "CRC-16 REJECTED";
    }

    if (payload.length >= 7) {
      var abcdBuf = new ArrayBuffer(4);
      var abcdView = new DataView(abcdBuf);
      abcdView.setUint8(0, payload[3]);
      abcdView.setUint8(1, payload[4]);
      abcdView.setUint8(2, payload[5]);
      abcdView.setUint8(3, payload[6]);
      var fAbcd = abcdView.getFloat32(0, false);

      var cdabBuf = new ArrayBuffer(4);
      var cdabView = new DataView(cdabBuf);
      cdabView.setUint8(0, payload[5]);
      cdabView.setUint8(1, payload[6]);
      cdabView.setUint8(2, payload[3]);
      cdabView.setUint8(3, payload[4]);
      var fCdab = cdabView.getFloat32(0, false);

      if (byId("mb-abcd-val")) byId("mb-abcd-val").textContent = Number.isFinite(fAbcd) ? fAbcd.toFixed(3) : "NaN";
      if (byId("mb-cdab-val")) byId("mb-cdab-val").textContent = Number.isFinite(fCdab) ? fCdab.toFixed(3) : "NaN";
    }
  }

  document.querySelectorAll("[data-mb-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll("[data-mb-preset]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      byId("mb-hex-input").value = btn.getAttribute("data-mb-preset");
      decodeModbusFrame();
    });
  });
  function encodeModbusFloatFrame() {
    var slave = Math.max(1, Math.min(247, Math.round(Number((byId("mb-enc-slave") && byId("mb-enc-slave").value) || 1))));
    var val = Number(String((byId("mb-enc-val") && byId("mb-enc-val").value) || "29.14").replace(",", "."));
    if (!Number.isFinite(val)) val = 29.14;
    var order = (byId("mb-enc-order") && byId("mb-enc-order").value) || "ABCD";
    var buf = new ArrayBuffer(4);
    var dv = new DataView(buf);
    dv.setFloat32(0, val, false);
    var b0 = dv.getUint8(0), b1 = dv.getUint8(1), b2 = dv.getUint8(2), b3 = dv.getUint8(3);
    var payload = order === "CDAB"
      ? [slave, 0x03, 0x04, b2, b3, b0, b1]
      : [slave, 0x03, 0x04, b0, b1, b2, b3];
    var crc = crc16Modbus(payload);
    var full = payload.concat([crc & 0xFF, (crc >> 8) & 0xFF]);
    var hex = full.map(function (b) { return ("00" + b.toString(16).toUpperCase()).slice(-2); }).join("");
    if (byId("mb-hex-input")) byId("mb-hex-input").value = hex;
    decodeModbusFrame();
  }

  if (byId("mb-encode-btn")) byId("mb-encode-btn").addEventListener("click", encodeModbusFloatFrame);
  if (byId("mb-decode-btn")) byId("mb-decode-btn").addEventListener("click", decodeModbusFrame);
  decodeModbusFrame();

  /* 10 Commissioning Missions (Native Bilingual EN / ID) */
  var missionsEn = [
    { q: "01. 15 kW DOL pulls ~180 A on start vs 25.64 A (As-Built; IE3 ref 29.14 A). Best CT + guard?", opts: ["50/5 A Class 1", "300/5 A Class 0.5 + 7.0 s debounce", "100/5 A no debounce"], ans: 1, why: "50/5 A faces high burden/ALF saturation risk at simulated 180 A DOL startup; 300/5 A gives 1.67x headroom vs 180 A (1.47x vs 204 A IE3) with bench-verified 7.0 s debounce (noting < 10% In steady accuracy caveat)." },
    { q: "02. Hardwired E-Stop contact wiring for IEC 60204 fail-safe wire break?", opts: ["Normally Open (NO)", "Normally Closed (NC) + Rung 0 gating", "Software UI stop only"], ans: 1, why: "NC de-energizes outputs automatically on snapped conductor." },
    { q: "03. Prevent Wi-Fi/TCP reconnects from stalling Modbus protection?", opts: ["Single Arduino delay()", "Pin 500 ms protection on Core 1, HMI on Core 0", "Poll every 5 s"], ans: 1, why: "Dual-core FreeRTOS isolation protects Core 1 deterministic 500 ms deadlines from blocking network stalls." },
    { q: "04. Milk-filling conveyor Q0.0 vs fill valve Q0.1 mutual exclusion?", opts: ["Lock Q0.0 whenever Q0.1 active", "Open-loop 2 s sleep", "Energize both simultaneously"], ans: 0, why: "NOT Q0.1 contact prevents bottle movement while solenoid pours." },
    { q: "05. As-built firmware sustained trip threshold for 25.64 A prototype motor setpoint?", opts: ["20.00 A", "29.49 A (115% as-built)", "180.0 A"], ans: 1, why: "1.15 x 25.64 A = 29.49 A custom firmware trip ceiling after 7.0 s bench debounce (IE3 ref: 29.14 A)." },
    { q: "06. Schneider PM2230 reads 0x41CD 0x1EB8. If word-swapped CDAB reads noise, fix?", opts: ["Invert RS-485 A/B", "Switch parser endianness to ABCD", "Multiply by 10"], ans: 1, why: "Big-endian Float32 ABCD reconstructs 25.640 A accurately (manual CDAB toggle supported via NVS/HTTP/Serial)." },
    { q: "07. Contactor coil driven from 3.3 V MCU GPIO near 380 VAC loads needs?", opts: ["Direct GPIO trace", "EL817 5 kV opto-isolation + Fuji SC-N2 40 A AC-3", "Unshielded breadboard"], ans: 1, why: "Galvanic 5 kV optocoupler + 40 A AC-3 (Ith 60 A, +37.3% vs IE3 29.14 A / +56.0% vs 25.64 A as-built) isolate noise & surges." },
    { q: "08. Corrupt CRC-16 trailer in RS-485 response must trigger?", opts: ["Silent zero overwrite", "Reject frame, increment CRC_ERR, keep quality check", "Reboot PLC"], ans: 1, why: "CRC validation prevents phantom current readings from poisoning protection." },
    { q: "09. NVS fault latch after trip should clear only when?", opts: ["Immediately after 100 ms", "On explicit operator HMI/software Reset with I_rms < 29.49 A", "On page refresh"], ans: 1, why: "Prevents hazardous automatic restart into an unresolved mechanical jam; requires explicit operator HMI/software Reset once I_rms drops below 29.49 A." },
    { q: "10. Minimum RS-485 inter-frame silent gap at 9,600 bps (11-bit 8E1 worst-case vs 10-bit 8N1)?", opts: ["0.1 ms", "t3.5 (>= 4.01 ms for 8E1 / 3.65 ms for 8N1)", "500 ms"], ans: 1, why: "Modbus RTU mandates 3.5 character times: >= 4.01 ms (11-bit 8E1 worst-case bound) or 3.65 ms (10-bit 8N1 default) at 9,600 bps." }
  ];

  var missionsId = [
    { q: "01. Start DOL 15 kW menarik ~180 A vs 25,64 A (As-Built; acuan IE3 29,14 A). CT + proteksi terbaik?", opts: ["CT 50/5 A Kelas 1", "CT 300/5 A Kelas 0,5 + debounce 7,0 s", "CT 100/5 A tanpa debounce"], ans: 1, why: "CT 50/5 A berisiko jenuh pada simulasi inrush DOL 180 A; CT 300/5 A memberi ruang 1,67x atas 180 A (1,47x atas 204 A IE3) bersama debounce 7,0 s teruji bangku (dengan catatan akurasi beban < 10% In)." },
    { q: "02. Pengkabelan kontak E-Stop keras sesuai IEC 60204 agar fail-safe saat kabel putus?", opts: ["Normally Open (NO)", "Normally Closed (NC) + gerbang Rung 0", "Tombol stop perangkat lunak saja"], ans: 1, why: "Kontak NC otomatis memutus seluruh keluaran ketika konduktor putus." },
    { q: "03. Cara mencegah rekoneksi Wi-Fi/TCP memblokir siklus proteksi Modbus?", opts: ["Satu loop delay() Arduino", "Kunci proteksi 500 ms di Core 1, HMI di Core 0", "Polling tiap 5 detik"], ans: 1, why: "Isolasi FreeRTOS Dual-Core menjaga tenggat deterministik 500 ms di Core 1 tetap bebas hambatan jaringan." },
    { q: "04. Interlock saling kunci (mutual exclusion) konveyor Q0.0 vs katup isi Q0.1?", opts: ["Kunci Q0.0 selama Q0.1 aktif", "Jeda loop terbuka 2 s", "Aktifkan keduanya bersamaan"], ans: 0, why: "Kontak NOT Q0.1 mencegah botol bergerak selama katup solenoid menuang." },
    { q: "05. Ambang trip arus lebih berkelanjutan firmware as-built untuk acuan prototipe 25,64 A?", opts: ["20,00 A", "29,49 A (115% as-built)", "180,0 A"], ans: 1, why: "1,15 x 25,64 A = 29,49 A batas trip firmware setelah debounce bangku 7,0 s (acuan IE3: 29,14 A)." },
    { q: "06. Schneider PM2230 mengirim 0x41CD 0x1EB8. Jika mode CDAB menghasilkan angka acak, solusinya?", opts: ["Tukar kabel RS-485 A/B", "Atur urutan word parser ke ABCD", "Kalikan dengan 10"], ans: 1, why: "Float32 big-endian ABCD merekonstruksi 25,640 A dengan tepat (toggle manual CDAB tersedia lewat NVS/HTTP/Serial)." },
    { q: "07. Koil kontaktor yang dikendalikan GPIO MCU 3,3 V di dekat beban 380 VAC memerlukan?", opts: ["Jalur GPIO langsung", "Opto-isolasi EL817 5 kV + kontaktor Fuji SC-N2 40 A AC-3", "Breadboard tanpa perisai"], ans: 1, why: "Optocoupler galvanik 5 kV + kontaktor 40 A AC-3 (Ith 60 A, +37,3% vs IE3 29,14 A / +56,0% vs 25,64 A as-built) mengisolasi noise dan lonjakan." },
    { q: "08. Trailer CRC-16 rusak pada respons RS-485 harus memicu tindakan apa?", opts: ["Timpa diam-diam dengan nol", "Tolak frame, naikkan CRC_ERR, pertahankan cek kualitas", "Reboot PLC"], ans: 1, why: "Validasi CRC mencegah pembacaan arus palsu merusak keputusan proteksi." },
    { q: "09. Pengunci gangguan (latch) NVS setelah trip hanya boleh dilepas saat?", opts: ["Otomatis setelah 100 ms", "Saat operator menekan Reset eksplisit di HMI/perangkat lunak dengan I_rms < 29,49 A", "Saat halaman dimuat ulang"], ans: 1, why: "Mencegah restart otomatis berbahaya pada gangguan mekanis yang belum selesai; memerlukan Reset eksplisit operator setelah I_rms turun di bawah 29,49 A." },
    { q: "10. Jeda senyap minimum antar-frame RS-485 pada 9.600 bps (batas terburuk 11-bit 8E1 vs 10-bit 8N1)?", opts: ["0,1 ms", "t3,5 (>= 4,01 ms untuk 8E1 / 3,65 ms untuk 8N1)", "500 ms"], ans: 1, why: "Modbus RTU mensyaratkan 3,5 waktu karakter: >= 4,01 ms (batas terburuk 11-bit 8E1) atau 3,65 ms (bawaan 10-bit 8N1) pada 9.600 bps." }
  ];

  var solved = {};
  try { solved = JSON.parse(sessionStorage.getItem("obp_plc_missions") || "{}") || {}; } catch (_e) { solved = {}; }

  function renderMissions() {
    var grid = byId("plc-missions-grid");
    if (!grid) return;
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    var missions = isId ? missionsId : missionsEn;
    grid.replaceChildren();
    var rightCnt = 0;
    missions.forEach(function (m, idx) {
      var card = document.createElement("div");
      card.className = "drill-card";
      var h3 = document.createElement("h3");
      h3.id = "plc-m-q-" + idx;
      h3.textContent = m.q;
      card.appendChild(h3);

      var optsWrap = document.createElement("div");
      optsWrap.className = "drill-options";
      optsWrap.setAttribute("role", "group");
      optsWrap.setAttribute("aria-labelledby", h3.id);
      var picked = solved[String(idx)];
      if (picked === m.ans) rightCnt += 1;

      m.opts.forEach(function (optTxt, oi) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "drill-opt-btn";
        b.textContent = optTxt;
        b.setAttribute("aria-pressed", picked === oi ? "true" : "false");
        if (picked !== undefined) {
          if (oi === m.ans) b.classList.add("is-correct");
          else if (oi === picked) b.classList.add("is-wrong");
        }
        b.addEventListener("click", function () {
          solved[String(idx)] = oi;
          try { sessionStorage.setItem("obp_plc_missions", JSON.stringify(solved)); } catch (_e) { /* noop */ }
          renderMissions();
        });
        optsWrap.appendChild(b);
      });
      card.appendChild(optsWrap);

      if (picked !== undefined) {
        var vd = document.createElement("div");
        vd.className = "drill-verdict " + (picked === m.ans ? "is-pass" : "is-hint");
        var passLbl = isId ? "LULUS: " : "PASS: ";
        var revLbl = isId ? "TINJAU: " : "REVIEW: ";
        vd.textContent = (picked === m.ans ? passLbl : revLbl) + m.why;
        card.appendChild(vd);
      }
      grid.appendChild(card);
    });
    if (byId("plc-mission-score")) {
      byId("plc-mission-score").textContent = rightCnt + " / " + missions.length + (isId ? " SELESAI" : " SOLVED");
    }
  }

  if (byId("plc-missions-reset")) {
    byId("plc-missions-reset").addEventListener("click", function () {
      solved = {};
      try { sessionStorage.removeItem("obp_plc_missions"); } catch (_e) { /* noop */ }
      renderMissions();
    });
  }
  if (byId("plc-missions-export")) {
    byId("plc-missions-export").addEventListener("click", function () {
      var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
      var missions = isId ? missionsId : missionsEn;
      var lines = ["# PLC & Protection Commissioning Report", "Timestamp: " + new Date().toISOString(), ""];
      var rightCnt = 0;
      missions.forEach(function (m, idx) {
        var picked = solved[String(idx)];
        var ok = picked === m.ans;
        if (ok) rightCnt += 1;
        lines.push((idx + 1) + ". " + m.q + " -> " + (picked === undefined ? "UNANSWERED" : (ok ? "PASS" : "REVIEW")));
      });
      lines.splice(2, 0, "Score: " + rightCnt + " / " + missions.length);
      var blob = new Blob([lines.join("\n") + "\n"], { type: "text/markdown;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "plc_commissioning_score.md";
      a.click();
    });
  }

  window.addEventListener("obp:langchange", renderMissions);
  stepPlcScan();
  renderMissions();
})();
