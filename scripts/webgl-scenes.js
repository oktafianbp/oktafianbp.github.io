/* Procedural 3D industrial CAD scene geometry definitions. */
(function () {
  "use strict";

  if (!window.OBP3D) return;
  var OBP = window.OBP3D;
  var G = OBP.Geo;
  var hex = OBP.hexToRgb;

  /* Reusable Pre-Allocated Geometry Cache (Zero Per-Frame GC Allocations) */
  var M = {
    box1: G.box(1, 1, 1),
    cyl1: G.cylinder(0.5, 0.5, 1, 18),
    cyl6: G.cylinder(0.5, 0.5, 1, 8),
    torusCT: G.torus(0.24, 0.08, 22, 12),
    torusRing: G.torus(1.0, 0.032, 36, 10),
    sph1: G.sphere(0.5, 16, 12),
    sphLow: G.sphere(0.5, 10, 8),
    octa: G.octahedron(0.42),
    cone1: G.cone(0.32, 0.72, 14),
    scanCone: G.cone(0.24, 0.9, 12),
    helixCopper: G.helixTube(0.28, 0.88, 4.0, 36, 0.045),
  };

  function sampleColor(rgb, n, outC, offset) {
    for (var i = 0; i < n; i += 1) {
      outC[offset + i * 3] = rgb[0];
      outC[offset + i * 3 + 1] = rgb[1];
      outC[offset + i * 3 + 2] = rgb[2];
    }
  }

  function makeStreamParticles(pList, colHex, count, speed, t, fnPt, sizeBase) {
    var col = hex(colHex);
    var pos = new Float32Array(count * 3);
    var cols = new Float32Array(count * 3);
    var sizes = new Float32Array(count);
    for (var i = 0; i < count; i += 1) {
      var u = ((i / count) + t * speed) % 1;
      if (u < 0) u += 1;
      var pt = fnPt(u, i);
      pos[i * 3] = pt[0]; pos[i * 3 + 1] = pt[1]; pos[i * 3 + 2] = pt[2];
      sizes[i] = sizeBase || 10;
    }
    sampleColor(col, count, cols, 0);
    pList.addParticles(pos, cols, sizes);
  }

  /* 1. HERO MOTOR SCADA + DUAL-CORE ESP32 + 3x TOROIDAL CT + FUJI SC-N2 CONTACTOR (PRECISION CAD STYLE) */
  OBP.registerScene("hero-motor-panel", function (h, ctx) {
    if (!ctx.stage.hasHeroCam) {
      ctx.stage.hasHeroCam = true;
      ctx.stage.cam = { yaw: -0.22, pitch: 0.34, dist: 4.9, tx: 0, ty: 0.05, tz: 0 };
      ctx.stage.targetCamera = { yaw: -0.22, pitch: 0.34, dist: 4.9, tx: 0, ty: 0.05, tz: 0 };
    }
    var st = ctx.state.mode || "auto";
    var isFault = st === "fault";
    var isStop = st === "estop";
    var speed = isStop ? 0 : (isFault ? 1.55 : 0.62);
    var spin = isStop ? 0 : ctx.t * (isFault ? 5.2 : 2.2);
    var heat = isFault ? 0.85 : 0.05;

    h.addGrid(-0.95, 6.4, 12, isFault ? "#472430" : "#1E2D3D", 0.55);

    // DIN-Rail & Base Chassis
    h.addMesh(M.box1, { pos: [0, -0.78, 0], scl: [4.2, 0.14, 2.0], color: "#1B2430", metal: 0.7, rim: "#5EEAD4" });
    h.addMesh(M.box1, { pos: [0, -0.45, -0.3], scl: [3.8, 0.1, 0.25], color: "#64748B", metal: 0.85 });

    // Galvano 5 kV EL817 Isolation Barrier Plane
    h.addMesh(M.box1, {
      pos: [0.05, -0.1, 0],
      scl: [0.08, 1.28, 1.85],
      color: isStop ? "#9F1239" : "#0F766E",
      emissive: isStop ? "#450A0A" : "#0B3B34",
      metal: 0.2,
    });

    // Left (HV Side): 3 Copper-Wound 300/5 A Toroidal CTs + Fuji SC-N2 40 A AC-3 (Ith 60 A) Contactor + Motor Rotor Preview
    [-1.45, -0.95, -0.45].forEach(function (xPos, idx) {
      h.addMesh(M.torusCT, {
        pos: [xPos, -0.02, -0.25],
        rot: [0, 0.2, 0],
        scl: [0.95, 0.95, 0.95],
        color: idx === 1 && isFault ? "#F59E0B" : "#B45309",
        metal: 0.88,
        heat: isFault ? 0.55 : 0,
      });
      h.addMesh(M.cyl1, { pos: [xPos, -0.02, -0.25], scl: [0.11, 1.35, 0.11], color: "#D97706", metal: 0.92, rot: [Math.PI * 0.5, 0, 0] });
    });

    // Contactor body & moving AC-3 armature plunger
    var plungerY = (isFault || isStop) ? -0.18 : -0.34;
    h.addMesh(M.box1, { pos: [-0.95, -0.42, 0.42], scl: [0.95, 0.55, 0.65], color: "#334155", metal: 0.55, heat: heat * 0.35 });
    h.addMesh(M.box1, {
      pos: [-0.95, plungerY, 0.42],
      scl: [0.5, 0.18, 0.38],
      color: isStop ? "#FDA4AF" : (isFault ? "#FDE68A" : "#5EEAD4"),
      emissive: isStop ? "#4C0519" : "#064E3B",
      metal: 0.4,
    });

    // Right (LV Core 1 / Core 0 ESP32 + Schneider PM2230 Gateway)
    h.addMesh(M.box1, { pos: [1.05, -0.28, -0.18], scl: [1.35, 0.62, 0.95], color: "#1E293B", metal: 0.6 });
    // Core 1 Die (Protection 500 ms)
    h.addMesh(M.box1, {
      pos: [0.75, 0.08, -0.18],
      scl: [0.46, 0.14, 0.58],
      color: isFault ? "#FDE68A" : (isStop ? "#FDA4AF" : "#34D399"),
      emissive: isFault ? "#78350F" : (isStop ? "#881337" : "#064E3B"),
      metal: 0.5,
    });
    // Core 0 Die (WebSocket < 10 ms)
    h.addMesh(M.box1, {
      pos: [1.35, 0.08, -0.18],
      scl: [0.46, 0.14, 0.58],
      color: "#60A5FA",
      emissive: "#1E3A8A",
      metal: 0.5,
    });
    // Spinning Status Gyro Beacon above LV Gateway
    h.addMesh(M.cyl6, {
      pos: [1.05, 0.42, 0.38],
      rot: [0, spin, 0],
      scl: [0.34, 0.24, 0.34],
      color: isStop ? "#F43F5E" : (isFault ? "#F59E0B" : "#10B981"),
      emissive: isStop ? "#4C0519" : (isFault ? "#78350F" : "#064E3B"),
      metal: 0.35,
    });

    //  Copper Stator Helical Coil + PM2230 Orbital Telemetry Halo
    h.addMesh(M.helixCopper, {
      pos: [-1.55, 0.42, 0.48],
      rot: [Math.PI * 0.5, spin * 0.35, 0],
      scl: [0.75, 0.72, 0.75],
      color: "#D97706",
      emissive: isFault ? "#78350F" : "#291808",
      metal: 0.9,
      heat: isFault ? 0.65 : 0.08,
    });
    h.addMesh(M.torusRing, {
      pos: [1.05, 0.1, -0.18],
      rot: [Math.PI * 0.46, ctx.t * 0.65, 0],
      scl: [0.82, 0.82, 0.82],
      color: "#5EEAD4",
      emissive: "#0B3B34",
      metal: 0.75,
    });

    //  Precision Cursor-Tracking 3D Optical Scanner Turret
    var px = ctx.stage ? (ctx.stage.pointerX || 0) : 0;
    var py = ctx.stage ? (ctx.stage.pointerY || 0) : 0;
    var turretYaw = px * 1.15;
    var turretPitch = 0.68 + py * 0.55;
    h.addMesh(M.octa, {
      pos: [0.05, 0.88, -0.32],
      rot: [turretPitch * 0.4, turretYaw + ctx.t * 0.35, 0],
      scl: [0.46, 0.46, 0.46],
      color: "#5EEAD4",
      emissive: "#0F766E",
      metal: 0.8,
    });
    h.addMesh(M.scanCone, {
      pos: [0.05 + px * 0.25, 0.44, -0.15 + py * 0.18],
      rot: [Math.PI + py * 0.55, 0, -px * 0.9],
      scl: [0.85, 0.72, 0.85],
      color: isStop ? "#F43F5E" : "#38BDF8",
      emissive: isStop ? "#4C0519" : "#075985",
      metal: 0.25,
    });

    // Glowing Signal Conduits & Animated Packet Streams
    h.addLineSegment([-1.45, 0.25, -0.25], [0.75, 0.25, -0.18], isFault ? "#FDE68A" : "#34D399", 0.78);
    h.addLineSegment([0.75, 0.25, -0.18], [1.95, 0.55, 0.35], isStop ? "#FDA4AF" : "#60A5FA", 0.78);

    makeStreamParticles(h, isStop ? "#FDA4AF" : (isFault ? "#FDE68A" : "#5EEAD4"), 18, speed, ctx.t, function (u) {
      return [-1.55 + u * 2.35, 0.26 + Math.sin(u * Math.PI) * 0.16, -0.25 + u * 0.08];
    }, isFault ? 13 : 9);
    makeStreamParticles(h, "#60A5FA", 12, speed * 1.35, ctx.t, function (u) {
      return [0.75 + u * 1.25, 0.24 + u * 0.34, -0.18 + u * 0.55];
    }, 8.5);
  });

  /* 2. 360-DEGREE EXPLODED 5-TIER WEBGL PURDUE TOWER (L0 -> L4) */
  OBP.registerScene("purdue-tower-3d", function (h, ctx) {
    if (!ctx.stage.hasInit) {
      ctx.stage.hasInit = true;
      ctx.stage.cam = { yaw: -0.45, pitch: 0.38, dist: 5.5, tx: 0, ty: 0.0, tz: 0 };
      ctx.stage.targetCamera = { yaw: -0.45, pitch: 0.38, dist: 5.5, tx: 0, ty: 0.0, tz: 0 };
    }
    var activeLayer = Number(ctx.state.layer != null ? ctx.state.layer : 1);
    var spread = Number(ctx.state.spread || 62) / 100; // ~0.4 to 0.82
    var t = ctx.t;
    var layers = [
      { code: "L0", col: "#F59E0B", scl: [2.6, 0.12, 1.8] },
      { code: "L1", col: "#10B981", scl: [2.35, 0.12, 1.65] },
      { code: "L2", col: "#5EEAD4", scl: [2.1, 0.12, 1.5] },
      { code: "L3", col: "#60A5FA", scl: [1.85, 0.12, 1.35] },
      { code: "L4", col: "#A78BFA", scl: [1.6, 0.12, 1.2] },
    ];
    var stepY = Math.max(0.32, Math.min(0.62, spread * 0.68));

    layers.forEach(function (ly, idx) {
      var y = (idx - 2) * stepY;
      var sel = idx === activeLayer;
      h.addMesh(M.box1, {
        pos: [0, y, 0],
        rot: [0, sel ? Math.sin(t * 1.4) * 0.08 : 0, 0],
        scl: ly.scl,
        color: sel ? ly.col : "#1E293B",
        emissive: sel ? ly.col : "#090D12",
        rim: ly.col,
        metal: sel ? 0.45 : 0.72,
      });
      // Mini server / PLC nodules on each layer
      h.addMesh(M.box1, { pos: [-0.5, y + 0.1, 0], scl: [0.28, 0.1, 0.28], color: ly.col, metal: 0.5 });
      h.addMesh(M.cyl6, { pos: [0.48, y + 0.1, 0], rot: [0, t * (0.6 + idx * 0.15), 0], scl: [0.22, 0.12, 0.22], color: "#E2E8F0", metal: 0.8 });
    });

    // Vertical Fiber Optic Conduits & Telemetry Streams
    [[-0.8, -0.4], [0.8, 0.4]].forEach(function (c) {
      h.addLineSegment([c[0], -2 * stepY, c[1]], [c[0], 2 * stepY + 0.2, c[1]], "#5EEAD4", 0.65);
      makeStreamParticles(h, "#5EEAD4", 10, 0.45, t, function (u) {
        return [c[0], -2 * stepY + u * (4 * stepY + 0.2), c[1]];
      }, 9.5);
    });
  });

  /* 3. PULSAR / 3D-FORCE-GRAPH OT-IT & DEVOPS TOPOLOGY (WITH CAMERA FLY-TO) */
  var ROLE_CAMS = {
    power: { yaw: -0.7, pitch: 0.35, dist: 4.5, tx: -1.1, ty: 0.2, tz: 0.2 },
    automation: { yaw: -0.15, pitch: 0.38, dist: 4.4, tx: -0.2, ty: 0.1, tz: -0.3 },
    datacenter: { yaw: 0.35, pitch: 0.42, dist: 4.6, tx: 0.0, ty: 0.35, tz: 0.0 },
    software: { yaw: 0.72, pitch: 0.34, dist: 4.4, tx: 1.05, ty: 0.2, tz: 0.25 },
    risk: { yaw: 0.95, pitch: 0.48, dist: 4.8, tx: 0.9, ty: 0.5, tz: -0.3 },
  };
  var TOPO_NODES = [
    { id: "pln", p: [-1.45, 0.1, 0.45], col: "#FDE68A", roles: { power: 1, datacenter: 1 } },
    { id: "motor", p: [-0.7, -0.25, -0.35], col: "#34D399", roles: { power: 1, automation: 1, datacenter: 1 } },
    { id: "plc", p: [-0.05, 0.45, -0.6], col: "#5EEAD4", roles: { automation: 1, datacenter: 1 } },
    { id: "laravel", p: [0.85, -0.15, 0.3], col: "#60A5FA", roles: { software: 1, risk: 1 } },
    { id: "edge", p: [1.45, 0.55, -0.2], col: "#A78BFA", roles: { software: 1, risk: 1, datacenter: 1 } },
    { id: "pwa", p: [0.35, 0.85, 0.65], col: "#38BDF8", roles: { software: 1 } },
  ];
  var TOPO_EDGES = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [1, 4], [0, 3]];

  OBP.registerScene("role-devops-topology", function (h, ctx) {
    var preset = ctx.state.preset || "power";
    var t = ctx.t;
    h.addGrid(-0.95, 5.8, 10, "#1C2A38", 0.5);

    // Central Domain Architecture Core + Outer Torus
    h.addMesh(M.torusRing, { pos: [0, 0.15, 0], rot: [Math.PI * 0.48, t * 0.25, 0], scl: [1.55, 1.55, 1.55], color: "#1E293B", rim: "#5EEAD4", metal: 0.7 });
    if (preset === "power") {
      h.addMesh(M.box1, { pos: [0, -0.22, 0], scl: [0.9, 0.65, 0.65], color: "#475569", metal: 0.75 });
      [-0.25, 0, 0.25].forEach(function (bx) {
        h.addMesh(M.cone1, { pos: [bx, 0.34, 0], scl: [0.22, 0.5, 0.22], color: "#FDE68A", emissive: "#78350F", metal: 0.45 });
      });
    } else if (preset === "automation") {
      h.addMesh(M.box1, { pos: [-0.25, -0.1, 0], scl: [0.75, 0.72, 0.35], color: "#334155", rim: "#34D399", metal: 0.65 });
      h.addMesh(M.helixCopper, { pos: [0.32, 0.05, 0], rot: [Math.PI * 0.5, t * 1.4, 0], scl: [0.55, 0.62, 0.55], color: "#D97706", metal: 0.9 });
    } else if (preset === "datacenter") {
      [-0.28, 0.28].forEach(function (rx) {
        h.addMesh(M.box1, { pos: [rx, 0.0, 0], scl: [0.34, 1.05, 0.58], color: "#1E293B", emissive: "#064E3B", rim: "#5EEAD4", metal: 0.7 });
      });
    } else if (preset === "software") {
      h.addMesh(M.octa, { pos: [0, 0.22, 0], rot: [t * 0.35, t * 0.85, 0], scl: [0.85, 0.85, 0.85], color: "#60A5FA", emissive: "#1E3A8A", metal: 0.85 });
    } else {
      h.addMesh(M.torusRing, { pos: [0, 0.15, 0], rot: [t * 0.4, -t * 0.5, 0], scl: [0.85, 0.85, 0.85], color: "#A78BFA", emissive: "#4C1D95" });
      h.addMesh(M.octa, { pos: [0, 0.15, 0], rot: [0, -t * 0.9, 0], scl: [0.58, 0.58, 0.58], color: "#5EEAD4", emissive: "#0B5D4E" });
    }

    TOPO_NODES.forEach(function (nd, idx) {
      var active = Boolean(nd.roles[preset]);
      var py = nd.p[1] + Math.sin(t * 1.4 + idx) * 0.08;
      h.addMesh(M.sph1, {
        pos: [nd.p[0], py, nd.p[2]],
        scl: active ? [0.46, 0.46, 0.46] : [0.28, 0.28, 0.28],
        color: active ? nd.col : "#334155",
        emissive: active ? nd.col : "#090D12",
        metal: 0.4,
      });
      if (active) {
        h.addMesh(M.torusRing, {
          pos: [nd.p[0], py, nd.p[2]],
          rot: [Math.PI * 0.42, t * 0.9 + idx, 0],
          scl: [0.34, 0.34, 0.34],
          color: nd.col,
          emissive: nd.col,
        });
      }
    });

    TOPO_EDGES.forEach(function (e, ei) {
      var a = TOPO_NODES[e[0]], b = TOPO_NODES[e[1]];
      var both = Boolean(a.roles[preset] && b.roles[preset]);
      h.addLineSegment(a.p, b.p, both ? "#5EEAD4" : "#334155", both ? 0.85 : 0.3);
      if (both) {
        makeStreamParticles(h, a.col, 6, 0.55 + ei * 0.05, t, function (u) {
          return [
            a.p[0] + (b.p[0] - a.p[0]) * u,
            a.p[1] + (b.p[1] - a.p[1]) * u + Math.sin(u * Math.PI) * 0.14,
            a.p[2] + (b.p[2] - a.p[2]) * u,
          ];
        }, 9.5);
      }
    });
  });

  /* 4. 4-RING COMPETENCY GYROSCOPE (#skills-matrix) */
  OBP.registerScene("skills-orbital-core", function (h, ctx) {
    var cat = ctx.state.skillCat || "all";
    var ap = ctx.state.activePillar || "";
    if (ap === "power" || ap === "ot") cat = "ot";
    else if (ap === "plc" || ap === "iiot") cat = "iiot";
    else if (ap === "software" || ap === "security") cat = "software";
    var t = ctx.t;
    var rings = [
      { key: "ot", r: 1.45, col: "#FDE68A", sp: 0.35, tilt: [0.45, 0.2, 0] },
      { key: "iiot", r: 1.15, col: "#34D399", sp: -0.45, tilt: [1.1, -0.3, 0.4] },
      { key: "software", r: 0.86, col: "#60A5FA", sp: 0.62, tilt: [-0.6, 0.5, 0.2] },
    ];
    h.addGrid(-1.1, 4.8, 8, "#162230", 0.4);
    h.addMesh(M.octa, { pos: [0, 0, 0], rot: [t * 0.4, t * 0.75, 0], scl: [0.68, 0.68, 0.68], color: "#5EEAD4", emissive: "#0B5D4E", metal: 0.8 });
    rings.forEach(function (rg, i) {
      var hi = cat === "all" || cat === rg.key;
      h.addMesh(M.torusRing, {
        pos: [0, 0, 0],
        rot: [rg.tilt[0] + t * rg.sp * 0.4, rg.tilt[1] + t * rg.sp, rg.tilt[2]],
        scl: [rg.r, rg.r, rg.r],
        color: hi ? rg.col : "#334155",
        emissive: hi ? rg.col : "#090D12",
        metal: 0.75,
      });
      var ang = t * rg.sp * 2.2 + i * 2.1;
      h.addMesh(M.sphLow, {
        pos: [Math.cos(ang) * rg.r, Math.sin(ang) * rg.r * 0.55, Math.sin(ang) * rg.r * 0.6],
        scl: [0.22, 0.22, 0.22],
        color: rg.col,
        emissive: rg.col,
      });
    });
  });

  /* 5. REAL-TIME 15 kW 3-PHASE INDUCTION MOTOR DIGITAL TWIN (/twin/) */
  OBP.registerScene("twin-motor-3d", function (h, ctx) {
    var loadA = Number(ctx.state.loadA != null ? ctx.state.loadA : 25.64);
    var tempC = Number(ctx.state.tempC != null ? ctx.state.tempC : 62.4);
    var heat = Math.max(0, Math.min(1, (tempC - 55) / 60));
    var trip = ctx.state.mode === "fault" || ctx.state.mode === "estop" || loadA >= 29.49 || tempC >= 100;
    var rotorAng = trip ? 0.4 : ctx.t * (loadA >= 100 ? 12 : 4.5);

    h.addGrid(-0.92, 6.0, 12, "#1E293B", 0.5);
    // Motor Mounting Feet & Bedplate
    h.addMesh(M.box1, { pos: [0, -0.78, 0], scl: [2.8, 0.14, 1.7], color: "#1E293B", metal: 0.75 });
    // Ribbed Stator Barrel with PT100 Heat Shader
    h.addMesh(M.cyl1, {
      pos: [-0.25, 0.02, 0],
      rot: [0, 0, Math.PI * 0.5],
      scl: [1.28, 1.65, 1.28],
      color: "#334155",
      metal: 0.8,
      heat: heat,
    });
    for (var f = -2; f <= 2; f += 1) {
      h.addMesh(M.cyl1, {
        pos: [-0.25 + f * 0.28, 0.02, 0],
        rot: [0, 0, Math.PI * 0.5],
        scl: [1.38, 0.05, 1.38],
        color: "#475569",
        metal: 0.85,
        heat: heat * 0.85,
      });
    }
    // Terminal Box on top
    h.addMesh(M.box1, { pos: [-0.25, 0.74, 0], scl: [0.46, 0.24, 0.46], color: "#0F766E", metal: 0.5 });
    // Rotating Shaft & Cooling Fan Impeller
    h.addMesh(M.cyl1, { pos: [0.95, 0.02, 0], rot: [0, rotorAng, Math.PI * 0.5], scl: [0.22, 1.15, 0.22], color: "#E2E8F0", metal: 0.95 });
    [0, Math.PI * 0.33, Math.PI * 0.66].forEach(function (a) {
      h.addMesh(M.box1, {
        pos: [1.22, 0.02, 0],
        rot: [rotorAng + a, 0, 0],
        scl: [0.08, 0.78, 0.12],
        color: "#5EEAD4",
        emissive: "#0B3B34",
        metal: 0.7,
      });
    });
    // 3x Toroidal 300/5 A CTs on Right Cable Conduit + Contactor
    [0.55, 0.92, 1.29].forEach(function (zOff) {
      h.addMesh(M.torusCT, { pos: [-0.25, -0.35, zOff * 0.55 + 0.55], rot: [Math.PI * 0.5, 0, 0], scl: [0.55, 0.55, 0.55], color: "#B45309", metal: 0.9, heat: trip ? 0.4 : 0 });
    });
    makeStreamParticles(h, trip ? "#FDA4AF" : "#5EEAD4", 16, trip ? 0 : 0.7, ctx.t, function (u) {
      return [-0.25 + (u - 0.5) * 1.4, 0.88, 0.15];
    }, 9.5);
  });

  /* 6. 20 kV PDKB & SOLAR LED STREETLIGHT DIORAMA (/twin/) */
  OBP.registerScene("twin-grid-solar-3d", function (h, ctx) {
    var hr = Number(ctx.state.hour != null ? ctx.state.hour : 13);
    var isDay = hr >= 6 && hr <= 17;
    var sunAngle = ((hr - 6) / 12) * Math.PI;
    ctx.stage.sunDir = isDay ? [Math.cos(sunAngle) * 4, Math.max(1.2, Math.sin(sunAngle) * 5), 2.8] : [-1.5, 3.0, 2.0];

    h.addGrid(-0.92, 6.2, 12, isDay ? "#1E3A5F" : "#111927", 0.55);
    // 20 kV Utility Concrete Pole + Crossarm + 3 Ceramic Insulators
    h.addMesh(M.cyl1, { pos: [-1.15, 0.05, -0.3], scl: [0.22, 1.95, 0.22], color: "#64748B", metal: 0.25 });
    h.addMesh(M.box1, { pos: [-1.15, 0.78, -0.3], scl: [1.25, 0.1, 0.12], color: "#94A3B8", metal: 0.7 });
    [-1.62, -1.15, -0.68].forEach(function (ix) {
      h.addMesh(M.cyl1, { pos: [ix, 0.92, -0.3], scl: [0.12, 0.2, 0.12], color: "#BAE6FD", emissive: "#0284C7", metal: 0.3 });
    });

    // Illustrative Solar LED Streetlight Pole + Tilted Solar Panel + Enclosure + Night LED Cone
    h.addMesh(M.cyl1, { pos: [1.05, -0.05, 0.25], scl: [0.16, 1.75, 0.16], color: "#CBD5E1", metal: 0.85 });
    h.addMesh(M.box1, { pos: [1.05, 0.88, 0.25], rot: [0.38, -0.25, 0], scl: [1.1, 0.06, 0.72], color: "#1D4ED8", emissive: isDay ? "#1E40AF" : "#0B1530", rim: "#FDE68A", metal: 0.65 });
    h.addMesh(M.box1, { pos: [1.05, -0.3, 0.36], scl: [0.34, 0.4, 0.26], color: "#0F766E", metal: 0.55 });
    // Streetlight Lamp Head & Night Glow
    h.addMesh(M.box1, {
      pos: [0.62, 0.68, 0.25],
      scl: [0.42, 0.08, 0.24],
      color: isDay ? "#475569" : "#FDE68A",
      emissive: isDay ? "#000000" : "#F59E0B",
      metal: 0.5,
    });
    if (!isDay) {
      h.addMesh(M.cyl1, { pos: [0.62, -0.08, 0.25], scl: [0.12, 1.4, 0.12], color: "#FDE68A", emissive: "#92400E" });
    }
    makeStreamParticles(h, "#5EEAD4", 14, 0.65, ctx.t, function (u) {
      return [-1.8 + u * 1.35, 1.02 - Math.sin(u * Math.PI) * 0.12, -0.3];
    }, 9.0);
  });

  /* 7. SIEMENS S7-1200 PLC RACK + ANIMATED BOTTLING CONVEYOR & E-STOP STACK LIGHT */
  OBP.registerScene("twin-plc-line-3d", function (h, ctx) {
    var estopOk = ctx.state.estopOk !== false;
    var q00 = ctx.state.q00 !== undefined ? Boolean(ctx.state.q00) : true;
    var q01 = Boolean(ctx.state.q01);
    var m01 = Boolean(ctx.state.m01) || !estopOk;
    var t = ctx.t;

    h.addGrid(-0.92, 6.2, 12, m01 ? "#3F1A24" : "#1D2C3A", 0.55);

    // S7-1200 CPU 1214C Rack on Backplate
    h.addMesh(M.box1, { pos: [-1.15, 0.25, -0.55], scl: [1.35, 0.92, 0.42], color: "#334155", metal: 0.5 });
    h.addMesh(M.box1, { pos: [-1.45, 0.25, -0.31], scl: [0.42, 0.72, 0.06], color: "#0F766E", emissive: "#064E3B" });
    // Stack Light Tower (Emerald / Amber / Crimson)
    h.addMesh(M.cyl1, {
      pos: [-1.62, 0.92, -0.55],
      scl: [0.22, 0.45, 0.22],
      color: m01 ? "#F43F5E" : (q01 ? "#FDE68A" : "#34D399"),
      emissive: m01 ? (Math.sin(t * 9) > 0 ? "#E11D48" : "#4C0519") : (q01 ? "#92400E" : "#065F46"),
    });

    // Conveyor Belt Bed & Rollers
    h.addMesh(M.box1, { pos: [0.35, -0.45, 0.25], scl: [3.2, 0.24, 0.9], color: "#1E293B", metal: 0.72 });
    // Moving Bottles (pause smoothly under filling nozzle when q01 active or E-Stop)
    var beltPos = (q00 && !q01 && !m01) ? (t * 0.75) % 1.0 : 0.42;
    [-1.0, 0.0, 1.0].forEach(function (baseX, bi) {
      var bx = -0.85 + ((baseX + 1.0 + beltPos * 1.4) % 2.6);
      h.addMesh(M.cyl1, {
        pos: [bx, -0.05, 0.25],
        scl: [0.28, 0.52, 0.28],
        color: bi === 1 && q01 ? "#60A5FA" : "#BAE6FD",
        emissive: bi === 1 && q01 ? "#1D4ED8" : "#0C4A6E",
        metal: 0.25,
      });
    });

    // Stainless Steel Filling Solenoid Valve & Nozzle
    h.addMesh(M.box1, { pos: [0.35, 0.72, 0.25], scl: [0.48, 0.36, 0.44], color: q01 ? "#3B82F6" : "#64748B", emissive: q01 ? "#1D4ED8" : "#000000", metal: 0.8 });
    h.addMesh(M.cyl1, { pos: [0.35, 0.38, 0.25], scl: [0.14, 0.38, 0.14], color: "#E2E8F0", metal: 0.92 });
    if (q01 && !m01) {
      makeStreamParticles(h, "#60A5FA", 12, 1.6, t, function (u) {
        return [0.35, 0.22 - u * 0.34, 0.25];
      }, 10);
    }
  });

  /* 8. /scada/ 3D SWITCHGEAR & BUSBAR THERMAL BAY */
  OBP.registerScene("scada-switchgear-3d", function (h, ctx) {
    var pmt = ctx.state.pmtClosed !== false;
    var lbs = ctx.state.lbsClosed !== false;
    var km1 = ctx.state.km1Closed !== false;
    var heat = ctx.state.mode === "fault" ? 0.85 : 0.05;
    h.addGrid(-0.92, 6.0, 10, "#1E293B", 0.5);
    // 20 kV Bus A Bars
    h.addMesh(M.box1, { pos: [0, 0.92, -0.4], scl: [4.2, 0.12, 0.16], color: pmt ? "#34D399" : "#64748B", emissive: pmt ? "#064E3B" : "#000000", metal: 0.85 });
    // PMT-201 Breaker Cabinet
    h.addMesh(M.box1, { pos: [-1.25, 0.05, 0], scl: [0.88, 1.15, 0.82], color: "#1E293B", metal: 0.75 });
    h.addMesh(M.box1, { pos: [-1.25, 0.22, 0.44], scl: [0.36, 0.36, 0.08], color: pmt ? "#10B981" : "#F43F5E", emissive: pmt ? "#064E3B" : "#881337" });
    // LBS-202 Rotating Knife Switch
    h.addMesh(M.box1, { pos: [0, -0.25, 0], scl: [0.85, 0.65, 0.75], color: "#334155", metal: 0.7 });
    h.addMesh(M.box1, { pos: [0, 0.28, 0], rot: [0, 0, lbs ? 0 : 0.68], scl: [0.12, 0.65, 0.1], color: lbs ? "#5EEAD4" : "#FDE68A", metal: 0.9 });
    // KM1 Motor Thermal Bay
    h.addMesh(M.box1, { pos: [1.3, -0.1, 0], scl: [0.92, 0.95, 0.85], color: "#1E293B", metal: 0.7, heat: heat });
    h.addMesh(M.cyl1, { pos: [1.3, 0.58, 0], rot: [0, ctx.t * (km1 ? 3.2 : 0), 0], scl: [0.38, 0.25, 0.38], color: km1 ? "#34D399" : "#FDA4AF", emissive: km1 ? "#064E3B" : "#881337" });
    if (pmt && lbs && km1) {
      makeStreamParticles(h, "#5EEAD4", 15, 0.8, ctx.t, function (u) {
        return [-1.5 + u * 3.0, 0.92, -0.4];
      }, 9);
    }
  });

  /* 9. /api-docs/ PULSAR / D_NETVIZ_3D CLOUDFLARE EDGE & MCP PACKET PIPELINE */
  OBP.registerScene("api-edge-mcp-3d", function (h, ctx) {
    if (!ctx.stage.hasApiCam) {
      ctx.stage.hasApiCam = true;
      ctx.stage.cam = { yaw: -0.18, pitch: 0.34, dist: 5.4, tx: 0, ty: 0.1, tz: 0 };
      ctx.stage.targetCamera = { yaw: -0.18, pitch: 0.34, dist: 5.4, tx: 0, ty: 0.1, tz: 0 };
    }
    var t = ctx.t;
    var pulse = Number(ctx.state.pulse || 0);
    if (pulse > 0) ctx.state.pulse = Math.max(0, pulse - ctx.dt * 0.85);
    h.addGrid(-0.92, 6.8, 12, "#1C2938", 0.5);

    var stages = [
      { x: -1.85, y: 0.0, z: 0.25, col: "#60A5FA", s: 0.48 },
      { x: -0.65, y: 0.25, z: -0.25, col: "#FDE68A", s: 0.58 },
      { x: 0.55, y: 0.05, z: 0.25, col: "#5EEAD4", s: 0.54 },
      { x: 1.78, y: 0.28, z: -0.15, col: "#A78BFA", s: 0.52 },
    ];
    stages.forEach(function (stNode, idx) {
      var sScale = stNode.s + pulse * 0.16;
      h.addMesh(idx === 1 ? M.cyl6 : M.box1, {
        pos: [stNode.x, stNode.y + Math.sin(t * 1.5 + idx) * 0.05, stNode.z],
        rot: [0, t * 0.4 + idx, 0],
        scl: [sScale, sScale, sScale],
        color: stNode.col,
        emissive: pulse > 0.1 ? stNode.col : "#0B1622",
        metal: 0.65,
      });
      h.addMesh(M.torusRing, {
        pos: [stNode.x, stNode.y, stNode.z],
        rot: [Math.PI * 0.46, t * 0.8 * (idx % 2 === 0 ? 1 : -1), 0],
        scl: [0.42, 0.42, 0.42],
        color: stNode.col,
        emissive: stNode.col,
      });
    });
    for (var k = 0; k < stages.length - 1; k += 1) {
      var a = stages[k], b = stages[k + 1];
      h.addLineSegment([a.x, a.y, a.z], [b.x, b.y, b.z], pulse > 0.05 ? "#FDE68A" : "#5EEAD4", 0.78);
    }
    makeStreamParticles(h, pulse > 0.1 ? "#FDE68A" : "#5EEAD4", 22, 0.85 + pulse * 1.2, t, function (u) {
      var seg = Math.min(2, Math.floor(u * 3));
      var lu = (u * 3) - seg;
      var a = stages[seg], b = stages[seg + 1];
      return [
        a.x + (b.x - a.x) * lu,
        a.y + (b.y - a.y) * lu + Math.sin(lu * Math.PI) * 0.22,
        a.z + (b.z - a.z) * lu,
      ];
    }, 10.5 + pulse * 6);
  });

  /* 10. /design-system/ 3D OKLCH COLOR SPACE EXPLORER */
  var OKLCH_SWATCHES = {
    light: [
      { l: 0.97, c: 0.01, h: 100, col: "#F7F7F4" },
      { l: 0.34, c: 0.08, h: 175, col: "#0B5D4E" },
      { l: 0.42, c: 0.14, h: 255, col: "#1D4ED8" },
      { l: 0.52, c: 0.14, h: 65, col: "#B45309" },
      { l: 0.46, c: 0.17, h: 18, col: "#B91C1C" },
      { l: 0.22, c: 0.02, h: 240, col: "#111827" },
    ],
    dark: [
      { l: 0.14, c: 0.02, h: 240, col: "#0B0F14" },
      { l: 0.86, c: 0.11, h: 174, col: "#5EEAD4" },
      { l: 0.72, c: 0.14, h: 252, col: "#60A5FA" },
      { l: 0.90, c: 0.11, h: 85, col: "#FDE68A" },
      { l: 0.76, c: 0.13, h: 5, col: "#FDA4AF" },
      { l: 0.96, c: 0.01, h: 220, col: "#F3F5F7" },
    ],
  };

  OBP.registerScene("design-oklch-3d", function (h, ctx) {
    var dsMode = ctx.state.dsMode === "dark" ? "dark" : "light";
    var list = OKLCH_SWATCHES[dsMode];
    var t = ctx.t;
    h.addMesh(M.cyl1, { pos: [0, 0, 0], scl: [0.06, 2.0, 0.06], color: "#64748B" });
    h.addMesh(M.torusRing, { pos: [0, 0.95, 0], rot: [Math.PI * 0.5, 0, 0], scl: [1.25, 1.25, 1.25], color: "#334155" });
    h.addMesh(M.torusRing, { pos: [0, -0.95, 0], rot: [Math.PI * 0.5, 0, 0], scl: [1.25, 1.25, 1.25], color: "#334155" });
    list.forEach(function (sw, _idx) {
      var ang = (sw.h * Math.PI) / 180 + t * 0.28;
      var rad = 0.25 + sw.c * 6.5;
      var py = (sw.l - 0.55) * 1.9;
      h.addMesh(M.sph1, {
        pos: [Math.cos(ang) * rad, py, Math.sin(ang) * rad],
        scl: [0.34, 0.34, 0.34],
        color: sw.col,
        emissive: sw.col,
        metal: 0.2,
      });
      h.addLineSegment([0, py, 0], [Math.cos(ang) * rad, py, Math.sin(ang) * rad], sw.col, 0.45);
    });
  });

  /* 11. PROJECT SCROLL-SCRUBBED CUTAWAY + LABS CONSTELLATION + PARAMETRIC 3D LAB SURFACES */
  /* PT PLN (Persero) internship: 20 kV feeder pole, 3 pin insulators, PDKB insulated bucket, PMT/LBS */
  function renderPlnFeeder(h, t, x0) {
    h.addMesh(M.cyl1, { pos: [x0, 0.1, 0], scl: [0.16, 2.0, 0.16], color: "#9CA3AF", metal: 0.2 });
    h.addMesh(M.box1, { pos: [x0, 0.98, 0], scl: [1.35, 0.07, 0.1], color: "#64748B", metal: 0.7 });
    var phases = [-0.55, 0, 0.55];
    phases.forEach(function (dx, i) {
      h.addMesh(M.cone1, { pos: [x0 + dx, 1.1, 0], scl: [0.16, 0.24, 0.16], color: "#E2E8F0", emissive: "#1E293B", metal: 0.35 });
      h.addLineSegment([x0 + dx, 1.2, -1.6], [x0 + dx, 1.2, 1.6], "#FDE68A", 0.8);
      makeStreamParticles(h, "#FDE68A", 6, 0.55 + i * 0.08, t, function (u) {
        return [x0 + dx, 1.2, -1.6 + u * 3.2];
      }, 7.5);
    });
    // PDKB insulated boom + bucket working live-line (no outage)
    var sway = Math.sin(t * 0.8) * 0.06;
    h.addMesh(M.box1, { pos: [x0 + 0.7, -0.62, 0.65], scl: [0.75, 0.35, 0.45], color: "#F8FAFC", rim: "#F59E0B", metal: 0.3 });
    h.addLineSegment([x0 + 0.7, -0.42, 0.65], [x0 + 0.35 + sway, 0.92, 0.35], "#F59E0B", 0.95);
    h.addMesh(M.box1, { pos: [x0 + 0.35 + sway, 0.92, 0.35], scl: [0.22, 0.2, 0.22], color: "#F59E0B", emissive: "#78350F", metal: 0.25 });
    // PMT / LBS cubicles at the pole base
    h.addMesh(M.box1, { pos: [x0 - 0.55, -0.6, -0.45], scl: [0.4, 0.55, 0.3], color: "#334155", rim: "#5EEAD4", metal: 0.6 });
    h.addMesh(M.box1, { pos: [x0 - 0.05, -0.65, -0.45], scl: [0.32, 0.45, 0.3], color: "#1E293B", rim: "#5EEAD4", metal: 0.6 });
  }

  /* KKN UII at RTH Cingkrang, Desa Tepus: 6 poles across stage, garden, and parking zones */
  var KKN_POLES = [
    [-0.95, -0.55], [-0.35, -0.75],
    [0.35, -0.2], [0.95, 0.05],
    [-0.6, 0.65], [0.55, 0.75],
  ];
  function renderKknRthCingkrang(h, t, x0, sc) {
    var night = 0.5 + 0.5 * Math.sin(t * 0.35);
    h.addMesh(M.box1, { pos: [x0 - 0.65 * sc, -0.84, -0.65 * sc], scl: [0.9 * sc, 0.1, 0.45 * sc], color: "#475569", metal: 0.4 });
    h.addMesh(M.box1, { pos: [x0 + 0.65 * sc, -0.88, -0.05 * sc], scl: [0.95 * sc, 0.04, 0.7 * sc], color: "#14532D", metal: 0.05 });
    h.addMesh(M.box1, { pos: [x0, -0.88, 0.72 * sc], scl: [1.6 * sc, 0.03, 0.42 * sc], color: "#1F2937", metal: 0.1 });
    KKN_POLES.forEach(function (p, i) {
      var px = x0 + p[0] * sc, pz = p[1] * sc;
      h.addMesh(M.cyl1, { pos: [px, -0.3, pz], scl: [0.05, 1.15, 0.05], color: "#CBD5E1", metal: 0.8 });
      h.addMesh(M.box1, { pos: [px, 0.33, pz], rot: [0.55, 0, 0], scl: [0.32 * sc + 0.08, 0.025, 0.22 * sc + 0.05], color: "#1D4ED8", emissive: "#172554", metal: 0.6 });
      h.addMesh(M.box1, { pos: [px + 0.08, 0.18, pz], scl: [0.14, 0.04, 0.07], color: "#F8FAFC", emissive: night > 0.5 ? "#FDE68A" : "#1E293B" });
      h.addMesh(M.box1, { pos: [px, -0.55, pz + 0.05], scl: [0.08, 0.12, 0.05], color: "#10B981", emissive: "#064E3B" });
      if (night > 0.5) {
        makeStreamParticles(h, "#FDE68A", 4, 0.6 + i * 0.05, t, function (u) {
          return [px + 0.08, 0.14 - u * 0.95, pz];
        }, 6.5);
      }
    });
  }

  function renderProjectModel(h, ctx, slug) {
    var openOffset = 0.18 + ctx.scroll * 0.55;
    var t = ctx.t;
    h.addGrid(-0.92, 6.2, 12, "#1D2A38", 0.5);

    if (slug.indexOf("enterprise") !== -1 || slug.indexOf("cost") !== -1) {
      for (var i = 0; i < 6; i += 1) {
        var bx = -1.65 + i * (0.64 + openOffset * 0.12);
        h.addMesh(i === 5 ? M.octa : M.box1, {
          pos: [bx, Math.sin(t * 1.4 + i) * 0.08, 0],
          rot: [0, t * 0.35 + i * 0.25, 0],
          scl: [0.46, 0.58, 0.46],
          color: i === 5 ? "#5EEAD4" : "#60A5FA",
          emissive: i === 5 ? "#064E3B" : "#1E3A8A",
          metal: 0.75,
        });
        if (i < 5) h.addLineSegment([bx + 0.23, 0, 0], [bx + 0.45, 0, 0], "#FDE68A", 0.85);
      }
      makeStreamParticles(h, "#5EEAD4", 12, 0.6, t, function (u) {
        return [-1.65 + u * 3.25, 0.35 + Math.sin(u * Math.PI * 2) * 0.12, 0.25];
      }, 9);
    } else if (slug.indexOf("pln") !== -1 && (slug.indexOf("solar") !== -1 || slug.indexOf("kkn") !== -1)) {
      // Two separate field engagements shown side by side with a hard divider
      renderPlnFeeder(h, t, -1.35);
      renderKknRthCingkrang(h, t, 1.25, 0.62);
      h.addLineSegment([0.0, -0.9, -1.4], [0.0, -0.9, 1.4], "#F59E0B", 0.9);
      h.addLineSegment([0.0, -0.9, -1.4], [0.0, 1.2, -1.4], "#F59E0B", 0.5);
    } else if (slug.indexOf("pln") !== -1) {
      renderPlnFeeder(h, t, 0);
    } else if (slug.indexOf("kkn") !== -1 || slug.indexOf("solar") !== -1) {
      renderKknRthCingkrang(h, t, 0, 1.0);
    } else if (slug.indexOf("s7-1200") !== -1 || slug.indexOf("plc") !== -1) {
      OBP._reusePlcLine(h, ctx);
      h.addMesh(M.helixCopper, { pos: [-0.4, 0.05, 0.25], rot: [Math.PI * 0.5, t * 1.2, 0], scl: [0.48, 0.5, 0.48], color: "#D97706", metal: 0.9 });
    } else {
      h.addMesh(M.box1, { pos: [0, -0.4, 0], scl: [2.8, 0.22, 1.5], color: "#1E293B", metal: 0.7 });
      h.addMesh(M.cyl1, { pos: [-0.65, 0.05, 0], rot: [0, 0, Math.PI * 0.5], scl: [0.85, 1.25, 0.85], color: "#475569", metal: 0.85 });
      h.addMesh(M.helixCopper, { pos: [-0.65, 0.05, 0], rot: [0, 0, Math.PI * 0.5], scl: [0.72, 1.05, 0.72], color: "#D97706", metal: 0.92 });
      h.addMesh(M.box1, { pos: [0.85, 0.1, 0], scl: [0.95, 0.55, 0.8], color: "#0F766E", emissive: "#064E3B", metal: 0.5 });
      h.addMesh(M.box1, { pos: [0, 0.65 + openOffset * 0.35, 0], scl: [2.7, 0.12, 1.45], color: "#334155", rim: "#5EEAD4", metal: 0.8 });
    }
  }

  OBP.registerScene("project-cutaway-3d", function (h, ctx) {
    renderProjectModel(h, ctx, ctx.stage.param || "motor-scada");
  });

  /* 14. WORK FLAGSHIP MORPHING 3D DIORAMA (Homepage #work) */
  OBP.registerScene("work-flagship-diorama", function (h, ctx) {
    renderProjectModel(h, ctx, ctx.state.activeWork || "motor-scada");
  });

  function renderLabOrbit(h, ctx, activeIdx) {
    var t = ctx.t;
    h.addGrid(-0.95, 5.6, 10, "#172230", 0.45);
    h.addMesh(M.octa, { pos: [0, 0.12, 0], rot: [t * 0.3, t * 0.8, 0], scl: [0.62, 0.62, 0.62], color: "#5EEAD4", emissive: "#0B5D4E", metal: 0.8 });
    for (var i = 0; i < 9; i += 1) {
      var a = (i / 9) * Math.PI * 2 + t * 0.32;
      var rad = 1.45 + (i % 2) * 0.38;
      var isHi = activeIdx ? (i + 1 === activeIdx) : false;
      var col = isHi ? "#5EEAD4" : (i < 2 || i === 5 ? "#FDE68A" : "#60A5FA");
      var p = [Math.cos(a) * rad, Math.sin(a * 2) * 0.24, Math.sin(a) * rad];
      h.addMesh(isHi ? M.octa : M.sphLow, {
        pos: p,
        rot: isHi ? [t, t * 1.4, 0] : [0, 0, 0],
        scl: isHi ? [0.44, 0.44, 0.44] : [0.28, 0.28, 0.28],
        color: col,
        emissive: col,
      });
      h.addLineSegment([0, 0.12, 0], p, col, isHi ? 0.95 : 0.38);
      if (isHi) {
        makeStreamParticles(h, "#5EEAD4", 8, 0.9, t, function (u) {
          return [p[0] * u, 0.12 + (p[1] - 0.12) * u, p[2] * u];
        }, 10);
      }
    }
  }

  OBP.registerScene("labs-hub-3d", function (h, ctx) {
    renderLabOrbit(h, ctx, ctx.state.activeLab || 0);
  });

  /* 15. HOMEPAGE 9-LAB CONSTELLATION & PARAMETRIC ORBIT (#labs-showcase) */
  OBP.registerScene("labs-constellation-3d", function (h, ctx) {
    renderLabOrbit(h, ctx, Number(ctx.state.activeLab || 2));
  });

  /* Cached Parametric 3D Mesh per Lab Parameter */
  var labSurfaceCache = { key: "", geo: null };
  OBP.registerScene("lab-surface-3d", function (h, ctx) {
    var sweepNorm = Number(ctx.state.sweepNorm != null ? ctx.state.sweepNorm : 0.5);
    var labId = ctx.stage.param || "02";
    var cacheKey = labId + "|" + sweepNorm.toFixed(2);
    if (labSurfaceCache.key !== cacheKey) {
      labSurfaceCache.key = cacheKey;
      labSurfaceCache.geo = G.ribbonSurface(function (u, v) {
        var amp = 0.45 + sweepNorm * 0.55;
        if (labId.indexOf("02") !== -1) {
          // DOL Inrush Spike at low u + Sustained Thermal Slope
          return amp * (Math.exp(-u * 5.0) * (1.2 + v * 0.6) + (v > 0.5 ? u * 0.75 : 0.15)) - 0.35;
        }
        return amp * Math.sin(u * Math.PI * 2.2) * Math.cos(v * Math.PI * 1.5) * 0.65;
      }, 20, 20, 4.0, 3.6);
    }
    h.addGrid(-0.9, 5.2, 10, "#1E293B", 0.55);
    h.addMesh(labSurfaceCache.geo, {
      pos: [0, 0.05, 0],
      rot: [0, ctx.t * 0.18, 0],
      color: "#0F766E",
      rim: "#5EEAD4",
      metal: 0.45,
      heat: sweepNorm * 0.45,
    });
  });

  /* Dedicated Scene C for /twin/: UII Thesis 2.2 m Solar 4G LTE Paddy Telemetry Pole */
  OBP.registerScene("twin-paddy-solar-3d", function (h, ctx) {
    var t = ctx.t;
    var moist = Number(ctx.state.moist != null ? ctx.state.moist : 72);
    var water = Number(ctx.state.water != null ? ctx.state.water : 8.5);
    var alertHigh = water > 20.0;
    h.addGrid(-0.95, 5.4, 10, "#1E293B", 0.55);
    // Terraced paddy plot + water surface level responding to slider
    h.addMesh(M.box1, { pos: [0, -0.88, 0], scl: [3.6, 0.14, 2.6], color: "#5C3A21", metal: 0.08 });
    var waterH = Math.max(0.03, Math.min(0.32, (water / 25.0) * 0.28));
    h.addMesh(M.box1, { pos: [0, -0.80 + waterH * 0.5, 0], scl: [3.3, waterH, 2.3], color: alertHigh ? "#F59E0B" : "#0F766E", emissive: alertHigh ? "#92400E" : "#064E3B", metal: 0.2 });
    // 2.2 m Galvanized mast + concrete plinth
    h.addMesh(M.box1, { pos: [-0.45, -0.74, -0.15], scl: [0.46, 0.28, 0.46], color: "#64748B", metal: 0.15 });
    h.addMesh(M.cyl1, { pos: [-0.45, 0.25, -0.15], scl: [0.11, 2.05, 0.11], color: "#CBD5E1", metal: 0.85 });
    // Angled solar PV array at mast top
    h.addMesh(M.box1, { pos: [-0.45, 1.32, -0.15], rot: [0.34, -0.22, 0], scl: [1.18, 0.06, 0.78], color: "#1D4ED8", emissive: "#1E3A8A", metal: 0.55 });
    // IP65 control box (12 V 7 Ah SLA + PWM SCC + XL4015 + UNO + SIM7000E)
    h.addMesh(M.box1, { pos: [-0.45, 0.28, 0.10], scl: [0.48, 0.58, 0.34], color: "#334155", metal: 0.45 });
    h.addMesh(M.cyl1, { pos: [-0.16, 0.76, 0.10], scl: [0.03, 0.48, 0.03], color: "#F59E0B", metal: 0.8 });
    // Pulsing 4G LTE / NB-IoT RF telemetry ring
    var rfScale = 0.25 + ((t * 0.7) % 1) * 0.85;
    h.addMesh(M.torusRing, { pos: [-0.16, 1.02, 0.10], rot: [Math.PI * 0.5, 0, 0], scl: [rfScale, rfScale, 0.25], color: "#60A5FA", emissive: "#2563EB", metal: 0.1 });
    // Soil probe pod: FC-28 resistive moisture probe + TCS3200 optical color hood
    h.addMesh(M.box1, { pos: [0.85, -0.58, 0.45], scl: [0.38, 0.24, 0.32], color: "#1E293B", metal: 0.35 });
    h.addMesh(M.cyl1, { pos: [0.85, -0.40, 0.45], scl: [0.09, 0.08, 0.09], color: moist < 50 ? "#F59E0B" : "#5EEAD4", emissive: moist < 50 ? "#D97706" : "#0D9488" });
    h.addLineSegment([-0.45, 0.05, 0.10], [0.85, -0.55, 0.45], "#5EEAD4", 0.75);
  });

  /* Helper references for project cutaways */
  OBP._reuseGridSolar = function (h, _ctx) {
    var hr = 13;
    h.addMesh(M.cyl1, { pos: [-1.15, 0.05, -0.3], scl: [0.22, 1.95, 0.22], color: "#64748B", metal: 0.25 });
    h.addMesh(M.box1, { pos: [-1.15, 0.78, -0.3], scl: [1.25, 0.1, 0.12], color: "#94A3B8", metal: 0.7 });
    h.addMesh(M.cyl1, { pos: [1.05, -0.05, 0.25], scl: [0.16, 1.75, 0.16], color: "#CBD5E1", metal: 0.85 });
    h.addMesh(M.box1, { pos: [1.05, 0.88, 0.25], rot: [0.38, -0.25, 0], scl: [1.1, 0.06, 0.72], color: "#1D4ED8", emissive: hr ? "#1E40AF" : "#000000" });
  };
  OBP._reusePlcLine = function (h, _ctx) {
    h.addMesh(M.box1, { pos: [-1.15, 0.25, -0.55], scl: [1.35, 0.92, 0.42], color: "#334155", metal: 0.5 });
    h.addMesh(M.box1, { pos: [0.35, -0.45, 0.25], scl: [3.2, 0.24, 0.9], color: "#1E293B", metal: 0.72 });
    h.addMesh(M.cyl1, { pos: [0.35, -0.05, 0.25], scl: [0.28, 0.52, 0.28], color: "#60A5FA", emissive: "#1D4ED8" });
    h.addMesh(M.cyl1, { pos: [0.35, 0.48, 0.25], scl: [0.14, 0.42, 0.14], color: "#E2E8F0", metal: 0.9 });
  };

  /* Bind DOM Interactive Controls -> Live WebGL Uniforms & Cameras */
  function bindListeners() {
    document.querySelectorAll("[data-3d-scan]").forEach(function (b) {
      b.addEventListener("click", function () { OBP.triggerScan(b.getAttribute("data-3d-scan")); });
    });
    document.querySelectorAll("[data-3d-reset]").forEach(function (b) {
      b.addEventListener("click", function () { OBP.resetView(b.getAttribute("data-3d-reset")); });
    });
    document.querySelectorAll("[data-3d-cam]").forEach(function (b) {
      b.addEventListener("click", function () {
        var target = b.getAttribute("data-3d-target");
        var preset = b.getAttribute("data-3d-cam") || "hero";
        if (typeof OBP.setCameraPreset === "function") OBP.setCameraPreset(target, preset);
        if (b.parentElement) {
          b.parentElement.querySelectorAll("[data-3d-cam]").forEach(function (sib) {
            sib.classList.toggle("is-active", sib === b);
          });
        }
      });
    });
    document.querySelectorAll("[data-work-3d]").forEach(function (b) {
      b.addEventListener("click", function () {
        var slug = b.getAttribute("data-work-3d") || "motor";
        OBP.setSceneState("work-flagship-diorama", { activeWork: slug });
        OBP.triggerScan("work-3d-canvas");
        if (b.parentElement) {
          b.parentElement.querySelectorAll("[data-work-3d]").forEach(function (sib) {
            sib.classList.toggle("is-active", sib === b);
          });
        }
      });
    });
    document.querySelectorAll("[data-lab-3d]").forEach(function (b) {
      b.addEventListener("click", function () {
        var num = Number(b.getAttribute("data-lab-3d") || 2);
        OBP.setSceneState("labs-constellation-3d", { activeLab: num });
        OBP.triggerScan("home-labs-3d-canvas");
        if (b.parentElement) {
          b.parentElement.querySelectorAll("[data-lab-3d]").forEach(function (sib) {
            sib.classList.toggle("is-active", sib === b);
          });
        }
      });
    });

    var heroWrap = document.getElementById("hero-3d-wrap");
    var heroToggle = document.getElementById("hero-3d-toggle");
    var heroScan = document.getElementById("hero-3d-scan");
    var heroUsesPbr = Boolean(heroWrap && heroWrap.querySelector("canvas[data-pbr-scene]"));
    if (heroToggle && heroWrap && !heroUsesPbr) {
      heroToggle.addEventListener("click", function () {
        var next2d = !heroWrap.classList.contains("is-2d-fallback");
        heroWrap.classList.toggle("is-2d-fallback", next2d);
        heroWrap.classList.toggle("is-3d-live", !next2d);
        heroToggle.setAttribute("aria-pressed", next2d ? "false" : "true");
        heroToggle.textContent = next2d ? "3D Live" : "2D CAD";
      });
    }
    if (heroScan && !heroUsesPbr) {
      heroScan.addEventListener("click", function () { OBP.triggerScan("hero-motor-panel"); });
    }
    if (!heroUsesPbr) {
      document.querySelectorAll("[data-bus-mode]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          OBP.setSceneState("hero-motor-panel", { mode: btn.getAttribute("data-bus-mode") || "auto" });
        });
      });
    }

    // Exploded 3D OT-IT Stack Sync
    document.querySelectorAll(".iso3d-layer[data-iso-layer]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        OBP.setSceneState("purdue-tower-3d", { layer: Number(btn.getAttribute("data-iso-layer") || 1) });
      });
    });
    var spreadEl = document.getElementById("iso3d-spread");
    if (spreadEl) {
      spreadEl.addEventListener("input", function () {
        OBP.setSceneState("purdue-tower-3d", { spread: Number(spreadEl.value) });
      });
    }
    var isoScanBtn = document.getElementById("iso3d-scan-btn");
    if (isoScanBtn) {
      isoScanBtn.addEventListener("click", function () { OBP.triggerScan("purdue-tower-3d"); });
    }

    // Role Matcher Camera Fly-To
    document.querySelectorAll("[data-jd-preset]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var p = btn.getAttribute("data-jd-preset") || "power";
        OBP.setSceneState("role-devops-topology", { preset: p, targetCamera: ROLE_CAMS[p] || ROLE_CAMS.power });
      });
    });

    // Skills Gyroscope Filter
    document.querySelectorAll("[data-skill-cat], [data-spec-filter]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var c = btn.getAttribute("data-skill-cat") || btn.getAttribute("data-spec-filter") || "all";
        OBP.setSceneState("skills-orbital-core", { skillCat: c });
      });
    });

    // /twin/ Scene & Parameter Controls
    var twinCanvas = document.getElementById("twin-3d-canvas");
    if (twinCanvas) {
      document.querySelectorAll("[data-twin-scene]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          var s = btn.getAttribute("data-twin-scene");
          var nextScene = s === "motor" ? "twin-motor-3d" : (s === "paddy" ? "twin-paddy-solar-3d" : "twin-grid-solar-3d");
          var twinCvs = document.getElementById("twin-3d-canvas");
          if (twinCvs) twinCvs.setAttribute("data-3d-scene", nextScene);
          if (typeof OBP.setScene === "function") OBP.setScene("twin-3d-canvas", nextScene);
        });
      });
      var hrIn = document.getElementById("tw-solar-hr");
      if (hrIn) hrIn.addEventListener("input", function () { OBP.setSceneState("twin-grid-solar-3d", { hour: Number(hrIn.value) }); });
      var mIn = document.getElementById("tw-pad-moist");
      var wIn = document.getElementById("tw-pad-water");
      if (mIn) mIn.addEventListener("input", function () { OBP.setSceneState("twin-paddy-solar-3d", { moist: Number(mIn.value) }); });
      if (wIn) wIn.addEventListener("input", function () { OBP.setSceneState("twin-paddy-solar-3d", { water: Number(wIn.value) }); });
    }

    // /api-docs/ Packet Bursts
    document.querySelectorAll("[data-mcp-call], [data-api-get]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        OBP.emitPulse("api-edge-mcp-3d");
        OBP.triggerScan("api-edge-mcp-3d");
      });
    });

    // /design-system/ OKLCH Light/Dark Toggle
    document.querySelectorAll("[data-ds-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        OBP.setSceneState("design-oklch-3d", { dsMode: btn.getAttribute("data-ds-mode") || "light" });
      });
    });

    // /labs/* Sweep Range Live Parametric 3D Surface Deformation
    var sweepRange = document.getElementById("lab-sweep-range");
    if (sweepRange) {
      sweepRange.addEventListener("input", function () {
        var mn = Number(sweepRange.min || 0), mx = Number(sweepRange.max || 100), v = Number(sweepRange.value || 0);
        var norm = mx > mn ? (v - mn) / (mx - mn) : 0.5;
        OBP.setSceneState("lab-surface-3d", { sweepNorm: norm });
      });
    }

    // /plc-studio/ Live Coil Mirroring via zero-polling CustomEvent ("obp:plc-state")
    if (document.getElementById("plc-3d-canvas")) {
      window.addEventListener("obp:plc-state", function (ev) {
        var d = (ev && ev.detail) || {};
        OBP.setSceneState("twin-plc-line-3d", {
          q00: Boolean(d.q00),
          q01: Boolean(d.q01),
          m01: Boolean(d.m01),
          estopOk: d.estopOk !== false,
        });
      });
    }

    // /scada/ Live Switchgear Mirroring via zero-polling CustomEvent ("obp:scada-state")
    if (document.getElementById("scada-3d-canvas")) {
      window.addEventListener("obp:scada-state", function (ev) {
        var d = (ev && ev.detail) || {};
        OBP.setSceneState("scada-switchgear-3d", {
          pmtClosed: d.pmtClosed !== false,
          mode: d.mode || "auto",
        });
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bindListeners);
  } else {
    bindListeners();
  }
})();
