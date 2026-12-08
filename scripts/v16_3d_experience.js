/* Oktafian Bayu Prakosa v16.0 - Spatial 3D Horizon, Exuvia Optical HUD, Folvra X-Ray Lens & All-Card Physics */
(function () {
  "use strict";

  var STORAGE_HUD_KEY = "obp-exuvia-collapsed";
  var spatialCanvas = null;
  var spatialCtx = null;
  var waveList = [];
  var rafId = null;
  var pointerX = 0.5;
  var pointerY = 0.5;
  var scrollNorm = 0;
  var activeLock = "HERO OT-IT PANEL";
  var tiltCards = [];
  var folvraCount = 0;
  var appEmblemCount = 0;

  var TILT_SELECTOR = [
    ".ios-app-tile",
    ".studio-3d-card",
    ".all-proj-card",
    ".diag-card",
    ".lab-card",
    ".edge-api-card",
    ".cv-card",
    ".globe-panel",
    ".pillar-card",
    ".skill-pillar",
    ".ds-card",
    ".proj-card",
    ".metric-card",
  ].join(", ");

  function lang() {
    return typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
  }

  function isEco() {
    return document.documentElement.getAttribute("data-3d-mode") === "eco";
  }

  function isReduced() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function isDark() {
    return document.documentElement.getAttribute("data-theme") === "dark";
  }

  /* 1. Ambient Full-Viewport 3D Spatial Perspective Lattice + Floating Octahedral Nodes */
  function buildSpatialNodes() {
    var nodes = [];
    for (var i = 0; i < 24; i += 1) {
      nodes.push({
        x: ((i % 6) - 2.5) * 1.45 + ((i * 37) % 10) * 0.08,
        y: (Math.floor(i / 6) - 1.5) * 0.95,
        z: 1.8 + (i % 5) * 1.25,
        phase: i * 0.72,
        amber: i % 5 === 0,
      });
    }
    return nodes;
  }

  var SPATIAL_NODES = buildSpatialNodes();

  function resizeSpatial() {
    if (!spatialCanvas) return;
    var w = window.innerWidth || 1280;
    var h = window.innerHeight || 720;
    var dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    var tw = Math.round(w * dpr);
    var th = Math.round(h * dpr);
    if (spatialCanvas.width !== tw || spatialCanvas.height !== th) {
      spatialCanvas.width = tw;
      spatialCanvas.height = th;
    }
  }

  function mountSpatialBg() {
    if (document.getElementById("obp-spatial-3d-bg")) return;
    spatialCanvas = document.createElement("canvas");
    spatialCanvas.id = "obp-spatial-3d-bg";
    spatialCanvas.setAttribute("aria-hidden", "true");
    document.body.insertBefore(spatialCanvas, document.body.firstChild);
    spatialCtx = spatialCanvas.getContext("2d");
    resizeSpatial();
  }

  function drawSpatialFrame(tSec) {
    if (!spatialCtx || !spatialCanvas || isEco() || isReduced()) return;
    var w = spatialCanvas.width;
    var h = spatialCanvas.height;
    if (w < 40 || h < 40) return;

    spatialCtx.clearRect(0, 0, w, h);
    var dark = isDark();
    var lineRgb = dark ? "94,234,212" : "15,118,110";
    var amberRgb = dark ? "251,191,36" : "180,83,9";
    var pxOff = (pointerX - 0.5) * w * 0.06;
    var pyOff = (pointerY - 0.5) * h * 0.05;
    var horizonY = h * 0.58 + pyOff + scrollNorm * h * 0.08;
    var vanishX = w * 0.5 - pxOff;

    // Converging Perspective Floor Grid (Cloud-Pass forward scroll motion)
    spatialCtx.strokeStyle = "rgba(" + lineRgb + "," + (dark ? "0.10" : "0.06") + ")";
    spatialCtx.lineWidth = 1;
    for (var col = -6; col <= 6; col += 1) {
      spatialCtx.beginPath();
      spatialCtx.moveTo(vanishX + col * w * 0.04, horizonY);
      spatialCtx.lineTo(vanishX + col * w * 0.22, h);
      spatialCtx.stroke();
    }
    var roll = (tSec * 0.35 + scrollNorm * 4.0) % 1;
    for (var row = 0; row < 6; row += 1) {
      var k = Math.pow((row + roll) / 6, 1.85);
      var ry = horizonY + k * (h - horizonY);
      spatialCtx.beginPath();
      spatialCtx.moveTo(0, ry);
      spatialCtx.lineTo(w, ry);
      spatialCtx.stroke();
    }

    // Drifting 3D Projected Diamond Constellations
    var focal = Math.min(w, h) * 0.72;
    for (var i = 0; i < SPATIAL_NODES.length; i += 1) {
      var n = SPATIAL_NODES[i];
      var zLoop = ((n.z + scrollNorm * 3.5 + tSec * 0.14) % 6.0) + 1.1;
      var wx = n.x + Math.sin(tSec * 0.4 + n.phase) * 0.22 - (pointerX - 0.5) * 0.5;
      var wy = n.y + Math.cos(tSec * 0.35 + n.phase) * 0.14 - (pointerY - 0.5) * 0.3;
      var sx = w * 0.5 + (wx / zLoop) * focal;
      var sy = h * 0.48 + (wy / zLoop) * focal;
      var r = Math.max(2.2, (16 / zLoop));
      var alpha = Math.max(0.05, Math.min(0.28, (1.4 / zLoop) * (dark ? 0.34 : 0.22)));
      spatialCtx.strokeStyle = "rgba(" + (n.amber ? amberRgb : lineRgb) + "," + alpha.toFixed(2) + ")";
      spatialCtx.beginPath();
      spatialCtx.moveTo(sx, sy - r);
      spatialCtx.lineTo(sx + r, sy);
      spatialCtx.lineTo(sx, sy + r);
      spatialCtx.lineTo(sx - r, sy);
      spatialCtx.closePath();
      spatialCtx.stroke();
    }
  }

  /* 2. Diagnostics Card Real-Time Engineering Waveforms */
  function mountDiagnosticsWaveforms() {
    var cards = document.querySelectorAll(".diag-card");
    var kinds = ["inrush", "butterworth", "sha256", "grid"];
    cards.forEach(function (card, idx) {
      if (card.querySelector(".diag-wave-canvas")) return;
      var c = document.createElement("canvas");
      c.className = "diag-wave-canvas";
      c.width = 240;
      c.height = 36;
      c.setAttribute("aria-hidden", "true");
      card.appendChild(c);
      waveList.push({ canvas: c, ctx: c.getContext("2d"), kind: kinds[idx % kinds.length] });
    });
  }

  function drawWaveforms(tSec) {
    if (isEco() || isReduced()) return;
    for (var i = 0; i < waveList.length; i += 1) {
      var item = waveList[i];
      var ctx = item.ctx;
      if (!ctx) continue;
      var w = item.canvas.width;
      var h = item.canvas.height;
      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = "#0B0F14";
      ctx.fillRect(0, 0, w, h);

      ctx.strokeStyle = item.kind === "inrush" ? "#F59E0B" : (item.kind === "sha256" ? "#60A5FA" : "#5EEAD4");
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      for (var x = 0; x < w; x += 3) {
        var u = x / w;
        var y = h * 0.5;
        if (item.kind === "inrush") {
          var decay = Math.exp(-((u + tSec * 0.25) % 1) * 4.5);
          y += Math.sin(u * 26 - tSec * 7) * (h * 0.38) * (0.25 + decay * 0.75);
        } else if (item.kind === "butterworth") {
          y += Math.sin(u * 12 - tSec * 3.2) * (h * 0.28);
        } else if (item.kind === "sha256") {
          var sq = Math.sin(u * 20 - tSec * 4.8) > 0 ? -1 : 1;
          y += sq * (h * 0.26);
        } else {
          y += Math.sin(u * 16 - tSec * 4.0) * (h * 0.26) + Math.sin(u * 32 + tSec * 2) * 2.2;
        }
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
  }

  /* 3. Interactive Apps 5 Unique 3D Isometric Cubes */
  function mountAppEmblems() {
    var tiles = document.querySelectorAll(".ios-app-tile");
    tiles.forEach(function (tile, idx) {
      if (tile.querySelector(".ios-app-pbr-box") || tile.querySelector(".ios-app-3d-emblem")) {
        appEmblemCount += 1;
        return;
      }
      var href = (tile.getAttribute("href") || "").toLowerCase();
      var kind = href.indexOf("scada") !== -1 ? "scada" :
        (href.indexOf("plc") !== -1 ? "plc" :
        (href.indexOf("api") !== -1 ? "api" :
        (href.indexOf("design") !== -1 ? "design" : "twin")));
      var wrap = document.createElement("span");
      wrap.className = "ios-app-3d-emblem";
      wrap.setAttribute("data-emblem", kind);
      wrap.setAttribute("aria-hidden", "true");
      wrap.innerHTML = '<span class="ios-cube-spin" style="animation-delay:' + (-idx * 1.3) + 's">' +
        '<span class="ios-cube-face f1"></span><span class="ios-cube-face f2"></span><span class="ios-cube-face f3"></span>' +
        "</span>";
      tile.appendChild(wrap);
      appEmblemCount += 1;
    });
  }

  /* 4. Folvra Cursor X-Ray Blueprint Lens + Saltmere Micro-Telemetry */
  function mountFolvraLenses() {
    var mediaFrames = document.querySelectorAll(".studio-3d-media");
    mediaFrames.forEach(function (frame) {
      if (!frame.querySelector(".folvra-lens-overlay")) {
        var ov = document.createElement("div");
        ov.className = "folvra-lens-overlay";
        ov.setAttribute("aria-hidden", "true");
        ov.innerHTML = '<span class="folvra-lens-badge">' + (lang() === "id" ? "LENSA SPESIFIKASI" : "SPEC LENS") + "</span>";
        frame.appendChild(ov);
      }
      folvraCount += 1;
      frame.addEventListener("pointermove", function (ev) {
        if (isEco() || isReduced()) return;
        var r = frame.getBoundingClientRect();
        frame.style.setProperty("--lx", (ev.clientX - r.left).toFixed(1) + "px");
        frame.style.setProperty("--ly", (ev.clientY - r.top).toFixed(1) + "px");
        frame.classList.add("is-lens-active");
      });
      frame.addEventListener("pointerleave", function () {
        frame.classList.remove("is-lens-active");
      });
    });
  }

  function animateSaltmereDials(tSec) {
    if (isEco() || isReduced()) return;
    var dials = document.querySelectorAll("#saltmere-gauges .saltmere-needle");
    for (var i = 0; i < dials.length; i += 1) {
      var base = Number(dials[i].getAttribute("data-base-deg") || "");
      if (!dials[i].hasAttribute("data-base-deg")) {
        var tr = dials[i].style.transform || "";
        var m = tr.match(/rotate\(([-\d.]+)deg\)/);
        base = m ? Number(m[1]) : 0;
        dials[i].setAttribute("data-base-deg", String(base));
      }
      var jitter = Math.sin(tSec * (1.8 + i * 0.5) + i * 1.4) * 3.2;
      dials[i].style.transform = "rotate(" + (base + jitter).toFixed(1) + "deg)";
    }
  }

  /* 5. Universal Card Spring 3D Tilt + Exuvia Focus Sync + Work/Lab Diorama Hover Sync */
  function readCardLabel(el) {
    var h = el.querySelector("h2, h3, h4, .ios-app-name, .studio-3d-name, .cv-title, strong");
    return h ? h.textContent.trim().slice(0, 32) : "INDUSTRIAL MODULE";
  }

  function updateHudText() {
    var titleEl = document.getElementById("exuvia-hud-title");
    var lockEl = document.getElementById("exuvia-hud-lock");
    var coordEl = document.getElementById("exuvia-hud-coords");
    var togEl = document.getElementById("exuvia-hud-toggle");
    var isId = lang() === "id";
    if (titleEl) titleEl.textContent = isId ? "PEMINDAI 3D EXUVIA" : "EXUVIA 3D SCANNER";
    if (lockEl) lockEl.textContent = (isId ? "Fokus: " : "Lock: ") + activeLock;
    if (coordEl) {
      coordEl.textContent = "X:" + Math.round(pointerX * 100) + "%  Y:" + Math.round(pointerY * 100) + "%  Z:" + Math.round(scrollNorm * 100) + "%";
    }
    if (togEl) {
      var hud = document.getElementById("obp-exuvia-hud");
      var col = hud && hud.getAttribute("data-collapsed") === "true";
      togEl.textContent = col ? (isId ? "Buka" : "Open") : (isId ? "Lipat" : "Min");
    }
  }

  function mountExuviaHud() {
    if (document.getElementById("obp-exuvia-hud")) return;
    var hud = document.createElement("aside");
    hud.id = "obp-exuvia-hud";
    hud.setAttribute("aria-label", "3D Optical Telemetry Inspector");
    var collapsed = false;
    try { collapsed = localStorage.getItem(STORAGE_HUD_KEY) === "1"; } catch (_e) {}
    if (collapsed) hud.setAttribute("data-collapsed", "true");

    hud.innerHTML =
      '<div class="exuvia-hud-head">' +
        '<span class="exuvia-hud-title">' +
          '<span class="exuvia-reticle" id="exuvia-reticle" aria-hidden="true"></span>' +
          '<span id="exuvia-hud-title">EXUVIA 3D SCANNER</span>' +
        "</span>" +
        '<button type="button" class="exuvia-hud-toggle" id="exuvia-hud-toggle">Min</button>' +
      "</div>" +
      '<div class="exuvia-hud-body">' +
        '<div class="exuvia-hud-target" id="exuvia-hud-lock">Lock: HERO OT-IT PANEL</div>' +
        '<div class="exuvia-hud-coords" id="exuvia-hud-coords">X:50%  Y:50%  Z:0%</div>' +
      "</div>";

    document.body.appendChild(hud);
    var togBtn = document.getElementById("exuvia-hud-toggle");
    if (togBtn) {
      togBtn.addEventListener("click", function () {
        var next = hud.getAttribute("data-collapsed") !== "true";
        hud.setAttribute("data-collapsed", next ? "true" : "false");
        try { localStorage.setItem(STORAGE_HUD_KEY, next ? "1" : "0"); } catch (_e) {}
        updateHudText();
      });
    }
    updateHudText();
  }

  function mountTiltAndHoverSync() {
    var nodes = document.querySelectorAll(TILT_SELECTOR);
    var fine = Boolean(window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches);
    nodes.forEach(function (card) {
      if (card.dataset.obpTiltBound) {
        tiltCards.push(card);
        return;
      }
      card.dataset.obpTiltBound = "1";
      card.classList.add("obp-tilt-3d");
      tiltCards.push(card);

      card.addEventListener("pointerenter", function () {
        activeLock = readCardLabel(card);
        updateHudText();

        if (window.OBP3D) {
          if (card.classList.contains("all-proj-card")) {
            var href = ((card.getAttribute("href") || "") + " " + card.textContent).toLowerCase();
            var hasPln = href.indexOf("pln") !== -1;
            var hasKkn = href.indexOf("kkn") !== -1 || href.indexOf("cingkrang") !== -1;
            var slug = href.indexOf("enterprise") !== -1 || href.indexOf("cost") !== -1 ? "enterprise" :
              (hasPln && hasKkn ? "pln-20kv-pdkb-solar" :
              (hasPln ? "pln" :
              (hasKkn ? "kkn" :
              (href.indexOf("s7-1200") !== -1 || href.indexOf("plc") !== -1 ? "plc" : "motor"))));
            window.OBP3D.setSceneState("work-flagship-diorama", { activeWork: slug });
          } else if (card.classList.contains("lab-card")) {
            var m = (card.textContent || "").match(/0?([1-9])\b/);
            if (m) window.OBP3D.setSceneState("labs-constellation-3d", { activeLab: Number(m[1]) });
          } else if (card.classList.contains("skill-pillar") || card.classList.contains("pillar-card")) {
            var k = card.getAttribute("data-skill-cat") || card.getAttribute("data-pillar") || "ot";
            window.OBP3D.setSceneState("skills-orbital-core", { activePillar: k });
          }
        }
      });

      if (!fine) return;

      card.addEventListener("pointermove", function (ev) {
        if (isEco() || isReduced() || window.innerWidth < 768) return;
        var r = card.getBoundingClientRect();
        if (r.width < 20 || r.height < 20) return;
        var nx = Math.max(0, Math.min(1, (ev.clientX - r.left) / r.width));
        var ny = Math.max(0, Math.min(1, (ev.clientY - r.top) / r.height));
        var rx = ((0.5 - ny) * 7.5).toFixed(2) + "deg";
        var ry = ((nx - 0.5) * 9.0).toFixed(2) + "deg";
        card.style.setProperty("--rx", rx);
        card.style.setProperty("--ry", ry);
        card.style.setProperty("--mx", Math.round(nx * 100) + "%");
        card.style.setProperty("--my", Math.round(ny * 100) + "%");
        card.classList.add("is-tilting");
      });

      card.addEventListener("pointerleave", function () {
        card.classList.remove("is-tilting");
        card.style.setProperty("--rx", "0deg");
        card.style.setProperty("--ry", "0deg");
      });
    });
  }

  /* 6. Shared Bounded Animation Loop */
  function frameLoop(nowMs) {
    rafId = null;
    if (document.hidden || isEco() || isReduced()) return;
    var tSec = (nowMs || 0) / 1000;
    drawSpatialFrame(tSec);
    drawWaveforms(tSec);
    animateSaltmereDials(tSec);
    rafId = window.requestAnimationFrame(frameLoop);
  }

  function kickLoop() {
    if (document.hidden || isEco() || isReduced()) return;
    if (!rafId) rafId = window.requestAnimationFrame(frameLoop);
  }

  function boot() {
    mountSpatialBg();
    mountDiagnosticsWaveforms();
    mountAppEmblems();
    mountFolvraLenses();
    mountExuviaHud();
    mountTiltAndHoverSync();

    window.addEventListener("resize", resizeSpatial, { passive: true });
    window.addEventListener("scroll", function () {
      var dh = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      scrollNorm = Math.max(0, Math.min(1, (window.scrollY || 0) / dh));
      updateHudText();
    }, { passive: true });

    window.addEventListener("pointermove", function (ev) {
      pointerX = Math.max(0, Math.min(1, ev.clientX / Math.max(1, window.innerWidth || 1)));
      pointerY = Math.max(0, Math.min(1, ev.clientY / Math.max(1, window.innerHeight || 1)));
      var ret = document.getElementById("exuvia-reticle");
      if (ret) {
        ret.style.setProperty("--gx", Math.round((0.5 - pointerY) * 28) + "deg");
        ret.style.setProperty("--gy", Math.round((pointerX - 0.5) * 28) + "deg");
      }
      updateHudText();
    }, { passive: true });

    window.addEventListener("obp:langchange", updateHudText);
    var modeBtn = document.getElementById("engine3d-mode-btn");
    if (modeBtn) modeBtn.addEventListener("click", function () { window.setTimeout(kickLoop, 40); });
    document.addEventListener("visibilitychange", kickLoop);

    kickLoop();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }

  window.OBP3D_V16 = {
    getStats: function () {
      return {
        spatialActive: Boolean(spatialCanvas && spatialCtx),
        tiltCardsCount: tiltCards.length,
        exuviaActive: Boolean(document.getElementById("obp-exuvia-hud")),
        folvraLenses: folvraCount,
        waveformCanvases: waveList.length,
        appEmblems: appEmblemCount,
        mode: isEco() ? "eco" : "full",
      };
    },
  };
})();
