/* Oktafian Bayu Prakosa v18.0 - Lazy Adaptive Three.js PBR + 7 Modular Blender CAD GLBs (<220 KB) + Non-Pinning GSAP ScrollTrigger & Demo Otomasi */
(function () {
  "use strict";

  var slots = [];
  var manifestPromise = null;
  var threeLoading = null;
  var gsapLoading = null;
  var sharedRenderer = null;
  var sharedEnvMap = null;
  var rafId = null;
  var lastIdleDrawMs = 0;
  var lastInteractMs = 0;
  var globalPointerX = 0;
  var globalPointerY = 0;
  var glErrorCount = 0;
  var renderedFrames = 0;
  var stRefreshTimer = null;

  var MODEL_FILES = {
    "pbr-motor-inka": "assets/models/motor-15kw-scada.glb",
    "pbr-pln-pdkb": "assets/models/pln-20kv-pdkb.glb",
    "pbr-kkn-cingkrang": "assets/models/kkn-rth-cingkrang.glb",
    "pbr-plc-s71200": "assets/models/plc-s71200-line.glb",
    "pbr-enterprise-sha256": "assets/models/cost-governance-vault.glb",
    "pbr-thesis-paddy": "assets/models/skripsi-sawah-4g.glb",
    "pbr-java-career-map": "assets/models/peta-jawa-3d.glb",
  };

  var DEFAULT_CAMS = {
    "pbr-motor-inka": { yaw: -0.46, pitch: 0.36, dist: 5.5, tx: 0, ty: 0.05, tz: 0 },
    "pbr-pln-pdkb": { yaw: -0.52, pitch: 0.34, dist: 5.4, tx: 0, ty: 0.22, tz: 0 },
    "pbr-kkn-cingkrang": { yaw: -0.56, pitch: 0.48, dist: 6.2, tx: 0, ty: -0.1, tz: 0 },
    "pbr-plc-s71200": { yaw: -0.46, pitch: 0.38, dist: 5.6, tx: 0, ty: 0.06, tz: 0 },
    "pbr-enterprise-sha256": { yaw: -0.44, pitch: 0.44, dist: 5.5, tx: 0, ty: 0.05, tz: 0 },
    "pbr-thesis-paddy": { yaw: -0.45, pitch: 0.34, dist: 5.4, tx: 0, ty: 0.25, tz: 0 },
    "pbr-java-career-map": { yaw: -0.18, pitch: 0.56, dist: 5.5, tx: 0.1, ty: 0.05, tz: 0 },
    "pbr-app-preview": { yaw: -0.42, pitch: 0.34, dist: 3.1, tx: 0, ty: 0, tz: 0 },
  };

  var JAVA_PINS = {
    uii: { name: "UII Yogyakarta", x: -1.15, z: -0.15, col: "#60A5FA", cam: { yaw: -0.35, pitch: 0.54, dist: 4.3, tx: -1.05, ty: 0.1, tz: -0.15 } },
    pln: { name: "PT PLN ULP Kartasura", x: -0.15, z: -0.42, col: "#FDE68A", cam: { yaw: -0.1, pitch: 0.52, dist: 4.2, tx: -0.15, ty: 0.1, tz: -0.38 } },
    kkn: { name: "KKN RTH Cingkrang", x: -0.55, z: 0.75, col: "#5EEAD4", cam: { yaw: 0.25, pitch: 0.52, dist: 4.3, tx: -0.5, ty: 0.1, tz: 0.68 } },
    inka: { name: "PT INKA EDC Madiun", x: 1.45, z: -0.1, col: "#5EEAD4", cam: { yaw: 0.52, pitch: 0.48, dist: 4.3, tx: 1.35, ty: 0.15, tz: -0.1 } },
  };

  var DEMO_SCRIPTS = {
    "pbr-motor-inka": [
      { mode: "normal", exp: 0, en: "Step 1/4: Normal Run 25.64 A (Core 1 500 ms)", id: "Tahap 1/4: Normal 25,64 A (Core 1 500 ms)" },
      { mode: "inrush", exp: 0.25, en: "Step 2/4: DOL Inrush 180 A (7.0 s Debounce)", id: "Tahap 2/4: Arus Start DOL 180 A (Debounce 7,0 dtk)" },
      { mode: "trip", exp: 0.55, en: "Step 3/4: Trip 29.49 A (NVS Latch + LED Red)", id: "Tahap 3/4: Trip 29,49 A (Pengunci NVS + LED Merah)" },
      { mode: "normal", exp: 0, en: "Step 4/4: Latch Reset -> Safe Standby", id: "Tahap 4/4: Reset Pengunci -> Siaga Aman" },
    ],
    "pbr-pln-pdkb": [
      { mode: "pdkb", exp: 0, en: "Step 1/3: 20 kV Energized Feeder Online", id: "Tahap 1/3: Penyulang 20 kV Bertegangan Aktif" },
      { mode: "pdkb", exp: 0.35, en: "Step 2/3: PDKB Boom & Bypass Jumper Live (0 K3)", id: "Tahap 2/3: Boom PDKB & Jumper Bypass Aktif (0 K3)" },
      { mode: "pdkb", exp: 0, en: "Step 3/3: PMT/LBS Verified (18,143.2 kWh Saved)", id: "Tahap 3/3: PMT/LBS Terjaga (18.143,2 kWh Aman)" },
    ],
    "pbr-kkn-cingkrang": [
      { mode: "day", hour: 11, exp: 0, en: "Step 1/3: 11:00 WIB Solar Charge 600 Wp -> LiFePO4", id: "Tahap 1/3: 11:00 WIB Pengisian Surya 600 Wp -> LiFePO4" },
      { mode: "night", hour: 18, exp: 0.2, en: "Step 2/3: 18:00 WIB Dusk LDR Trigger", id: "Tahap 2/3: 18:00 WIB Pemicu LDR Senja" },
      { mode: "night", hour: 21, exp: 0, en: "Step 3/3: 21:00 WIB 6 Instanced Poles Active (-87.6%)", id: "Tahap 3/3: 21:00 WIB 6 Tiang PJU Menyala (-87,6%)" },
    ],
    "pbr-plc-s71200": [
      { mode: "run", exp: 0, en: "Step 1/4: Q0.0 Conveyor Transport -> I0.2 Sensor", id: "Tahap 1/4: Konveyor Q0.0 -> Sensor I0.2" },
      { mode: "run", exp: 0.28, en: "Step 2/4: Q0.1 5 s Fill Dwell + Q0.4 Heater (<63 C)", id: "Tahap 2/4: Jeda Isi 5 dtk Q0.1 + Pemanas Q0.4 (<63 C)" },
      { mode: "estop", exp: 0.45, en: "Step 3/4: I0.1 NC E-Stop Fail-Safe Halt", id: "Tahap 3/4: Uji E-Stop NC I0.1 Fail-Safe" },
      { mode: "run", exp: 0, en: "Step 4/4: E-Stop Cleared -> Auto Cycle Resumed", id: "Tahap 4/4: E-Stop Reset -> Siklus Otomatis Aktif" },
    ],
    "pbr-enterprise-sha256": [
      { mode: "approve", exp: 0.35, en: "Step 1/3: 6-Division ISO 37001 22-Role SoD", id: "Tahap 1/3: Alur 6 Divisi SoD ISO 37001 (22 Peran)" },
      { mode: "approve", exp: 0.15, en: "Step 2/3: SHA-256 Immutable Ledger Seal", id: "Tahap 2/3: Segel Rantai Kriptografi SHA-256" },
      { mode: "etag", exp: 0, en: "Step 3/3: HTTP 304 ETag Cache (-85% Payload)", id: "Tahap 3/3: Cache HTTP 304 ETag (-85% Payload)" },
    ],
    "pbr-thesis-paddy": [
      { mode: "scan", exp: 0.42, en: "Step 1/3: FC-28 (93.34%) & TCS3200 Soil Read", id: "Tahap 1/3: Baca Sensor FC-28 (93,34%) & TCS3200" },
      { mode: "scan", exp: 0.2, en: "Step 2/3: On-Device Naive Bayes Inference (56 B)", id: "Tahap 2/3: Inferensi Naive Bayes On-Device (56 B)" },
      { mode: "uplink", exp: 0, en: "Step 3/3: SIM7000E 4G LTE / NB-IoT Uplink Burst", id: "Tahap 3/3: Pulsa Uplink SIM7000E 4G LTE / NB-IoT" },
    ],
    "pbr-java-career-map": [
      { pin: "inka", en: "1/4: PT INKA EDC Madiun (Aug 2026 - Now)", id: "1/4: PT INKA EDC Madiun (Agu 2026 - Kini)" },
      { pin: "pln", en: "2/4: PT PLN ULP Kartasura (Kerja Praktik 2024)", id: "2/4: PT PLN ULP Kartasura (Kerja Praktik 2024)" },
      { pin: "kkn", en: "3/4: KKN RTH Cingkrang, Gunung Kidul (2025)", id: "3/4: KKN RTH Cingkrang, Gunung Kidul (2025)" },
      { pin: "uii", en: "4/4: UII Yogyakarta (B.Eng. IABEE 2021-2025)", id: "4/4: UII Yogyakarta (S.T. IABEE 2021-2025)" },
    ],
  };

  function lang() {
    return typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
  }

  function isEco() {
    return document.documentElement.getAttribute("data-3d-mode") === "eco";
  }

  function isHrFastMode() {
    var root = document.documentElement;
    return root.getAttribute("data-visitor-mode") === "hr"
      || root.getAttribute("data-view-mode") === "hr"
      || window.location.search.indexOf("mode=hr") !== -1;
  }

  function isReduced() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function isMobile() {
    return (window.innerWidth || 1280) < 768;
  }

  function markInteraction() {
    lastInteractMs = performance.now();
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

  function loadScriptOnce(src, globalCheck) {
    if (globalCheck()) return Promise.resolve(true);
    return new Promise(function (resolve) {
      var s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.onload = function () { resolve(Boolean(globalCheck())); };
      s.onerror = function () { resolve(false); };
      document.head.appendChild(s);
    });
  }

  function ensureThreeLoaded() {
    if (window.OBP_THREE && window.OBP_THREE.THREE) return Promise.resolve(true);
    if (!threeLoading) {
      threeLoading = loadScriptOnce(getRootPrefix() + "scripts/vendor/three-pbr-bundle.min.js", function () {
        return Boolean(window.OBP_THREE && window.OBP_THREE.THREE);
      });
    }
    return threeLoading;
  }

  function ensureGsapLoaded() {
    if (isMobile() || isEco() || isReduced() || isHrFastMode()) return Promise.resolve(false);
    if (window.OBP_GSAP && window.OBP_GSAP.gsap) return Promise.resolve(true);
    if (!gsapLoading) {
      gsapLoading = loadScriptOnce(getRootPrefix() + "scripts/vendor/gsap-bundle.min.js", function () {
        return Boolean(window.OBP_GSAP && window.OBP_GSAP.gsap);
      });
    }
    return gsapLoading;
  }

  function loadManifest() {
    if (!manifestPromise) {
      manifestPromise = fetch(getRootPrefix() + "data/models_manifest.json")
        .then(function (r) { return r.ok ? r.json() : null; })
        .catch(function () { return null; });
    }
    return manifestPromise;
  }

  function initSharedRenderer() {
    if (sharedRenderer) return true;
    if (!window.OBP_THREE || !window.OBP_THREE.THREE) return false;
    var THREE = window.OBP_THREE.THREE;
    var RoomEnvironment = window.OBP_THREE.RoomEnvironment;
    try {
      sharedRenderer = new THREE.WebGLRenderer({
        antialias: !isMobile(),
        alpha: true,
        powerPreference: "high-performance",
        preserveDrawingBuffer: true,
      });
      sharedRenderer.toneMapping = THREE.ACESFilmicToneMapping;
      sharedRenderer.toneMappingExposure = 1.15;
      sharedRenderer.outputColorSpace = THREE.SRGBColorSpace;
      sharedRenderer.setPixelRatio(1);

      if (RoomEnvironment) {
        var pmrem = new THREE.PMREMGenerator(sharedRenderer);
        sharedEnvMap = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
        pmrem.dispose();
      }
      return true;
    } catch (_e) {
      glErrorCount += 1;
      sharedRenderer = null;
      return false;
    }
  }

  function createBaseScene(bgHex) {
    var THREE = window.OBP_THREE.THREE;
    var scene = new THREE.Scene();
    if (sharedEnvMap) scene.environment = sharedEnvMap;
    scene.background = new THREE.Color(bgHex || 0x0b1017);

    var key = new THREE.DirectionalLight(0xf8fafc, 2.05);
    key.position.set(4.5, 6.2, 4.2);
    scene.add(key);

    var rim = new THREE.DirectionalLight(0x5eead4, 1.0);
    rim.position.set(-4.2, 3.0, -3.5);
    scene.add(rim);

    var amb = new THREE.HemisphereLight(0xdbeafe, 0x0f172a, 0.65);
    scene.add(amb);

    var grid = new THREE.GridHelper(6.8, 14, 0x1e3547, 0x131f2b);
    grid.position.y = -1.04;
    scene.add(grid);

    return { scene: scene, key: key, rim: rim, grid: grid };
  }

  function buildMiniAppFallback(kind) {
    var THREE = window.OBP_THREE.THREE;
    var base = createBaseScene(0x0c131c);
    base.grid.visible = false;
    var g = new THREE.Group();
    base.scene.add(g);
    var mIron = new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.8, roughness: 0.3 });
    var mTeal = new THREE.MeshStandardMaterial({ color: 0x5eead4, emissive: 0x14b8a6, emissiveIntensity: 0.7, metalness: 0.3, roughness: 0.25 });
    var mAmber = new THREE.MeshStandardMaterial({ color: 0xfde68a, emissive: 0xd97706, emissiveIntensity: 0.7, metalness: 0.35, roughness: 0.25 });
    var mBlue = new THREE.MeshStandardMaterial({ color: 0x60a5fa, emissive: 0x1d4ed8, emissiveIntensity: 0.6, metalness: 0.5, roughness: 0.25 });
    var mCopper = new THREE.MeshStandardMaterial({ color: 0xd97706, metalness: 0.9, roughness: 0.22 });

    if (kind === "scada") {
      g.add(new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.35, 0.72), mIron));
      var led = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.14, 0.08), mTeal);
      led.position.set(0, 0.35, 0.39);
      g.add(led);
    } else if (kind === "plc") {
      g.add(new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.85, 0.45), mIron));
      [-0.4, 0, 0.4].forEach(function (x) {
        var d = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.18, 0.08), mAmber);
        d.position.set(x, 0.18, 0.25);
        g.add(d);
      });
    } else if (kind === "design") {
      g.add(new THREE.Mesh(new THREE.OctahedronGeometry(0.72, 0), mTeal));
      var rg = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.04, 10, 32), mBlue);
      rg.rotation.x = Math.PI * 0.42;
      g.add(rg);
    } else if (kind === "api") {
      g.add(new THREE.Mesh(new THREE.TorusKnotGeometry(0.5, 0.14, 40, 8), mBlue));
    } else {
      var st = new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.48, 1.0, 16), mCopper);
      st.rotation.z = Math.PI * 0.5;
      g.add(st);
      var sh = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 1.5, 10), mIron);
      sh.rotation.z = Math.PI * 0.5;
      g.add(sh);
    }
    return { base: base, root: g, nodes: {}, isMini: true };
  }

  function indexGlbNodes(gltfScene) {
    var nodes = {};
    gltfScene.traverse(function (o) {
      if (o.name) nodes[o.name] = o;
      if (o.userData && Array.isArray(o.userData.explodeVec)) {
        o.userData.basePos = o.position.clone();
      }
      if (o.isMesh && o.material) {
        // Clone emissive/led/fx materials so state transitions stay isolated per slot, and enforce anti-transmission safeguard
        if (/^(led_|fx_|inst_ct_)/.test(o.name)) {
          o.material = o.material.clone();
        }
        if (o.material.transparent && "transmission" in o.material) {
          o.material.transmission = 0;
        }
      }
    });
    return nodes;
  }

  function applyExplode(root, amount) {
    if (!root) return;
    root.traverse(function (o) {
      if (o.userData && o.userData.basePos && Array.isArray(o.userData.explodeVec)) {
        var b = o.userData.basePos;
        var v = o.userData.explodeVec;
        o.position.set(b.x + v[0] * amount, b.y + v[1] * amount, b.z + v[2] * amount);
      }
    });
  }

  function setMatTint(obj, colorHex, emissiveHex, intensity) {
    if (!obj) return;
    obj.traverse(function (o) {
      if (o.isMesh && o.material) {
        if (colorHex != null && o.material.color) o.material.color.setHex(colorHex);
        if (emissiveHex != null && o.material.emissive) o.material.emissive.setHex(emissiveHex);
        if (intensity != null && "emissiveIntensity" in o.material) o.material.emissiveIntensity = intensity;
      }
    });
  }

  function updateSlotAnimation(slot, tSec) {
    if (!slot.loaded) return;
    var n = slot.nodes;
    var st = slot.state;
    var kind = slot.kind;

    if (slot.isMini) {
      slot.modelRoot.rotation.y = tSec * 0.85;
      slot.modelRoot.rotation.x = Math.sin(tSec * 0.6) * 0.14;
      return;
    }

    applyExplode(slot.modelRoot, slot.explode);

    if (kind === "pbr-motor-inka") {
      var mode = st.mode || "normal";
      var isTrip = mode === "trip" || mode === "estop";
      var isInrush = mode === "inrush" || mode === "fault";
      var sp = isTrip ? 0 : (isInrush ? 2.6 : 1.0);
      if (n.grp_rotor_shaft) n.grp_rotor_shaft.rotation.x = isTrip ? 0 : tSec * 4.5 * sp;
      if (n.fx_halo) n.fx_halo.rotation.y = tSec * 0.9;
      if (n.grp_plunger) n.grp_plunger.position.y = isTrip ? 0.34 : 0.25;
      setMatTint(n.led_contactor_plunger, isTrip ? 0xfda4af : (isInrush ? 0xfde68a : 0x5eead4), isTrip ? 0xe11d48 : (isInrush ? 0xd97706 : 0x14b8a6), 1.4);
      setMatTint(n.led_core1, isTrip ? 0xfda4af : (isInrush ? 0xfde68a : 0x5eead4), isTrip ? 0xe11d48 : (isInrush ? 0xd97706 : 0x14b8a6), 1.4);
      setMatTint(n.fx_opto_wall, isTrip ? 0xfda4af : 0x5eead4, null, null);
      if (n.grp_exuvia_gimbal) {
        n.grp_exuvia_gimbal.rotation.y = globalPointerX * 0.95;
        n.grp_exuvia_gimbal.rotation.x = globalPointerY * 0.55;
      }
    } else if (kind === "pbr-pln-pdkb") {
      var out = st.mode === "outage";
      if (n.grp_pdkb_truck) n.grp_pdkb_truck.visible = !out;
      if (n.grp_pdkb_bucket) n.grp_pdkb_bucket.position.x = -0.66 + Math.sin(tSec * 1.1) * 0.06;
      setMatTint(n.led_pmt_status, out ? 0xfda4af : 0x5eead4, out ? 0xe11d48 : 0x14b8a6, 1.5);
      for (var w = 0; w < 3; w += 1) {
        setMatTint(n["fx_wire_" + w], out ? 0x64748b : 0xfde68a, out ? 0x4c0519 : 0xd97706, out ? 0.2 : 1.4);
      }
    } else if (kind === "pbr-kkn-cingkrang") {
      var hr = st.hour != null ? Number(st.hour) : (st.mode === "day" ? 12 : 21);
      var night = hr < 6 || hr >= 18;
      slot.base.key.intensity = night ? 0.55 : 2.35;
      slot.base.scene.background.setHex(night ? 0x070d16 : 0x102234);
      for (var p = 1; p <= 6; p += 1) {
        if (n["fx_cone_" + p]) n["fx_cone_" + p].visible = night;
        setMatTint(n["led_lamp_" + p], night ? 0xfef08a : 0x94a3b8, night ? 0xf59e0b : 0x1e293b, night ? 1.6 : 0.05);
      }
    } else if (kind === "pbr-plc-s71200") {
      var es = st.mode === "estop";
      var cyc = es ? 0.48 : (tSec * 0.24) % 1;
      var atSens = cyc > 0.35 && cyc < 0.68;
      var filling = !es && atSens;
      var bx = cyc < 0.35 ? (-1.65 + (cyc / 0.35) * 1.65) : (cyc < 0.68 ? 0 : ((cyc - 0.68) / 0.32) * 1.75);
      if (n.inst_bottle_1) n.inst_bottle_1.position.x = bx;
      if (n.fx_fill_level) {
        var fp = cyc < 0.35 ? 0.12 : (cyc < 0.68 ? (0.12 + ((cyc - 0.35) / 0.33) * 0.88) : 1.0);
        n.fx_fill_level.scale.y = fp;
      }
      if (n.fx_fluid_stream) n.fx_fluid_stream.visible = filling;
      setMatTint(n.fx_laser_i02, atSens ? 0xfde68a : 0x5eead4, atSens ? 0xd97706 : 0x14b8a6, 1.3);
      setMatTint(n.led_i01_estop, es ? 0xfda4af : 0x5eead4, es ? 0xe11d48 : 0x14b8a6, 1.5);
      setMatTint(n.led_i02_sensor, atSens ? 0xfde68a : 0x334155, atSens ? 0xd97706 : 0x000000, atSens ? 1.4 : 0.1);
      setMatTint(n.led_q00_conv, (!es && !filling) ? 0x5eead4 : 0x334155, (!es && !filling) ? 0x14b8a6 : 0x000000, (!es && !filling) ? 1.3 : 0.1);
      setMatTint(n.led_q01_fill, filling ? 0x60a5fa : 0x334155, filling ? 0x2563eb : 0x000000, filling ? 1.5 : 0.1);
      setMatTint(n.led_q04_heat, !es ? 0xfde68a : 0x334155, !es ? 0xd97706 : 0x000000, !es ? 1.1 : 0.1);
    } else if (kind === "pbr-enterprise-sha256") {
      var etag = st.mode === "etag";
      var hi = (Math.floor(tSec * 1.5) % 6) + 1;
      if (n.grp_sha256_vault) n.grp_sha256_vault.rotation.y = tSec * (etag ? 1.9 : 0.75);
      if (n.grp_etag_ring) n.grp_etag_ring.rotation.y = -tSec * (etag ? 1.7 : 0.6);
      for (var d = 1; d <= 6; d += 1) {
        var act = d === hi || etag;
        setMatTint(n["led_div_" + d], act ? 0x5eead4 : 0x3b82f6, act ? 0x14b8a6 : 0x1d4ed8, act ? 1.5 : 0.35);
      }
    } else if (kind === "pbr-thesis-paddy") {
      var sc = st.mode === "scan";
      if (n.fx_rf_ring) {
        var u = (tSec * 0.8) % 1;
        n.fx_rf_ring.scale.setScalar(0.45 + u * 2.1);
      }
      setMatTint(n.led_soil_scan, sc ? 0xfde68a : 0x5eead4, sc ? 0xd97706 : 0x14b8a6, 1.5);
    } else if (kind === "pbr-java-career-map") {
      var focus = st.activePin || "inka";
      Object.keys(JAVA_PINS).forEach(function (k) {
        var isHi = k === focus;
        var pin = n["led_pin_" + k];
        var ring = n["fx_ring_" + k];
        if (pin) {
          pin.rotation.y = tSec * (isHi ? 2.2 : 0.8);
          pin.scale.setScalar(isHi ? 1.32 : 0.92);
        }
        if (ring) ring.scale.setScalar(isHi ? 1.2 + Math.sin(tSec * 3) * 0.15 : 0.9);
      });
    }
  }

  function getCallouts(slot) {
    var st = slot.state;
    var isId = lang() === "id";
    var k = slot.kind;
    if (k === "pbr-motor-inka") {
      var m0 = st.mode || "normal";
      return [
        { pos: [-1.45, 0.72, -0.3], text: m0 === "trip" ? "29.49 A TRIP!" : (m0 === "inrush" ? "6x DOL INRUSH (7.0 s)" : "15 kW · 25.64 A"), col: m0 === "trip" ? "#FDA4AF" : (m0 === "inrush" ? "#FDE68A" : "#5EEAD4") },
        { pos: [0.08, 0.85, 0.4], text: "EL817 5 kV", col: "#5EEAD4" },
        { pos: [1.3, 0.55, -0.1], text: "CORE 1 (500 ms) · CORE 0 (<10 ms)", col: "#93C5FD" },
      ];
    }
    if (k === "pbr-pln-pdkb") {
      var out = st.mode === "outage";
      return [
        { pos: [0, 1.68, 0], text: out ? (isId ? "TANPA PDKB: PADAM" : "NO PDKB: OUTAGE") : "20 kV PDKB LIVE · 347 JOBS · 0 K3", col: out ? "#FDA4AF" : "#FDE68A" },
        { pos: [-1.28, 0.08, -0.45], text: out ? "PMT OPEN" : "PMT / LBS CLOSED", col: out ? "#FDA4AF" : "#5EEAD4" },
      ];
    }
    if (k === "pbr-kkn-cingkrang") {
      var hr = st.hour != null ? Number(st.hour) : (st.mode === "day" ? 12 : 21);
      var ng = hr < 6 || hr >= 18;
      return [
        { pos: [-1.35, -0.32, -1.12], text: isId ? "PANGGUNG" : "STAGE", col: "#CBD5E1" },
        { pos: [1.15, -0.32, -0.35], text: isId ? "TAMAN" : "GARDEN", col: "#86EFAC" },
        { pos: [-0.15, -0.35, 1.25], text: isId ? "PARKIR" : "PARKING", col: "#93C5FD" },
        { pos: [0, 1.48, 0], text: ng ? "RTH CINGKRANG · LDR ON (6x100 Wp)" : "RTH CINGKRANG · LiFePO4 CHARGE", col: ng ? "#FDE68A" : "#5EEAD4" },
      ];
    }
    if (k === "pbr-plc-s71200") {
      var es = st.mode === "estop";
      return [
        { pos: [-1.32, 1.0, -1.05], text: es ? "%I0.1 NC E-STOP TRIP!" : "SIEMENS S7-1200 CPU 1214C", col: es ? "#FDA4AF" : "#5EEAD4" },
        { pos: [0, 1.05, 0.35], text: es ? (isId ? "OUTPUT MATI AMAN" : "FAIL-SAFE HALT") : "I0.2 OPT · Q0.1 5 s · Q0.4 <63 C", col: es ? "#FDA4AF" : "#93C5FD" },
      ];
    }
    if (k === "pbr-enterprise-sha256") {
      var et = st.mode === "etag";
      return [
        { pos: [0, 1.18, 0], text: et ? "HTTP 304 ETag (-85% PAYLOAD)" : "6 DIVISIONS · ISO 37001 22-ROLE SoD", col: et ? "#5EEAD4" : "#FDE68A" },
        { pos: [0, -0.78, 1.45], text: "SHA-256 SEAL · 394 TESTS · 6,255 ASSERTS", col: "#93C5FD" },
      ];
    }
    if (k === "pbr-thesis-paddy") {
      var sc = st.mode === "scan";
      return [
        { pos: [-0.2, 1.9, 0], text: "SIM7000E 4G LTE / NB-IoT · 12V 7Ah", col: "#93C5FD" },
        { pos: [1.05, -0.25, 0.45], text: sc ? (isId ? "NAIVE BAYES: SUBUR (93,34%)" : "NAIVE BAYES: FERTILE (93.34%)") : "FC-28 (93.34%, n=50) · TCS3200", col: "#FDE68A" },
      ];
    }
    if (k === "pbr-java-career-map") {
      return Object.keys(JAVA_PINS).map(function (pk) {
        var p = JAVA_PINS[pk];
        return { pos: [p.x, 0.72, p.z], text: p.name, col: p.col };
      });
    }
    return [];
  }

  function drawCallouts(ctx, w, h, camera, labels) {
    if (!labels || !labels.length) return;
    var THREE = window.OBP_THREE.THREE;
    ctx.save();
    ctx.font = "600 11px ui-monospace, SFMono-Regular, Menlo, monospace";
    for (var i = 0; i < labels.length; i += 1) {
      var lb = labels[i];
      var v = new THREE.Vector3(lb.pos[0], lb.pos[1], lb.pos[2]).project(camera);
      if (v.z > 1) continue;
      var sx = Math.max(76, Math.min(w - 76, (v.x * 0.5 + 0.5) * w));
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

  function loadSlotModel(slot) {
    if (slot.loading || slot.loaded || isEco()) return;
    slot.loading = true;
    ensureThreeLoaded().then(function (ok) {
      if (!ok || !initSharedRenderer()) {
        slot.loading = false;
        return;
      }
      var THREE = window.OBP_THREE.THREE;
      slot.camera = new THREE.PerspectiveCamera(40, 1.5, 0.1, 60);

      if (slot.kind === "pbr-app-preview") {
        var mini = buildMiniAppFallback(slot.param);
        slot.base = mini.base;
        slot.modelRoot = mini.root;
        slot.nodes = mini.nodes;
        slot.isMini = true;
        slot.loaded = true;
        slot.loading = false;
        kickLoop();
        return;
      }

      loadManifest().then(function (mf) {
        var rel = (mf && mf.models && mf.models[slot.kind] && mf.models[slot.kind].file) || MODEL_FILES[slot.kind];
        if (!rel) {
          slot.loading = false;
          return;
        }
        var loader = new window.OBP_THREE.GLTFLoader();
        loader.load(getRootPrefix() + rel, function (gltf) {
          slot.base = createBaseScene(slot.kind === "pbr-java-career-map" ? 0x090f17 : 0x0b1017);
          slot.modelRoot = gltf.scene;
          slot.nodes = indexGlbNodes(gltf.scene);
          slot.base.scene.add(slot.modelRoot);
          slot.loaded = true;
          slot.loading = false;
          bindGsapForSlot(slot);
          kickLoop();
        }, undefined, function () {
          // Graceful plug-and-play fallback to real field photo
          slot.loading = false;
          var media = slot.canvas.closest(".studio-3d-media");
          if (media) media.classList.add("is-photo-mode");
        });
      });
    });
  }

  function renderSlot(slot, tSec) {
    if (!slot.visible || !slot.loaded || !sharedRenderer || !slot.ctx2d || isEco()) return;
    var parent = slot.canvas.parentElement;
    if (!parent) return;
    var cw = parent.clientWidth || 320;
    var ch = parent.clientHeight || 200;
    if (cw < 20 || ch < 20) return;

    var dprCap = isMobile() ? 1.25 : 1.75;
    var dpr = Math.min(window.devicePixelRatio || 1, dprCap);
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
    var autoYaw = (slot.dragging || isReduced()) ? 0 : Math.sin(tUse * 0.3 + slot.seed) * 0.1;
    var yaw = slot.cam.yaw + autoYaw + (slot.scrollYawOffset || 0);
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

    updateSlotAnimation(slot, tUse);

    sharedRenderer.setSize(tw, th, false);
    sharedRenderer.render(slot.base.scene, slot.camera);

    slot.ctx2d.clearRect(0, 0, tw, th);
    slot.ctx2d.drawImage(sharedRenderer.domElement, 0, 0, tw, th);

    drawCallouts(slot.ctx2d, tw, th, slot.camera, getCallouts(slot));
    renderedFrames += 1;
  }

  /* Adaptive FPS Loop: 60fps while interacting/demoing, ~26fps idle, 0fps offscreen/hidden */
  function loop(nowMs) {
    rafId = null;
    if (document.hidden || isEco() || !sharedRenderer) return;
    var highRate = (nowMs - lastInteractMs) < 1600 || slots.some(function (s) { return s.visible && (s.dragging || s.demoPlaying); });
    if (!highRate && (nowMs - lastIdleDrawMs) < 38) {
      rafId = window.requestAnimationFrame(loop);
      return;
    }
    lastIdleDrawMs = nowMs;

    var tSec = (nowMs || 0) / 1000;
    var anyVis = false;
    for (var i = 0; i < slots.length; i += 1) {
      if (slots[i].visible && slots[i].loaded) {
        anyVis = true;
        renderSlot(slots[i], tSec);
      }
    }
    if (anyVis && !isReduced()) rafId = window.requestAnimationFrame(loop);
  }

  function kickLoop() {
    if (document.hidden || isEco()) return;
    if (!rafId) rafId = window.requestAnimationFrame(loop);
  }

  /* GSAP Non-Pinning ScrollTrigger Choreography (Desktop >= 1024px, Yields Immediately on User Interaction) */
  function bindGsapForSlot(slot) {
    if (slot.gsapBound || slot.isMini || isMobile() || isEco() || isReduced() || isHrFastMode()) return;
    ensureGsapLoaded().then(function (ok) {
      if (!ok || !window.OBP_GSAP || slot.gsapBound) return;
      slot.gsapBound = true;
      var gsap = window.OBP_GSAP.gsap;
      var ScrollTrigger = window.OBP_GSAP.ScrollTrigger;
      var mm = gsap.matchMedia();
      mm.add("(min-width: 1024px) and (prefers-reduced-motion: no-preference)", function () {
        var triggerEl = slot.canvas.closest(".studio-3d-card, .java-career-stage") || slot.canvas;
        var st = ScrollTrigger.create({
          trigger: triggerEl,
          start: "top 85%",
          end: "bottom 15%",
          scrub: 0.6,
          pin: false,
          onUpdate: function (self) {
            if (slot.userOverride || slot.demoPlaying || isEco() || isHrFastMode()) return;
            markInteraction();
            slot.scrollYawOffset = (self.progress - 0.5) * 0.28;
            kickLoop();
          },
        });
        return function () { st.kill(); };
      });
    });
  }

  function refreshScrollTriggersDebounced() {
    if (!window.OBP_GSAP || !window.OBP_GSAP.ScrollTrigger) return;
    if (stRefreshTimer) window.clearTimeout(stRefreshTimer);
    stRefreshTimer = window.setTimeout(function () {
      try { window.OBP_GSAP.ScrollTrigger.refresh(); } catch (_e) {}
    }, 180);
  }

  /* 1-Click Sequential "Demo Otomasi Berantai" (Play / Pause / Reset) */
  function applyDemoStep(slot, step) {
    if (!step) return;
    if (step.mode) slot.state.mode = step.mode;
    if (step.hour != null) {
      slot.state.hour = step.hour;
      var hl = document.getElementById("kkn-solar-hour-val");
      var hi = document.getElementById("kkn-solar-hour-range");
      if (hl) hl.textContent = String(step.hour).padStart(2, "0") + ":00 WIB";
      if (hi) hi.value = String(step.hour);
    }
    if (step.exp != null) {
      slot.targetExplode = step.exp;
      var er = document.getElementById(slot.id + "-exp");
      var ev = document.getElementById(slot.id + "-exp-val");
      if (er) er.value = String(Math.round(step.exp * 100));
      if (ev) ev.textContent = Math.round(step.exp * 100) + "%";
    }
    if (step.pin && JAVA_PINS[step.pin]) {
      var p = JAVA_PINS[step.pin];
      slot.state.activePin = step.pin;
      slot.targetCam = { yaw: p.cam.yaw, pitch: p.cam.pitch, dist: p.cam.dist, tx: p.cam.tx, ty: p.cam.ty, tz: p.cam.tz };
    }
    var badge = document.getElementById(slot.id + "-demo-badge");
    if (badge) badge.textContent = lang() === "id" ? step.id : step.en;
    markInteraction();
    kickLoop();
  }

  function stopSlotDemo(slot, resetUi) {
    slot.demoPlaying = false;
    if (slot.demoTimer) {
      window.clearInterval(slot.demoTimer);
      slot.demoTimer = null;
    }
    var btn = document.querySelector('[data-pbr-demo="' + slot.id + '"]');
    if (btn) {
      btn.setAttribute("aria-pressed", "false");
      btn.classList.remove("is-active");
      btn.textContent = lang() === "id" ? "Demo Otomasi" : "Auto Demo";
    }
    if (resetUi) {
      var badge = document.getElementById(slot.id + "-demo-badge");
      if (badge) badge.textContent = lang() === "id" ? "Siap (Interaktif)" : "Ready (Interactive)";
    }
  }

  function toggleSlotDemo(slot) {
    if (slot.demoPlaying) {
      stopSlotDemo(slot, false);
      return;
    }
    var seq = DEMO_SCRIPTS[slot.kind];
    if (!seq || !seq.length) return;
    slot.userOverride = false;
    slot.demoPlaying = true;
    slot.demoStepIdx = 0;
    var card = slot.canvas.closest(".studio-3d-card");
    if (card) {
      var media = card.querySelector(".studio-3d-media");
      if (media) media.classList.remove("is-photo-mode");
    }
    var btn = document.querySelector('[data-pbr-demo="' + slot.id + '"]');
    if (btn) {
      btn.setAttribute("aria-pressed", "true");
      btn.classList.add("is-active");
      btn.textContent = lang() === "id" ? "Jeda Demo" : "Pause Demo";
    }
    loadSlotModel(slot);
    applyDemoStep(slot, seq[0]);
    slot.demoTimer = window.setInterval(function () {
      if (!slot.demoPlaying || document.hidden || isEco()) return;
      slot.demoStepIdx = (slot.demoStepIdx + 1) % seq.length;
      applyDemoStep(slot, seq[slot.demoStepIdx]);
    }, 2400);
  }

  function boot() {
    var nodes = document.querySelectorAll("canvas[data-pbr-scene]");
    nodes.forEach(function (canvas, idx) {
      if (canvas.dataset.pbrBound) return;
      canvas.dataset.pbrBound = "1";
      var kind = canvas.getAttribute("data-pbr-scene");
      var dc = DEFAULT_CAMS[kind] || DEFAULT_CAMS["pbr-motor-inka"];
      var slot = {
        id: canvas.id || ("pbr-" + idx),
        canvas: canvas,
        ctx2d: canvas.getContext("2d"),
        kind: kind,
        param: canvas.getAttribute("data-pbr-param") || "",
        base: null,
        modelRoot: null,
        nodes: {},
        camera: null,
        cam: { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz },
        targetCam: { yaw: dc.yaw, pitch: dc.pitch, dist: dc.dist, tx: dc.tx, ty: dc.ty, tz: dc.tz },
        state: { mode: canvas.getAttribute("data-pbr-mode") || "normal", activePin: "inka" },
        explode: 0,
        targetExplode: 0,
        scrollYawOffset: 0,
        userOverride: false,
        demoPlaying: false,
        demoTimer: null,
        demoStepIdx: 0,
        dragging: false,
        lastX: 0,
        lastY: 0,
        seed: idx * 0.85,
        visible: false,
        loading: false,
        loaded: false,
        gsapBound: false,
        isMini: kind === "pbr-app-preview",
      };

      canvas.addEventListener("pointerdown", function (ev) {
        slot.dragging = true;
        slot.userOverride = true;
        if (slot.demoPlaying) stopSlotDemo(slot, false);
        slot.lastX = ev.clientX;
        slot.lastY = ev.clientY;
        markInteraction();
      });
      window.addEventListener("pointermove", function (ev) {
        if (!slot.dragging) return;
        slot.cam.yaw -= (ev.clientX - slot.lastX) * 0.008;
        slot.cam.pitch = Math.max(0.08, Math.min(1.25, slot.cam.pitch + (ev.clientY - slot.lastY) * 0.006));
        slot.targetCam.yaw = slot.cam.yaw;
        slot.targetCam.pitch = slot.cam.pitch;
        slot.lastX = ev.clientX;
        slot.lastY = ev.clientY;
        markInteraction();
        renderSlot(slot, performance.now() / 1000);
      });
      window.addEventListener("pointerup", function () { slot.dragging = false; });

      if (typeof IntersectionObserver === "function") {
        var io = new IntersectionObserver(function (entries) {
          entries.forEach(function (ent) {
            slot.visible = ent.isIntersecting;
            if (slot.visible) {
              if (!slot.loaded && !slot.loading) loadSlotModel(slot);
              kickLoop();
            }
          });
        }, { rootMargin: "240px 0px" });
        io.observe(canvas);
      } else {
        slot.visible = true;
        loadSlotModel(slot);
      }
      slots.push(slot);
    });

    // Bind PBR mode buttons, 0-100% Explode sliders, KKN 24h slider, Demo Otomasi, Photo toggle & Java pins
    document.querySelectorAll("[data-pbr-target][data-pbr-set-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-target");
        var md = btn.getAttribute("data-pbr-set-mode");
        slots.forEach(function (s) {
          if (s.id === tid) {
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, true);
            s.state.mode = md;
            if (md === "day") s.state.hour = 12;
            if (md === "night") s.state.hour = 21;
            var card = s.canvas.closest(".studio-3d-card");
            if (card) {
              var media = card.querySelector(".studio-3d-media");
              if (media) media.classList.remove("is-photo-mode");
            }
            loadSlotModel(s);
            markInteraction();
            renderSlot(s, performance.now() / 1000);
          }
        });
        if (btn.parentElement) {
          btn.parentElement.querySelectorAll("[data-pbr-set-mode], [data-sc-photo]").forEach(function (sib) {
            sib.classList.toggle("is-active", sib === btn);
          });
        }
        kickLoop();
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
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, false);
            s.targetExplode = val;
            markInteraction();
            renderSlot(s, performance.now() / 1000);
          }
        });
        kickLoop();
      });
    });

    document.querySelectorAll("[data-pbr-demo]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-pbr-demo");
        slots.forEach(function (s) { if (s.id === tid) toggleSlotDemo(s); });
      });
    });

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

    var kknHr = document.getElementById("kkn-solar-hour-range");
    if (kknHr) {
      kknHr.addEventListener("input", function () {
        var h = Number(kknHr.value || 21);
        var lbl = document.getElementById("kkn-solar-hour-val");
        if (lbl) lbl.textContent = String(h).padStart(2, "0") + ":00 WIB";
        slots.forEach(function (s) {
          if (s.id === "showcase-3d-kkn") {
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, false);
            s.state.hour = h;
            markInteraction();
            renderSlot(s, performance.now() / 1000);
          }
        });
        kickLoop();
      });
    }

    document.querySelectorAll("[data-java-pin]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-java-pin");
        var p = JAVA_PINS[key];
        slots.forEach(function (s) {
          if (s.id === "java-career-3d-canvas" && p) {
            s.userOverride = true;
            if (s.demoPlaying) stopSlotDemo(s, false);
            s.state.activePin = key;
            s.targetCam = { yaw: p.cam.yaw, pitch: p.cam.pitch, dist: p.cam.dist, tx: p.cam.tx, ty: p.cam.ty, tz: p.cam.tz };
            markInteraction();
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
        kickLoop();
      });
    });

    // Debounced ScrollTrigger refresh on native <details> toggle
    document.querySelectorAll("details").forEach(function (dt) {
      dt.addEventListener("toggle", refreshScrollTriggersDebounced);
    });

    window.addEventListener("pointermove", function (ev) {
      globalPointerX = (ev.clientX / Math.max(1, window.innerWidth || 1)) - 0.5;
      globalPointerY = (ev.clientY / Math.max(1, window.innerHeight || 1)) - 0.5;
    }, { passive: true });
    window.addEventListener("obp:langchange", function () {
      slots.forEach(function (s) {
        if (s.loaded) renderSlot(s, performance.now() / 1000);
        if (!s.demoPlaying) stopSlotDemo(s, true);
      });
      var act = document.querySelector("[data-java-pin].is-active");
      if (act) act.click();
    });
    window.addEventListener("obp:viewmode", refreshScrollTriggersDebounced);
    document.addEventListener("visibilitychange", kickLoop);
    var modeBtn = document.getElementById("engine3d-mode-btn");
    if (modeBtn) modeBtn.addEventListener("click", function () {
      window.setTimeout(function () {
        if (!isEco()) slots.forEach(function (s) { if (s.visible && !s.loaded) loadSlotModel(s); });
        kickLoop();
      }, 40);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }

  window.OBP3D_PBR = {
    refreshScrollTriggers: refreshScrollTriggersDebounced,
    getStats: function () {
      return {
        threeLoaded: Boolean(window.OBP_THREE && window.OBP_THREE.THREE),
        gsapLoaded: Boolean(window.OBP_GSAP && window.OBP_GSAP.gsap),
        rendererReady: Boolean(sharedRenderer),
        slotCount: slots.length,
        loadedSlots: slots.filter(function (s) { return s.loaded; }).length,
        renderedFrames: renderedFrames,
        glErrors: glErrorCount,
      };
    },
  };
})();
