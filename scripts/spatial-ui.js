/* Ambient spatial background, waveform strips, spec lens, and card tilt */
(function () {
  "use strict";

  var spatialCanvas = null;
  var spatialCtx = null;
  var waveList = [];
  var rafId = null;
  var pointerX = 0.5;
  var pointerY = 0.5;
  var scrollNorm = 0;
  var lastActivityMs = performance.now();
  var IDLE_PAUSE_MS = 10000;
  var tiltCards = [];
  var lensCount = 0;
  var appEmblemCount = 0;

  var TILT_SELECTOR = [
    ".ios-app-tile",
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
      var k = ((row + roll) / 6) ** 1.85;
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
      var spin = document.createElement("span");
      spin.className = "ios-cube-spin";
      spin.style.animationDelay = (-idx * 1.3) + "s";
      ["f1", "f2", "f3"].forEach(function (cls) {
        var face = document.createElement("span");
        face.className = "ios-cube-face " + cls;
        spin.appendChild(face);
      });
      wrap.appendChild(spin);
      tile.appendChild(wrap);
      appEmblemCount += 1;
    });
  }

  /* Cursor inspection blueprint lens (skip live 3D PBR canvas frames to prevent reticle collision) */
  function mountSpecLenses() {
    var mediaFrames = document.querySelectorAll(".studio-3d-media");
    mediaFrames.forEach(function (frame) {
      if (frame.querySelector(".showcase-3d-canvas")) return;
      if (!frame.querySelector(".spec-lens-overlay")) {
        var ov = document.createElement("div");
        ov.className = "spec-lens-overlay";
        ov.setAttribute("aria-hidden", "true");
        var badge = document.createElement("span");
        badge.className = "spec-lens-badge";
        badge.textContent = lang() === "id" ? "LENSA SPESIFIKASI" : "SPEC LENS";
        ov.appendChild(badge);
        frame.appendChild(ov);
      }
      lensCount += 1;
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

  var gaugeDials = null;
  function animateGaugeDials(tSec) {
    if (isEco() || isReduced()) return;
    if (!gaugeDials) {
      gaugeDials = document.querySelectorAll("#instrument-gauges .instrument-needle");
    }
    var dials = gaugeDials;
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

  /* Card 3D tilt and diorama hover sync */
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
        if (window.OBP3D) {
          if (card.classList.contains("lab-card")) {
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

  /* Shared bounded animation loop with 10 s idle pause for battery/CPU efficiency */
  function frameLoop(nowMs) {
    rafId = null;
    if (document.hidden || isEco() || isReduced()) return;
    if ((nowMs - lastActivityMs) > IDLE_PAUSE_MS) return;
    var tSec = (nowMs || 0) / 1000;
    drawSpatialFrame(tSec);
    drawWaveforms(tSec);
    animateGaugeDials(tSec);
    rafId = window.requestAnimationFrame(frameLoop);
  }

  function kickLoop() {
    lastActivityMs = performance.now();
    if (document.hidden || isEco() || isReduced()) return;
    if (!rafId) rafId = window.requestAnimationFrame(frameLoop);
  }

  function boot() {
    mountSpatialBg();
    mountDiagnosticsWaveforms();
    mountAppEmblems();
    mountSpecLenses();
    mountTiltAndHoverSync();

    window.addEventListener("resize", resizeSpatial, { passive: true });
    window.addEventListener("scroll", function () {
      var dh = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      scrollNorm = Math.max(0, Math.min(1, (window.scrollY || 0) / dh));
      kickLoop();
    }, { passive: true });

    window.addEventListener("pointermove", function (ev) {
      pointerX = Math.max(0, Math.min(1, ev.clientX / Math.max(1, window.innerWidth || 1)));
      pointerY = Math.max(0, Math.min(1, ev.clientY / Math.max(1, window.innerHeight || 1)));
      kickLoop();
    }, { passive: true });

    var modeBtn = document.getElementById("engine3d-mode-btn");
    if (modeBtn) modeBtn.addEventListener("click", function () { window.setTimeout(kickLoop, 40); });
    document.addEventListener("visibilitychange", kickLoop);

    // Paint one crisp static frame at boot; start continuous rAF loop only after real user interaction
    // so cold mobile TBT and battery usage stay minimal.
    drawSpatialFrame(0);
    drawWaveforms(0);
    if ((window.innerWidth || 0) >= 1024 && !document.hidden && !isEco() && !isReduced()) {
      kickLoop();
    }
  }

  function scheduleBoot() {
    var run = function () {
      if (typeof window.requestIdleCallback === "function") {
        window.requestIdleCallback(boot, { timeout: 4500 });
      } else {
        window.setTimeout(boot, 1800);
      }
    };
    if (document.readyState === "complete") {
      run();
    } else {
      window.addEventListener("load", run, { once: true });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", scheduleBoot, { once: true });
  } else {
    scheduleBoot();
  }

  window.OBP3D_V16 = {
    getStats: function () {
      return {
        spatialActive: Boolean(spatialCanvas && spatialCtx),
        tiltCardsCount: tiltCards.length,
        specLenses: lensCount,
        waveformCanvases: waveList.length,
        appEmblems: appEmblemCount,
        mode: isEco() ? "eco" : "full",
      };
    },
  };
})();
