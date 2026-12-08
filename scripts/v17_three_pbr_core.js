/* Oktafian Bayu Prakosa v17.0 - Self-Hosted Three.js PBR Single-Renderer Engine, GLB Loader, 0-100% Exploded CAD Dissector & 3D Java Career Map */
(function () {
  "use strict";

  var slots = [];
  var glbCache = {};
  var sharedRenderer = null;
  var sharedEnvMap = null;
  var sharedMats = null;
  var rafId = null;
  var globalPointerX = 0;
  var globalPointerY = 0;
  var scrollNorm = 0;
  var glErrorCount = 0;
  var renderedFrames = 0;

  function lang() {
    return typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
  }

  function isEco() {
    return document.documentElement.getAttribute("data-3d-mode") === "eco";
  }

  function isReduced() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function getRootPrefix() {
    var link = document.querySelector('link[href*="v15_webgl_3d.css"]');
    if (link) {
      var h = link.getAttribute("href") || "";
      var i = h.indexOf("styles/");
      if (i >= 0) return h.slice(0, i);
    }
    return "";
  }

  function initSharedThree() {
    if (sharedRenderer) return true;
    if (!window.OBP_THREE || !window.OBP_THREE.THREE) return false;
    var THREE = window.OBP_THREE.THREE;
    var RoomEnvironment = window.OBP_THREE.RoomEnvironment;
    try {
      sharedRenderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        powerPreference: "high-performance",
        preserveDrawingBuffer: true,
      });
      sharedRenderer.toneMapping = THREE.ACESFilmicToneMapping;
      sharedRenderer.toneMappingExposure = 1.16;
      sharedRenderer.outputColorSpace = THREE.SRGBColorSpace;
      sharedRenderer.setPixelRatio(1);

      if (RoomEnvironment) {
        var pmrem = new THREE.PMREMGenerator(sharedRenderer);
        sharedEnvMap = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
        pmrem.dispose();
      }

      sharedMats = {
        castIron: new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.78, roughness: 0.34 }),
        darkChassis: new THREE.MeshStandardMaterial({ color: 0x16202c, metalness: 0.65, roughness: 0.42 }),
        brushedSteel: new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.88, roughness: 0.24 }),
        copper: new THREE.MeshStandardMaterial({ color: 0xd97706, metalness: 0.92, roughness: 0.22 }),
        ceramic: new THREE.MeshPhysicalMaterial({ color: 0xe2e8f0, metalness: 0.06, roughness: 0.16, clearcoat: 0.9 }),
        concrete: new THREE.MeshStandardMaterial({ color: 0x8b95a3, metalness: 0.05, roughness: 0.88 }),
        tealAccent: new THREE.MeshStandardMaterial({ color: 0x14b8a6, emissive: 0x0b3b34, metalness: 0.55, roughness: 0.28 }),
        tealGlow: new THREE.MeshStandardMaterial({ color: 0x5eead4, emissive: 0x14b8a6, emissiveIntensity: 0.8, metalness: 0.3, roughness: 0.2 }),
        amberGlow: new THREE.MeshStandardMaterial({ color: 0xfde68a, emissive: 0xd97706, emissiveIntensity: 0.75, metalness: 0.35, roughness: 0.25 }),
        roseGlow: new THREE.MeshStandardMaterial({ color: 0xfda4af, emissive: 0xe11d48, emissiveIntensity: 0.9, metalness: 0.3, roughness: 0.25 }),
        blueAccent: new THREE.MeshStandardMaterial({ color: 0x3b82f6, emissive: 0x1d4ed8, emissiveIntensity: 0.45, metalness: 0.6, roughness: 0.26 }),
        solarCell: new THREE.MeshPhysicalMaterial({ color: 0x1d4ed8, metalness: 0.55, roughness: 0.18, clearcoat: 0.75 }),
        pcbGreen: new THREE.MeshStandardMaterial({ color: 0x065f46, metalness: 0.35, roughness: 0.45 }),
        grassPark: new THREE.MeshStandardMaterial({ color: 0x15803d, metalness: 0.04, roughness: 0.88 }),
        asphalt: new THREE.MeshStandardMaterial({ color: 0x1f2937, metalness: 0.08, roughness: 0.82 }),
        glassOpto: new THREE.MeshPhysicalMaterial({ color: 0x5eead4, metalness: 0.1, roughness: 0.08, transparent: true, opacity: 0.42, clearcoat: 1.0 }),
        glassBottle: new THREE.MeshPhysicalMaterial({ color: 0xcbe8ff, metalness: 0.05, roughness: 0.06, transparent: true, opacity: 0.55, clearcoat: 1.0 }),
        safetyYellow: new THREE.MeshStandardMaterial({ color: 0xf59e0b, metalness: 0.32, roughness: 0.38 }),
        whitePaint: new THREE.MeshStandardMaterial({ color: 0xf1f5f9, metalness: 0.15, roughness: 0.35 }),
      };
      return true;
    } catch (_e) {
      glErrorCount += 1;
      sharedRenderer = null;
      return false;
    }
  }

  function makeSolarTexture() {
    var THREE = window.OBP_THREE.THREE;
    var c = document.createElement("canvas");
    c.width = 128; c.height = 128;
    var ctx = c.getContext("2d");
    ctx.fillStyle = "#172554";
    ctx.fillRect(0, 0, 128, 128);
    ctx.strokeStyle = "rgba(147,197,253,0.45)";
    ctx.lineWidth = 2;
    for (var i = 0; i <= 128; i += 16) {
      ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 128); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(128, i); ctx.stroke();
    }
    var tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function loadGlbNormalized(relPath, targetSize, onReady) {
    if (!window.OBP_THREE || !window.OBP_THREE.GLTFLoader) return;
    var THREE = window.OBP_THREE.THREE;
    var url = getRootPrefix() + relPath;
    if (glbCache[url] && glbCache[url].scene) {
      onReady(glbCache[url].scene.clone(true));
      return;
    }
    if (!glbCache[url]) {
      glbCache[url] = { scene: null, cbs: [onReady] };
      var loader = new window.OBP_THREE.GLTFLoader();
      loader.load(url, function (gltf) {
        var root = new THREE.Group();
        var model = gltf.scene;
        var box = new THREE.Box3().setFromObject(model);
        var size = new THREE.Vector3();
        var center = new THREE.Vector3();
        box.getSize(size);
        box.getCenter(center);
        var maxDim = Math.max(size.x, size.y, size.z, 0.001);
        var sc = targetSize / maxDim;
        model.position.sub(center);
        model.scale.setScalar(sc);
        model.traverse(function (o) {
          if (o.isMesh && o.material) {
            if (typeof o.material.metalness === "number") o.material.metalness = Math.max(o.material.metalness, 0.35);
            if (typeof o.material.roughness === "number") o.material.roughness = Math.min(o.material.roughness, 0.65);
          }
        });
        root.add(model);
        glbCache[url].scene = root;
        glbCache[url].cbs.forEach(function (fn) { fn(root.clone(true)); });
        glbCache[url].cbs = [];
      }, undefined, function () {
        glbCache[url].cbs = [];
      });
    } else {
      glbCache[url].cbs.push(onReady);
    }
  }

  function makeBaseScene(bgHex) {
    var THREE = window.OBP_THREE.THREE;
    var scene = new THREE.Scene();
    if (sharedEnvMap) scene.environment = sharedEnvMap;
    if (bgHex != null) scene.background = new THREE.Color(bgHex);

    var key = new THREE.DirectionalLight(0xf8fafc, 2.1);
    key.position.set(4.5, 6.5, 4.2);
    scene.add(key);

    var rim = new THREE.DirectionalLight(0x5eead4, 1.05);
    rim.position.set(-4.2, 3.0, -3.5);
    scene.add(rim);

    var warm = new THREE.PointLight(0xf59e0b, 1.1, 14);
    warm.position.set(2.5, 1.8, -2.5);
    scene.add(warm);

    var amb = new THREE.HemisphereLight(0xdbeafe, 0x0f172a, 0.65);
    scene.add(amb);

    return { scene: scene, key: key, warm: warm, rim: rim };
  }

  function tagExplode(obj, dx, dy, dz) {
    obj.userData.basePos = obj.position.clone();
    obj.userData.explodeVec = { x: dx, y: dy, z: dz };
    return obj;
  }

  function applyExplode(root, amount) {
    root.traverse(function (o) {
      if (o.userData && o.userData.basePos && o.userData.explodeVec) {
        var b = o.userData.basePos;
        var v = o.userData.explodeVec;
        o.position.set(b.x + v.x * amount, b.y + v.y * amount, b.z + v.z * amount);
      }
    });
  }

  /* 1. PT INKA EDC - 15 kW 3-Phase Motor Protection + Dual-Core Web SCADA (Hybrid GLB + Parametric CAD) */
  function buildMotorInkaScene() {
    var THREE = window.OBP_THREE.THREE;
    var m = sharedMats;
    var base = makeBaseScene(0x0b1017);
    var root = new THREE.Group();
    base.scene.add(root);

    var grid = new THREE.GridHelper(7.5, 15, 0x1e3a4c, 0x142230);
    grid.position.y = -1.05;
    root.add(grid);

    // Baseplate & DIN Rail
    var chassis = new THREE.Mesh(new THREE.BoxGeometry(5.2, 0.16, 2.5), m.darkChassis);
    chassis.position.set(0, -0.92, 0);
    root.add(tagExplode(chassis, 0, -0.45, 0));

    var dinRail = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.08, 0.24), m.brushedSteel);
    dinRail.position.set(0, -0.68, -0.42);
    root.add(tagExplode(dinRail, 0, -0.15, -0.35));

    // Real 3D AI Studio GLB Induction Motor on Left-Rear (+ procedural finned stator fallback)
    var motorHolder = new THREE.Group();
    motorHolder.position.set(-1.55, -0.22, -0.35);
    tagExplode(motorHolder, -0.85, 0.25, -0.45);
    root.add(motorHolder);

    var procMotor = new THREE.Group();
    var bodyCyl = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 1.12, 24), m.castIron);
    bodyCyl.rotation.z = Math.PI * 0.5;
    procMotor.add(bodyCyl);
    for (var fi = 0; fi < 10; fi += 1) {
      var ang = (fi / 10) * Math.PI * 2;
      var fin = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.04, 0.09), m.castIron);
      fin.position.set(0, Math.cos(ang) * 0.49, Math.sin(ang) * 0.49);
      fin.rotation.x = ang;
      procMotor.add(fin);
    }
    var termBox = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.22, 0.36), m.copper);
    termBox.position.set(0, 0.54, 0);
    procMotor.add(termBox);
    var shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.65, 16), m.brushedSteel);
    shaft.rotation.z = Math.PI * 0.5;
    shaft.position.set(0.75, 0, 0);
    procMotor.add(shaft);
    motorHolder.add(procMotor);

    loadGlbNormalized("assets/models/motor_15kw_inka.glb", 1.55, function (glbModel) {
      procMotor.visible = false;
      motorHolder.add(glbModel);
    });

    // 3x Copper-Wound 300/5 A Class 0.5 Toroidal CTs + R/S/T Busbars
    var ctGroup = new THREE.Group();
    var ctMeshes = [];
    var ctOrbs = [];
    [-1.45, -0.95, -0.45].forEach(function (bx, idx) {
      var tor = new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.055, 16, 28), m.copper.clone());
      tor.position.set(bx, -0.18, 0.48);
      ctGroup.add(tor);
      ctMeshes.push(tor);
      var bus = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.95, 12), m.copper);
      bus.rotation.x = Math.PI * 0.5;
      bus.position.set(bx, -0.18, 0.48);
      ctGroup.add(bus);
      var orb = new THREE.Mesh(new THREE.SphereGeometry(0.055, 12, 10), m.tealGlow.clone());
      orb.position.set(bx, -0.18, 0.15);
      ctGroup.add(orb);
      ctOrbs.push({ mesh: orb, bx: bx, phase: idx * 0.33 });
    });
    root.add(tagExplode(ctGroup, -0.4, 0.45, 0.65));

    // Fuji SC-N2 50 A Contactor + Animated Mechanical Plunger
    var contactorGrp = new THREE.Group();
    contactorGrp.position.set(-0.95, -0.58, 0.55);
    contactorGrp.add(new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.46, 0.62), m.castIron));
    var plunger = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.16, 0.34), m.tealGlow.clone());
    plunger.position.set(0, 0.25, 0);
    contactorGrp.add(plunger);
    root.add(tagExplode(contactorGrp, -0.35, -0.1, 0.8));

    // 5 kV EL817 Physical Glass Optocoupler Barrier Wall
    var optoWall = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.38, 2.2), m.glassOpto.clone());
    optoWall.position.set(0.08, -0.1, 0);
    root.add(tagExplode(optoWall, 0, 0.85, 0));

    // Right: Schneider PM2230 + Dual-Core ESP32 PCB (Core 1 500 ms + Core 0 <10 ms)
    var lvGroup = new THREE.Group();
    lvGroup.position.set(1.28, -0.45, -0.12);
    lvGroup.add(new THREE.Mesh(new THREE.BoxGeometry(1.75, 0.48, 1.15), m.pcbGreen));
    var core1 = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.16, 0.56), m.tealGlow.clone());
    core1.position.set(-0.36, 0.3, 0);
    lvGroup.add(core1);
    var core0 = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.16, 0.56), m.blueAccent.clone());
    core0.position.set(0.36, 0.3, 0);
    lvGroup.add(core0);
    var halo = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.024, 12, 48), m.tealGlow);
    halo.rotation.x = Math.PI * 0.48;
    halo.position.set(0, 0.55, 0);
    lvGroup.add(halo);
    root.add(tagExplode(lvGroup, 0.8, 0.3, 0.15));

    // Exuvia Cursor-Tracking GLB Optical Scanner Gimbal above barrier
    var gimbalHolder = new THREE.Group();
    gimbalHolder.position.set(0.08, 1.05, -0.35);
    tagExplode(gimbalHolder, 0, 1.25, -0.3);
    root.add(gimbalHolder);

    var procGimbal = new THREE.Mesh(new THREE.OctahedronGeometry(0.24, 0), m.tealGlow);
    gimbalHolder.add(procGimbal);
    loadGlbNormalized("assets/models/exuvia_gimbal.glb", 0.78, function (glbModel) {
      procGimbal.visible = false;
      gimbalHolder.add(glbModel);
    });

    // Packet Orbs bridging RS-485 & WebSocket
    var packets = [];
    for (var pi = 0; pi < 6; pi += 1) {
      var pk = new THREE.Mesh(new THREE.SphereGeometry(0.048, 10, 8), m.tealGlow);
      root.add(pk);
      packets.push({ mesh: pk, off: pi / 6 });
    }

    return {
      scene: base.scene,
      root: root,
      defaultCam: { yaw: -0.42, pitch: 0.36, dist: 5.5, ty: 0.05 },
      update: function (t, st, exp, px, py) {
        applyExplode(root, exp);
        var mode = st.mode || "normal";
        var isTrip = mode === "trip" || mode === "estop";
        var isInrush = mode === "inrush" || mode === "fault";
        var speed = isTrip ? 0 : (isInrush ? 2.6 : 1.0);

        shaft.rotation.x = isTrip ? 0 : t * 4.5 * speed;
        halo.rotation.z = t * 0.85;
        plunger.position.y = isTrip ? 0.34 : 0.22;
        plunger.material.color.setHex(isTrip ? 0xfda4af : (isInrush ? 0xfde68a : 0x5eead4));
        plunger.material.emissive.setHex(isTrip ? 0xe11d48 : (isInrush ? 0xd97706 : 0x14b8a6));
        core1.material.color.setHex(isTrip ? 0xfda4af : (isInrush ? 0xfde68a : 0x5eead4));
        core1.material.emissive.setHex(isTrip ? 0xe11d48 : (isInrush ? 0xd97706 : 0x14b8a6));
        optoWall.material.color.setHex(isTrip ? 0xfda4af : 0x5eead4);

        ctMeshes.forEach(function (tm) {
          tm.material.emissive.setHex(isTrip ? 0x991b1b : (isInrush ? 0x92400e : 0x000000));
          tm.material.emissiveIntensity = isTrip ? 0.85 : (isInrush ? 0.55 : 0);
        });
        ctOrbs.forEach(function (co) {
          co.mesh.visible = !isTrip;
          var u = (t * 0.75 * speed + co.phase) % 1;
          co.mesh.position.z = 0.05 + u * 0.88;
          co.mesh.material.color.setHex(isInrush ? 0xfde68a : 0x5eead4);
        });
        packets.forEach(function (p) {
          var u = (t * 0.65 + p.off) % 1;
          p.mesh.position.set(-0.45 + u * 1.9, 0.25 + Math.sin(u * Math.PI) * 0.25, 0.35 - u * 0.45);
        });

        gimbalHolder.rotation.y = px * 0.95;
        gimbalHolder.rotation.x = py * 0.55;
      },
      labels: function (st, isId) {
        var m0 = st.mode || "normal";
        return [
          { pos: [-1.55, 0.65, -0.35], text: m0 === "trip" ? "29.49 A TRIP!" : (m0 === "inrush" ? "6x DOL INRUSH (7.0 s)" : "15 kW · 25.64 A"), col: m0 === "trip" ? "#FDA4AF" : (m0 === "inrush" ? "#FDE68A" : "#5EEAD4") },
          { pos: [0.08, 0.82, 0.5], text: "EL817 5 kV", col: "#5EEAD4" },
          { pos: [1.3, 0.55, -0.1], text: isId ? "CORE 1 (500 ms) · CORE 0 (<10 ms)" : "CORE 1 (500 ms) · CORE 0 (<10 ms)", col: "#93C5FD" },
        ];
      },
    };
  }

  /* 2. Kerja Praktik PT PLN ULP Kartasura - 20 kV Distribution Pole + Ceramic Shed Insulators + PDKB Live-Line Truck */
  function buildPlnPdkbScene() {
    var THREE = window.OBP_THREE.THREE;
    var m = sharedMats;
    var base = makeBaseScene(0x0b1017);
    var root = new THREE.Group();
    base.scene.add(root);
    root.add(new THREE.GridHelper(7.0, 14, 0x3b2f1c, 0x161d26)).position.y = -1.05;

    // Concrete 20 kV tapered pole + steel crossarm + angled braces
    var pole = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 2.35, 16), m.concrete);
    pole.position.set(0, 0.12, 0);
    root.add(pole);

    var xarmGrp = new THREE.Group();
    xarmGrp.position.set(0, 1.02, 0);
    xarmGrp.add(new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.09, 0.12), m.brushedSteel));
    [-0.55, 0.55].forEach(function (bx) {
      var brace = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.04, 0.04), m.brushedSteel);
      brace.position.set(bx * 0.55, -0.22, 0);
      brace.rotation.z = bx > 0 ? 0.65 : -0.65;
      xarmGrp.add(brace);
    });
    // 3 multi-shed ceramic 20 kV pin insulators + conductors
    var wireMeshes = [];
    var pulseOrbs = [];
    [-0.88, 0, 0.88].forEach(function (ix, idx) {
      for (var sh = 0; sh < 3; sh += 1) {
        var shed = new THREE.Mesh(new THREE.CylinderGeometry(0.07 + sh * 0.025, 0.11 + sh * 0.02, 0.06, 16), m.ceramic);
        shed.position.set(ix, 0.09 + sh * 0.07, 0);
        xarmGrp.add(shed);
      }
      var wire = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 4.2, 8), m.amberGlow.clone());
      wire.rotation.x = Math.PI * 0.5;
      wire.position.set(ix, 0.31, 0);
      xarmGrp.add(wire);
      wireMeshes.push(wire);

      var orb = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), m.amberGlow.clone());
      orb.position.set(ix, 0.31, -1.8);
      xarmGrp.add(orb);
      pulseOrbs.push({ mesh: orb, phase: idx * 0.33 });
    });
    root.add(tagExplode(xarmGrp, 0, 0.72, 0));

    // PDKB Insulated Boom Truck & Live-Line Crew Bucket
    var pdkbGrp = new THREE.Group();
    pdkbGrp.position.set(1.25, -0.78, 0.85);
    pdkbGrp.add(new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.42, 0.62), m.whitePaint));
    var cab = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.48, 0.58), m.safetyYellow);
    cab.position.set(-0.42, 0.08, 0);
    pdkbGrp.add(cab);
    var boom = new THREE.Mesh(new THREE.BoxGeometry(0.09, 1.85, 0.09), m.safetyYellow);
    boom.position.set(-0.22, 0.95, -0.25);
    boom.rotation.z = 0.46;
    boom.rotation.x = -0.25;
    pdkbGrp.add(boom);
    var bucket = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.32, 0.32), m.safetyYellow);
    bucket.position.set(-0.68, 1.72, -0.48);
    pdkbGrp.add(bucket);
    root.add(tagExplode(pdkbGrp, 0.85, 0.15, 0.65));

    // PMT / LBS / DS Switchgear Cubicles
    var cubGrp = new THREE.Group();
    cubGrp.position.set(-1.3, -0.62, -0.45);
    cubGrp.add(new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.82, 0.52), m.castIron));
    var pmtLed = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.08, 0.06), m.tealGlow.clone());
    pmtLed.position.set(0, 0.25, 0.27);
    cubGrp.add(pmtLed);
    root.add(tagExplode(cubGrp, -0.8, 0.1, -0.4));

    return {
      scene: base.scene,
      root: root,
      defaultCam: { yaw: -0.52, pitch: 0.34, dist: 5.4, ty: 0.22 },
      update: function (t, st, exp) {
        applyExplode(root, exp);
        var outage = st.mode === "outage";
        pdkbGrp.visible = !outage;
        bucket.position.x = -0.68 + Math.sin(t * 1.1) * 0.06;
        pmtLed.material.color.setHex(outage ? 0xfda4af : 0x5eead4);
        pmtLed.material.emissive.setHex(outage ? 0xe11d48 : 0x14b8a6);
        wireMeshes.forEach(function (w) {
          w.material.color.setHex(outage ? 0x64748b : 0xfde68a);
          w.material.emissive.setHex(outage ? 0x4c0519 : 0xd97706);
        });
        pulseOrbs.forEach(function (po) {
          po.mesh.visible = !outage;
          var u = (t * 0.65 + po.phase) % 1;
          po.mesh.position.z = -2.0 + u * 4.0;
        });
      },
      labels: function (st, isId) {
        var out = st.mode === "outage";
        return [
          { pos: [0, 1.65, 0], text: out ? (isId ? "TANPA PDKB: PADAM" : "NO PDKB: OUTAGE") : "20 kV PDKB LIVE · 347 JOBS · 0 K3", col: out ? "#FDA4AF" : "#FDE68A" },
          { pos: [-1.3, 0.05, -0.45], text: out ? "PMT OPEN" : "PMT / LBS CLOSED", col: out ? "#FDA4AF" : "#5EEAD4" },
        ];
      },
    };
  }

  /* 3. KKN UII Angkatan 70 - RTH Cingkrang 6 x 100 Wp Solar PV Street Lighting (3 Zones, 24h LDR Cycle) */
  function buildKknCingkrangScene() {
    var THREE = window.OBP_THREE.THREE;
    var m = sharedMats;
    var base = makeBaseScene(0x091019);
    var root = new THREE.Group();
    base.scene.add(root);

    var solarTex = makeSolarTexture();
    var pvMat = new THREE.MeshPhysicalMaterial({ map: solarTex, metalness: 0.45, roughness: 0.18, clearcoat: 0.75 });

    // Terrain base + 3 documented zones: Panggung (Stage), Taman (Garden), Parkir (Parking)
    var ground = new THREE.Mesh(new THREE.BoxGeometry(5.2, 0.16, 4.2), m.darkChassis);
    ground.position.set(0, -0.96, 0);
    root.add(ground);

    var stageZone = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.24, 1.15), m.castIron);
    stageZone.position.set(-1.35, -0.78, -1.15);
    root.add(tagExplode(stageZone, -0.45, 0.15, -0.45));

    var gardenZone = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.12, 1.65), m.grassPark);
    gardenZone.position.set(1.15, -0.84, -0.35);
    root.add(tagExplode(gardenZone, 0.45, 0.1, -0.25));

    var parkZone = new THREE.Mesh(new THREE.BoxGeometry(3.8, 0.08, 1.05), m.asphalt);
    parkZone.position.set(-0.15, -0.86, 1.25);
    root.add(tagExplode(parkZone, 0, 0.05, 0.55));

    // 6 Commissioned Poles (Lampu 1 - 6): 100 Wp Panel + LiFePO4 Box + 128-LED + Volumetric Light Cone
    var coords = [[-1.85, -1.05], [-0.72, -1.35], [0.72, -0.75], [1.75, 0.05], [-1.15, 1.15], [1.05, 1.22]];
    var cones = [];
    var leds = [];
    var poleGrp = new THREE.Group();
    var coneMat = new THREE.MeshBasicMaterial({ color: 0xfde68a, transparent: true, opacity: 0.18, depthWrite: false });

    coords.forEach(function (c, i) {
      var pg = new THREE.Group();
      pg.position.set(c[0], -0.86, c[1]);
      var post = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.042, 1.48, 10), m.brushedSteel);
      post.position.y = 0.74;
      pg.add(post);

      var panel = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.035, 0.34), pvMat);
      panel.position.set(0, 1.52, 0);
      panel.rotation.x = 0.36;
      pg.add(panel);

      var arm = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.03, 0.04), m.brushedSteel);
      arm.position.set(0.13, 1.32, 0);
      pg.add(arm);

      var led = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.045, 0.1), m.amberGlow.clone());
      led.position.set(0.24, 1.29, 0);
      pg.add(led);
      leds.push(led);

      var batt = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.18, 0.1), m.pcbGreen);
      batt.position.set(0, 0.42, 0.07);
      pg.add(batt);

      var cone = new THREE.Mesh(new THREE.ConeGeometry(0.55, 1.28, 18, 1, true), coneMat);
      cone.position.set(0.24, 0.64, 0);
      pg.add(cone);
      cones.push(cone);

      tagExplode(pg, c[0] * 0.25, 0.55 + (i % 2) * 0.2, c[1] * 0.25);
      poleGrp.add(pg);
    });
    root.add(poleGrp);

    // Orbiting Sun / Moon Indicator
    var sunMesh = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), m.amberGlow.clone());
    root.add(sunMesh);

    return {
      scene: base.scene,
      root: root,
      defaultCam: { yaw: -0.58, pitch: 0.48, dist: 6.2, ty: -0.1 },
      update: function (t, st, exp) {
        applyExplode(root, exp);
        var night = st.mode !== "day";
        var hr = st.hour != null ? Number(st.hour) : (night ? 21 : 12);
        var isNightNow = hr < 6 || hr >= 18;
        var sunAng = ((hr - 6) / 12) * Math.PI;
        sunMesh.position.set(Math.cos(sunAng) * 2.6, Math.sin(sunAng) * 1.9 + 0.35, -1.6);
        sunMesh.visible = !isNightNow;
        base.key.intensity = isNightNow ? 0.55 : 2.35;
        base.scene.background.setHex(isNightNow ? 0x070d16 : 0x102032);
        cones.forEach(function (cn) { cn.visible = isNightNow; });
        leds.forEach(function (ld) {
          ld.material.emissiveIntensity = isNightNow ? 1.4 : 0.05;
          ld.material.color.setHex(isNightNow ? 0xfef08a : 0x94a3b8);
        });
      },
      labels: function (st, isId) {
        var hr = st.hour != null ? Number(st.hour) : (st.mode === "day" ? 12 : 21);
        var night = hr < 6 || hr >= 18;
        return [
          { pos: [-1.35, -0.35, -1.15], text: isId ? "PANGGUNG" : "STAGE", col: "#CBD5E1" },
          { pos: [1.15, -0.35, -0.35], text: isId ? "TAMAN" : "GARDEN", col: "#86EFAC" },
          { pos: [-0.15, -0.4, 1.25], text: isId ? "PARKIR" : "PARKING", col: "#93C5FD" },
          { pos: [0, 1.45, 0], text: night ? "RTH CINGKRANG · LDR ON (6x100 Wp · -87.6%)" : "RTH CINGKRANG · LiFePO4 CHARGE", col: night ? "#FDE68A" : "#5EEAD4" },
        ];
      },
    };
  }

  /* 4. UII Automation Lab - Siemens S7-1200 CPU 1214C Automated Filling & Heating PLC */
  function buildPlcS71200Scene() {
    var THREE = window.OBP_THREE.THREE;
    var m = sharedMats;
    var base = makeBaseScene(0x0b1017);
    var root = new THREE.Group();
    base.scene.add(root);
    root.add(new THREE.GridHelper(7.0, 14, 0x1c3147, 0x131d28)).position.y = -1.0;

    // Siemens S7-1200 CPU 1214C DIN Rack
    var plcGrp = new THREE.Group();
    plcGrp.position.set(-1.35, 0.25, -1.05);
    plcGrp.add(new THREE.Mesh(new THREE.BoxGeometry(1.75, 0.96, 0.42), m.castIron));
    var plcLeds = [];
    for (var li = 0; li < 5; li += 1) {
      var led = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.06), m.tealGlow.clone());
      led.position.set(-0.56 + li * 0.28, 0.24, 0.23);
      plcGrp.add(led);
      plcLeds.push(led);
    }
    root.add(tagExplode(plcGrp, -0.55, 0.65, -0.6));

    // Conveyor frame & belt + photoelectric laser %I0.2
    var convGrp = new THREE.Group();
    convGrp.position.set(0, -0.68, 0.35);
    convGrp.add(new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.34, 0.95), m.darkChassis));
    var laser = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 1.05, 8), m.amberGlow.clone());
    laser.rotation.x = Math.PI * 0.5;
    laser.position.set(0, 0.36, 0);
    convGrp.add(laser);
    root.add(tagExplode(convGrp, 0, -0.35, 0.45));

    // Heated Tank (<63 C) + Filling Nozzle %Q0.1 + Fluid Stream
    var tankGrp = new THREE.Group();
    tankGrp.position.set(1.05, 0.32, -0.82);
    tankGrp.add(new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 1.15, 22), m.brushedSteel));
    var heaterBand = new THREE.Mesh(new THREE.CylinderGeometry(0.47, 0.47, 0.22, 22), m.amberGlow);
    heaterBand.position.y = -0.22;
    tankGrp.add(heaterBand);
    root.add(tagExplode(tankGrp, 0.75, 0.55, -0.45));

    var nozzle = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.06, 0.52, 14), m.brushedSteel);
    nozzle.position.set(0, 0.55, 0.35);
    root.add(tagExplode(nozzle, 0, 0.75, 0.25));

    var stream = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.72, 10), m.blueAccent);
    stream.position.set(0, -0.02, 0.35);
    root.add(stream);

    // Physical Glass Bottle moving on conveyor
    var bottle = new THREE.Group();
    var bBody = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.17, 0.48, 18), m.glassBottle);
    var bNeck = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.14, 0.14, 16), m.glassBottle);
    bNeck.position.y = 0.3;
    var bFill = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.14, 0.38, 16), m.blueAccent);
    bFill.position.y = -0.04;
    bottle.add(bBody, bNeck, bFill);
    bottle.position.set(-1.6, -0.26, 0.35);
    root.add(bottle);

    return {
      scene: base.scene,
      root: root,
      defaultCam: { yaw: -0.46, pitch: 0.38, dist: 5.5, ty: 0.08 },
      update: function (t, st, exp) {
        applyExplode(root, exp);
        var estop = st.mode === "estop";
        var cyc = estop ? 0.48 : (t * 0.24) % 1;
        var atSensor = cyc > 0.35 && cyc < 0.68;
        var filling = !estop && atSensor;
        var bx = cyc < 0.35 ? (-1.75 + (cyc / 0.35) * 1.75) : (cyc < 0.68 ? 0 : ((cyc - 0.68) / 0.32) * 1.85);
        bottle.position.x = bx;
        var fillPct = cyc < 0.35 ? 0.12 : (cyc < 0.68 ? (0.12 + ((cyc - 0.35) / 0.33) * 0.88) : 1.0);
        bFill.scale.y = fillPct;
        bFill.position.y = -0.22 + fillPct * 0.19;
        stream.visible = filling;
        laser.material.color.setHex(atSensor ? 0xfde68a : 0x5eead4);

        // LED indicators: I0.1 E-Stop, I0.2 Sensor, Q0.0 Conv, Q0.1 Fill, Q0.4 Heater
        plcLeds[0].material.color.setHex(estop ? 0xfda4af : 0x5eead4);
        plcLeds[0].material.emissive.setHex(estop ? 0xe11d48 : 0x14b8a6);
        plcLeds[1].material.emissiveIntensity = atSensor ? 1.2 : 0.05;
        plcLeds[2].material.emissiveIntensity = (!estop && !filling) ? 1.1 : 0.05;
        plcLeds[3].material.emissiveIntensity = filling ? 1.3 : 0.05;
        plcLeds[4].material.emissiveIntensity = !estop ? 0.9 : 0.05;
      },
      labels: function (st, isId) {
        var es = st.mode === "estop";
        return [
          { pos: [-1.35, 0.98, -1.05], text: es ? "%I0.1 NC E-STOP TRIP!" : "SIEMENS S7-1200 CPU 1214C", col: es ? "#FDA4AF" : "#5EEAD4" },
          { pos: [0, 1.02, 0.35], text: es ? (isId ? "SEMUA OUTPUT MATI AMAN" : "FAIL-SAFE HALT") : "I0.2 OPT · Q0.1 5 s · Q0.4 <63 C", col: es ? "#FDA4AF" : "#93C5FD" },
        ];
      },
    };
  }

  /* 5. PT INKA EDC Clean-Room - 6-Division Cost Governance & SHA-256 Crystal Vault */
  function buildEnterpriseShaScene() {
    var THREE = window.OBP_THREE.THREE;
    var m = sharedMats;
    var base = makeBaseScene(0x0b1017);
    var root = new THREE.Group();
    base.scene.add(root);
    root.add(new THREE.GridHelper(6.8, 14, 0x1b334f, 0x121c29)).position.y = -1.0;

    var towers = [];
    var packets = [];
    for (var i = 0; i < 6; i += 1) {
      var a = (i / 6) * Math.PI * 2;
      var px = Math.cos(a) * 1.65, pz = Math.sin(a) * 1.45;
      var tw = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.95, 0.52), m.blueAccent.clone());
      tw.position.set(px, -0.45, pz);
      tagExplode(tw, Math.cos(a) * 0.9, 0.25, Math.sin(a) * 0.9);
      root.add(tw);
      towers.push(tw);

      var pk = new THREE.Mesh(new THREE.SphereGeometry(0.065, 10, 8), m.amberGlow.clone());
      root.add(pk);
      packets.push({ mesh: pk, x: px, z: pz, idx: i });
    }

    var vault = new THREE.Mesh(new THREE.OctahedronGeometry(0.58, 0), m.tealGlow);
    vault.position.set(0, 0.22, 0);
    root.add(tagExplode(vault, 0, 0.85, 0));

    var ring1 = new THREE.Mesh(new THREE.TorusGeometry(1.18, 0.03, 12, 48), m.tealGlow);
    ring1.rotation.x = Math.PI * 0.45;
    ring1.position.y = 0.22;
    root.add(tagExplode(ring1, 0, 0.45, 0));

    return {
      scene: base.scene,
      root: root,
      defaultCam: { yaw: -0.45, pitch: 0.44, dist: 5.6, ty: 0.05 },
      update: function (t, st, exp) {
        applyExplode(root, exp);
        var etag = st.mode === "etag";
        var hi = Math.floor(t * 1.5) % 6;
        vault.rotation.y = t * (etag ? 1.8 : 0.75);
        vault.rotation.x = Math.sin(t * 0.9) * 0.22;
        ring1.rotation.z = -t * (etag ? 1.6 : 0.6);
        towers.forEach(function (tw, idx) {
          var active = idx === hi || etag;
          tw.material.color.setHex(active ? 0x5eead4 : 0x3b82f6);
          tw.material.emissiveIntensity = active ? 0.85 : 0.25;
        });
        packets.forEach(function (p) {
          var u = (t * (etag ? 1.6 : 0.85) + p.idx / 6) % 1;
          p.mesh.position.set(p.x * (1 - u), -0.05 + Math.sin(u * Math.PI) * 0.45, p.z * (1 - u));
          p.mesh.material.color.setHex(etag ? 0x5eead4 : 0xfde68a);
        });
      },
      labels: function (st) {
        var et = st.mode === "etag";
        return [
          { pos: [0, 1.18, 0], text: et ? "HTTP 304 ETag (-85% PAYLOAD)" : "6 DIVISIONS · ISO 37001 22-ROLE SoD", col: et ? "#5EEAD4" : "#FDE68A" },
          { pos: [0, -0.78, 1.5], text: "SHA-256 SEAL · 394 TESTS · 6,255 ASSERTS", col: "#93C5FD" },
        ];
      },
    };
  }

  /* 6. UII Final Thesis - 2.2 m Off-Grid Solar 4G LTE/NB-IoT Paddy Telemetry & On-Device Naive Bayes */
  function buildThesisPaddyScene() {
    var THREE = window.OBP_THREE.THREE;
    var m = sharedMats;
    var base = makeBaseScene(0x091117);
    var root = new THREE.Group();
    base.scene.add(root);

    var solarTex = makeSolarTexture();
    var pvMat = new THREE.MeshPhysicalMaterial({ map: solarTex, metalness: 0.45, roughness: 0.18, clearcoat: 0.75 });

    // Paddy soil bed
    var soil = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.22, 3.2), m.grassPark);
    soil.position.set(0, -0.95, 0);
    root.add(soil);

    // 2.2 m Galvanized Pole
    var pole = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.065, 2.25, 14), m.brushedSteel);
    pole.position.set(-0.3, 0.15, -0.15);
    root.add(pole);

    // 20x30x40 cm Outdoor IP Enclosure + Internal Electronics (visible on Explode!)
    var ipBox = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.74, 0.4), m.whitePaint);
    ipBox.position.set(-0.3, 0.08, 0.08);
    root.add(tagExplode(ipBox, -0.65, 0.05, 0.55));

    var pcbCore = new THREE.Group();
    pcbCore.position.set(-0.3, 0.08, 0.05);
    pcbCore.add(new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.24, 0.12), m.pcbGreen));
    var sla = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.24, 0.22), m.darkChassis);
    sla.position.y = -0.22;
    pcbCore.add(sla);
    root.add(tagExplode(pcbCore, 0.45, 0.05, 0.35));

    // Tilted Solar Array
    var panel = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.05, 0.75), pvMat);
    panel.position.set(-0.3, 1.32, -0.15);
    panel.rotation.x = 0.42;
    root.add(tagExplode(panel, 0, 0.65, -0.2));

    // 4G LTE / NB-IoT Antenna + Pulsing RF Rings
    var ant = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.85, 8), m.tealGlow);
    ant.position.set(0.05, 1.45, 0.05);
    root.add(ant);
    var rings = [];
    for (var ri = 0; ri < 3; ri += 1) {
      var rg = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.018, 8, 32), m.blueAccent.clone());
      rg.rotation.x = Math.PI * 0.5;
      rg.position.set(0.05, 1.72, 0.05);
      root.add(rg);
      rings.push({ mesh: rg, off: ri / 3 });
    }

    // Soil Probes (FC-28 Moisture 93.34% & TCS3200 RGB Naive Bayes)
    var probe = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.34, 0.26), m.tealGlow.clone());
    probe.position.set(1.05, -0.72, 0.45);
    root.add(tagExplode(probe, 0.55, 0.35, 0.35));

    return {
      scene: base.scene,
      root: root,
      defaultCam: { yaw: -0.45, pitch: 0.34, dist: 5.4, ty: 0.28 },
      update: function (t, st, exp) {
        applyExplode(root, exp);
        var scan = st.mode === "scan";
        rings.forEach(function (r) {
          var u = (t * 0.75 + r.off) % 1;
          r.mesh.scale.setScalar(0.35 + u * 2.4);
          r.mesh.material.opacity = 1 - u;
          r.mesh.material.transparent = true;
        });
        probe.material.color.setHex(scan ? 0xfde68a : 0x5eead4);
        probe.material.emissive.setHex(scan ? 0xd97706 : 0x14b8a6);
      },
      labels: function (st, isId) {
        var sc = st.mode === "scan";
        return [
          { pos: [-0.2, 1.88, 0], text: "SIM7000E 4G LTE / NB-IoT · 12V 7Ah", col: "#93C5FD" },
          { pos: [1.05, -0.25, 0.45], text: sc ? (isId ? "NAIVE BAYES: SUBUR (93,34%)" : "NAIVE BAYES: FERTILE (93.34%)") : "FC-28 (93.34%, n=50) · TCS3200", col: "#FDE68A" },
        ];
      },
    };
  }

  /* 7. Interactive 3D Java Career & Field Map (#about) - UII, PT PLN Kartasura, KKN RTH Cingkrang, PT INKA Madiun */
  var JAVA_PINS = [
    { key: "uii", name: "UII Yogyakarta", x: -1.15, z: -0.15, col: 0x60a5fa, cam: { yaw: -0.35, pitch: 0.55, dist: 4.4, tx: -1.0, ty: 0.1, tz: -0.1 } },
    { key: "pln", name: "PT PLN ULP Kartasura", x: -0.15, z: -0.42, col: 0xfde68a, cam: { yaw: -0.1, pitch: 0.52, dist: 4.3, tx: -0.15, ty: 0.1, tz: -0.35 } },
    { key: "kkn", name: "KKN RTH Cingkrang", x: -0.55, z: 0.75, col: 0x34d399, cam: { yaw: 0.25, pitch: 0.52, dist: 4.4, tx: -0.5, ty: 0.1, tz: 0.65 } },
    { key: "inka", name: "PT INKA EDC Madiun", x: 1.45, z: -0.1, col: 0x5eead4, cam: { yaw: 0.52, pitch: 0.48, dist: 4.4, tx: 1.35, ty: 0.15, tz: -0.1 } },
  ];

  function buildJavaCareerMapScene() {
    var THREE = window.OBP_THREE.THREE;
    var m = sharedMats;
    var base = makeBaseScene(0x090f17);
    var root = new THREE.Group();
    base.scene.add(root);
    root.add(new THREE.GridHelper(7.4, 16, 0x1b3446, 0x111e2a)).position.y = -0.65;

    // Stylized extruded Central-East Java relief slab
    var island = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.22, 1.95), m.darkChassis);
    island.position.set(0.1, -0.45, 0.08);
    root.add(island);
    var ridge = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.48, 6), m.castIron);
    ridge.position.set(-0.65, -0.12, -0.55);
    root.add(ridge);

    var pinObjs = [];
    JAVA_PINS.forEach(function (p) {
      var pg = new THREE.Group();
      pg.position.set(p.x, -0.34, p.z);
      var stem = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.65, 10), m.brushedSteel);
      stem.position.y = 0.32;
      pg.add(stem);
      var beacon = new THREE.Mesh(new THREE.OctahedronGeometry(0.18, 0), new THREE.MeshStandardMaterial({ color: p.col, emissive: p.col, emissiveIntensity: 0.75, metalness: 0.4, roughness: 0.2 }));
      beacon.position.y = 0.75;
      pg.add(beacon);
      var ring = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.018, 8, 28), new THREE.MeshBasicMaterial({ color: p.col }));
      ring.rotation.x = Math.PI * 0.5;
      ring.position.y = 0.04;
      pg.add(ring);
      root.add(pg);
      pinObjs.push({ key: p.key, beacon: beacon, ring: ring });
    });

    // Parabolic Career Arc Orbs connecting UII -> PLN -> KKN -> INKA
    var arcs = [[0, 1], [1, 2], [2, 3], [0, 3]];
    var arcOrbs = [];
    arcs.forEach(function (pair, idx) {
      var a = JAVA_PINS[pair[0]], b = JAVA_PINS[pair[1]];
      var pts = [];
      for (var s = 0; s <= 18; s += 1) {
        var u = s / 18;
        pts.push(new THREE.Vector3(a.x + (b.x - a.x) * u, -0.1 + Math.sin(u * Math.PI) * 0.72, a.z + (b.z - a.z) * u));
      }
      var curveGeo = new THREE.BufferGeometry().setFromPoints(pts);
      root.add(new THREE.Line(curveGeo, new THREE.LineBasicMaterial({ color: 0x5eead4, transparent: true, opacity: 0.6 })));
      var orb = new THREE.Mesh(new THREE.SphereGeometry(0.055, 10, 8), m.tealGlow);
      root.add(orb);
      arcOrbs.push({ mesh: orb, a: a, b: b, off: idx * 0.25 });
    });

    return {
      scene: base.scene,
      root: root,
      defaultCam: { yaw: -0.18, pitch: 0.56, dist: 5.6, ty: 0.05 },
      update: function (t, st) {
        var focus = st.activePin || "inka";
        pinObjs.forEach(function (po) {
          var isHi = po.key === focus;
          po.beacon.rotation.y = t * (isHi ? 2.2 : 0.8);
          po.beacon.scale.setScalar(isHi ? 1.32 : 0.92);
          po.ring.scale.setScalar(isHi ? 1.25 + Math.sin(t * 3) * 0.14 : 0.9);
        });
        arcOrbs.forEach(function (ao) {
          var u = (t * 0.42 + ao.off) % 1;
          ao.mesh.position.set(ao.a.x + (ao.b.x - ao.a.x) * u, -0.1 + Math.sin(u * Math.PI) * 0.72, ao.a.z + (ao.b.z - ao.a.z) * u);
        });
      },
      labels: function () {
        return JAVA_PINS.map(function (p) {
          return { pos: [p.x, 0.75, p.z], text: p.name, col: "#" + p.col.toString(16).padStart(6, "0") };
        });
      },
    };
  }

  /* 8. 5 Unique Domain Mini-3D Previews on Interactive Apps Launcher */
  function buildAppPreviewScene(kind) {
    var THREE = window.OBP_THREE.THREE;
    var m = sharedMats;
    var base = makeBaseScene(0x0c131c);
    var root = new THREE.Group();
    base.scene.add(root);

    var spinGroup = new THREE.Group();
    root.add(spinGroup);

    if (kind === "scada") {
      spinGroup.add(new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.35, 0.75), m.castIron));
      var bar = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.14, 0.1), m.tealGlow);
      bar.position.set(0, 0.35, 0.4);
      spinGroup.add(bar);
    } else if (kind === "plc") {
      spinGroup.add(new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.85, 0.45), m.castIron));
      [-0.4, 0, 0.4].forEach(function (x) {
        var d = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.18, 0.08), m.amberGlow);
        d.position.set(x, 0.18, 0.25);
        spinGroup.add(d);
      });
    } else if (kind === "design") {
      spinGroup.add(new THREE.Mesh(new THREE.OctahedronGeometry(0.72, 0), m.tealGlow));
      var rg = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.04, 12, 36), m.blueAccent);
      rg.rotation.x = Math.PI * 0.42;
      spinGroup.add(rg);
    } else if (kind === "api") {
      spinGroup.add(new THREE.Mesh(new THREE.TorusKnotGeometry(0.52, 0.14, 48, 10), m.blueAccent));
    } else {
      var st = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 1.05, 18), m.copper);
      st.rotation.z = Math.PI * 0.5;
      spinGroup.add(st);
      var sh = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 1.55, 12), m.brushedSteel);
      sh.rotation.z = Math.PI * 0.5;
      spinGroup.add(sh);
    }

    return {
      scene: base.scene,
      root: root,
      defaultCam: { yaw: -0.4, pitch: 0.32, dist: 3.1, ty: 0 },
      update: function (t) {
        spinGroup.rotation.y = t * 0.85;
        spinGroup.rotation.x = Math.sin(t * 0.6) * 0.15;
      },
      labels: function () { return []; },
    };
  }

  var BUILDERS = {
    "pbr-motor-inka": buildMotorInkaScene,
    "pbr-pln-pdkb": buildPlnPdkbScene,
    "pbr-kkn-cingkrang": buildKknCingkrangScene,
    "pbr-plc-s71200": buildPlcS71200Scene,
    "pbr-enterprise-sha256": buildEnterpriseShaScene,
    "pbr-thesis-paddy": buildThesisPaddyScene,
    "pbr-java-career-map": buildJavaCareerMapScene,
    "pbr-app-preview": buildAppPreviewScene,
  };

  function drawCallouts(ctx, w, h, camera, labels) {
    if (!labels || !labels.length) return;
    var THREE = window.OBP_THREE.THREE;
    ctx.save();
    ctx.font = "600 11px ui-monospace, SFMono-Regular, Menlo, monospace";
    for (var i = 0; i < labels.length; i += 1) {
      var lb = labels[i];
      var v = new THREE.Vector3(lb.pos[0], lb.pos[1], lb.pos[2]).project(camera);
      if (v.z > 1) continue;
      var sx = Math.max(72, Math.min(w - 72, (v.x * 0.5 + 0.5) * w));
      var sy = Math.max(20, Math.min(h - 14, (-v.y * 0.5 + 0.5) * h));
      var tw = ctx.measureText(lb.text).width + 12;
      ctx.fillStyle = "rgba(11, 15, 20, 0.86)";
      ctx.fillRect(sx - tw * 0.5, sy - 11, tw, 17);
      ctx.strokeStyle = lb.col || "#5EEAD4";
      ctx.lineWidth = 1;
      ctx.strokeRect(sx - tw * 0.5, sy - 11, tw, 17);
      ctx.fillStyle = lb.col || "#5EEAD4";
      ctx.textAlign = "center";
      ctx.fillText(lb.text, sx, sy + 1);
    }
    ctx.restore();
  }

  function renderSlot(slot, tSec) {
    if (!slot.visible || !sharedRenderer || !slot.ctx2d || isEco()) return;
    var parent = slot.canvas.parentElement;
    if (!parent) return;
    var cw = parent.clientWidth || 320;
    var ch = parent.clientHeight || 220;
    if (cw < 20 || ch < 20) return;

    var dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    var tw = Math.min(960, Math.round(cw * dpr));
    var th = Math.min(540, Math.round(ch * dpr));
    if (slot.canvas.width !== tw || slot.canvas.height !== th) {
      slot.canvas.width = tw;
      slot.canvas.height = th;
    }

    slot.explode += (slot.targetExplode - slot.explode) * 0.14;
    if (!slot.dragging) {
      slot.cam.yaw += (slot.targetCam.yaw - slot.cam.yaw) * 0.08;
      slot.cam.pitch += (slot.targetCam.pitch - slot.cam.pitch) * 0.08;
      slot.cam.dist += (slot.targetCam.dist - slot.cam.dist) * 0.08;
      slot.cam.tx += ((slot.targetCam.tx || 0) - slot.cam.tx) * 0.08;
      slot.cam.ty += ((slot.targetCam.ty || 0) - slot.cam.ty) * 0.08;
      slot.cam.tz += ((slot.targetCam.tz || 0) - slot.cam.tz) * 0.08;
    }

    var tUse = isReduced() ? 0 : tSec;
    var autoYaw = (slot.dragging || isReduced()) ? 0 : Math.sin(tUse * 0.32 + slot.seed) * 0.12 + (scrollNorm - 0.5) * 0.14;
    var yaw = slot.cam.yaw + autoYaw;
    var pitch = Math.max(0.08, Math.min(1.25, slot.cam.pitch));
    var d = slot.cam.dist;

    slot.camera.aspect = tw / Math.max(1, th);
    slot.camera.position.set(
      slot.cam.tx + d * Math.cos(pitch) * Math.sin(yaw),
      slot.cam.ty + d * Math.sin(pitch),
      slot.cam.tz + d * Math.cos(pitch) * Math.cos(yaw)
    );
    slot.camera.lookAt(slot.cam.tx, slot.cam.ty, slot.cam.tz);
    slot.camera.updateProjectionMatrix();

    slot.built.update(tUse, slot.state, slot.explode, globalPointerX, globalPointerY);

    sharedRenderer.setSize(tw, th, false);
    sharedRenderer.render(slot.built.scene, slot.camera);

    slot.ctx2d.clearRect(0, 0, tw, th);
    slot.ctx2d.drawImage(sharedRenderer.domElement, 0, 0, tw, th);

    var lbs = slot.built.labels ? slot.built.labels(slot.state, lang() === "id") : [];
    drawCallouts(slot.ctx2d, tw, th, slot.camera, lbs);
    renderedFrames += 1;
  }

  function loop(nowMs) {
    rafId = null;
    if (document.hidden || isEco()) return;
    var tSec = (nowMs || 0) / 1000;
    var anyVis = false;
    for (var i = 0; i < slots.length; i += 1) {
      if (slots[i].visible) {
        anyVis = true;
        renderSlot(slots[i], tSec);
      }
    }
    if (anyVis && !isReduced()) rafId = window.requestAnimationFrame(loop);
  }

  function kick() {
    if (document.hidden || isEco() || !sharedRenderer) return;
    if (!rafId) rafId = window.requestAnimationFrame(loop);
  }

  function mountPbrCanvases() {
    if (!initSharedThree()) return;
    var THREE = window.OBP_THREE.THREE;
    var nodes = document.querySelectorAll("canvas[data-pbr-scene]");
    nodes.forEach(function (canvas, idx) {
      if (canvas.dataset.pbrBound) return;
      canvas.dataset.pbrBound = "1";
      var kind = canvas.getAttribute("data-pbr-scene");
      var param = canvas.getAttribute("data-pbr-param") || "";
      var fn = BUILDERS[kind];
      if (!fn) return;
      var built = fn(param);
      var dc = built.defaultCam || { yaw: -0.45, pitch: 0.38, dist: 5.4, ty: 0 };
      var slot = {
        id: canvas.id || ("pbr-" + idx),
        canvas: canvas,
        ctx2d: canvas.getContext("2d"),
        kind: kind,
        built: built,
        camera: new THREE.PerspectiveCamera(40, 1.5, 0.1, 60),
        cam: { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx || 0, ty: dc.ty || 0, tz: dc.tz || 0 },
        targetCam: { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx || 0, ty: dc.ty || 0, tz: dc.tz || 0 },
        state: { mode: canvas.getAttribute("data-pbr-mode") || "normal", activePin: "inka" },
        explode: 0,
        targetExplode: 0,
        dragging: false,
        lastX: 0,
        lastY: 0,
        seed: idx * 0.9,
        visible: true,
      };

      canvas.addEventListener("pointerdown", function (ev) {
        slot.dragging = true;
        slot.lastX = ev.clientX;
        slot.lastY = ev.clientY;
      });
      window.addEventListener("pointermove", function (ev) {
        if (!slot.dragging) return;
        slot.cam.yaw -= (ev.clientX - slot.lastX) * 0.008;
        slot.cam.pitch = Math.max(0.08, Math.min(1.25, slot.cam.pitch + (ev.clientY - slot.lastY) * 0.006));
        slot.targetCam.yaw = slot.cam.yaw;
        slot.targetCam.pitch = slot.cam.pitch;
        slot.lastX = ev.clientX;
        slot.lastY = ev.clientY;
        renderSlot(slot, performance.now() / 1000);
      });
      window.addEventListener("pointerup", function () { slot.dragging = false; });

      if (typeof IntersectionObserver === "function") {
        var io = new IntersectionObserver(function (entries) {
          entries.forEach(function (ent) {
            slot.visible = ent.isIntersecting;
            if (slot.visible) kick();
          });
        }, { rootMargin: "160px 0px" });
        io.observe(canvas);
      }
      slots.push(slot);
    });

    // Bind PBR mode buttons, 0-100% Explode sliders, KKN 24h hour slider, Java Map pins & photo toggles
    document.querySelectorAll("[data-pbr-target][data-pbr-set-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-target");
        var md = btn.getAttribute("data-pbr-set-mode");
        slots.forEach(function (s) {
          if (s.id === tid) {
            s.state.mode = md;
            if (md === "day") s.state.hour = 12;
            if (md === "night") s.state.hour = 21;
            var card = s.canvas.closest(".studio-3d-card");
            if (card) {
              var media = card.querySelector(".studio-3d-media");
              if (media) media.classList.remove("is-photo-mode");
            }
            renderSlot(s, performance.now() / 1000);
          }
        });
        if (btn.parentElement) {
          btn.parentElement.querySelectorAll("[data-pbr-set-mode], [data-sc-photo]").forEach(function (sib) {
            sib.classList.toggle("is-active", sib === btn);
          });
        }
        kick();
      });
    });

    document.querySelectorAll("[data-pbr-explode]").forEach(function (rng) {
      rng.addEventListener("input", function () {
        var tid = rng.getAttribute("data-pbr-explode");
        var val = Number(rng.value || 0) / 100;
        var out = document.getElementById(tid + "-exp-val");
        if (out) out.textContent = Math.round(val * 100) + "%";
        slots.forEach(function (s) {
          if (s.id === tid) {
            s.targetExplode = val;
            renderSlot(s, performance.now() / 1000);
          }
        });
        kick();
      });
    });

    var kknHr = document.getElementById("kkn-solar-hour-range");
    if (kknHr) {
      kknHr.addEventListener("input", function () {
        var h = Number(kknHr.value || 21);
        var lbl = document.getElementById("kkn-solar-hour-val");
        if (lbl) lbl.textContent = String(h).padStart(2, "0") + ":00 WIB";
        slots.forEach(function (s) {
          if (s.id === "showcase-3d-kkn") {
            s.state.hour = h;
            renderSlot(s, performance.now() / 1000);
          }
        });
        kick();
      });
    }

    document.querySelectorAll("[data-java-pin]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-java-pin");
        var found = JAVA_PINS.find(function (p) { return p.key === key; });
        slots.forEach(function (s) {
          if (s.id === "java-career-3d-canvas" && found) {
            s.state.activePin = key;
            s.targetCam = { yaw: found.cam.yaw, pitch: found.cam.pitch, dist: found.cam.dist, tx: found.cam.tx, ty: found.cam.ty, tz: found.cam.tz };
            renderSlot(s, performance.now() / 1000);
          }
        });
        if (btn.parentElement) {
          btn.parentElement.querySelectorAll("[data-java-pin]").forEach(function (sib) {
            sib.classList.toggle("is-active", sib === btn);
          });
        }
        var infoEl = document.getElementById("java-career-readout");
        if (infoEl) {
          var isId = lang() === "id";
          var desc = {
            uii: isId ? "UII Yogyakarta (2021 - 2025): S.T. Teknik Elektro (IABEE Washington Accord), Skripsi 4G LTE/NB-IoT 93,34%, Lab PLC S7-1200, TOEFL ITP 590." : "UII Yogyakarta (2021 - 2025): B.Eng. Electrical Engineering (IABEE Washington Accord), 4G LTE/NB-IoT Thesis 93.34%, S7-1200 Lab, TOEFL ITP 590.",
            pln: isId ? "PT PLN ULP Kartasura (Kerja Praktik, Okt - Nov 2024): 347 pekerjaan PDKB 20 kV, 18.143,2 kWh terselamatkan, SAIDI >55%, SAIFI 68%, 0 K3 PEPARNAS XVII." : "PT PLN ULP Kartasura (Kerja Praktik, Oct - Nov 2024): 347 live-line 20 kV PDKB jobs, 18,143.2 kWh saved, >55% SAIDI, 68% SAIFI, 0 K3 PEPARNAS XVII.",
            kkn: isId ? "RTH Cingkrang, Desa Tepus (KKN UII, Jan - Feb 2025): Koordinator tim 5 orang, 6 tiang PJU surya 100 Wp LiFePO4, hemat CAPEX 87,6%, JUPAMU DOI 10.66031." : "RTH Cingkrang, Desa Tepus (KKN UII, Jan - Feb 2025): 5-member team coordinator, 6 x 100 Wp LiFePO4 solar poles, 87.6% CAPEX cut, JUPAMU DOI 10.66031.",
            inka: isId ? "PT INKA (Persero) EDC Madiun (Agu 2026 - Kini): Proteksi Motor 15 kW Web SCADA Dual-Core + Tata Kelola Biaya 6 Divisi SHA-256 (394 tes)." : "PT INKA (Persero) EDC Madiun (Aug 2026 - Present): 15 kW Motor Protection Dual-Core Web SCADA + 6-Division SHA-256 Cost Governance (394 tests).",
          };
          infoEl.textContent = desc[key] || desc.inka;
        }
        kick();
      });
    });

    window.addEventListener("pointermove", function (ev) {
      globalPointerX = (ev.clientX / Math.max(1, window.innerWidth || 1)) - 0.5;
      globalPointerY = (ev.clientY / Math.max(1, window.innerHeight || 1)) - 0.5;
    }, { passive: true });
    window.addEventListener("scroll", function () {
      var dh = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      scrollNorm = Math.max(0, Math.min(1, (window.scrollY || 0) / dh));
    }, { passive: true });
    window.addEventListener("obp:langchange", function () { slots.forEach(function (s) { renderSlot(s, performance.now() / 1000); }); var act = document.querySelector("[data-java-pin].is-active"); if (act) act.click(); });
    document.addEventListener("visibilitychange", kick);
    var modeBtn = document.getElementById("engine3d-mode-btn");
    if (modeBtn) modeBtn.addEventListener("click", function () { window.setTimeout(kick, 40); });

    kick();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountPbrCanvases);
  } else {
    mountPbrCanvases();
  }

  window.OBP3D_PBR = {
    getStats: function () {
      return {
        threeLoaded: Boolean(window.OBP_THREE && window.OBP_THREE.THREE),
        rendererReady: Boolean(sharedRenderer),
        slotCount: slots.length,
        renderedFrames: renderedFrames,
        glErrors: glErrorCount,
      };
    },
  };
})();
