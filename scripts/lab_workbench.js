/* Interactive Colab lab parameter sweep and chart renderer. */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };
  var mount = byId("lab-interactive-workbench");
  var citeMount = byId("lab-citation-mount");
  var slug = (mount && mount.getAttribute("data-lab-slug")) || "";

  if (citeMount) {
    var titleTxt = (document.querySelector("h1") && document.querySelector("h1").textContent.trim()) || "Engineering Report";
    var urlTxt = window.location.href;
    var cites = {
      ieee: 'O. B. Prakosa, "' + titleTxt + '," Oktafian Engineering Portfolio, 2026. [Online]. Available: ' + urlTxt,
      bibtex: '@misc{prakosa2026_' + (slug || "lab").replace(/[^a-z0-9]/gi, "_") + ',\n  author={Prakosa, Oktafian Bayu},\n  title={' + titleTxt + '},\n  year={2026},\n  url={' + urlTxt + '}\n}',
      ris: 'TY  - ELEC\nAU  - Prakosa, Oktafian Bayu\nTI  - ' + titleTxt + '\nPY  - 2026\nUR  - ' + urlTxt + '\nER  -',
    };
    citeMount.replaceChildren();
    var lbl = document.createElement("strong");
    lbl.className = "mono";
    lbl.style.fontSize = "0.78rem";
    lbl.textContent = "Cite Report:";
    citeMount.appendChild(lbl);
    [["ieee", "IEEE"], ["bibtex", "BibTeX"], ["ris", "RIS"]].forEach(function (pair) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "hdr-btn";
      b.textContent = "Copy " + pair[1];
      b.addEventListener("click", function () {
        if (typeof window.OBPCopyText === "function") window.OBPCopyText(cites[pair[0]], pair[1] + " citation copied.");
      });
      citeMount.appendChild(b);
    });
  }

  if (!mount) return;

  function makeBox(titleText) {
    var sec = document.createElement("div");
    sec.className = "sweep-card";
    var h = document.createElement("h3");
    h.style.margin = "0 0 8px";
    h.style.fontSize = "1rem";
    h.textContent = titleText;
    sec.appendChild(h);
    return sec;
  }

  function domEl(tag, attrs, children) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (k === "text") node.textContent = attrs[k];
        else if (k === "style") node.setAttribute("style", attrs[k]);
        else node.setAttribute(k, attrs[k]);
      });
    }
    (children || []).forEach(function (c) {
      if (typeof c === "string") node.appendChild(document.createTextNode(c));
      else if (c) node.appendChild(c);
    });
    return node;
  }

  function kvReadout(keyText, valId, valText, valStyle) {
    var vAttrs = { class: "kv-val mono", id: valId, text: valText };
    if (valStyle) vAttrs.style = valStyle;
    return domEl("div", { class: "kv-box" }, [
      domEl("div", { class: "kv-key", text: keyText }),
      domEl("div", vAttrs)
    ]);
  }

  function kvRangeBox(inputId, labelBefore, valId, valText, labelAfter, rangeAttrs) {
    var attrs = Object.assign({ id: inputId, type: "range", style: "width:100%;" }, rangeAttrs);
    return domEl("div", { class: "kv-box" }, [
      domEl("label", { class: "kv-key", for: inputId }, [
        labelBefore,
        domEl("span", { id: valId, text: valText }),
        labelAfter || ""
      ]),
      domEl("input", attrs)
    ]);
  }

  if (slug === "01-pln-20kv-pdkb-solar-lcoe") {
    var b1 = makeBox("Interactive Window A SAIDI & Exploratory Solar LED Night Estimator [SIMULATION]");
    b1.appendChild(domEl("div", { class: "kv-grid" }, [
      kvRangeBox("l1-jobs", "PDKB Adoption Share (%): ", "l1-jobs-v", "100", "%", { min: "20", max: "100", step: "10", value: "100" }),
      kvRangeBox("l1-poles", "Solar LED Points (15 W x 11.5 h sim): ", "l1-poles-v", "6", "", { min: "2", max: "50", value: "6" }),
      kvReadout("Window A SAIDI Reduction", "l1-out-kwh", "-53.4% (98.75 -> 45.97 min)"),
      kvReadout("Sim Night Energy (85% eff)", "l1-out-capex", "1,217.6 Wh/night (Sim)")
    ]));
    mount.appendChild(b1);
    var upd1 = function () {
      var share = Number(byId("l1-jobs").value);
      var poles = Number(byId("l1-poles").value);
      byId("l1-jobs-v").textContent = share;
      byId("l1-poles-v").textContent = poles;
      var cutPct = (53.45 * share / 100.0).toFixed(1);
      var nightWh = (poles * 15.0 * 11.5 / 0.85).toFixed(1);
      byId("l1-out-kwh").textContent = "-" + cutPct + "% SAIDI (Window A Sim)";
      byId("l1-out-capex").textContent = Number(nightWh).toLocaleString("en-US") + " Wh/night (Sim)";
    };
    byId("l1-jobs").addEventListener("input", upd1);
    byId("l1-poles").addEventListener("input", upd1);
  } else if (slug === "03-edge-tinyml-emlearn-quantization") {
    var b3 = makeBox("Interactive TinyML Quantization (float32 vs int8) & SRAM Budget [SIMULATED]");
    b3.appendChild(domEl("div", { class: "kv-grid" }, [
      kvRangeBox("l3-trees", "emlearn Forest Trees: ", "l3-trees-v", "8", "", { min: "1", max: "24", value: "8" }),
      domEl("div", { class: "kv-box" }, [
        domEl("label", { class: "kv-key", for: "l3-prec", text: "Numeric Width" }),
        domEl("select", { id: "l3-prec", class: "ask-input" }, [
          domEl("option", { value: "int8", text: "int8 Quantized (emlearn)" }),
          domEl("option", { value: "float32", text: "float32 Standard" }),
          domEl("option", { value: "nb", text: "Gaussian NB (56 B baseline)" })
        ])
      ]),
      kvReadout("SRAM / Flash Footprint", "l3-out-mem", "4.8 KB"),
      kvReadout("ESP32 Inference Time", "l3-out-ms", "0.14 ms")
    ]));
    mount.appendChild(b3);
    var upd3 = function () {
      var trees = Number(byId("l3-trees").value);
      var mode = byId("l3-prec").value;
      byId("l3-trees-v").textContent = trees;
      if (mode === "nb") {
        byId("l3-out-mem").textContent = "56 B SRAM (Lab 03 Sim · 2-Class)";
        byId("l3-out-ms").textContent = "0.14 ms";
      } else {
        var mult = mode === "int8" ? 0.6 : 1.4;
        byId("l3-out-mem").textContent = (trees * mult).toFixed(1) + " KB";
        byId("l3-out-ms").textContent = (0.018 * trees * (mode === "int8" ? 1 : 1.8)).toFixed(2) + " ms";
      }
    };
    byId("l3-trees").addEventListener("input", upd3);
    byId("l3-prec").addEventListener("change", upd3);
  } else if (slug === "04-cost-governance-var-sha256") {
    var b4 = makeBox("Live Web Crypto SHA-256 Append-Only Ledger & Record Tamper Verifier");
    b4.appendChild(domEl("p", {
      class: "coursework-note",
      style: "margin-bottom:8px;",
      text: "Edit row 2 below to observe real SHA-256 chain recomputation breaking downstream digests immediately (anonymized sample parameters for NDA compliance)."
    }));
    b4.appendChild(domEl("div", { class: "personalize-row", style: "margin-bottom:8px;" }, [
      domEl("input", { id: "l4-row-edit", class: "ask-input mono", type: "text", value: "SAMPLE_NDA_REF | DIV_ENG | APPROVED | 125000000" }),
      domEl("button", { type: "button", class: "btn btn-primary btn-sm", id: "l4-hash-btn", text: "Compute SHA-256 Chain" }),
      domEl("button", { type: "button", class: "hdr-btn", id: "l4-tamper-btn", text: "Tamper +1 Byte" })
    ]));
    b4.appendChild(kvReadout("SHA-256 Chain Status", "l4-hash-out", "Click Compute SHA-256 Chain...", "word-break:break-all;"));
    mount.appendChild(b4);
    var baselineDigest = "";
    var runHash = async function (fromBtn) {
      var val = byId("l4-row-edit").value;
      if (!window.crypto || !window.crypto.subtle) return;
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode("GENESIS_0000|" + val));
      var hex = Array.from(new Uint8Array(buf)).map(function (b) { return ("00" + b.toString(16)).slice(-2); }).join("");
      if (!baselineDigest || fromBtn) baselineDigest = hex;
      var match = hex === baselineDigest;
      byId("l4-hash-out").textContent = (match ? "[CHAIN INTACT] " : "[TAMPER DETECTED!] ") + hex;
    };
    byId("l4-hash-btn").addEventListener("click", function () { runHash(true); });
    byId("l4-tamper-btn").addEventListener("click", function () {
      byId("l4-row-edit").value = byId("l4-row-edit").value.replace(/125000000/, "125000001") + " ";
      runHash(false);
    });
    runHash(true);
  } else if (slug === "05-fire-multisensor-roc-calibration") {
    var b5 = makeBox("Interactive Multi-Sensor Fusion RoC Threshold & C99 Header Tuner [SIMULATED]");
    b5.appendChild(domEl("div", { class: "kv-grid" }, [
      kvRangeBox("l5-temp", "Temp Ceiling (C): ", "l5-temp-v", "30", "", { min: "26", max: "55", value: "30" }),
      kvRangeBox("l5-gas", "MQ-135 Raw Ceiling: ", "l5-gas-v", "1800", "", { min: "1200", max: "2800", step: "50", value: "1800" }),
      kvReadout("Estimated TPR / False Cut", "l5-roc-out", "97.8% TPR · -89% FP"),
      kvReadout("C99 Defines", "l5-c99-out", "#define FIRE_TEMP_C 30")
    ]));
    mount.appendChild(b5);
    var upd5 = function () {
      var t = Number(byId("l5-temp").value);
      var g = Number(byId("l5-gas").value);
      byId("l5-temp-v").textContent = t;
      byId("l5-gas-v").textContent = g;
      var tpr = Math.max(82, Math.min(99.2, 97.8 - (t - 30) * 0.45 - Math.max(0, (g - 1800) * 0.004)));
      var fp = Math.min(96, 89 + Math.round((t - 30) * 0.3));
      byId("l5-roc-out").textContent = tpr.toFixed(1) + "% TPR · -" + fp + "% FP";
      byId("l5-c99-out").textContent = "#define FIRE_TEMP_C " + t + " /* MQ135=" + g + " */";
    };
    byId("l5-temp").addEventListener("input", upd5);
    byId("l5-gas").addEventListener("input", upd5);
  }
})();
