/* Oktafian Bayu Prakosa v16.1 - 6 Spec-Accurate Interactive 3D Engineering Stages (Zero Generic AI Mockups) */
(function () {
  "use strict";

  var instances = [];
  var rafId = null;

  function isEco() {
    return document.documentElement.getAttribute("data-3d-mode") === "eco";
  }

  function isReduced() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function lang() {
    return typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
  }

  /* Lightweight 3D Isometric/Perspective Projector with Painter's Depth Sort */
  function makeCamera(w, h, yaw, pitch, scale) {
    var cy = Math.cos(yaw), sy = Math.sin(yaw);
    var cp = Math.cos(pitch), sp = Math.sin(pitch);
    var cx = w * 0.5, cy0 = h * 0.54;
    return {
      project: function (x, y, z) {
        var rx = x * cy - z * sy;
        var rz = x * sy + z * cy;
        var ry = y * cp - rz * sp;
        var depth = y * sp + rz * cp;
        var persp = 9.0 / Math.max(2.5, 9.0 - depth * 0.45);
        return {
          x: cx + rx * scale * persp,
          y: cy0 - ry * scale * persp,
          d: depth,
          s: scale * persp,
        };
      },
    };
  }

  function makeDrawQueue(cam) {
    var faces = [];
    var overlays = [];

    function pushBox(x, y, z, sx, sy, sz, topCol, leftCol, rightCol, strokeCol) {
      var hx = sx * 0.5, hy = sy * 0.5, hz = sz * 0.5;
      var corners = [
        cam.project(x - hx, y - hy, z - hz),
        cam.project(x + hx, y - hy, z - hz),
        cam.project(x + hx, y + hy, z - hz),
        cam.project(x - hx, y + hy, z - hz),
        cam.project(x - hx, y - hy, z + hz),
        cam.project(x + hx, y - hy, z + hz),
        cam.project(x + hx, y + hy, z + hz),
        cam.project(x - hx, y + hy, z + hz),
      ];
      var quads = [
        { idx: [3, 2, 6, 7], col: topCol },
        { idx: [0, 3, 7, 4], col: leftCol },
        { idx: [1, 2, 6, 5], col: rightCol },
        { idx: [4, 5, 6, 7], col: rightCol },
        { idx: [0, 1, 2, 3], col: leftCol },
      ];
      quads.forEach(function (q) {
        var pts = q.idx.map(function (i) { return corners[i]; });
        var ax = pts[1].x - pts[0].x, ay = pts[1].y - pts[0].y;
        var bx = pts[2].x - pts[0].x, by = pts[2].y - pts[0].y;
        var depth = (pts[0].d + pts[1].d + pts[2].d + pts[3].d) * 0.25;
        if (Math.abs(ax * by - ay * bx) > 1.5) {
          faces.push({ kind: "poly", pts: pts, fill: q.col, stroke: strokeCol || "rgba(15,23,42,0.55)", d: depth });
        }
      });
    }

    function pushLine(p1, p2, col, width, dash) {
      var a = cam.project(p1[0], p1[1], p1[2]);
      var b = cam.project(p2[0], p2[1], p2[2]);
      faces.push({ kind: "line", a: a, b: b, stroke: col, w: width || 2, dash: dash || null, d: (a.d + b.d) * 0.5 + 0.05 });
    }

    function pushDot(p, r, col, glow) {
      var a = cam.project(p[0], p[1], p[2]);
      faces.push({ kind: "dot", a: a, r: r, fill: col, glow: glow || false, d: a.d + 0.12 });
    }

    function pushCone(topP, botP, radius, col) {
      var top = cam.project(topP[0], topP[1], topP[2]);
      var b1 = cam.project(botP[0] - radius, botP[1], botP[2]);
      var b2 = cam.project(botP[0] + radius, botP[1], botP[2]);
      faces.push({ kind: "cone", pts: [top, b1, b2], fill: col, d: (top.d + b1.d) * 0.5 - 0.1 });
    }

    function pushRing(p, rad, col, alpha) {
      var a = cam.project(p[0], p[1], p[2]);
      faces.push({ kind: "ring", a: a, r: rad * a.s, stroke: col, alpha: alpha || 0.7, d: a.d + 0.08 });
    }

    function pushLabel(p, text, col) {
      var a = cam.project(p[0], p[1], p[2]);
      overlays.push({ x: a.x, y: a.y, text: text, col: col || "#5EEAD4" });
    }

    function pushGrid(y, half, step, col) {
      for (var v = -half; v <= half + 0.01; v += step) {
        pushLine([-half, y, v], [half, y, v], col, 1);
        pushLine([v, y, -half], [v, y, half], col, 1);
      }
    }

    function flush(ctx) {
      faces.sort(function (a, b) { return a.d - b.d; });
      for (var i = 0; i < faces.length; i += 1) {
        var f = faces[i];
        if (f.kind === "poly") {
          ctx.beginPath();
          ctx.moveTo(f.pts[0].x, f.pts[0].y);
          for (var j = 1; j < f.pts.length; j += 1) ctx.lineTo(f.pts[j].x, f.pts[j].y);
          ctx.closePath();
          ctx.fillStyle = f.fill;
          ctx.fill();
          ctx.strokeStyle = f.stroke;
          ctx.lineWidth = 1;
          ctx.stroke();
        } else if (f.kind === "line") {
          ctx.save();
          if (f.dash) ctx.setLineDash(f.dash);
          ctx.strokeStyle = f.stroke;
          ctx.lineWidth = f.w;
          ctx.beginPath();
          ctx.moveTo(f.a.x, f.a.y);
          ctx.lineTo(f.b.x, f.b.y);
          ctx.stroke();
          ctx.restore();
        } else if (f.kind === "dot") {
          ctx.beginPath();
          ctx.arc(f.a.x, f.a.y, f.r, 0, Math.PI * 2);
          ctx.fillStyle = f.fill;
          ctx.fill();
          if (f.glow) {
            ctx.beginPath();
            ctx.arc(f.a.x, f.a.y, f.r * 2.1, 0, Math.PI * 2);
            ctx.fillStyle = f.fill.replace("1)", "0.24)");
            ctx.fill();
          }
        } else if (f.kind === "cone") {
          ctx.beginPath();
          ctx.moveTo(f.pts[0].x, f.pts[0].y);
          ctx.lineTo(f.pts[1].x, f.pts[1].y);
          ctx.lineTo(f.pts[2].x, f.pts[2].y);
          ctx.closePath();
          ctx.fillStyle = f.fill;
          ctx.fill();
        } else if (f.kind === "ring") {
          ctx.save();
          ctx.globalAlpha = f.alpha;
          ctx.strokeStyle = f.stroke;
          ctx.lineWidth = 1.6;
          ctx.beginPath();
          ctx.ellipse(f.a.x, f.a.y, Math.max(4, f.r), Math.max(2, f.r * 0.45), 0, 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }
      }
      ctx.font = "600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace";
      for (var k = 0; k < overlays.length; k += 1) {
        var o = overlays[k];
        var tw = ctx.measureText(o.text).width + 10;
        ctx.fillStyle = "rgba(11, 15, 20, 0.84)";
        ctx.fillRect(o.x - tw * 0.5, o.y - 11, tw, 16);
        ctx.strokeStyle = o.col;
        ctx.lineWidth = 1;
        ctx.strokeRect(o.x - tw * 0.5, o.y - 11, tw, 16);
        ctx.fillStyle = o.col;
        ctx.textAlign = "center";
        ctx.fillText(o.text, o.x, o.y + 0.5);
      }
    }

    return {
      box: pushBox,
      line: pushLine,
      dot: pushDot,
      cone: pushCone,
      ring: pushRing,
      label: pushLabel,
      grid: pushGrid,
      flush: flush,
    };
  }

  /* 1. PT INKA EDC - 15 kW 3-Phase Motor Protection + Dual-Core Web SCADA */
  function drawMotorScene(q, t, mode, isId) {
    var isInrush = mode === "inrush";
    var isTrip = mode === "trip";
    var speed = isTrip ? 0 : (isInrush ? 2.4 : 1.0);
    q.grid(-0.95, 2.8, 0.7, "rgba(94,234,212,0.12)");

    // Base chassis & DIN rail
    q.box(0, -0.82, 0, 4.4, 0.18, 2.2, "#1E293B", "#0F172A", "#16202E", "#334155");
    q.box(0, -0.58, -0.45, 3.9, 0.08, 0.24, "#94A3B8", "#64748B", "#475569");

    // Left: 3x 300/5 A Copper Toroidal CTs + R/S/T busbars
    [-1.65, -1.15, -0.65].forEach(function (bx, idx) {
      q.box(bx, -0.18, -0.45, 0.34, 0.44, 0.34, isTrip ? "#F59E0B" : "#D97706", "#92400E", "#B45309");
      q.line([bx, -0.18, -1.05], [bx, -0.18, 0.45], idx === 1 && isTrip ? "#FB7185" : "#FDE68A", 2.4);
      if (!isTrip) {
        var u = (t * speed * 0.7 + idx * 0.33) % 1;
        q.dot([bx, -0.18, -1.0 + u * 1.4], isInrush ? 4.5 : 3.2, isInrush ? "rgba(251,191,36,1)" : "rgba(94,234,212,1)", true);
      }
    });

    // Fuji SC-N2 50 A Contactor + Plunger
    q.box(-1.15, -0.34, 0.55, 1.05, 0.52, 0.72, "#334155", "#1E293B", "#263344");
    var plungerY = isTrip ? 0.05 : -0.05;
    q.box(-1.15, plungerY, 0.55, 0.5, 0.14, 0.38, isTrip ? "#FB7185" : "#34D399", "#065F46", "#047857");

    // 5 kV EL817 Optocoupler Isolation Barrier
    q.box(0.02, -0.08, 0, 0.1, 1.25, 1.95, isTrip ? "#FB7185" : "#14B8A6", "#0F766E", "#115E59");

    // Right: PM2230 RS-485 + Dual-Core ESP32 (Core 1 500 ms + Core 0 <10 ms)
    q.box(1.18, -0.34, -0.25, 1.55, 0.58, 1.05, "#1E293B", "#0F172A", "#16202E", "#475569");
    q.box(0.82, 0.04, -0.25, 0.52, 0.16, 0.62, isTrip ? "#FB7185" : (isInrush ? "#FDE68A" : "#34D399"), "#065F46", "#047857");
    q.box(1.52, 0.04, -0.25, 0.52, 0.16, 0.62, "#60A5FA", "#1D4ED8", "#2563EB");

    // Animated RS-485 & WebSocket stream
    q.line([-0.65, 0.14, -0.45], [0.82, 0.18, -0.25], isTrip ? "#FB7185" : "#5EEAD4", 2);
    q.line([1.52, 0.18, -0.25], [2.15, 0.68, 0.55], "#60A5FA", 2, [4, 4]);
    for (var p = 0; p < 5; p += 1) {
      var up = (t * 0.8 + p * 0.2) % 1;
      q.dot([-0.65 + up * 1.47, 0.15 + Math.sin(up * Math.PI) * 0.15, -0.45 + up * 0.2], 3, "rgba(94,234,212,1)", true);
      q.dot([1.52 + up * 0.63, 0.18 + up * 0.5, -0.25 + up * 0.8], 2.8, "rgba(96,165,250,1)", false);
    }

    q.label([-1.15, 0.65, 0.45], isTrip ? "29.49 A TRIP!" : (isInrush ? "6x DOL INRUSH (7.0 s)" : "3x CT 300/5 A · 25.64 A"), isTrip ? "#FB7185" : (isInrush ? "#FDE68A" : "#5EEAD4"));
    q.label([0.02, 0.72, -0.65], "EL817 5 kV", "#5EEAD4");
    q.label([1.22, 0.55, -0.25], isId ? "CORE 1 (500 ms) | CORE 0 (<10 ms)" : "CORE 1 (500 ms) | CORE 0 (<10 ms)", "#60A5FA");
  }

  /* 2. Kerja Praktik PT PLN ULP Kartasura - 20 kV PDKB Live-Line Feeder */
  function drawPlnScene(q, t, mode, isId) {
    var outage = mode === "outage";
    q.grid(-0.95, 2.6, 0.65, "rgba(251,191,36,0.11)");

    // Concrete 20 kV pole + steel crossarm
    q.box(0, 0.1, 0, 0.22, 2.05, 0.22, "#CBD5E1", "#64748B", "#94A3B8");
    q.box(0, 0.92, 0, 1.9, 0.1, 0.14, "#94A3B8", "#475569", "#64748B");

    // 3 Ceramic Pin Insulators + 20 kV R/S/T Overhead Lines
    [-0.78, 0, 0.78].forEach(function (px, idx) {
      q.box(px, 1.08, 0, 0.18, 0.24, 0.18, "#F8FAFC", "#94A3B8", "#CBD5E1");
      var lineCol = outage ? "#FB7185" : "#FDE68A";
      q.line([px, 1.22, -2.0], [px, 1.22, 2.0], lineCol, outage ? 1.8 : 2.5, outage ? [5, 5] : null);
      if (!outage) {
        for (var k = 0; k < 3; k += 1) {
          var u = (t * 0.55 + k * 0.33 + idx * 0.11) % 1;
          q.dot([px, 1.22, -2.0 + u * 4.0], 3.3, "rgba(253,230,138,1)", true);
        }
      }
    });

    // PDKB Insulated Truck + Boom + Live-Line Crew Bucket
    if (!outage) {
      var sway = Math.sin(t * 1.1) * 0.06;
      q.box(1.1, -0.68, 0.85, 1.0, 0.44, 0.62, "#F8FAFC", "#CBD5E1", "#E2E8F0", "#F59E0B");
      q.line([1.0, -0.45, 0.85], [0.55 + sway, 0.82, 0.45], "#F59E0B", 4);
      q.box(0.55 + sway, 0.88, 0.45, 0.36, 0.3, 0.34, "#F59E0B", "#B45309", "#D97706");
    }

    // PMT / LBS Switchgear Cubicles
    q.box(-1.15, -0.58, -0.7, 0.65, 0.72, 0.46, outage ? "#9F1239" : "#334155", "#1E293B", "#263344", outage ? "#FB7185" : "#5EEAD4");
    q.box(-1.15, -0.58, 0.2, 0.5, 0.56, 0.42, "#1E293B", "#0F172A", "#16202E", "#5EEAD4");

    q.label([0, 1.52, 0], outage ? (isId ? "TANPA PDKB: PADAM TERJADWAL" : "NO PDKB: PLANNED BLACKOUT") : "PDKB 20 kV LIVE · 347 JOBS · 0 K3", outage ? "#FB7185" : "#FDE68A");
    q.label([-1.15, 0.08, -0.7], outage ? "PMT OPEN" : "PMT/LBS CLOSED", outage ? "#FB7185" : "#5EEAD4");
  }

  /* 3. KKN UII Angkatan 70 - 600 Wp Solar PV Street Lighting at RTH Cingkrang */
  function drawKknScene(q, t, mode, isId) {
    var night = mode !== "day";
    q.grid(-0.95, 2.6, 0.65, night ? "rgba(94,234,212,0.12)" : "rgba(56,189,248,0.16)");

    // RTH Cingkrang 3 Zones: Panggung (Stage), Taman (Garden), Parkir (Parking)
    q.box(-1.1, -0.84, -0.95, 1.5, 0.18, 0.85, "#475569", "#1E293B", "#334155");
    q.box(1.05, -0.89, -0.25, 1.55, 0.08, 1.25, "#15803D", "#14532D", "#166534");
    q.box(-0.1, -0.9, 1.05, 2.7, 0.06, 0.72, "#1F2937", "#111827", "#1E293B");

    // 6 Commissioned Poles (Lampu 1 - 6): 100 Wp Panel + LiFePO4 Box + 128-LED Fixture
    var poles = [
      [-1.55, -0.82], [-0.55, -1.12],
      [0.65, -0.58], [1.55, 0.05],
      [-0.95, 0.95], [0.85, 1.05],
    ];
    poles.forEach(function (p, idx) {
      var px = p[0], pz = p[1];
      q.box(px, -0.18, pz, 0.08, 1.48, 0.08, "#E2E8F0", "#94A3B8", "#CBD5E1");
      q.box(px, 0.62, pz, 0.42, 0.05, 0.3, "#2563EB", "#1D4ED8", "#1E40AF");
      q.box(px + 0.16, 0.44, pz, 0.22, 0.06, 0.12, night ? "#FEF08A" : "#94A3B8", "#475569", "#64748B");
      q.box(px, -0.45, pz + 0.07, 0.12, 0.18, 0.08, "#10B981", "#047857", "#065F46");
      if (night) {
        q.cone([px + 0.16, 0.4, pz], [px + 0.16, -0.86, pz], 0.48, "rgba(253,230,138,0.16)");
      } else {
        var u = (t * 0.8 + idx * 0.16) % 1;
        q.dot([px - 0.15 + u * 0.15, 1.35 - u * 0.72, pz], 2.8, "rgba(251,191,36,0.95)", true);
      }
    });

    q.label([-1.1, -0.55, -0.95], isId ? "PANGGUNG" : "STAGE", "#CBD5E1");
    q.label([1.05, -0.62, -0.25], isId ? "TAMAN" : "GARDEN", "#86EFAC");
    q.label([-0.1, -0.62, 1.05], isId ? "PARKIR" : "PARKING", "#93C5FD");
    q.label([0, 1.36, 0], night ? "RTH CINGKRANG · LDR AUTO-ON (6x100 Wp)" : "RTH CINGKRANG · SOLAR CHARGE (LiFePO4)", night ? "#FDE68A" : "#38BDF8");
  }

  /* 4. UII Automation Lab - Siemens S7-1200 CPU 1214C Filling & Heating PLC */
  function drawPlcScene(q, t, mode, isId) {
    var estop = mode === "estop";
    var cycle = estop ? 0.45 : (t * 0.26) % 1;
    var atSensor = cycle > 0.36 && cycle < 0.66;
    var filling = !estop && atSensor;
    var bx = cycle < 0.36 ? (-1.55 + (cycle / 0.36) * 1.55) : (cycle < 0.66 ? 0.0 : ((cycle - 0.66) / 0.34) * 1.65);

    q.grid(-0.95, 2.6, 0.65, "rgba(96,165,250,0.12)");

    // S7-1200 CPU 1214C Rack at rear
    q.box(-1.1, 0.15, -0.95, 1.65, 0.92, 0.38, "#334155", "#1E293B", "#263344", "#64748B");
    q.dot([-1.65, 0.38, -0.74], 3.5, estop ? "rgba(251,113,133,1)" : "rgba(52,211,153,1)", true);
    q.dot([-1.35, 0.38, -0.74], 3.5, atSensor ? "rgba(253,230,138,1)" : "rgba(100,116,139,1)", atSensor);
    q.dot([-1.05, 0.38, -0.74], 3.5, !estop && !filling ? "rgba(52,211,153,1)" : "rgba(100,116,139,1)", !estop && !filling);
    q.dot([-0.75, 0.38, -0.74], 3.5, filling ? "rgba(96,165,250,1)" : "rgba(100,116,139,1)", filling);

    // Conveyor frame & belt
    q.box(0, -0.58, 0.35, 3.6, 0.32, 0.92, "#1E293B", "#0F172A", "#16202E", "#475569");
    q.line([0, -0.25, -0.15], [0, -0.25, 0.85], atSensor ? "#FDE68A" : "#38BDF8", 1.8, [3, 3]);

    // Heated filling tank & valve nozzle Q0.1 + Heater Q0.4 (<63 C)
    q.box(0.85, 0.35, -0.82, 0.85, 1.05, 0.72, "#475569", "#334155", "#3F4E62", "#F59E0B");
    q.box(0, 0.65, 0.35, 0.24, 0.45, 0.24, filling ? "#60A5FA" : "#64748B", "#334155", "#475569");
    if (filling) {
      q.line([0, 0.42, 0.35], [0, -0.18, 0.35], "#60A5FA", 4);
      q.dot([0, 0.1 + ((t * 3) % 1) * 0.25, 0.35], 3.5, "rgba(96,165,250,1)", true);
    }

    // Moving Bottle on Conveyor
    q.box(bx, -0.2, 0.35, 0.34, 0.46, 0.34, filling ? "#93C5FD" : "#E2E8F0", "#64748B", "#94A3B8", "#38BDF8");

    q.label([-1.1, 0.86, -0.95], estop ? "%I0.1 NC E-STOP TRIP!" : "S7-1200 CPU 1214C", estop ? "#FB7185" : "#5EEAD4");
    q.label([0, 1.08, 0.35], estop ? (isId ? "SEMUA OUTPUT MATI AMAN" : "FAIL-SAFE DE-ENERGIZED") : (filling ? "Q0.1 FILL DWELL (5 s) · Q0.4 <63 C" : "Q0.0 CONVEYOR RUN · I0.2 SCAN"), estop ? "#FB7185" : (filling ? "#60A5FA" : "#34D399"));
  }

  /* 5. PT INKA EDC Clean-Room - 6-Division Cost Governance & SHA-256 Approval Chain */
  function drawEnterpriseScene(q, t, mode) {
    var etag = mode === "etag";
    q.grid(-0.95, 2.6, 0.65, "rgba(96,165,250,0.12)");

    var activeDiv = Math.floor(t * 1.4) % 6;
    for (var i = 0; i < 6; i += 1) {
      var ang = (i / 6) * Math.PI * 2 + 0.35;
      var px = Math.cos(ang) * 1.55;
      var pz = Math.sin(ang) * 1.25;
      var isHi = i === activeDiv;
      q.box(px, -0.32 + (isHi ? 0.14 : 0), pz, 0.48, 0.85, 0.48, isHi ? "#5EEAD4" : "#3B82F6", "#1E3A8A", "#1D4ED8", "#60A5FA");
      q.line([px, 0.15, pz], [0, 0.25, 0], isHi ? "#FDE68A" : "rgba(96,165,250,0.45)", isHi ? 2.4 : 1.3);
      if (isHi || etag) {
        var u = (t * (etag ? 2.0 : 1.1) + i * 0.16) % 1;
        q.dot([px * (1 - u), 0.15 + u * 0.1, pz * (1 - u)], 3.4, etag ? "rgba(94,234,212,1)" : "rgba(253,230,138,1)", true);
      }
    }

    // Central SHA-256 Immutable Ledger Vault + ETag Ring
    q.box(0, 0.15 + Math.sin(t * 1.8) * 0.08, 0, 0.72, 0.78, 0.72, "#14B8A6", "#0F766E", "#115E59", "#5EEAD4");
    q.ring([0, 0.18, 0], 1.15 + Math.sin(t * 2.2) * 0.06, etag ? "#5EEAD4" : "#60A5FA", 0.75);

    q.label([0, 1.15, 0], etag ? "HTTP 304 ETag (-85% PAYLOAD)" : "6 DIVISIONS · 22-ROLE ISO 37001 SoD", etag ? "#5EEAD4" : "#FDE68A");
    q.label([0, -0.78, 1.35], "SHA-256 SEAL · 394 TESTS · 6,255 ASSERTS", "#60A5FA");
  }

  /* 6. UII Final Thesis - 2.2 m Off-Grid Solar 4G LTE/NB-IoT Paddy Telemetry */
  function drawThesisScene(q, t, mode, isId) {
    var scan = mode === "scan";
    q.grid(-0.95, 2.5, 0.62, "rgba(52,211,153,0.14)");

    // Paddy Soil Grid Bed
    q.box(0, -0.88, 0, 3.2, 0.14, 2.2, "#14532D", "#052E16", "#166534", "#22C55E");

    // 2.2 m Galvanized Pole + 20x30x40 cm IP Enclosure (Arduino + SIM7000E + SLA + XL4015)
    q.box(-0.25, 0.12, -0.15, 0.12, 1.95, 0.12, "#CBD5E1", "#64748B", "#94A3B8");
    q.box(-0.25, 0.05, 0.02, 0.52, 0.68, 0.36, "#E2E8F0", "#94A3B8", "#CBD5E1", "#5EEAD4");
    q.box(-0.25, 1.12, -0.15, 1.05, 0.06, 0.68, "#2563EB", "#1D4ED8", "#1E40AF");

    // 4G LTE / NB-IoT Antenna + Pulsing Uplink Rings
    q.line([-0.05, 0.4, 0.02], [-0.05, 1.55, 0.02], "#5EEAD4", 2.2);
    for (var r = 0; r < 3; r += 1) {
      var ur = ((t * 0.85 + r * 0.33) % 1);
      q.ring([-0.05, 1.55, 0.02], 0.15 + ur * 1.1, "#38BDF8", (1 - ur) * 0.85);
    }

    // Soil Probes (FC-28 Moisture 93.34% & TCS3200 RGB Naive Bayes)
    q.line([-0.25, -0.25, 0.02], [0.85, -0.78, 0.45], "#FDE68A", 1.8);
    q.box(0.85, -0.72, 0.45, 0.24, 0.28, 0.24, scan ? "#FDE68A" : "#34D399", "#065F46", "#047857");
    if (scan) {
      q.ring([0.85, -0.72, 0.45], 0.35 + ((t * 1.5) % 1) * 0.65, "#FDE68A", 0.85);
    }

    q.label([-0.25, 1.72, 0], "SIM7000E 4G LTE / NB-IoT · 12 V 7 Ah", "#38BDF8");
    q.label([0.85, -0.25, 0.55], scan ? (isId ? "NAIVE BAYES: SUBUR (93,34%)" : "NAIVE BAYES: FERTILE (93.34%)") : "FC-28 (93.34%, n=50) · TCS3200", "#FDE68A");
  }

  var RENDERERS = {
    motor: drawMotorScene,
    pln: drawPlnScene,
    kkn: drawKknScene,
    plc: drawPlcScene,
    enterprise: drawEnterpriseScene,
    thesis: drawThesisScene,
  };

  function resizeCanvas(inst) {
    var p = inst.canvas.parentElement;
    if (!p) return false;
    var cw = p.clientWidth || 320;
    var ch = p.clientHeight || 220;
    var dpr = Math.min(window.devicePixelRatio || 1, 1.75);
    var tw = Math.max(160, Math.round(cw * dpr));
    var th = Math.max(120, Math.round(ch * dpr));
    if (inst.canvas.width !== tw || inst.canvas.height !== th) {
      inst.canvas.width = tw;
      inst.canvas.height = th;
    }
    return cw > 10 && ch > 10;
  }

  function renderInstance(inst, tSec) {
    if (!inst.visible || !inst.ctx || isEco()) return;
    if (!resizeCanvas(inst)) return;
    var ctx = inst.ctx;
    var w = inst.canvas.width;
    var h = inst.canvas.height;
    var dpr = Math.min(window.devicePixelRatio || 1, 1.75);

    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    var grad = ctx.createRadialGradient(w * 0.5, h * 0.42, w * 0.05, w * 0.5, h * 0.5, w * 0.65);
    grad.addColorStop(0, "#13202E");
    grad.addColorStop(1, "#090D12");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);

    ctx.scale(dpr, dpr);
    var lw = w / dpr, lh = h / dpr;
    var autoYaw = isReduced() ? 0 : Math.sin(tSec * 0.35 + inst.seed) * 0.14;
    var cam = makeCamera(lw, lh, inst.yaw + autoYaw, inst.pitch, Math.min(lw, lh) * 0.21);
    var q = makeDrawQueue(cam);
    var fn = RENDERERS[inst.kind];
    if (fn) fn(q, isReduced() ? 0 : tSec, inst.mode, lang() === "id");
    q.flush(ctx);
    ctx.restore();
  }

  function tick(nowMs) {
    rafId = null;
    if (document.hidden || isEco()) return;
    var tSec = (nowMs || 0) / 1000;
    var anyVis = false;
    for (var i = 0; i < instances.length; i += 1) {
      if (instances[i].visible) {
        anyVis = true;
        renderInstance(instances[i], tSec);
      }
    }
    if (anyVis && !isReduced()) rafId = window.requestAnimationFrame(tick);
  }

  function kick() {
    if (document.hidden || isEco()) return;
    if (!rafId) rafId = window.requestAnimationFrame(tick);
  }

  function mountAll() {
    var nodes = document.querySelectorAll("canvas[data-showcase-3d]");
    nodes.forEach(function (canvas, idx) {
      if (canvas.dataset.sc3dBound) return;
      canvas.dataset.sc3dBound = "1";
      var inst = {
        id: canvas.id || ("sc3d-" + idx),
        canvas: canvas,
        ctx: canvas.getContext("2d"),
        kind: canvas.getAttribute("data-showcase-3d") || "motor",
        mode: canvas.getAttribute("data-showcase-mode") || "normal",
        yaw: -0.58,
        pitch: 0.42,
        seed: idx * 1.1,
        dragging: false,
        lastX: 0,
        lastY: 0,
        visible: true,
      };
      canvas.addEventListener("pointerdown", function (ev) {
        inst.dragging = true;
        inst.lastX = ev.clientX;
        inst.lastY = ev.clientY;
      });
      window.addEventListener("pointermove", function (ev) {
        if (!inst.dragging) return;
        inst.yaw -= (ev.clientX - inst.lastX) * 0.008;
        inst.pitch = Math.max(0.12, Math.min(1.05, inst.pitch + (ev.clientY - inst.lastY) * 0.006));
        inst.lastX = ev.clientX;
        inst.lastY = ev.clientY;
        renderInstance(inst, performance.now() / 1000);
      });
      window.addEventListener("pointerup", function () { inst.dragging = false; });

      if (typeof IntersectionObserver === "function") {
        var io = new IntersectionObserver(function (entries) {
          entries.forEach(function (ent) {
            inst.visible = ent.isIntersecting;
            if (inst.visible) kick();
          });
        }, { rootMargin: "140px 0px" });
        io.observe(canvas);
      }
      instances.push(inst);
    });

    // Mode buttons on each functional 3D card
    document.querySelectorAll("[data-sc-target][data-sc-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-sc-target");
        var m = btn.getAttribute("data-sc-mode");
        instances.forEach(function (inst) {
          if (inst.id === tid) {
            inst.mode = m;
            var frame = inst.canvas.closest(".studio-3d-card");
            if (frame) {
              var media = frame.querySelector(".studio-3d-media");
              if (media) media.classList.remove("is-photo-mode");
            }
            renderInstance(inst, performance.now() / 1000);
          }
        });
        if (btn.parentElement) {
          btn.parentElement.querySelectorAll("[data-sc-mode], [data-sc-photo]").forEach(function (sib) {
            sib.classList.toggle("is-active", sib === btn);
          });
        }
        kick();
      });
    });

    // Toggle real field photo/evidence mode right inside card
    document.querySelectorAll("[data-sc-photo]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var card = btn.closest(".studio-3d-card");
        if (!card) return;
        var media = card.querySelector(".studio-3d-media");
        if (!media) return;
        var showPhoto = !media.classList.contains("is-photo-mode");
        media.classList.toggle("is-photo-mode", showPhoto);
        btn.classList.toggle("is-active", showPhoto);
      });
    });

    window.addEventListener("obp:langchange", function () {
      instances.forEach(function (inst) { renderInstance(inst, performance.now() / 1000); });
    });
    document.addEventListener("visibilitychange", kick);
    var modeBtn = document.getElementById("engine3d-mode-btn");
    if (modeBtn) modeBtn.addEventListener("click", function () { window.setTimeout(kick, 40); });

    kick();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountAll);
  } else {
    mountAll();
  }

  window.OBP3D_SHOWCASE = {
    count: function () { return instances.length; },
  };
})();
