/* W3C DTCG design token, APCA contrast, and CycloneDX SBOM inspector. */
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
    return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  }
  function wcagRatio(fg, bg) {
    var l1 = 0.2126 * srgbToLin(fg[0]) + 0.7152 * srgbToLin(fg[1]) + 0.0722 * srgbToLin(fg[2]);
    var l2 = 0.2126 * srgbToLin(bg[0]) + 0.7152 * srgbToLin(bg[1]) + 0.0722 * srgbToLin(bg[2]);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }
  function apcaLc(fg, bg) {
    var y = function (rgb) {
      var lin = function (v) { return (v / 255) ** 2.4; };
      var lum = 0.2126729 * lin(rgb[0]) + 0.7151522 * lin(rgb[1]) + 0.0721750 * lin(rgb[2]);
      // biome-ignore lint/suspicious/noApproximativeNumericConstant: exact APCA W3 blkClmp exponent 1.414
      return lum > 0.022 ? lum : lum + (0.022 - lum) ** 1.414;
    };
    var txtY = y(fg);
    var bgY = y(bg);
    if (Math.abs(bgY - txtY) < 0.0005) return 0;
    if (bgY > txtY) {
      var sapc = (bgY ** 0.56 - txtY ** 0.57) * 1.14;
      return sapc < 0.1 ? 0 : (sapc - 0.027) * 100;
    }
    var sapcRev = (bgY ** 0.65 - txtY ** 0.62) * 1.14;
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
  var currentDsMode = "light";
  function renderTokens(mode) {
    currentDsMode = mode || "light";
    var grid = byId("ds-swatch-grid");
    if (!grid || !tokenData || !tokenData.color || !tokenData.color[currentDsMode]) return;
    grid.replaceChildren();
    var entries = Object.entries(tokenData.color[currentDsMode]);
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
      title.textContent = currentDsMode + "." + name;
      var hexLine = document.createElement("span");
      hexLine.className = "mono";
      hexLine.textContent = hex + (comps ? " · oklch(" + comps + ")" : "");
      var cpBtn = document.createElement("button");
      cpBtn.type = "button";
      cpBtn.className = "hdr-btn";
      cpBtn.textContent = "Copy HEX";
      cpBtn.setAttribute("aria-label", "Copy HEX " + hex + " for " + currentDsMode + "." + name);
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
      document.querySelectorAll("[data-ds-mode]").forEach(function (b) {
        var act = b === btn;
        b.classList.toggle("is-active", act);
        b.setAttribute("aria-pressed", act ? "true" : "false");
      });
      renderTokens(btn.getAttribute("data-ds-mode"));
    });
  });
  if (byId("ds-copy-css")) {
    byId("ds-copy-css").addEventListener("click", function () {
      if (!tokenData || !tokenData.color || !tokenData.color[currentDsMode]) return;
      var lines = [":root /* W3C DTCG " + currentDsMode + " */ {"];
      Object.entries(tokenData.color[currentDsMode]).forEach(function (pair) {
        var val = pair[1] && pair[1].$value ? pair[1].$value.hex : "";
        if (val) lines.push("  --obp-" + pair[0].replace(/[^a-zA-Z0-9_-]/g, "-") + ": " + val + ";");
      });
      lines.push("}");
      var cssOut = lines.join("\n");
      if (typeof window.OBPCopyText === "function") window.OBPCopyText(cssOut, "Copied :root CSS (" + currentDsMode + ").");
    });
  }

  /* IEC 60617 & ISA-5.1 Vector Foundry */
  var SVG_NS = "http://www.w3.org/2000/svg";
  var SYMBOLS = [
    { name: "3-Phase AC Motor (M 3~)", nodes: [
      { tag: "circle", attrs: { cx: "40", cy: "40", r: "24", fill: "none", stroke: "CURRENT", "stroke-width": "2.5" } },
      { tag: "text", attrs: { x: "40", y: "44", "text-anchor": "middle", fill: "CURRENT", "font-family": "monospace", "font-size": "12", "font-weight": "700" }, text: "M 3~" }
    ] },
    { name: "20 kV Circuit Breaker (PMT)", nodes: [
      { tag: "line", attrs: { x1: "40", y1: "6", x2: "40", y2: "24", stroke: "CURRENT", "stroke-width": "2.5" } },
      { tag: "rect", attrs: { x: "24", y: "24", width: "32", height: "32", fill: "none", stroke: "CURRENT", "stroke-width": "2.2" } },
      { tag: "path", attrs: { d: "M32 32l16 16M48 32l-16 16", stroke: "CURRENT", "stroke-width": "2.2" } },
      { tag: "line", attrs: { x1: "40", y1: "56", x2: "40", y2: "74", stroke: "CURRENT", "stroke-width": "2.5" } }
    ] },
    { name: "Load Break Switch (LBS)", nodes: [
      { tag: "line", attrs: { x1: "40", y1: "8", x2: "40", y2: "28", stroke: "CURRENT", "stroke-width": "2.5" } },
      { tag: "circle", attrs: { cx: "40", cy: "28", r: "4", fill: "CURRENT" } },
      { tag: "line", attrs: { x1: "40", y1: "28", x2: "54", y2: "50", stroke: "CURRENT", "stroke-width": "2.5" } },
      { tag: "circle", attrs: { cx: "40", cy: "54", r: "4", fill: "none", stroke: "CURRENT", "stroke-width": "2" } },
      { tag: "line", attrs: { x1: "40", y1: "58", x2: "40", y2: "74", stroke: "CURRENT", "stroke-width": "2.5" } }
    ] },
    { name: "20 kV / 400 V Transformer", nodes: [
      { tag: "circle", attrs: { cx: "40", cy: "30", r: "16", fill: "none", stroke: "CURRENT", "stroke-width": "2.2" } },
      { tag: "circle", attrs: { cx: "40", cy: "50", r: "16", fill: "none", stroke: "CURRENT", "stroke-width": "2.2" } }
    ] },
    { name: "Solar PV + Battery Cell", nodes: [
      { tag: "rect", attrs: { x: "14", y: "16", width: "52", height: "32", fill: "none", stroke: "CURRENT", "stroke-width": "2" } },
      { tag: "path", attrs: { d: "M14 32h52M31 16v32M49 16v32M24 62h32M30 68h20", stroke: "CURRENT", "stroke-width": "2" } }
    ] },
    { name: "ISA-5.1 Control Valve XV-101", nodes: [
      { tag: "polygon", attrs: { points: "18,32 40,46 18,60", fill: "none", stroke: "CURRENT", "stroke-width": "2" } },
      { tag: "polygon", attrs: { points: "62,32 40,46 62,60", fill: "none", stroke: "CURRENT", "stroke-width": "2" } },
      { tag: "line", attrs: { x1: "40", y1: "46", x2: "40", y2: "24", stroke: "CURRENT", "stroke-width": "2" } },
      { tag: "rect", attrs: { x: "26", y: "10", width: "28", height: "14", fill: "none", stroke: "CURRENT", "stroke-width": "2" } }
    ] },
  ];
  var STATE_COLOR = { run: "#34D399", warn: "#FDE68A", trip: "#FDA4AF" };
  function buildSymbolSvg(sym, st, col) {
    var svgEl = document.createElementNS(SVG_NS, "svg");
    svgEl.setAttribute("xmlns", SVG_NS);
    svgEl.setAttribute("viewBox", "0 0 80 80");
    svgEl.setAttribute("width", "64");
    svgEl.setAttribute("height", "64");
    svgEl.setAttribute("role", "img");
    svgEl.setAttribute("aria-label", sym.name + " (" + st + ")");
    sym.nodes.forEach(function (spec) {
      var node = document.createElementNS(SVG_NS, spec.tag);
      Object.keys(spec.attrs).forEach(function (ak) {
        node.setAttribute(ak, String(spec.attrs[ak]).replace(/CURRENT/g, col));
      });
      if (spec.text) node.textContent = spec.text;
      svgEl.appendChild(node);
    });
    return svgEl;
  }
  function renderSymbols(st) {
    var grid = byId("ds-symbol-grid");
    if (!grid) return;
    grid.replaceChildren();
    var col = STATE_COLOR[st] || "#34D399";
    var serializer = typeof XMLSerializer === "function" ? new XMLSerializer() : null;
    SYMBOLS.forEach(function (sym) {
      var svgEl = buildSymbolSvg(sym, st, col);
      var svgMarkup = serializer ? serializer.serializeToString(svgEl) : "";
      var box = document.createElement("div");
      box.className = "kv-box";
      box.style.display = "grid";
      box.style.gap = "8px";
      box.style.justifyItems = "center";
      var holder = document.createElement("div");
      holder.appendChild(svgEl);
      var lbl = document.createElement("div");
      lbl.className = "mono";
      lbl.style.fontSize = "0.78rem";
      lbl.style.textAlign = "center";
      lbl.textContent = sym.name;
      var row = document.createElement("div");
      row.style.display = "flex";
      row.style.gap = "6px";
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "app-btn-dark";
      btn.textContent = "Copy SVG";
      btn.setAttribute("aria-label", "Copy SVG for " + sym.name);
      btn.addEventListener("click", function () {
        if (typeof window.OBPCopyText === "function") window.OBPCopyText(svgMarkup, "Copied SVG: " + sym.name);
      });
      var dlBtn = document.createElement("button");
      dlBtn.type = "button";
      dlBtn.className = "app-btn-dark";
      dlBtn.textContent = ".svg";
      dlBtn.setAttribute("aria-label", "Download SVG file for " + sym.name);
      dlBtn.addEventListener("click", function () {
        var blob = new Blob([svgMarkup + "\n"], { type: "image/svg+xml;charset=utf-8" });
        var a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = sym.name.toLowerCase().replace(/[^a-z0-9]+/g, "_") + "_" + st + ".svg";
        a.click();
      });
      row.appendChild(btn);
      row.appendChild(dlBtn);
      box.appendChild(holder);
      box.appendChild(lbl);
      box.appendChild(row);
      grid.appendChild(box);
    });
  }
  document.querySelectorAll("[data-sym-state]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll("[data-sym-state]").forEach(function (b) {
        var act = b === btn;
        b.classList.toggle("is-active", act);
        b.setAttribute("aria-pressed", act ? "true" : "false");
      });
      renderSymbols(btn.getAttribute("data-sym-state"));
    });
  });
  renderSymbols("run");

  /* CycloneDX 1.6 SBOM Explorer */
  var sbomItems = [];
  var sbomMeta = {};
  function renderSbom(filterText) {
    var q = String(filterText || "").toLowerCase().trim();
    var tb = byId("sbom-tbody");
    if (!tb) return;
    tb.replaceChildren();
    var shown = sbomItems.filter(function (c) {
      return !q || c.name.toLowerCase().includes(q) || (c.purl || "").toLowerCase().includes(q);
    });
    if (byId("sbom-meta-count")) {
      var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
      var visN = Math.min(40, shown.length);
      var totalN = (sbomMeta && typeof sbomMeta.total_components === "number")
        ? sbomMeta.total_components
        : ((sbomMeta && typeof sbomMeta.components_count === "number") ? sbomMeta.components_count : sbomItems.length);
      var fixableN = (sbomMeta && typeof sbomMeta.vulnerabilities === "number") ? sbomMeta.vulnerabilities : 0;
      var watchArr = (sbomMeta && Array.isArray(sbomMeta.accepted_risk_vulns)) ? sbomMeta.accepted_risk_vulns : [];
      var watchEn = watchArr.length > 0 ? ("; " + watchArr.length + " upstream-unfixed watch: " + watchArr.join(", ")) : "";
      var watchId = watchArr.length > 0 ? ("; " + watchArr.length + " pantauan upstream tanpa perbaikan: " + watchArr.join(", ")) : "";
      byId("sbom-meta-count").textContent = isId
        ? ("Menampilkan " + visN + " dari " + shown.length + " paket cocok (Total CycloneDX 1.6: " + totalN + ", " + fixableN + " CVE dapat diperbaiki via OSV + pip-audit" + watchId + ")")
        : ("Showing " + visN + " of " + shown.length + " matching packages (Total CycloneDX 1.6: " + totalN + ", " + fixableN + " fixable CVEs via OSV + pip-audit" + watchEn + ")");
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
    sbomMeta = d || {};
    sbomItems = Array.isArray(d.components) ? d.components : [];
    renderSbom("");
  }).catch(function () {
    if (byId("sbom-meta-count")) byId("sbom-meta-count").textContent = "SBOM JSON unavailable offline; run build_web_portfolio.py.";
  });
  if (byId("sbom-search")) {
    byId("sbom-search").addEventListener("input", function () { renderSbom(this.value); });
  }
  if (byId("sbom-export-csv")) {
    byId("sbom-export-csv").addEventListener("click", function () {
      var rows = ["name,version,type,purl"].concat(sbomItems.map(function (c) {
        return [c.name, c.version, c.type || "library", c.purl || ""].map(function (v) {
          return '"' + String(v || "").replace(/"/g, '""') + '"';
        }).join(",");
      }));
      var blob = new Blob([rows.join("\n") + "\n"], { type: "text/csv;charset=utf-8" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "oktafianbp_cyclonedx_1_6_sbom.csv";
      a.click();
    });
  }
  window.addEventListener("obp:langchange", function () {
    renderSbom(byId("sbom-search") ? byId("sbom-search").value : "");
  });
})();
