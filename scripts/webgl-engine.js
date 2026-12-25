/* Procedural WebGL + GLSL Engine with Context Pool & Canvas2D Fallback */
(function () {
  "use strict";

  var MAX_GL_CONTEXTS = 3;
  var STORAGE_KEY = "obp-3d-mode";
  var SECONDARY_CANVAS_IDS = { "role-3d-canvas": 1, "skills-3d-canvas": 1, "home-labs-3d-canvas": 1 };
  var registries = {};
  var stages = [];
  var activeGlStages = [];
  var frameCounter = 0;
  var totalGlErrors = 0;
  var rafId = null;
  var lastTickMs = 0;
  var scrollProgress = 0;
  var mode = "full";

  try {
    var savedMode = localStorage.getItem(STORAGE_KEY);
    if (savedMode === "eco" || savedMode === "full") mode = savedMode;
  } catch (_e) {}

  function prefersReduced() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function isHrFastMode() {
    var root = document.documentElement;
    return root.getAttribute("data-visitor-mode") === "hr"
      || root.getAttribute("data-view-mode") === "hr"
      || window.location.search.indexOf("mode=hr") !== -1;
  }

  function isAdaptiveConstrained() {
    var narrow = (window.innerWidth || 1280) < 1024;
    var saveData = Boolean(navigator.connection && navigator.connection.saveData);
    var lowCore = typeof navigator.hardwareConcurrency === "number" && navigator.hardwareConcurrency > 0 && navigator.hardwareConcurrency <= 4;
    return narrow || mode === "eco" || isHrFastMode() || saveData || lowCore || prefersReduced();
  }

  function ensureOptInButton(stage) {
    if (!stage || !stage.canvas || !stage.canvas.parentElement) return;
    var host = stage.canvas.parentElement;
    var btn = host.querySelector(".obp-secondary-3d-optin");
    if (stage.userOptIn || !isAdaptiveConstrained()) {
      if (btn) btn.hidden = true;
      return;
    }
    if (!btn) {
      btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-outline btn-sm obp-secondary-3d-optin";
      btn.style.cssText = "position:absolute;right:12px;bottom:12px;z-index:5;background:rgba(11,15,20,0.88);color:#5EEAD4;border-color:rgba(94,234,212,0.45);";
      btn.addEventListener("click", function () {
        stage.userOptIn = true;
        btn.hidden = true;
        if (mode === "eco") setMode("full");
        drawStageFrame(stage, performance.now() / 1000, 0.016);
        ensureLoop();
      });
      if (getComputedStyle(host).position === "static") host.style.position = "relative";
      host.appendChild(btn);
    }
    btn.hidden = false;
    btn.textContent = lang() === "id" ? "Muat Visual 3D" : "Load 3D Visual";
  }

  function lang() {
    return typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
  }

  function hexToRgb(hex) {
    if (Array.isArray(hex)) return hex.slice(0, 3);
    var s = String(hex || "#5EEAD4").replace("#", "");
    if (s.length === 3) s = s[0] + s[0] + s[1] + s[1] + s[2] + s[2];
    var n = parseInt(s, 16);
    if (Number.isNaN(n)) return [0.37, 0.92, 0.83];
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }

  /* Minimal Column-Major 4x4 Matrix & Vector Math */
  var M4 = {
    identity: function () {
      var o = new Float32Array(16);
      o[0] = 1; o[5] = 1; o[10] = 1; o[15] = 1;
      return o;
    },
    multiply: function (a, b) {
      var o = new Float32Array(16);
      for (var c = 0; c < 4; c += 1) {
        for (var r = 0; r < 4; r += 1) {
          o[c * 4 + r] =
            a[r] * b[c * 4] +
            a[4 + r] * b[c * 4 + 1] +
            a[8 + r] * b[c * 4 + 2] +
            a[12 + r] * b[c * 4 + 3];
        }
      }
      return o;
    },
    perspective: function (fovRad, aspect, near, far) {
      var f = 1.0 / Math.tan(fovRad * 0.5);
      var nf = 1.0 / (near - far);
      var o = new Float32Array(16);
      o[0] = f / Math.max(0.1, aspect);
      o[5] = f;
      o[10] = (far + near) * nf;
      o[11] = -1;
      o[14] = (2 * far * near) * nf;
      return o;
    },
    lookAt: function (eye, target, up) {
      var zx = eye[0] - target[0], zy = eye[1] - target[1], zz = eye[2] - target[2];
      var zl = Math.hypot(zx, zy, zz) || 1;
      zx /= zl; zy /= zl; zz /= zl;
      var xx = up[1] * zz - up[2] * zy;
      var xy = up[2] * zx - up[0] * zz;
      var xz = up[0] * zy - up[1] * zx;
      var xl = Math.hypot(xx, xy, xz) || 1;
      xx /= xl; xy /= xl; xz /= xl;
      var yx = zy * xz - zz * xy;
      var yy = zz * xx - zx * xz;
      var yz = zx * xy - zy * xx;
      var o = new Float32Array(16);
      o[0] = xx; o[1] = yx; o[2] = zx; o[3] = 0;
      o[4] = xy; o[5] = yy; o[6] = zy; o[7] = 0;
      o[8] = xz; o[9] = yz; o[10] = zz; o[11] = 0;
      o[12] = -(xx * eye[0] + xy * eye[1] + xz * eye[2]);
      o[13] = -(yx * eye[0] + yy * eye[1] + yz * eye[2]);
      o[14] = -(zx * eye[0] + zy * eye[1] + zz * eye[2]);
      o[15] = 1;
      return o;
    },
    trs: function (pos, rot, scl) {
      var px = pos ? pos[0] : 0, py = pos ? pos[1] : 0, pz = pos ? pos[2] : 0;
      var rx = rot ? rot[0] : 0, ry = rot ? rot[1] : 0, rz = rot ? rot[2] : 0;
      var sx = scl ? scl[0] : 1, sy = scl ? scl[1] : 1, sz = scl ? scl[2] : 1;
      var cx = Math.cos(rx), sxr = Math.sin(rx);
      var cy = Math.cos(ry), syr = Math.sin(ry);
      var cz = Math.cos(rz), szr = Math.sin(rz);
      var o = new Float32Array(16);
      o[0] = cy * cz * sx;
      o[1] = (cx * szr + sxr * syr * cz) * sx;
      o[2] = (sxr * szr - cx * syr * cz) * sx;
      o[4] = -cy * szr * sy;
      o[5] = (cx * cz - sxr * syr * szr) * sy;
      o[6] = (sxr * cz + cx * syr * szr) * sy;
      o[8] = syr * sz;
      o[9] = -sxr * cy * sz;
      o[10] = cx * cy * sz;
      o[12] = px; o[13] = py; o[14] = pz; o[15] = 1;
      return o;
    },
    normalMat3: function (m) {
      var a00 = m[0], a01 = m[1], a02 = m[2];
      var a10 = m[4], a11 = m[5], a12 = m[6];
      var a20 = m[8], a21 = m[9], a22 = m[10];
      var b01 = a22 * a11 - a12 * a21;
      var b11 = -a22 * a10 + a12 * a20;
      var b21 = a21 * a10 - a11 * a20;
      var det = a00 * b01 + a01 * b11 + a02 * b21;
      if (Math.abs(det) < 1e-6) return new Float32Array([1, 0, 0, 0, 1, 0, 0, 0, 1]);
      var inv = 1.0 / det;
      return new Float32Array([
        b01 * inv, (-a22 * a01 + a02 * a21) * inv, (a12 * a01 - a02 * a11) * inv,
        b11 * inv, (a22 * a00 - a02 * a20) * inv, (-a12 * a00 + a02 * a10) * inv,
        b21 * inv, (-a21 * a00 + a01 * a20) * inv, (a11 * a00 - a01 * a10) * inv,
      ]);
    },
  };

  /* Procedural 3D Geometry Builders */
  var Geo = {
    box: function (w, h, d) {
      var x = (w || 1) * 0.5, y = (h || 1) * 0.5, z = (d || 1) * 0.5;
      var faces = [
        { n: [0, 0, 1], v: [[-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]] },
        { n: [0, 0, -1], v: [[x, -y, -z], [-x, -y, -z], [-x, y, -z], [x, y, -z]] },
        { n: [0, 1, 0], v: [[-x, y, z], [x, y, z], [x, y, -z], [-x, y, -z]] },
        { n: [0, -1, 0], v: [[-x, -y, -z], [x, -y, -z], [x, -y, z], [-x, -y, z]] },
        { n: [1, 0, 0], v: [[x, -y, z], [x, -y, -z], [x, y, -z], [x, y, z]] },
        { n: [-1, 0, 0], v: [[-x, -y, -z], [-x, -y, z], [-x, y, z], [-x, y, -z]] },
      ];
      var pos = [], nrm = [], idx = [];
      faces.forEach(function (f, fi) {
        var base = fi * 4;
        f.v.forEach(function (pt) {
          pos.push(pt[0], pt[1], pt[2]);
          nrm.push(f.n[0], f.n[1], f.n[2]);
        });
        idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
      });
      return { positions: new Float32Array(pos), normals: new Float32Array(nrm), indices: new Uint16Array(idx) };
    },

    cylinder: function (rTop, rBot, h, seg) {
      seg = seg || 18;
      var hh = (h || 1) * 0.5;
      var pos = [], nrm = [], idx = [];
      var slopeY = (rBot - rTop) / (h || 1);
      for (var i = 0; i <= seg; i += 1) {
        var th = (i / seg) * Math.PI * 2;
        var ct = Math.cos(th), st = Math.sin(th);
        var nl = Math.hypot(ct, slopeY, st) || 1;
        pos.push(rTop * ct, hh, rTop * st, rBot * ct, -hh, rBot * st);
        nrm.push(ct / nl, slopeY / nl, st / nl, ct / nl, slopeY / nl, st / nl);
      }
      for (i = 0; i < seg; i += 1) {
        var a = i * 2, b = a + 1, c = a + 2, d = a + 3;
        idx.push(a, b, c, c, b, d);
      }
      // Top and bottom caps
      var topCenter = pos.length / 3;
      pos.push(0, hh, 0); nrm.push(0, 1, 0);
      var botCenter = pos.length / 3;
      pos.push(0, -hh, 0); nrm.push(0, -1, 0);
      var capStart = pos.length / 3;
      for (i = 0; i <= seg; i += 1) {
        var th2 = (i / seg) * Math.PI * 2;
        pos.push(rTop * Math.cos(th2), hh, rTop * Math.sin(th2)); nrm.push(0, 1, 0);
        pos.push(rBot * Math.cos(th2), -hh, rBot * Math.sin(th2)); nrm.push(0, -1, 0);
      }
      for (i = 0; i < seg; i += 1) {
        var tc0 = capStart + i * 2, tc1 = tc0 + 2;
        var bc0 = tc0 + 1, bc1 = tc1 + 1;
        idx.push(topCenter, tc1, tc0, botCenter, bc0, bc1);
      }
      return { positions: new Float32Array(pos), normals: new Float32Array(nrm), indices: new Uint16Array(idx) };
    },

    torus: function (R, r, segU, segV) {
      segU = segU || 22; segV = segV || 12;
      var pos = [], nrm = [], idx = [];
      for (var u = 0; u <= segU; u += 1) {
        var phi = (u / segU) * Math.PI * 2;
        var cp = Math.cos(phi), sp = Math.sin(phi);
        for (var v = 0; v <= segV; v += 1) {
          var th = (v / segV) * Math.PI * 2;
          var ct = Math.cos(th), st = Math.sin(th);
          var rr = R + r * ct;
          pos.push(rr * cp, r * st, rr * sp);
          nrm.push(ct * cp, st, ct * sp);
        }
      }
      var row = segV + 1;
      for (u = 0; u < segU; u += 1) {
        for (v = 0; v < segV; v += 1) {
          var i0 = u * row + v, i1 = i0 + 1, i2 = (u + 1) * row + v, i3 = i2 + 1;
          idx.push(i0, i2, i1, i1, i2, i3);
        }
      }
      return { positions: new Float32Array(pos), normals: new Float32Array(nrm), indices: new Uint16Array(idx) };
    },

    sphere: function (r, segU, segV) {
      segU = segU || 16; segV = segV || 12;
      var pos = [], nrm = [], idx = [];
      for (var v = 0; v <= segV; v += 1) {
        var th = (v / segV) * Math.PI;
        var st = Math.sin(th), ct = Math.cos(th);
        for (var u = 0; u <= segU; u += 1) {
          var phi = (u / segU) * Math.PI * 2;
          var nx = st * Math.cos(phi), ny = ct, nz = st * Math.sin(phi);
          pos.push(r * nx, r * ny, r * nz);
          nrm.push(nx, ny, nz);
        }
      }
      var row = segU + 1;
      for (v = 0; v < segV; v += 1) {
        for (u = 0; u < segU; u += 1) {
          var a = v * row + u, b = a + row;
          idx.push(a, b, a + 1, a + 1, b, b + 1);
        }
      }
      return { positions: new Float32Array(pos), normals: new Float32Array(nrm), indices: new Uint16Array(idx) };
    },

    ribbonSurface: function (fn, nx, nz, sx, sz) {
      nx = nx || 22; nz = nz || 22; sx = sx || 4.4; sz = sz || 4.4;
      var pos = [], nrm = [], idx = [];
      var eps = 0.05;
      for (var iz = 0; iz <= nz; iz += 1) {
        var vz = iz / nz;
        var z = (vz - 0.5) * sz;
        for (var ix = 0; ix <= nx; ix += 1) {
          var vx = ix / nx;
          var x = (vx - 0.5) * sx;
          var y = fn(vx, vz);
          var dx = (fn(vx + eps, vz) - fn(vx - eps, vz)) / (2 * eps * sx);
          var dz = (fn(vx, vz + eps) - fn(vx, vz - eps)) / (2 * eps * sz);
          var l = Math.hypot(-dx, 1, -dz) || 1;
          pos.push(x, y, z);
          nrm.push(-dx / l, 1 / l, -dz / l);
        }
      }
      var row = nx + 1;
      for (iz = 0; iz < nz; iz += 1) {
        for (ix = 0; ix < nx; ix += 1) {
          var a = iz * row + ix, b = a + row;
          idx.push(a, b, a + 1, a + 1, b, b + 1);
        }
      }
      return { positions: new Float32Array(pos), normals: new Float32Array(nrm), indices: new Uint16Array(idx) };
    },

    octahedron: function (r) {
      r = r || 0.5;
      var vtx = [
        [0, r, 0], [r, 0, 0], [0, 0, r],
        [-r, 0, 0], [0, 0, -r], [0, -r, 0],
      ];
      var tris = [
        [0, 2, 1], [0, 1, 4], [0, 4, 3], [0, 3, 2],
        [5, 1, 2], [5, 4, 1], [5, 3, 4], [5, 2, 3],
      ];
      var pos = [], nrm = [], idx = [];
      for (var t = 0; t < tris.length; t += 1) {
        var a = vtx[tris[t][0]], b = vtx[tris[t][1]], c = vtx[tris[t][2]];
        var ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
        var vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
        var nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
        var l = Math.hypot(nx, ny, nz) || 1;
        nx /= l; ny /= l; nz /= l;
        var base = t * 3;
        pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
        nrm.push(nx, ny, nz, nx, ny, nz, nx, ny, nz);
        idx.push(base, base + 1, base + 2);
      }
      return { positions: new Float32Array(pos), normals: new Float32Array(nrm), indices: new Uint16Array(idx) };
    },

    cone: function (r, h, seg) {
      r = r || 0.35; h = h || 0.8; seg = seg || 14;
      var pos = [], nrm = [], idx = [];
      var hy = h * 0.5;
      var slope = r / Math.max(0.05, h);
      var nl = Math.hypot(1, slope) || 1;
      for (var i = 0; i <= seg; i += 1) {
        var th = (i / seg) * Math.PI * 2;
        var ct = Math.cos(th), st = Math.sin(th);
        pos.push(r * ct, -hy, r * st, 0, hy, 0);
        nrm.push(ct / nl, slope / nl, st / nl, ct / nl, slope / nl, st / nl);
      }
      for (var k = 0; k < seg; k += 1) {
        var a = k * 2, b = a + 2, c = a + 1;
        idx.push(a, c, b);
      }
      var bc = pos.length / 3;
      pos.push(0, -hy, 0);
      nrm.push(0, -1, 0);
      for (var m = 0; m <= seg; m += 1) {
        var ph = (m / seg) * Math.PI * 2;
        pos.push(r * Math.cos(ph), -hy, r * Math.sin(ph));
        nrm.push(0, -1, 0);
      }
      for (var j = 0; j < seg; j += 1) {
        idx.push(bc, bc + 2 + j, bc + 1 + j);
      }
      return { positions: new Float32Array(pos), normals: new Float32Array(nrm), indices: new Uint16Array(idx) };
    },

    helixTube: function (r, h, turns, seg, tubeR) {
      r = r || 0.42; h = h || 1.1; turns = turns || 3.5; seg = seg || 42; tubeR = tubeR || 0.055;
      var sides = 6;
      var pos = [], nrm = [], idx = [];
      for (var i = 0; i <= seg; i += 1) {
        var u = i / seg;
        var a = u * Math.PI * 2 * turns;
        var cx = r * Math.cos(a), cy = (u - 0.5) * h, cz = r * Math.sin(a);
        var rx = Math.cos(a), rz = Math.sin(a);
        for (var j = 0; j <= sides; j += 1) {
          var v = (j / sides) * Math.PI * 2;
          var cv = Math.cos(v), sv = Math.sin(v);
          var nx = cv * rx, ny = sv, nz = cv * rz;
          pos.push(cx + tubeR * nx, cy + tubeR * ny, cz + tubeR * nz);
          nrm.push(nx, ny, nz);
        }
      }
      var row = sides + 1;
      for (var ii = 0; ii < seg; ii += 1) {
        for (var jj = 0; jj < sides; jj += 1) {
          var i0 = ii * row + jj, i1 = i0 + 1, i2 = (ii + 1) * row + jj, i3 = i2 + 1;
          idx.push(i0, i2, i1, i1, i2, i3);
        }
      }
      return { positions: new Float32Array(pos), normals: new Float32Array(nrm), indices: new Uint16Array(idx) };
    },

    gridLines: function (size, div) {
      size = size || 6; div = div || 10;
      var step = size / div, half = size * 0.5;
      var pts = [];
      for (var i = 0; i <= div; i += 1) {
        var c = -half + i * step;
        pts.push(-half, 0, c, half, 0, c);
        pts.push(c, 0, -half, c, 0, half);
      }
      return new Float32Array(pts);
    },
  };

  /* WebGL1 Shaders (Compatible Across Hardware GPU and Headless Chromium SwiftShader) */
  var VS_MESH = [
    "attribute vec3 aPos;",
    "attribute vec3 aNrm;",
    "uniform mat4 uMVP;",
    "uniform mat4 uModel;",
    "uniform mat3 uNrmMat;",
    "varying vec3 vWorld;",
    "varying vec3 vNrm;",
    "void main(){",
    "  vec4 w = uModel * vec4(aPos, 1.0);",
    "  vWorld = w.xyz;",
    "  vNrm = normalize(uNrmMat * aNrm);",
    "  gl_Position = uMVP * vec4(aPos, 1.0);",
    "}",
  ].join("\n");

  var FS_MESH = [
    "precision mediump float;",
    "varying vec3 vWorld;",
    "varying vec3 vNrm;",
    "uniform vec3 uCam;",
    "uniform vec3 uColor;",
    "uniform vec3 uEmissive;",
    "uniform vec3 uRimColor;",
    "uniform float uMetal;",
    "uniform float uHeat;",
    "uniform vec3 uSunDir;",
    "uniform vec3 uScanOrigin;",
    "uniform float uScanRadius;",
    "uniform float uScanWidth;",
    "uniform float uScanActive;",
    "uniform float uTime;",
    "void main(){",
    "  vec3 N = normalize(vNrm);",
    "  vec3 V = normalize(uCam - vWorld);",
    "  vec3 L1 = normalize(uSunDir);",
    "  vec3 L2 = normalize(vec3(-2.5, 1.8, -2.0));",
    "  float d1 = max(dot(N, L1), 0.0);",
    "  float d2 = max(dot(N, L2), 0.0);",
    "  float hemi = 0.5 + 0.5 * N.y;",
    "  vec3 H1 = normalize(L1 + V);",
    "  float spec = pow(max(dot(N, H1), 0.0), mix(14.0, 44.0, uMetal));",
    "  float fres = pow(1.0 - max(dot(N, V), 0.0), 2.5);",
    "  vec3 lit = uColor * (0.24 + 0.34 * hemi + 0.78 * d1 + 0.28 * d2);",
    "  lit += mix(vec3(0.22), uColor, uMetal) * spec * 0.58;",
    "  lit += mix(uRimColor, vec3(0.96, 0.56, 0.24), 0.28 * d2) * fres * 0.46;",
    "  float contour = pow(max(0.0, sin((vWorld.y * 14.0) - uTime * 2.1)), 12.0);",
    "  lit += uRimColor * contour * (0.08 + 0.14 * uMetal);",
    "  lit += uEmissive;",
    "  if (uHeat > 0.01) {",
    "    vec3 hot = mix(vec3(0.99, 0.72, 0.16), vec3(0.99, 0.34, 0.44), clamp(uHeat, 0.0, 1.0));",
    "    lit = mix(lit, hot + uRimColor * 0.2, clamp(uHeat * 0.78, 0.0, 0.85));",
    "  }",
    "  if (uScanActive > 0.01) {",
    "    float sd = distance(vWorld, uScanOrigin);",
    "    float ring = exp(-pow((sd - uScanRadius) / max(0.08, uScanWidth), 2.0));",
    "    float echoRing = exp(-pow((sd - (uScanRadius - 0.65)) / 0.16, 2.0)) * 0.45;",
    "    lit += vec3(0.37, 0.92, 0.83) * (ring + echoRing) * uScanActive * 1.45;",
    "  }",
    "  gl_FragColor = vec4(clamp(lit, 0.0, 1.0), 1.0);",
    "}",
  ].join("\n");

  var VS_POINTS = [
    "attribute vec3 aPos;",
    "attribute vec3 aCol;",
    "attribute float aSize;",
    "uniform mat4 uVP;",
    "uniform float uDpr;",
    "varying vec3 vCol;",
    "void main(){",
    "  vCol = aCol;",
    "  vec4 clip = uVP * vec4(aPos, 1.0);",
    "  gl_Position = clip;",
    "  gl_PointSize = clamp((aSize * uDpr) / max(0.8, clip.w * 0.34), 2.0, 26.0);",
    "}",
  ].join("\n");

  var FS_POINTS = [
    "precision mediump float;",
    "varying vec3 vCol;",
    "void main(){",
    "  vec2 c = gl_PointCoord - vec2(0.5);",
    "  float d = dot(c, c);",
    "  if (d > 0.25) discard;",
    "  float a = smoothstep(0.25, 0.01, d);",
    "  gl_FragColor = vec4(vCol, a);",
    "}",
  ].join("\n");

  var VS_LINES = [
    "attribute vec3 aPos;",
    "uniform mat4 uVP;",
    "void main(){",
    "  gl_Position = uVP * vec4(aPos, 1.0);",
    "}",
  ].join("\n");

  var FS_LINES = [
    "precision mediump float;",
    "uniform vec3 uCol;",
    "uniform float uAlpha;",
    "void main(){",
    "  gl_FragColor = vec4(uCol, uAlpha);",
    "}",
  ].join("\n");

  function compileProgram(gl, vsSrc, fsSrc) {
    function makeShader(type, src) {
      var sh = gl.createShader(type);
      gl.shaderSource(sh, src);
      gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
        totalGlErrors += 1;
        gl.deleteShader(sh);
        return null;
      }
      return sh;
    }
    var vs = makeShader(gl.VERTEX_SHADER, vsSrc);
    var fs = makeShader(gl.FRAGMENT_SHADER, fsSrc);
    if (!vs || !fs) return null;
    var prog = gl.createProgram();
    gl.attachShader(prog, vs);
    gl.attachShader(prog, fs);
    gl.linkProgram(prog);
    gl.deleteShader(vs);
    gl.deleteShader(fs);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
      totalGlErrors += 1;
      gl.deleteProgram(prog);
      return null;
    }
    return prog;
  }

  function createGlResources(gl) {
    var pMesh = compileProgram(gl, VS_MESH, FS_MESH);
    var pPts = compileProgram(gl, VS_POINTS, FS_POINTS);
    var pLine = compileProgram(gl, VS_LINES, FS_LINES);
    if (!pMesh || !pPts || !pLine) return null;
    return {
      pMesh: pMesh,
      aMeshPos: gl.getAttribLocation(pMesh, "aPos"),
      aMeshNrm: gl.getAttribLocation(pMesh, "aNrm"),
      uMesh: {
        uMVP: gl.getUniformLocation(pMesh, "uMVP"),
        uModel: gl.getUniformLocation(pMesh, "uModel"),
        uNrmMat: gl.getUniformLocation(pMesh, "uNrmMat"),
        uCam: gl.getUniformLocation(pMesh, "uCam"),
        uColor: gl.getUniformLocation(pMesh, "uColor"),
        uEmissive: gl.getUniformLocation(pMesh, "uEmissive"),
        uRimColor: gl.getUniformLocation(pMesh, "uRimColor"),
        uMetal: gl.getUniformLocation(pMesh, "uMetal"),
        uHeat: gl.getUniformLocation(pMesh, "uHeat"),
        uSunDir: gl.getUniformLocation(pMesh, "uSunDir"),
        uScanOrigin: gl.getUniformLocation(pMesh, "uScanOrigin"),
        uScanRadius: gl.getUniformLocation(pMesh, "uScanRadius"),
        uScanWidth: gl.getUniformLocation(pMesh, "uScanWidth"),
        uScanActive: gl.getUniformLocation(pMesh, "uScanActive"),
        uTime: gl.getUniformLocation(pMesh, "uTime"),
      },
      pPts: pPts,
      aPtPos: gl.getAttribLocation(pPts, "aPos"),
      aPtCol: gl.getAttribLocation(pPts, "aCol"),
      aPtSize: gl.getAttribLocation(pPts, "aSize"),
      uPtVP: gl.getUniformLocation(pPts, "uVP"),
      uPtDpr: gl.getUniformLocation(pPts, "uDpr"),
      pLine: pLine,
      aLinePos: gl.getAttribLocation(pLine, "aPos"),
      uLineVP: gl.getUniformLocation(pLine, "uVP"),
      uLineCol: gl.getUniformLocation(pLine, "uCol"),
      uLineAlpha: gl.getUniformLocation(pLine, "uAlpha"),
      ptPosBuf: gl.createBuffer(),
      ptColBuf: gl.createBuffer(),
      ptSizeBuf: gl.createBuffer(),
      lineBuf: gl.createBuffer(),
      meshCache: new WeakMap(),
    };
  }

  function isNearViewport(el) {
    if (!el || !el.getBoundingClientRect) return false;
    var r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    var vh = window.innerHeight || document.documentElement.clientHeight || 900;
    return r.bottom >= -160 && r.top <= vh + 160;
  }

  function attachCanvasDirectListeners(stage, canvas) {
    if (!canvas || canvas.dataset.obpCanvasHooks) return;
    canvas.dataset.obpCanvasHooks = "1";
    if (!canvas.hasAttribute("tabindex")) canvas.setAttribute("tabindex", "0");
    canvas.removeAttribute("aria-hidden");
    if (!canvas.getAttribute("role")) canvas.setAttribute("role", "img");
    if (!canvas.getAttribute("aria-label")) canvas.setAttribute("aria-label", "Interactive 3D WebGL engineering scene (use arrow keys to orbit, +/- to zoom)");
    canvas.addEventListener("pointerdown", function (ev) {
      stage.dragging = true;
      stage._dragLastX = ev.clientX;
      stage._dragLastY = ev.clientY;
    });
    canvas.addEventListener("keydown", function (ev) {
      var handled = true;
      if (ev.key === "ArrowLeft") stage.cam.yaw -= 0.14;
      else if (ev.key === "ArrowRight") stage.cam.yaw += 0.14;
      else if (ev.key === "ArrowUp") stage.cam.pitch = Math.min(1.2, stage.cam.pitch + 0.10);
      else if (ev.key === "ArrowDown") stage.cam.pitch = Math.max(-0.9, stage.cam.pitch - 0.10);
      else if (ev.key === "+" || ev.key === "=") stage.cam.dist = Math.max(2.6, stage.cam.dist - 0.35);
      else if (ev.key === "-" || ev.key === "_") stage.cam.dist = Math.min(9.0, stage.cam.dist + 0.35);
      else if (ev.key === "r" || ev.key === "R") {
        stage.cam = { yaw: -0.45, pitch: 0.42, dist: 5.2, tx: 0, ty: 0.15, tz: 0 };
      } else {
        handled = false;
      }
      if (handled) {
        ev.preventDefault();
        stage.targetCamera = { yaw: stage.cam.yaw, pitch: stage.cam.pitch, dist: stage.cam.dist, tx: stage.cam.tx, ty: stage.cam.ty, tz: stage.cam.tz };
        drawStageFrame(stage, performance.now() / 1000, 0.016);
      }
    });
    canvas.addEventListener("webglcontextlost", function (ev) {
      ev.preventDefault();
      stage.gl = null;
      stage.glRes = null;
      activeGlStages = activeGlStages.filter(function (s) { return s !== stage; });
    });
    canvas.addEventListener("webglcontextrestored", function () {
      stage.forceCanvas2d = false;
      if (stage.visible) {
        drawStageFrame(stage, performance.now() / 1000, 0.016);
        ensureLoop();
      }
    });
  }

  function releaseStageGl(stage) {
    if (!stage || !stage.gl) return;
    var gl = stage.gl;
    var oldCanvas = stage.canvas;
    var res = stage.glRes;
    if (res) {
      [res.ptPosBuf, res.ptColBuf, res.ptSizeBuf, res.lineBuf].forEach(function (b) { if (b) gl.deleteBuffer(b); });
      stage.buffers.forEach(function (bufs) {
        if (bufs.pos) gl.deleteBuffer(bufs.pos);
        if (bufs.nrm) gl.deleteBuffer(bufs.nrm);
        if (bufs.idx) gl.deleteBuffer(bufs.idx);
      });
      stage.buffers = [];
      if (res.pMesh) gl.deleteProgram(res.pMesh);
      if (res.pPts) gl.deleteProgram(res.pPts);
      if (res.pLine) gl.deleteProgram(res.pLine);
    }
    if (oldCanvas && oldCanvas.parentNode) {
      var freshCanvas = oldCanvas.cloneNode(false);
      freshCanvas.dataset.obp3dBound = "1";
      delete freshCanvas.dataset.obpCanvasHooks;
      if (stage.io) {
        try { stage.io.unobserve(oldCanvas); } catch (_e) {}
      }
      oldCanvas.parentNode.replaceChild(freshCanvas, oldCanvas);
      stage.canvas = freshCanvas;
      attachCanvasDirectListeners(stage, freshCanvas);
      if (stage.io) {
        try { stage.io.observe(freshCanvas); } catch (_e) {}
      }
    }
    var ext = gl.getExtension("WEBGL_lose_context");
    if (ext) { try { ext.loseContext(); } catch (_e) {} }
    stage.gl = null;
    stage.glRes = null;
    activeGlStages = activeGlStages.filter(function (s) { return s !== stage; });
  }

  function ensureStageContext(stage) {
    if (mode !== "full") return "eco";
    var isSecondary = Boolean(SECONDARY_CANVAS_IDS[stage.id]);
    if (isSecondary && isAdaptiveConstrained() && !stage.userOptIn) {
      if (stage.gl) releaseStageGl(stage);
      ensureOptInButton(stage);
      if (!stage.ctx2d) {
        try { stage.ctx2d = stage.canvas.getContext("2d"); } catch (_e) { stage.ctx2d = null; }
      }
      return stage.ctx2d ? "canvas2d" : "none";
    }
    if (stage.gl) {
      if (typeof stage.gl.isContextLost === "function" && stage.gl.isContextLost()) {
        releaseStageGl(stage);
      } else {
        stage.lastUsed = Date.now();
        return "webgl";
      }
    }
    if (!stage.forceCanvas2d) {
      // Strict LRU eviction: always release least-recently-used offscreen secondary stage first so main 7-GLB Three.js renderer never loses context
      while (activeGlStages.length >= MAX_GL_CONTEXTS) {
        var sorted = activeGlStages.slice().sort(function (a, b) {
          if (a.visible !== b.visible) return a.visible ? 1 : -1;
          return (a.lastUsed || 0) - (b.lastUsed || 0);
        });
        var victim = sorted[0];
        if (!victim || victim === stage) break;
        releaseStageGl(victim);
      }
      if (activeGlStages.length < MAX_GL_CONTEXTS) {
        var gl = null;
        try {
          gl = stage.canvas.getContext("webgl", { alpha: true, antialias: true, preserveDrawingBuffer: true });
        } catch (_e) {
          gl = null;
        }
        if (gl && !(typeof gl.isContextLost === "function" && gl.isContextLost())) {
          var res = createGlResources(gl);
          if (res) {
            stage.gl = gl;
            stage.glRes = res;
            stage.buffers = [];
            stage.lastUsed = Date.now();
            activeGlStages.push(stage);
            return "webgl";
          }
        }
        stage.forceCanvas2d = true;
      }
    }
    if (!stage.ctx2d) {
      try {
        stage.ctx2d = stage.canvas.getContext("2d");
      } catch (_e) {
        stage.ctx2d = null;
      }
    }
    return stage.ctx2d ? "canvas2d" : "none";
  }

  function buildSceneHelper(_stage) {
    var items = [];
    var particles = [];
    var lines = [];
    return {
      Geo: Geo,
      addMesh: function (geo, opts) {
        opts = opts || {};
        items.push({
          geo: geo,
          pos: opts.pos || [0, 0, 0],
          rot: opts.rot || [0, 0, 0],
          scl: opts.scl || [1, 1, 1],
          color: hexToRgb(opts.color || "#94A3B8"),
          emissive: hexToRgb(opts.emissive || "#000000"),
          rim: hexToRgb(opts.rim || "#5EEAD4"),
          metal: opts.metal != null ? opts.metal : 0.45,
          heat: opts.heat || 0,
        });
      },
      addParticles: function (ptsArr, colsArr, sizesArr) {
        for (var i = 0; i < ptsArr.length; i += 3) {
          particles.push({
            x: ptsArr[i], y: ptsArr[i + 1], z: ptsArr[i + 2],
            r: colsArr[i], g: colsArr[i + 1], b: colsArr[i + 2],
            s: sizesArr[i / 3] || 10,
          });
        }
      },
      addLineSegment: function (p1, p2, col, alpha) {
        lines.push({ p1: p1, p2: p2, col: hexToRgb(col || "#5EEAD4"), alpha: alpha != null ? alpha : 0.55 });
      },
      addGrid: function (y, size, div, col, alpha) {
        var g = Geo.gridLines(size, div);
        for (var i = 0; i < g.length; i += 6) {
          lines.push({
            p1: [g[i], y, g[i + 2]],
            p2: [g[i + 3], y, g[i + 5]],
            col: hexToRgb(col || "#1E293B"),
            alpha: alpha != null ? alpha : 0.6,
          });
        }
      },
      _items: items,
      _particles: particles,
      _lines: lines,
    };
  }

  function renderWebGL(stage, drawCtx, eye, vp, camTarget, tSec) {
    var gl = stage.gl;
    var r = stage.glRes;
    var dpr = Math.min(window.devicePixelRatio || 1, 1.75);
    var w = stage.canvas.width;
    var h = stage.canvas.height;
    gl.viewport(0, 0, w, h);
    gl.clearColor(0.035, 0.051, 0.071, stage.transparentBg ? 0.0 : 1.0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.disable(gl.BLEND);

    var sun = stage.sunDir || [2.8, 4.4, 3.2];
    gl.useProgram(r.pMesh);
    gl.uniform3f(r.uMesh.uCam, eye[0], eye[1], eye[2]);
    gl.uniform3f(r.uMesh.uSunDir, sun[0], sun[1], sun[2]);
    gl.uniform3f(r.uMesh.uScanOrigin, 0, 0.3, 0);
    gl.uniform1f(r.uMesh.uScanRadius, stage.scanRadius);
    gl.uniform1f(r.uMesh.uScanWidth, 0.52);
    gl.uniform1f(r.uMesh.uScanActive, stage.scanActive);
    if (r.uMesh.uTime) gl.uniform1f(r.uMesh.uTime, (tSec || 0) % 1000.0);

    drawCtx._items.forEach(function (it) {
      var cached = r.meshCache.get(it.geo);
      if (!cached) {
        var pb = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, pb);
        gl.bufferData(gl.ARRAY_BUFFER, it.geo.positions, gl.STATIC_DRAW);
        var nb = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, nb);
        gl.bufferData(gl.ARRAY_BUFFER, it.geo.normals, gl.STATIC_DRAW);
        var ib = gl.createBuffer();
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, it.geo.indices, gl.STATIC_DRAW);
        cached = { pos: pb, nrm: nb, idx: ib, count: it.geo.indices.length };
        r.meshCache.set(it.geo, cached);
        stage.buffers.push(cached);
      }
      var model = M4.trs(it.pos, it.rot, it.scl);
      var mvp = M4.multiply(vp, model);
      var nm3 = M4.normalMat3(model);
      gl.uniformMatrix4fv(r.uMesh.uMVP, false, mvp);
      gl.uniformMatrix4fv(r.uMesh.uModel, false, model);
      gl.uniformMatrix3fv(r.uMesh.uNrmMat, false, nm3);
      gl.uniform3fv(r.uMesh.uColor, it.color);
      gl.uniform3fv(r.uMesh.uEmissive, it.emissive);
      gl.uniform3fv(r.uMesh.uRimColor, it.rim);
      gl.uniform1f(r.uMesh.uMetal, it.metal);
      gl.uniform1f(r.uMesh.uHeat, it.heat);

      gl.bindBuffer(gl.ARRAY_BUFFER, cached.pos);
      gl.enableVertexAttribArray(r.aMeshPos);
      gl.vertexAttribPointer(r.aMeshPos, 3, gl.FLOAT, false, 0, 0);

      gl.bindBuffer(gl.ARRAY_BUFFER, cached.nrm);
      gl.enableVertexAttribArray(r.aMeshNrm);
      gl.vertexAttribPointer(r.aMeshNrm, 3, gl.FLOAT, false, 0, 0);

      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, cached.idx);
      gl.drawElements(gl.TRIANGLES, cached.count, gl.UNSIGNED_SHORT, 0);
    });

    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);

    if (drawCtx._lines.length) {
      gl.useProgram(r.pLine);
      gl.uniformMatrix4fv(r.uLineVP, false, vp);
      var groups = {};
      drawCtx._lines.forEach(function (ln) {
        var k = ln.col.join(",") + "|" + ln.alpha;
        if (!groups[k]) groups[k] = { col: ln.col, alpha: ln.alpha, arr: [] };
        groups[k].arr.push(ln.p1[0], ln.p1[1], ln.p1[2], ln.p2[0], ln.p2[1], ln.p2[2]);
      });
      Object.keys(groups).forEach(function (gk) {
        var g = groups[gk];
        gl.uniform3fv(r.uLineCol, g.col);
        gl.uniform1f(r.uLineAlpha, g.alpha);
        gl.bindBuffer(gl.ARRAY_BUFFER, r.lineBuf);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(g.arr), gl.DYNAMIC_DRAW);
        gl.enableVertexAttribArray(r.aLinePos);
        gl.vertexAttribPointer(r.aLinePos, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.LINES, 0, g.arr.length / 3);
      });
    }

    if (drawCtx._particles.length) {
      gl.useProgram(r.pPts);
      gl.uniformMatrix4fv(r.uPtVP, false, vp);
      gl.uniform1f(r.uPtDpr, dpr);
      var n = drawCtx._particles.length;
      var pArr = new Float32Array(n * 3);
      var cArr = new Float32Array(n * 3);
      var sArr = new Float32Array(n);
      for (var i = 0; i < n; i += 1) {
        var pt = drawCtx._particles[i];
        pArr[i * 3] = pt.x; pArr[i * 3 + 1] = pt.y; pArr[i * 3 + 2] = pt.z;
        cArr[i * 3] = pt.r; cArr[i * 3 + 1] = pt.g; cArr[i * 3 + 2] = pt.b;
        sArr[i] = pt.s;
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, r.ptPosBuf);
      gl.bufferData(gl.ARRAY_BUFFER, pArr, gl.DYNAMIC_DRAW);
      gl.enableVertexAttribArray(r.aPtPos);
      gl.vertexAttribPointer(r.aPtPos, 3, gl.FLOAT, false, 0, 0);

      gl.bindBuffer(gl.ARRAY_BUFFER, r.ptColBuf);
      gl.bufferData(gl.ARRAY_BUFFER, cArr, gl.DYNAMIC_DRAW);
      gl.enableVertexAttribArray(r.aPtCol);
      gl.vertexAttribPointer(r.aPtCol, 3, gl.FLOAT, false, 0, 0);

      gl.bindBuffer(gl.ARRAY_BUFFER, r.ptSizeBuf);
      gl.bufferData(gl.ARRAY_BUFFER, sArr, gl.DYNAMIC_DRAW);
      gl.enableVertexAttribArray(r.aPtSize);
      gl.vertexAttribPointer(r.aPtSize, 1, gl.FLOAT, false, 0, 0);

      gl.depthMask(false);
      gl.drawArrays(gl.POINTS, 0, n);
      gl.depthMask(true);
    }

    if (camTarget) { stage.lastCamTarget = camTarget; }
  }

  /* Software Canvas2D Isometric/Perspective Fallback when WebGL Unavailable */
  function renderCanvas2DFallback(stage, drawCtx, vp) {
    var ctx = stage.ctx2d;
    if (!ctx) return;
    var w = stage.canvas.width;
    var h = stage.canvas.height;
    ctx.clearRect(0, 0, w, h);
    if (!stage.transparentBg) {
      ctx.fillStyle = "#090D12";
      ctx.fillRect(0, 0, w, h);
    }
    function project(pt) {
      var x = pt[0], y = pt[1], z = pt[2];
      var cw = vp[3] * x + vp[7] * y + vp[11] * z + vp[15];
      if (cw <= 0.1) return null;
      var nx = (vp[0] * x + vp[4] * y + vp[8] * z + vp[12]) / cw;
      var ny = (vp[1] * x + vp[5] * y + vp[9] * z + vp[13]) / cw;
      return [(nx * 0.5 + 0.5) * w, (0.5 - ny * 0.5) * h, cw];
    }
    drawCtx._lines.forEach(function (ln) {
      var a = project(ln.p1), b = project(ln.p2);
      if (!a || !b) return;
      ctx.strokeStyle = "rgba(" + Math.round(ln.col[0] * 255) + "," + Math.round(ln.col[1] * 255) + "," + Math.round(ln.col[2] * 255) + "," + ln.alpha + ")";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(a[0], a[1]);
      ctx.lineTo(b[0], b[1]);
      ctx.stroke();
    });
    var sorted = drawCtx._items.map(function (it) {
      var p = project(it.pos || [0, 0, 0]);
      return { it: it, p: p, z: p ? p[2] : 999 };
    }).sort(function (a, b) { return b.z - a.z; });
    sorted.forEach(function (entry) {
      if (!entry.p) return;
      var it = entry.it;
      var model = M4.trs(it.pos, it.rot, it.scl);
      var sc = Math.max(8, (w * 0.18) / Math.max(1.2, entry.z));
      var r = Math.min(255, Math.round((it.color[0] + it.heat * 0.5) * 235));
      var g = Math.min(255, Math.round((it.color[1] + (1 - it.heat) * 0.15) * 235));
      var b = Math.min(255, Math.round(it.color[2] * 235));
      ctx.fillStyle = "rgb(" + r + "," + g + "," + b + ")";
      ctx.strokeStyle = "rgba(94,234,212,0.55)";
      ctx.lineWidth = 1;
      var bw = Math.max(8, (model[0] || 0.4) * sc);
      var bh = Math.max(8, (model[5] || 0.4) * sc);
      ctx.fillRect(entry.p[0] - bw * 0.5, entry.p[1] - bh * 0.5, bw, bh);
      ctx.strokeRect(entry.p[0] - bw * 0.5, entry.p[1] - bh * 0.5, bw, bh);
    });
    drawCtx._particles.forEach(function (pt) {
      var p = project([pt.x, pt.y, pt.z]);
      if (!p) return;
      ctx.fillStyle = "rgb(" + Math.round(pt.r * 255) + "," + Math.round(pt.g * 255) + "," + Math.round(pt.b * 255) + ")";
      ctx.beginPath();
      ctx.arc(p[0], p[1], Math.max(2, (pt.s || 8) * 0.35), 0, Math.PI * 2);
      ctx.fill();
    });
  }

  function resizeStageCanvas(stage) {
    var host = stage.canvas.parentElement;
    if (!host) return false;
    var cw = host.clientWidth || 320;
    var ch = host.clientHeight || 220;
    var dpr = Math.min(window.devicePixelRatio || 1, 1.75);
    var tw = Math.max(160, Math.round(cw * dpr));
    var th = Math.max(120, Math.round(ch * dpr));
    if (stage.canvas.width !== tw || stage.canvas.height !== th) {
      stage.canvas.width = tw;
      stage.canvas.height = th;
    }
    return cw > 0 && ch > 0;
  }

  function drawStageFrame(stage, tSec, dt) {
    if (!stage.visible || mode !== "full") return;
    if (!resizeStageCanvas(stage)) return;
    var backend = ensureStageContext(stage);
    if (backend === "none" || backend === "eco") return;

    stage.engine = backend;
    var targetCam = stage.targetCamera || { yaw: -0.45, pitch: 0.42, dist: 5.2, tx: 0, ty: 0.15, tz: 0 };
    if (stage.state.autoOrbit && !stage.dragging && !prefersReduced()) {
      targetCam.yaw += dt * 0.42;
    }
    if (!stage.dragging) {
      stage.cam.yaw += (targetCam.yaw - stage.cam.yaw) * 0.08;
      stage.cam.pitch += (targetCam.pitch - stage.cam.pitch) * 0.08;
      stage.cam.dist += (targetCam.dist - stage.cam.dist) * 0.08;
      stage.cam.tx += ((targetCam.tx || 0) - stage.cam.tx) * 0.08;
      stage.cam.ty += ((targetCam.ty || 0) - stage.cam.ty) * 0.08;
      stage.cam.tz += ((targetCam.tz || 0) - stage.cam.tz) * 0.08;
    }
    stage.pointerX += (stage.targetPointerX - stage.pointerX) * 0.12;
    stage.pointerY += (stage.targetPointerY - stage.pointerY) * 0.12;

    if (stage.scanActive > 0) {
      stage.scanRadius += dt * 4.2;
      if (stage.scanRadius > 7.5) {
        stage.scanActive = 0;
        stage.scanRadius = -1;
      }
    }

    var scrollYaw = (!stage.dragging && !prefersReduced()) ? ((scrollProgress - 0.5) * 0.22) : 0;
    var scrollPitch = (!stage.dragging && !prefersReduced()) ? (Math.sin(scrollProgress * Math.PI) * 0.06) : 0;
    var yaw = stage.cam.yaw + stage.pointerX * 0.22 + scrollYaw;
    var pitch = Math.max(-1.1, Math.min(1.25, stage.cam.pitch + stage.pointerY * 0.14 + scrollPitch));
    var d = stage.cam.dist;
    var ex = stage.cam.tx + d * Math.cos(pitch) * Math.sin(yaw);
    var ey = stage.cam.ty + d * Math.sin(pitch);
    var ez = stage.cam.tz + d * Math.cos(pitch) * Math.cos(yaw);
    var eye = [ex, ey, ez];
    var center = [stage.cam.tx, stage.cam.ty, stage.cam.tz];
    var aspect = stage.canvas.width / Math.max(1, stage.canvas.height);
    var proj = M4.perspective(0.76, aspect, 0.1, 60.0);
    var view = M4.lookAt(eye, center, [0, 1, 0]);
    var vp = M4.multiply(proj, view);

    var helper = buildSceneHelper(stage);
    var sceneFn = registries[stage.sceneName];
    if (typeof sceneFn === "function") {
      sceneFn(helper, {
        t: prefersReduced() ? 0 : tSec,
        dt: dt,
        state: stage.state,
        scroll: scrollProgress,
        stage: stage,
        reduced: prefersReduced(),
        lang: lang(),
      });
    }

    if (backend === "webgl") renderWebGL(stage, helper, eye, vp, center, prefersReduced() ? 0 : tSec);
    else renderCanvas2DFallback(stage, helper, vp);
    frameCounter += 1;
  }

  function loop(nowMs) {
    rafId = null;
    if (document.hidden || mode !== "full") return;
    if (document.documentElement.classList.contains("motion-paused")) return;
    if (!lastTickMs) lastTickMs = nowMs;
    var dt = Math.min(0.06, Math.max(0.008, (nowMs - lastTickMs) / 1000));
    lastTickMs = nowMs;
    var tSec = nowMs / 1000;
    var anyVisible = false;

    for (var i = 0; i < stages.length; i += 1) {
      if (stages[i].visible) {
        anyVisible = true;
        drawStageFrame(stages[i], tSec, dt);
      }
    }
    if (anyVisible && (!prefersReduced() || stages.some(function (s) { return s.scanActive > 0; }))) {
      rafId = window.requestAnimationFrame(loop);
    }
  }

  function ensureLoop() {
    if (mode !== "full" || document.hidden) return;
    if (!rafId) rafId = window.requestAnimationFrame(loop);
  }

  function updateGlobalModeBtn() {
    document.documentElement.setAttribute("data-3d-mode", mode);
    var btn = document.getElementById("engine3d-mode-btn");
    if (btn) {
      var isId = lang() === "id";
      var label = mode === "full" ? (isId ? "3D: Penuh" : "3D: Full") : (isId ? "3D: Hemat" : "3D: Eco");
      btn.setAttribute("aria-pressed", mode === "full" ? "true" : "false");
      btn.classList.toggle("is-active", mode === "full");
      btn.textContent = label;
      btn.setAttribute("aria-label", label + " - " + (isId ? "Ubah detail grafis 3D (Penuh / Hemat)" : "Switch 3D graphics detail (Full / Eco)"));
    }
  }

  function setMode(nextMode) {
    mode = nextMode === "eco" ? "eco" : "full";
    try { localStorage.setItem(STORAGE_KEY, mode); } catch (_e) {}
    updateGlobalModeBtn();
    if (mode === "eco") {
      stages.slice().forEach(function (s) {
        releaseStageGl(s);
        ensureOptInButton(s);
      });
      document.querySelectorAll(".webgl-stage-shell .webgl-hud-status").forEach(function (el) {
        el.textContent = lang() === "id" ? "Mode Eco 2D aktif (klik Muat Visual 3D)" : "Eco 2D Mode Active (click Load 3D Visual)";
      });
    } else {
      stages.forEach(function (s) {
        s.userOptIn = true;
        ensureOptInButton(s);
        if (s.visible) drawStageFrame(s, performance.now() / 1000, 0.016);
      });
      document.querySelectorAll(".webgl-stage-shell .webgl-hud-status").forEach(function (el) {
        el.textContent = lang() === "id" ? "Orbit Interaktif Aktif" : "Interactive Orbit Active";
      });
      ensureLoop();
    }
    try { window.dispatchEvent(new CustomEvent("obp:3dmode", { detail: { mode: mode } })); } catch (_e2) {}
  }

  function mountCanvas(canvas) {
    if (!canvas || canvas.dataset.obp3dBound) return null;
    canvas.dataset.obp3dBound = "1";
    var sceneName = canvas.getAttribute("data-3d-scene") || "purdue-tower-3d";
    var stage = {
      id: canvas.id || ("stage-3d-" + (stages.length + 1)),
      canvas: canvas,
      sceneName: sceneName,
      param: canvas.getAttribute("data-3d-param") || "",
      transparentBg: canvas.hasAttribute("data-3d-transparent"),
      state: { mode: "auto", preset: "power", tempC: 62.4, loadA: 25.64, hour: 13, layer: 1, spread: 62, pulse: 0 },
      cam: { yaw: -0.45, pitch: 0.42, dist: 5.2, tx: 0, ty: 0.15, tz: 0 },
      targetCamera: { yaw: -0.45, pitch: 0.42, dist: 5.2, tx: 0, ty: 0.15, tz: 0 },
      dragging: false,
      pointerX: 0,
      pointerY: 0,
      targetPointerX: 0,
      targetPointerY: 0,
      scanActive: 0,
      scanRadius: -1,
      visible: isNearViewport(canvas),
      lastUsed: Date.now(),
      _dragLastX: 0,
      _dragLastY: 0,
      io: null,
      gl: null,
      glRes: null,
      ctx2d: null,
      buffers: [],
      engine: "pending",
    };

    attachCanvasDirectListeners(stage, canvas);

    window.addEventListener("pointermove", function (ev) {
      if (stage.dragging) {
        var dx = ev.clientX - stage._dragLastX;
        var dy = ev.clientY - stage._dragLastY;
        stage._dragLastX = ev.clientX;
        stage._dragLastY = ev.clientY;
        stage.cam.yaw -= dx * 0.008;
        stage.cam.pitch = Math.max(-0.9, Math.min(1.2, stage.cam.pitch + dy * 0.008));
        stage.targetCamera.yaw = stage.cam.yaw;
        stage.targetCamera.pitch = stage.cam.pitch;
        drawStageFrame(stage, performance.now() / 1000, 0.016);
      } else if (ev.target === stage.canvas) {
        var rect = stage.canvas.getBoundingClientRect();
        if (rect.width > 0 && rect.height > 0) {
          stage.targetPointerX = ((ev.clientX - rect.left) / rect.width) - 0.5;
          stage.targetPointerY = ((ev.clientY - rect.top) / rect.height) - 0.5;
        }
      }
    });
    window.addEventListener("pointerup", function () { stage.dragging = false; });

    if (typeof IntersectionObserver === "function") {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (ent) {
          stage.visible = ent.isIntersecting;
          if (!stage.visible) releaseStageGl(stage);
          else ensureLoop();
        });
      }, { rootMargin: "160px 0px" });
      stage.io = io;
      io.observe(canvas);
    }

    if (typeof ResizeObserver === "function" && canvas.parentElement) {
      var ro = new ResizeObserver(function () {
        if (stage.visible) drawStageFrame(stage, performance.now() / 1000, 0.016);
      });
      ro.observe(canvas.parentElement);
    }

    stages.push(stage);
    return stage;
  }

  function updateScroll() {
    var docH = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    scrollProgress = Math.max(0, Math.min(1, (window.scrollY || 0) / docH));
  }

  function boot() {
    updateGlobalModeBtn();
    var btn = document.getElementById("engine3d-mode-btn");
    if (btn && !btn.dataset.bound) {
      btn.dataset.bound = "1";
      btn.addEventListener("click", function () {
        setMode(mode === "full" ? "eco" : "full");
      });
    }
    window.addEventListener("scroll", updateScroll, { passive: true });
    document.addEventListener("visibilitychange", function () { if (!document.hidden) ensureLoop(); });
    window.addEventListener("obp:langchange", function () {
      updateGlobalModeBtn();
      stages.forEach(function (s) {
        if (SECONDARY_CANVAS_IDS[s.id]) ensureOptInButton(s);
      });
    });
    window.addEventListener("obp:viewmode", function () {
      stages.forEach(function (s) {
        if (SECONDARY_CANVAS_IDS[s.id] && isAdaptiveConstrained() && !s.userOptIn) {
          releaseStageGl(s);
          ensureOptInButton(s);
        } else {
          ensureOptInButton(s);
        }
      });
      ensureLoop();
    });
    window.addEventListener("obp:viewmode-full", function () {
      window.setTimeout(function () {
        stages.forEach(function (s) {
          ensureOptInButton(s);
          var r = s.canvas && s.canvas.getBoundingClientRect ? s.canvas.getBoundingClientRect() : null;
          if (r && r.width > 0 && r.height > 0) {
            s.visible = true;
            drawStageFrame(s, performance.now() / 1000, 0.016);
          }
        });
        ensureLoop();
      }, 60);
    });

    var nodes = document.querySelectorAll("canvas[data-3d-scene]");
    for (var i = 0; i < nodes.length; i += 1) {
      var st = mountCanvas(nodes[i]);
      if (st && mode === "eco") ensureOptInButton(st);
    }
    if (mode === "eco") {
      document.querySelectorAll(".webgl-stage-shell .webgl-hud-status").forEach(function (el) {
        el.textContent = lang() === "id" ? "Mode Eco 2D aktif (klik Muat Visual 3D)" : "Eco 2D Mode Active (click Load 3D Visual)";
      });
    }
    ensureLoop();
  }

  function scheduleBoot() {
    if (typeof window.requestIdleCallback === "function") {
      window.requestIdleCallback(boot, { timeout: 220 });
    } else {
      window.setTimeout(boot, 80);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", scheduleBoot);
  } else {
    scheduleBoot();
  }

  function findStages(target) {
    if (!target) return stages;
    return stages.filter(function (s) { return s.id === target || s.sceneName === target; });
  }

  window.OBP3D = {
    Geo: Geo,
    hexToRgb: hexToRgb,
    registerScene: function (name, fn) {
      registries[name] = fn;
      stages.forEach(function (s) {
        if (s.sceneName === name && s.visible) drawStageFrame(s, performance.now() / 1000, 0.016);
      });
    },
    getMode: function () { return mode; },
    setMode: setMode,
    triggerScan: function (target) {
      findStages(target).forEach(function (s) {
        s.scanRadius = -0.3;
        s.scanActive = 1.0;
        drawStageFrame(s, performance.now() / 1000, 0.016);
      });
      ensureLoop();
    },
    emitPulse: function (target) {
      findStages(target).forEach(function (s) {
        s.state.pulse = 1.0;
        drawStageFrame(s, performance.now() / 1000, 0.016);
      });
      ensureLoop();
    },
    setScene: function (target, nextSceneName) {
      findStages(target).forEach(function (s) {
        if (nextSceneName && registries[nextSceneName]) {
          s.sceneName = nextSceneName;
          if (s.canvas) s.canvas.setAttribute("data-3d-scene", nextSceneName);
          s.scanRadius = -0.3;
          s.scanActive = 1.0;
          drawStageFrame(s, performance.now() / 1000, 0.016);
        }
      });
      ensureLoop();
    },
    setSceneState: function (target, patch) {
      findStages(target).forEach(function (s) {
        Object.keys(patch || {}).forEach(function (k) {
          if (k === "targetCamera") s.targetCamera = patch[k];
          else s.state[k] = patch[k];
        });
        drawStageFrame(s, performance.now() / 1000, 0.016);
      });
      ensureLoop();
    },
    resetView: function (target) {
      findStages(target).forEach(function (s) {
        s.state.autoOrbit = false;
        s.targetCamera = { yaw: -0.45, pitch: 0.42, dist: 5.2, tx: 0, ty: 0.15, tz: 0 };
        s.targetPointerX = 0;
        s.targetPointerY = 0;
        drawStageFrame(s, performance.now() / 1000, 0.016);
      });
    },
    setCameraPreset: function (target, preset) {
      var presets = {
        hero: { yaw: -0.45, pitch: 0.42, dist: 5.2, tx: 0, ty: 0.15, tz: 0 },
        cad: { yaw: 0.0, pitch: 1.18, dist: 5.8, tx: 0, ty: 0.0, tz: 0 },
        low: { yaw: 0.55, pitch: 0.12, dist: 4.5, tx: 0, ty: 0.35, tz: 0 },
      };
      findStages(target).forEach(function (s) {
        if (preset === "orbit") {
          s.state.autoOrbit = !s.state.autoOrbit;
        } else {
          s.state.autoOrbit = false;
          var cam = presets[preset] || presets.hero;
          s.targetCamera = { yaw: cam.yaw, pitch: cam.pitch, dist: cam.dist, tx: cam.tx, ty: cam.ty, tz: cam.tz };
        }
        drawStageFrame(s, performance.now() / 1000, 0.016);
      });
      ensureLoop();
    },
    listScenes: function () { return stages.map(function (s) { return { id: s.id, scene: s.sceneName, engine: s.engine, visible: s.visible }; }); },
    getStats: function () {
      return {
        mode: mode,
        totalScenes: stages.length,
        activeContexts: activeGlStages.length,
        frameCount: frameCounter,
        glErrors: totalGlErrors,
        engines: stages.map(function (s) { return s.id + ":" + s.engine; }),
      };
    },
    verifyNonBlank: function (canvasId) {
      var target = findStages(canvasId)[0];
      if (!target) return false;
      var prevVisible = target.visible;
      target.visible = true;
      drawStageFrame(target, performance.now() / 1000, 0.016);
      var c = target.canvas;
      if (!c || c.width < 10 || c.height < 10) {
        target.visible = prevVisible;
        return false;
      }
      try {
        if (target.gl) {
          var gl = target.gl;
          var sx = Math.max(0, Math.floor(c.width * 0.2));
          var sy = Math.max(0, Math.floor(c.height * 0.2));
          var sw = Math.max(16, Math.floor(c.width * 0.6));
          var sh = Math.max(16, Math.floor(c.height * 0.6));
          var px = new Uint8Array(sw * sh * 4);
          gl.readPixels(sx, sy, sw, sh, gl.RGBA, gl.UNSIGNED_BYTE, px);
          var nonZero = 0;
          var first = px[0] + "," + px[1] + "," + px[2];
          var diff = false;
          for (var i = 0; i < px.length; i += 16) {
            if (px[i] + px[i + 1] + px[i + 2] > 18) nonZero += 1;
            if ((px[i] + "," + px[i + 1] + "," + px[i + 2]) !== first) diff = true;
          }
          target.visible = prevVisible;
          return nonZero > 10 && diff;
        }
        if (target.ctx2d) {
          var img = target.ctx2d.getImageData(0, 0, Math.min(120, c.width), Math.min(120, c.height)).data;
          var nz = 0;
          for (var j = 0; j < img.length; j += 16) {
            if (img[j] + img[j + 1] + img[j + 2] > 18) nz += 1;
          }
          target.visible = prevVisible;
          return nz > 4;
        }
      } catch (_e) {
        target.visible = prevVisible;
        return false;
      }
      target.visible = prevVisible;
      return false;
    },
  };
})();
