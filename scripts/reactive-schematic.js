/* Reactive IEC 60617/81346 Schematic & Timing Diagram Hydrator.
 * - Strictly lazy: Pinout hydrates ONLY when Pinout tab is active (?view=pinout or tab click);
 *   supporting diagrams hydrate via IntersectionObserver (preserves Lighthouse LCP & <img> fallback).
 * - Strict Zero-XSS allowlist sanitizer via DOMParser('image/svg+xml'): strips script/foreignObject/
 *   iframe/object/embed/style/animate/set, all on* handlers, and any non-# href/xlink:href.
 * - Per-instance ID prefixing (svg-inst-N-) eliminates <defs>/<marker>/<pattern> ID collisions.
 * - Keeps original loaded <img> intact in DOM for A4 Print & Playwright Gate 29.
 * - Syncs 2-way with digital-twin-sim.js (obp:3d-sim-state) & pbr-viewer.js (obp:3d-focus-node).
 */
(function () {
  "use strict";

  var instSeq = 0;
  var hydratedList = [];
  var lastSimByScene = {};

  var ALLOWED_TAGS = {
    svg: 1, g: 1, title: 1, desc: 1, defs: 1, pattern: 1, marker: 1,
    rect: 1, circle: 1, ellipse: 1, line: 1, polyline: 1, polygon: 1,
    path: 1, text: 1, tspan: 1, clippath: 1, lineargradient: 1, radialgradient: 1, stop: 1
  };

  function isIdLang() {
    var l = typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : (document.documentElement.lang || "en");
    return String(l).toLowerCase().indexOf("id") === 0;
  }

  function txt(en, id) {
    return isIdLang() ? id : en;
  }

  function getAssetVer() {
    var m = document.querySelector('meta[name="obp-asset-ver"]');
    return (m && m.getAttribute("content")) || "20261230c";
  }

  function sameOriginUrl(rawUrl) {
    try {
      var u = new URL(rawUrl, window.location.origin);
      if (u.origin !== window.location.origin) return "";
      if (u.protocol !== "http:" && u.protocol !== "https:") return "";
      if (!u.searchParams.has("v")) u.searchParams.set("v", getAssetVer());
      return u.toString();
    } catch (_e) {
      return "";
    }
  }

  function sanitizeAndPrefixSvg(rawXml) {
    var doc = new DOMParser().parseFromString(rawXml, "image/svg+xml");
    if (!doc || doc.querySelector("parsererror")) return null;
    var root = doc.documentElement;
    if (!root || String(root.localName || root.nodeName).toLowerCase() !== "svg") return null;

    instSeq += 1;
    var prefix = "svg-inst-" + instSeq + "-";
    var idMap = {};

    // Pass 1: sanitize tags & attributes, collect IDs
    function cleanNode(node) {
      if (node.nodeType === 8) {
        if (node.parentNode) node.parentNode.removeChild(node);
        return;
      }
      if (node.nodeType !== 1) return;
      var tag = String(node.localName || node.nodeName).toLowerCase();
      if (!ALLOWED_TAGS[tag]) {
        if (node.parentNode) node.parentNode.removeChild(node);
        return;
      }
      var attrs = Array.prototype.slice.call(node.attributes || []);
      for (var i = 0; i < attrs.length; i += 1) {
        var an = attrs[i].name;
        var al = an.toLowerCase();
        var av = String(attrs[i].value || "");
        if (al.indexOf("on") === 0 || al === "style") {
          node.removeAttribute(an);
          continue;
        }
        if (al === "href" || al === "xlink:href" || al === "src") {
          var trimV = av.trim();
          if (trimV.charAt(0) !== "#") {
            node.removeAttribute(an);
            continue;
          }
        }
        if (/javascript:|vbscript:|data\s*:/i.test(av)) {
          node.removeAttribute(an);
          continue;
        }
        if (al === "id" && av) {
          idMap[av] = prefix + av;
        }
      }
      var kids = Array.prototype.slice.call(node.childNodes || []);
      for (var k = 0; k < kids.length; k += 1) {
        cleanNode(kids[k]);
      }
    }
    cleanNode(root);

    // Pass 2: rewrite all IDs and internal fragment references with per-instance prefix
    function rewriteIds(node) {
      if (node.nodeType !== 1) return;
      var attrs = Array.prototype.slice.call(node.attributes || []);
      for (var i = 0; i < attrs.length; i += 1) {
        var an = attrs[i].name;
        var al = an.toLowerCase();
        var av = String(attrs[i].value || "");
        if (al === "id" && idMap[av]) {
          node.setAttribute("id", idMap[av]);
        } else if (al === "aria-labelledby" || al === "aria-describedby") {
          var toks = av.split(/\s+/).map(function (tok) { return idMap[tok] || tok; }).join(" ");
          node.setAttribute(an, toks);
        } else if ((al === "href" || al === "xlink:href") && av.charAt(0) === "#") {
          var refId = av.slice(1);
          if (idMap[refId]) node.setAttribute(an, "#" + idMap[refId]);
        } else if (av.indexOf("url(#") !== -1) {
          var replaced = av.replace(/url\(#([^)]+)\)/g, function (m, g1) {
            return idMap[g1] ? ("url(#" + idMap[g1] + ")") : m;
          });
          node.setAttribute(an, replaced);
        }
      }
      var kids = Array.prototype.slice.call(node.childNodes || []);
      for (var k = 0; k < kids.length; k += 1) {
        rewriteIds(kids[k]);
      }
    }
    rewriteIds(root);

    root.setAttribute("role", "group");
    root.classList.add("obp-reactive-svg");
    return document.importNode(root, true);
  }

  function applyLayerFilter(entry, layer) {
    entry.activeLayer = layer;
    if (entry.toolbarEl) {
      entry.toolbarEl.querySelectorAll("[data-svg-filter-layer]").forEach(function (b) {
        var on = b.getAttribute("data-svg-filter-layer") === layer;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }
    if (!entry.svgEl) return;
    entry.svgEl.querySelectorAll("[data-layer]").forEach(function (el) {
      var l = el.getAttribute("data-layer") || "";
      var dim = layer !== "all" && l !== layer;
      el.setAttribute("data-dimmed", dim ? "1" : "0");
    });
  }

  function selectPartInEntry(entry, partEl) {
    if (!entry || !entry.svgEl || !partEl) return;
    entry.svgEl.querySelectorAll(".svg-interactive-part.is-selected").forEach(function (el) {
      el.classList.remove("is-selected");
    });
    partEl.classList.add("is-selected");
    var partId = partEl.getAttribute("data-part") || "";
    var iecTag = partEl.getAttribute("data-iec-tag") || "";
    var layer = partEl.getAttribute("data-layer") || "";
    var label = partEl.getAttribute("aria-label") || partId;
    var spec = partEl.getAttribute("data-spec") || "";

    var bar = entry.inspectorEl;
    if (!bar) return;
    while (bar.firstChild) bar.removeChild(bar.firstChild);

    var infoWrap = document.createElement("div");
    infoWrap.className = "reactive-inspector-copy";
    if (iecTag) {
      var tagPill = document.createElement("span");
      tagPill.className = "pbr-honesty-tag";
      tagPill.textContent = iecTag + (layer ? (" · " + layer.toUpperCase()) : "");
      infoWrap.appendChild(tagPill);
    }
    var strong = document.createElement("strong");
    strong.textContent = " " + label;
    infoWrap.appendChild(strong);
    if (spec) {
      var sp = document.createElement("span");
      sp.className = "reactive-inspector-spec";
      sp.textContent = " | " + spec;
      infoWrap.appendChild(sp);
    }
    bar.appendChild(infoWrap);

    var btnWrap = document.createElement("div");
    btnWrap.className = "reactive-inspector-actions";
    if (partId) {
      var focusBtn = document.createElement("button");
      focusBtn.type = "button";
      focusBtn.className = "webgl-ctrl-btn is-active";
      focusBtn.setAttribute("data-focus-node", partId);
      focusBtn.setAttribute("data-focus-slot", entry.slotId || "project-pbr-canvas");
      focusBtn.textContent = txt("Highlight in 3D", "Sorot di 3D");
      btnWrap.appendChild(focusBtn);
    }
    var clrBtn = document.createElement("button");
    clrBtn.type = "button";
    clrBtn.className = "webgl-ctrl-btn";
    clrBtn.textContent = txt("Clear", "Tutup");
    clrBtn.addEventListener("click", function () {
      partEl.classList.remove("is-selected");
      bar.hidden = true;
      if (typeof partEl.focus === "function") partEl.focus();
    });
    btnWrap.appendChild(clrBtn);
    bar.appendChild(btnWrap);
    bar.hidden = false;
  }

  function applySimToSvg(entry, detail) {
    if (!entry || !entry.svgEl || !detail || !detail.telemetry) return;
    var tel = detail.telemetry;
    var code = String(tel.statusCode || "").toUpperCase();
    entry.svgEl.querySelectorAll("[data-sim-states]").forEach(function (el) {
      var states = String(el.getAttribute("data-sim-states") || "").toUpperCase().split(",");
      var active = states.indexOf(code) !== -1;
      el.classList.toggle("is-sim-active", active);
    });

    // Move dynamic operating-point markers on curves / timing diagrams
    var opMotor = entry.svgEl.querySelector('[data-sim-op-point="motor_curve"]');
    if (opMotor && tel.currentA != null) {
      var cur = Number(tel.currentA) || 0;
      var deb = Number(tel.debounceSec) || 0;
      var cx = tel.nvsLatched ? 725 : (cur >= 29.49 ? (470 + (deb / 7.0) * 255) : (cur > 35 ? 165 : 385));
      var cy = Math.max(55, Math.min(200, 200 - Math.min(180, cur) * 0.78));
      var circle = opMotor.querySelector("circle");
      var lbl = opMotor.querySelector("[data-op-label]");
      if (circle) {
        circle.setAttribute("cx", cx.toFixed(1));
        circle.setAttribute("cy", cy.toFixed(1));
      }
      if (lbl) {
        lbl.setAttribute("x", Math.min(735, cx + 10).toFixed(1));
        lbl.setAttribute("y", Math.max(60, cy - 5).toFixed(1));
        var curStr = isIdLang() ? cur.toFixed(1).replace(".", ",") : cur.toFixed(1);
        lbl.textContent = "OP: " + curStr + " A";
      }
    }

    var opPlc = entry.svgEl.querySelector('[data-sim-op-point="plc_timing"]');
    if (opPlc) {
      var xPos = 220;
      if (!tel.iStopNC) xPos = 645;
      else if (tel.qFillValve) xPos = 265 + ((Number(tel.tonSec) || 0) / 5.0) * 255;
      else if (tel.bottleX != null) {
        var norm = Math.max(0, Math.min(1, (Number(tel.bottleX) + 1.65) / 3.4));
        xPos = norm < 0.5 ? (175 + norm * 180) : (520 + (norm - 0.5) * 200);
      }
      var ln = opPlc.querySelector("line");
      var dot = opPlc.querySelector("circle");
      if (ln) { ln.setAttribute("x1", xPos.toFixed(1)); ln.setAttribute("x2", xPos.toFixed(1)); }
      if (dot) { dot.setAttribute("cx", xPos.toFixed(1)); }
    }
  }

  function buildLayerToolbar(entry) {
    var bar = entry.toolbarEl;
    if (!bar) return;
    while (bar.firstChild) bar.removeChild(bar.firstChild);
    var layers = [
      { id: "all", en: "All Layers", idLbl: "Semua Layer" },
      { id: "power", en: "Power", idLbl: "Daya" },
      { id: "control", en: "Control", idLbl: "Kontrol" },
      { id: "signal", en: "Signal / I-O", idLbl: "Sinyal / I-O" },
      { id: "safety", en: "Safety / Prot.", idLbl: "Proteksi / K3" }
    ];
    layers.forEach(function (ly) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "webgl-ctrl-btn reactive-layer-btn" + (ly.id === entry.activeLayer ? " is-active" : "");
      btn.setAttribute("data-svg-filter-layer", ly.id);
      btn.setAttribute("aria-pressed", ly.id === entry.activeLayer ? "true" : "false");
      btn.textContent = txt(ly.en, ly.idLbl);
      btn.addEventListener("click", function () {
        hydrateEntry(entry).then(function () {
          applyLayerFilter(entry, ly.id);
        });
      });
      bar.appendChild(btn);
    });
  }

  function hydrateEntry(entry) {
    if (entry.hydrated) return Promise.resolve(entry.svgEl);
    if (entry.nonInteractive) return Promise.resolve(null);
    if (entry.promise) return entry.promise;
    var url = sameOriginUrl(entry.svgSrc);
    if (!url) return Promise.resolve(null);

    entry.promise = fetch(url, { credentials: "same-origin" })
      .then(function (r) {
        if (!r.ok) throw new Error("SVG HTTP " + r.status);
        return r.text();
      })
      .then(function (rawText) {
        // Guard against static/Matplotlib SVGs lacking semantic interactive layers:
        // preserve intact <img> fallback and hide placebo filter toolbar.
        var probe = new DOMParser().parseFromString(rawText, "image/svg+xml");
        if (!probe || probe.querySelector("parsererror")) return null;
        var hasInteractive = Boolean(probe.querySelector("[data-layer], .svg-interactive-part"));
        if (!hasInteractive) {
          entry.nonInteractive = true;
          if (entry.toolbarEl) entry.toolbarEl.hidden = true;
          if (entry.inspectorEl) entry.inspectorEl.hidden = true;
          return null;
        }
        var svgEl = sanitizeAndPrefixSvg(rawText);
        if (!svgEl) return null;
        var mount = entry.mountEl;
        while (mount.firstChild) mount.removeChild(mount.firstChild);
        mount.appendChild(svgEl);
        entry.svgEl = svgEl;
        entry.hydrated = true;
        entry.container.classList.add("has-hydrated-svg");
        var fbImg = entry.container.querySelector(".reactive-svg-fallback-img");
        if (fbImg) fbImg.setAttribute("aria-hidden", "true");

        svgEl.querySelectorAll(".svg-interactive-part").forEach(function (part) {
          part.addEventListener("click", function (ev) {
            ev.stopPropagation();
            selectPartInEntry(entry, part);
          });
          part.addEventListener("keydown", function (ev) {
            if (ev.key === "Enter" || ev.key === " ") {
              ev.preventDefault();
              selectPartInEntry(entry, part);
            }
          });
        });

        applyLayerFilter(entry, entry.activeLayer);
        var sceneKey = entry.scene || svgEl.getAttribute("data-scene") || "";
        if (sceneKey && lastSimByScene[sceneKey]) {
          applySimToSvg(entry, lastSimByScene[sceneKey]);
        }
        return svgEl;
      })
      .catch(function () {
        entry.promise = null;
        if (entry.toolbarEl) {
          entry.toolbarEl.querySelectorAll("button").forEach(function (b) { b.disabled = true; });
        }
        if (entry.inspectorEl) {
          entry.inspectorEl.textContent = txt(
            "Interactive SVG layer controls unavailable offline; showing static schematic fallback.",
            "Filter layer SVG interaktif belum tersedia offline; menampilkan skematik statis cadangan."
          );
          entry.inspectorEl.hidden = false;
        }
        return null;
      });
    return entry.promise;
  }

  function registerContainer(container) {
    if (!container || container.dataset.reactiveBound === "1") return;
    container.dataset.reactiveBound = "1";

    var kind = container.getAttribute("data-reactive-svg") || "diagram";
    var scene = container.getAttribute("data-reactive-scene") || "";
    var slotId = container.getAttribute("data-reactive-slot") || "project-pbr-canvas";
    var img = container.querySelector("img");
    var svgSrc = container.getAttribute("data-svg-src") || (img && img.getAttribute("src")) || "";
    if (!svgSrc || svgSrc.indexOf(".svg") === -1) return;

    var pzTarget = container.querySelector("[data-panzoom-target]") || container;
    var mountEl = document.createElement("div");
    mountEl.className = "reactive-svg-mount";
    pzTarget.appendChild(mountEl);

    var toolbarEl = container.querySelector("[data-reactive-layer-bar]");
    var inspectorEl = container.querySelector("[data-reactive-inspector]");

    var entry = {
      container: container,
      kind: kind,
      scene: scene,
      slotId: slotId,
      svgSrc: svgSrc,
      mountEl: mountEl,
      toolbarEl: toolbarEl,
      inspectorEl: inspectorEl,
      svgEl: null,
      hydrated: false,
      promise: null,
      activeLayer: "all"
    };
    hydratedList.push(entry);
    buildLayerToolbar(entry);

    if (kind === "pinout") {
      // Strictly lazy: hydrate ONLY when Pinout tab is opened or ?view=pinout is active
      var panel = document.getElementById("panel-view-pinout");
      var tab = document.getElementById("tab-view-pinout");
      var checkPinoutOpen = function () {
        if (panel && !panel.hidden) hydrateEntry(entry);
      };
      if (tab) tab.addEventListener("click", function () { window.setTimeout(checkPinoutOpen, 30); });
      if (panel && typeof MutationObserver === "function") {
        new MutationObserver(checkPinoutOpen).observe(panel, { attributes: true, attributeFilter: ["hidden"] });
      }
      if (panel && !panel.hidden) checkPinoutOpen();
    } else if (typeof IntersectionObserver === "function") {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            hydrateEntry(entry);
            io.disconnect();
          }
        });
      }, { rootMargin: "120px 0px" });
      io.observe(container);
    }
  }

  function boot() {
    Array.prototype.slice.call(document.querySelectorAll("[data-reactive-svg]")).forEach(registerContainer);
  }

  window.addEventListener("obp:3d-sim-state", function (ev) {
    var det = ev && ev.detail;
    if (!det || !det.scene) return;
    lastSimByScene[det.scene] = det;
    hydratedList.forEach(function (entry) {
      if (entry.hydrated && (entry.scene === det.scene || (entry.svgEl && entry.svgEl.getAttribute("data-scene") === det.scene))) {
        applySimToSvg(entry, det);
      }
    });
  });

  window.addEventListener("obp:schematic-select-part", function (ev) {
    var det = ev && ev.detail;
    if (!det || !det.partId) return;
    var q = String(det.partId).toLowerCase();
    var pinEntry = hydratedList.find(function (e) { return e.kind === "pinout"; }) || hydratedList[0];
    if (!pinEntry) return;
    hydrateEntry(pinEntry).then(function (svgEl) {
      if (!svgEl) return;
      var parts = Array.prototype.slice.call(svgEl.querySelectorAll(".svg-interactive-part[data-part]"));
      var match = parts.find(function (p) {
        return String(p.getAttribute("data-part") || "").toLowerCase() === q;
      }) || parts.find(function (p) {
        var v = String(p.getAttribute("data-part") || "").toLowerCase();
        var lbl = String(p.getAttribute("aria-label") || "").toLowerCase();
        return v.indexOf(q) !== -1 || q.indexOf(v) !== -1 || lbl.indexOf(q) !== -1;
      });
      if (match) selectPartInEntry(pinEntry, match);
    });
  });

  window.addEventListener("obp:hydrate-pinout", function () {
    hydratedList.forEach(function (entry) {
      if (entry.kind === "pinout") hydrateEntry(entry);
    });
  });

  window.addEventListener("obp:langchange", function () {
    hydratedList.forEach(function (entry) {
      buildLayerToolbar(entry);
      if (entry.hydrated && entry.scene && lastSimByScene[entry.scene]) {
        applySimToSvg(entry, lastSimByScene[entry.scene]);
      }
    });
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }

  window.OBP_SCHEMATIC = {
    boot: boot,
    hydrateAll: function () { return Promise.all(hydratedList.map(hydrateEntry)); },
    filterLayer: function (layer) {
      hydratedList.forEach(function (entry) {
        if (entry.hydrated) applyLayerFilter(entry, layer);
      });
    },
    getStatus: function () {
      return hydratedList.map(function (e) {
        return { kind: e.kind, scene: e.scene, hydrated: e.hydrated, activeLayer: e.activeLayer };
      });
    }
  };
})();
