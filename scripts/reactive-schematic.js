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
  var deepLinkPartConsumed = false;

  // Compact prefix/ID alias map linking 129 GLB partIds and grp_* callout anchors to parent pinout SVG data-part blocks.
  var SUBSYSTEM_PART_ALIAS = {
    grp_motor_15kw: ["motor_15kw_stator"],
    grp_ct_busbar: ["motor_15kw_stator"],
    grp_contactor_scn2: ["contactor_fuji_scn2"],
    grp_el817_barrier: ["el817_5kv_barrier"],
    grp_esp32_pm2230: ["esp32_core1_ot_led", "scada_lv_bay"],
    led_pt100: ["pt100_rtd_probe"],
    grp_crossarm: ["pole_20kv"],
    grp_pmt_lbs: ["pmt_lbs_ds_switchgear"],
    grp_trafo_20kv: ["trafo_20kv_400v"],
    fx_jumper_bypass: ["pdkb_bypass_jumper"],
    grp_pdkb_bucket: ["pdkb_boom_truck"],
    grp_pdkb_truck: ["pdkb_boom_truck"],
    grp_solar_lamp: ["lamps_all"],
    grp_pole: ["lamps_all"],
    grp_vault: ["sha256_audit_vault"],
    grp_sha256: ["sha256_audit_vault"],
    grp_etag: ["http_304_etag_ring"],
    grp_sod: ["sod_div_engineering"],
    grp_plc_rack: ["plc_s71200_rack"],
    grp_i01_estop_iso13850: ["estop_i01_iso13850"],
    grp_conveyor: ["conveyor_drive_q00"],
    grp_heater_tank: ["tank_thermal_level_loop"],
    grp_filling_gantry: ["nozzle_q01_filling_solenoid"],
    fx_laser_i02: ["sensor_i02_photoelectric"],
    grp_solar_pv: ["solar_pv_array"],
    grp_soil_pod: ["fc28_tcs3200_soil_pod"],
    grp_sim7000: ["sim7000e_rf_uplink"],
    grp_uno_bay: ["uno_sim7000e_power_bay"],
    grp_sensor_fusion: ["sensor_fusion_cluster"],
    grp_buzzer: ["active_piezo_buzzer"],
    grp_esp32_oled: ["esp32_oled_revb_pcb"],
    grp_hcsr04: ["hcsr04_sonar_cone"],
    grp_nft_rack: ["nft_rack_sensors"],
    grp_esp32_hydro: ["esp32_telemetry_controller"],
    grp_parking_deck: ["smart_parking_deck"],
    grp_dual_mcu: ["dual_mcu_enclosure"],
    ct_metsect5ma030: ["motor_15kw_stator"],
    mcb_3p: ["motor_15kw_stator"],
    rotor_shaft: ["motor_15kw_stator"],
    contactor_plunger: ["contactor_fuji_scn2"],
    led_contactor: ["contactor_fuji_scn2"],
    opto_isolation: ["el817_5kv_barrier"],
    revb_hardened: ["el817_5kv_barrier"],
    lcd_16x2: ["scada_lv_bay"],
    active_buzzer: ["scada_lv_bay", "active_piezo_buzzer"],
    pilot_lamps: ["scada_lv_bay"],
    pm2230: ["scada_lv_bay"],
    max485: ["scada_lv_bay"],
    enclosure_backplane: ["scada_lv_bay"],
    cabinet_xray: ["scada_lv_bay"],
    crossarm: ["pole_20kv"],
    fco_: ["pole_20kv"],
    la_surge: ["pole_20kv"],
    ocr_gfr: ["pmt_lbs_ds_switchgear"],
    pmt_status: ["pmt_lbs_ds_switchgear"],
    pdkb_bucket: ["pdkb_boom_truck"],
    fx_cones: ["cones_all"],
    ip65_battery: ["lamps_all"],
    ldr_twilight: ["lamps_all"],
    site_base: ["zone_panggung", "lamps_all"],
    approved_422: ["sha256_audit_vault"],
    occ_409: ["acid_base_dais", "sod_div_engineering"],
    revb_kms: ["sha256_hash_core_revb"],
    ktp400: ["plc_s71200_rack"],
    stack_light: ["plc_s71200_rack"],
    plc_cpu: ["plc_s71200_rack"],
    revb_cat3: ["estop_i01_iso13850"],
    estop: ["estop_i01_iso13850"],
    bottle_: ["nozzle_q01_filling_solenoid"],
    filling_gantry: ["nozzle_q01_filling_solenoid"],
    copper_heater: ["tank_thermal_level_loop"],
    refill_solenoid: ["tank_thermal_level_loop"],
    tank_pasteurization: ["tank_thermal_level_loop"],
    galvanized_mast: ["solar_pv_array"],
    solar_pv: ["solar_pv_array"],
    paddy_soil: ["fc28_tcs3200_soil_pod"],
    revb_capacitive: ["fc28_tcs3200_soil_pod"],
    fc28: ["fc28_tcs3200_soil_pod"],
    microsd_spi: ["uno_sim7000e_power_bay"],
    pwm_scc: ["uno_sim7000e_power_bay"],
    sim7000: ["sim7000e_rf_uplink", "uno_sim7000e_power_bay"],
    ip65_enclosure: ["uno_sim7000e_power_bay", "esp32_telemetry_controller", "esp32_oled_revb_pcb"],
    ir_flame: ["sensor_fusion_cluster"],
    mq135: ["sensor_fusion_cluster"],
    dht11: ["sensor_fusion_cluster"],
    revb_adc: ["sensor_fusion_cluster"],
    enclosure_base: ["esp32_oled_revb_pcb"],
    enclosure_ip65: ["esp32_oled_revb_pcb"],
    front_polycarb: ["esp32_oled_revb_pcb"],
    led_stage0: ["led_stage2_bahaya"],
    led_stage1: ["led_stage2_bahaya"],
    dht22_radiation: ["nft_rack_sensors"],
    nft_6cup: ["nft_rack_sensors"],
    hc_sr04: ["hcsr04_sonar_cone"],
    hcsr04: ["hcsr04_sonar_cone"],
    ultrasonic: ["hcsr04_sonar_cone"],
    nutrient_water: ["hcsr04_sonar_cone"],
    reservoir_tank: ["hcsr04_sonar_cone"],
    reservoir_pump: ["revb_echo_divider_relay"],
    submersible_pump: ["revb_echo_divider_relay"],
    led2_water: ["led1_water_ok"],
    tcrt5000: ["smart_parking_deck"],
    ldr: ["smart_parking_deck", "lamps_all"],
    sw420: ["smart_parking_deck"],
    dht22_thermal: ["smart_parking_deck"],
    parked_sedan: ["smart_parking_deck"],
    static_entry: ["smart_parking_deck"],
    d12_piezo: ["dual_mcu_enclosure"],
    led_bay: ["dual_mcu_enclosure"],
    led_shock: ["dual_mcu_enclosure"],
    led_thermal: ["dual_mcu_enclosure"],
    revb_uart: ["revb_uart_level_shifter"]
  };
  var ALIAS_KEYS = Object.keys(SUBSYSTEM_PART_ALIAS).sort(function (a, b) {
    return b.length - a.length;
  });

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
    return (m && m.getAttribute("content")) || "20261231a";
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

  function resolvePartInSvg(entry, rawPartId) {
    if (!entry || !entry.svgEl || !rawPartId) return null;
    var rawStr = String(rawPartId).trim();
    var q = rawStr.toLowerCase();
    if (!q) return null;
    var parts = Array.prototype.slice.call(entry.svgEl.querySelectorAll(".svg-interactive-part[data-part]"));
    if (!parts.length) return null;

    // (a) Exact data-part match (case-insensitive)
    var match = parts.find(function (p) {
      return String(p.getAttribute("data-part") || "").toLowerCase() === q;
    });

    // (b) Compact SUBSYSTEM_PART_ALIAS prefix/ID lookup
    if (!match) {
      for (var i = 0; i < ALIAS_KEYS.length; i += 1) {
        var ak = ALIAS_KEYS[i];
        if (q === ak || q.indexOf(ak) !== -1) {
          var targets = SUBSYSTEM_PART_ALIAS[ak];
          for (var t = 0; t < targets.length; t += 1) {
            var tgt = targets[t].toLowerCase();
            match = parts.find(function (p) {
              return String(p.getAttribute("data-part") || "").toLowerCase() === tgt;
            }) || parts.find(function (p) {
              var v = String(p.getAttribute("data-part") || "").toLowerCase();
              var lbl = String(p.getAttribute("aria-label") || "").toLowerCase();
              return v.indexOf(tgt) !== -1 || lbl.indexOf(tgt) !== -1;
            });
            if (match) break;
          }
          if (match) break;
        }
      }
    }

    // (c) Substring / aria-label / token-overlap fallback
    if (!match) {
      match = parts.find(function (p) {
        var v = String(p.getAttribute("data-part") || "").toLowerCase();
        var lbl = String(p.getAttribute("aria-label") || "").toLowerCase();
        return v.indexOf(q) !== -1 || q.indexOf(v) !== -1 || lbl.indexOf(q) !== -1;
      });
    }
    if (!match) {
      var tokens = q.split(/[^a-z0-9]+/).filter(function (tok) {
        return tok.length >= 3 && tok !== "revb" && tok !== "all" && tok !== "part" && tok !== "unit" && tok !== "node";
      });
      var bestScore = 0;
      parts.forEach(function (p) {
        var hay = (
          String(p.getAttribute("data-part") || "") + " " +
          String(p.getAttribute("aria-label") || "") + " " +
          String(p.getAttribute("data-spec") || "")
        ).toLowerCase();
        var score = 0;
        tokens.forEach(function (tok) {
          if (hay.indexOf(tok) !== -1) score += 1;
        });
        if (score > bestScore) {
          bestScore = score;
          match = p;
        }
      });
      if (bestScore < 1) match = null;
    }

    if (match) {
      selectPartInEntry(entry, match);
      return match;
    }

    // (d) Bilingual fallback note so 0 sub-parts produce silent no-ops
    if (entry.inspectorEl) {
      entry.inspectorEl.textContent = txt(
        "3D sub-part '" + rawStr + "' belongs to this system schematic; select any highlighted block to inspect pins.",
        "Sub-komponen 3D '" + rawStr + "' tercakup dalam skematik sistem ini; klik blok mana pun untuk melihat pin."
      );
      entry.inspectorEl.hidden = false;
    }
    return null;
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
        if (entry.kind === "pinout" && !deepLinkPartConsumed) {
          deepLinkPartConsumed = true;
          try {
            var dlPart = new URLSearchParams(window.location.search || "").get("part");
            if (dlPart) resolvePartInSvg(entry, dlPart);
          } catch (_e) {}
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
    var pinEntry = hydratedList.find(function (e) { return e.kind === "pinout"; }) || hydratedList[0];
    if (!pinEntry) return;
    deepLinkPartConsumed = true;
    hydrateEntry(pinEntry).then(function (svgEl) {
      if (!svgEl) return;
      resolvePartInSvg(pinEntry, det.partId);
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
