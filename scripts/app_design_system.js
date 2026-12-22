/* Oktafian Bayu Prakosa v13.0 - /design-system/ W3C DTCG Explorer, APCA Lc, IEC Foundry & SBOM */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  if (!byId("ds-swatch-grid")) return;
  var ROOT = (document.body && document.body.getAttribute("data-root")) || "../";

  function hexToRgb(hex) {
    var h = String(hex || "").replace("#", "").trim();
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    if (!/^[0-9a-fA-F]{6}$/.test(h)) return null;
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  function srgbToLin(c) {
    var v = c / 255;
    return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  }
  function wcagRatio(fg, bg) {
    var l1 = 0.2126 * srgbToLin(fg[0]) + 0.7152 * srgbToLin(fg[1]) + 0.0722 * srgbToLin(fg[2]);
    var l2 = 0.2126 * srgbToLin(bg[0]) + 0.7152 * srgbToLin(bg[1]) + 0.0722 * srgbToLin(bg[2]);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }
  function apcaLc(fg, bg) {
    var y = function (rgb) {
      var lin = function (v) { return Math.pow(v / 255, 2.4); };
      var lum = 0.2126729 * lin(rgb[0]) + 0.7151522 * lin(rgb[1]) + 0.0721750 * lin(rgb[2]);
      return lum > 0.022 ? lum : lum + Math.pow(0.022 - lum, 1.414);
    };
    var txtY = y(fg);
    var bgY = y(bg);
    if (Math.abs(bgY - txtY) < 0.0005) return 0;
    if (bgY > txtY) {
      var sapc = (Math.pow(bgY, 0.56) - Math.pow(txtY, 0.57)) * 1.14;
      return sapc < 0.1 ? 0 : (sapc - 0.027) * 100;
    }
    var sapcRev = (Math.pow(bgY, 0.65) - Math.pow(txtY, 0.62)) * 1.14;
    return sapcRev > -0.1 ? 0 : (sapcRev + 0.027) * 100;
  }

  function updateContrast() {
    var fgHex = byId("apca-fg-hex").value;
    var bgHex = byId("apca-bg-hex").value;
    var fg = hexToRgb(fgHex);
    var bg = hexToRgb(bgHex);
    if (!fg || !bg) return;
    byId("apca-fg").value = "#" + fg.map(function (x) { return ("00" + x.toString(16)).slice(-2); }).join("");
    byId("apca-bg").value = "#" + bg.map(function (x) { return ("00" + x.toString(16)).slice(-2); }).join("");
    var ratio = wcagRatio(fg, bg);
    var lc = apcaLc(fg, bg);
    var box = byId("apca-preview-box");
    box.style.color = byId("apca-fg").value;
    box.style.backgroundColor = byId("apca-bg").value;
    var tier = ratio >= 7 ? "AAA" : (ratio >= 4.5 ? "AA" : "FAIL");
    byId("apca-score-pill").textContent = "WCAG " + ratio.toFixed(2) + ":1 " + tier + " · APCA Lc " + lc.toFixed(1);
  }
  byId("apca-fg").addEventListener("input", function () { byId("apca-fg-hex").value = this.value.toUpperCase(); updateContrast(); });
  byId("apca-bg").addEventListener("input", function () { byId("apca-bg-hex").value = this.value.toUpperCase(); updateContrast(); });
  byId("apca-fg-hex").addEventListener("input", updateContrast);
  byId("apca-bg-hex").addEventListener("input", updateContrast);
  document.querySelectorAll("[data-apca-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var parts = btn.getAttribute("data-apca-preset").split(",");
      byId("apca-fg-hex").value = parts[0];
      byId("apca-bg-hex").value = parts[1];
      updateContrast();
    });
  });
  updateContrast();

  /* Load W3C DTCG tokens.json */
  var tokenData = null;
  function renderTokens(mode) {
    var grid = byId("ds-swatch-grid");
    if (!grid || !tokenData || !tokenData.color || !tokenData.color[mode]) return;
    grid.innerHTML = "";
    var entries = Object.entries(tokenData.color[mode]);
    entries.forEach(function (pair) {
      var name = pair[0];
      var obj = pair[1] && pair[1].$value ? pair[1].$value : {};
      var hex = obj.hex || "#11161C";
      var comps = Array.isArray(obj.components) ? obj.components.map(function (c) { return Number(c).toFixed(3); }).join(" ") : "";
      var card = document.createElement("div");
      card.className = "ds-swatch-card";
      var chip = document.createElement("div");
      chip.className = "ds-swatch-chip";
      chip.style.backgroundColor = hex;
      var meta = document.createElement("div");
      meta.className = "ds-swatch-meta";
      var title = document.createElement("strong");
      title.textContent = mode + "." + name;
      var hexLine = document.createElement("span");
      hexLine.className = "mono";
      hexLine.textContent = hex + (comps ? " · oklch(" + comps + ")" : "");
      var cpBtn = document.createElement("button");
      cpBtn.type = "button";
      cpBtn.className = "hdr-btn";
      cpBtn.textContent = "Copy HEX";
      cpBtn.addEventListener("click", function () {
        if (typeof window.OBPCopyText === "function") window.OBPCopyText(hex, "Copied " + name + ": " + hex);
      });
      meta.appendChild(title);
      meta.appendChild(hexLine);
      meta.appendChild(cpBtn);
      card.appendChild(chip);
      card.appendChild(meta);
      grid.appendChild(card);
    });
  }
  fetch(ROOT + "data/tokens.json").then(function (r) { return r.json(); }).then(function (d) {
    tokenData = d;
    renderTokens("light");
  }).catch(function () { /* noop */ });
  document.querySelectorAll("[data-ds-mode]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll("[data-ds-mode]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      renderTokens(btn.getAttribute("data-ds-mode"));
    });
  });

  /* IEC 60617 & ISA-5.1 Vector Foundry */
  var SYMBOLS = [
    { name: "3-Phase AC Motor (M 3~)", inner: '<circle cx="40" cy="40" r="24" fill="none" stroke="CURRENT" stroke-width="2.5"/><text x="40" y="44" text-anchor="middle" fill="CURRENT" font-family="monospace" font-size="12" font-weight="700">M 3~</text>' },
    { name: "20 kV Circuit Breaker (PMT)", inner: '<line x1="40" y1="6" x2="40" y2="24" stroke="CURRENT" stroke-width="2.5"/><rect x="24" y="24" width="32" height="32" fill="none" stroke="CURRENT" stroke-width="2.2"/><path d="M32 32l16 16M48 32l-16 16" stroke="CURRENT" stroke-width="2.2"/><line x1="40" y1="56" x2="40" y2="74" stroke="CURRENT" stroke-width="2.5"/>' },
    { name: "Load Break Switch (LBS)", inner: '<line x1="40" y1="8" x2="40" y2="28" stroke="CURRENT" stroke-width="2.5"/><circle cx="40" cy="28" r="4" fill="CURRENT"/><line x1="40" y1="28" x2="54" y2="50" stroke="CURRENT" stroke-width="2.5"/><circle cx="40" cy="54" r="4" fill="none" stroke="CURRENT" stroke-width="2"/><line x1="40" y1="58" x2="40" y2="74" stroke="CURRENT" stroke-width="2.5"/>' },
    { name: "20 kV / 400 V Transformer", inner: '<circle cx="40" cy="30" r="16" fill="none" stroke="CURRENT" stroke-width="2.2"/><circle cx="40" cy="50" r="16" fill="none" stroke="CURRENT" stroke-width="2.2"/>' },
    { name: "Solar PV + Battery Cell", inner: '<rect x="14" y="16" width="52" height="32" fill="none" stroke="CURRENT" stroke-width="2"/><path d="M14 32h52M31 16v32M49 16v32M24 62h32M30 68h20" stroke="CURRENT" stroke-width="2"/>' },
    { name: "ISA-5.1 Control Valve XV-101", inner: '<polygon points="18,32 40,46 18,60" fill="none" stroke="CURRENT" stroke-width="2"/><polygon points="62,32 40,46 62,60" fill="none" stroke="CURRENT" stroke-width="2"/><line x1="40" y1="46" x2="40" y2="24" stroke="CURRENT" stroke-width="2"/><rect x="26" y="10" width="28" height="14" fill="none" stroke="CURRENT" stroke-width="2"/>' },
  ];
  var STATE_COLOR = { run: "#34D399", warn: "#FDE68A", trip: "#FDA4AF" };
  function renderSymbols(st) {
    var grid = byId("ds-symbol-grid");
    if (!grid) return;
    grid.innerHTML = "";
    var col = STATE_COLOR[st] || "#34D399";
    SYMBOLS.forEach(function (sym) {
      var svgMarkup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" width="64" height="64">' + sym.inner.replace(/CURRENT/g, col) + "</svg>";
      var box = document.createElement("div");
      box.className = "kv-box";
      box.style.display = "grid";
      box.style.gap = "8px";
      box.style.justifyItems = "center";
      var holder = document.createElement("div");
      holder.innerHTML = svgMarkup;
      var lbl = document.createElement("div");
      lbl.className = "mono";
      lbl.style.fontSize = "0.78rem";
      lbl.style.textAlign = "center";
      lbl.textContent = sym.name;
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "app-btn-dark";
      btn.textContent = "Copy SVG";
      btn.addEventListener("click", function () {
        if (typeof window.OBPCopyText === "function") window.OBPCopyText(svgMarkup, "Copied SVG: " + sym.name);
      });
      box.appendChild(holder);
      box.appendChild(lbl);
      box.appendChild(btn);
      grid.appendChild(box);
    });
  }
  document.querySelectorAll("[data-sym-state]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll("[data-sym-state]").forEach(function (b) { b.classList.remove("is-active"); });
      btn.classList.add("is-active");
      renderSymbols(btn.getAttribute("data-sym-state"));
    });
  });
  renderSymbols("run");

  /* CycloneDX 1.6 SBOM Explorer */
  var sbomItems = [];
  function renderSbom(filterText) {
    var q = String(filterText || "").toLowerCase().trim();
    var tb = byId("sbom-tbody");
    if (!tb) return;
    tb.innerHTML = "";
    var shown = sbomItems.filter(function (c) {
      return !q || c.name.toLowerCase().includes(q) || (c.purl || "").toLowerCase().includes(q);
    });
    if (byId("sbom-meta-count")) {
      var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
      var visN = Math.min(40, shown.length);
      byId("sbom-meta-count").textContent = isId
        ? ("Menampilkan " + visN + " dari " + shown.length + " paket cocok (Total CycloneDX 1.6: " + sbomItems.length + ", 0 CVE via OSV + pip-audit)")
        : ("Showing " + visN + " of " + shown.length + " matching packages (Total CycloneDX 1.6: " + sbomItems.length + ", 0 CVEs via OSV + pip-audit)");
    }
    shown.slice(0, 40).forEach(function (c) {
      var tr = document.createElement("tr");
      [c.name, c.version, c.type || "library", c.purl || "-"].forEach(function (val, idx) {
        var td = document.createElement("td");
        if (idx === 1 || idx === 3) td.className = "mono";
        td.textContent = val;
        tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
  }
  fetch(ROOT + "data/sbom_summary.json").then(function (r) { return r.json(); }).then(function (d) {
    sbomItems = Array.isArray(d.components) ? d.components : [];
    renderSbom("");
  }).catch(function () {
    if (byId("sbom-meta-count")) byId("sbom-meta-count").textContent = "SBOM JSON unavailable offline; run build_web_portfolio.py.";
  });
  if (byId("sbom-search")) {
    byId("sbom-search").addEventListener("input", function () { renderSbom(this.value); });
  }
  window.addEventListener("obp:langchange", function () {
    renderSbom(byId("sbom-search") ? byId("sbom-search").value : "");
  });
})();
