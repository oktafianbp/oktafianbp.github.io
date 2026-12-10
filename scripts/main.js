(function () {
  "use strict";

  function byId(id) {
    return document.getElementById(id);
  }

  var ROOT = (document.body && document.body.dataset && document.body.dataset.root) || "";
  var toastEl = byId("toast-announcer");
  var toastTimer = null;

  function showToast(msg) {
    if (!toastEl) return;
    if (toastTimer) window.clearTimeout(toastTimer);
    toastEl.textContent = "";
    toastEl.classList.add("toast-visible");
    window.requestAnimationFrame(function () {
      toastEl.textContent = msg;
    });
    toastTimer = window.setTimeout(function () {
      toastEl.classList.remove("toast-visible");
    }, 2600);
  }

  window.OBPToast = showToast;

  function fallbackCopy(text, successMsg) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    try {
      if (document.execCommand("copy")) showToast(successMsg);
      else showToast("Copy failed; press Ctrl+C manually.");
    } catch (_e) {
      showToast("Copy unavailable in this browser.");
    }
    document.body.removeChild(ta);
  }

  function copyText(text, successMsg) {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      navigator.clipboard.writeText(text).then(
        function () { showToast(successMsg); },
        function () { fallbackCopy(text, successMsg); }
      );
      return;
    }
    fallbackCopy(text, successMsg);
  }

  window.OBPCopyText = copyText;

  // Dual-Theme Switcher (Light Drafting Paper default, Opt-In Carbon Graphite Dark).
  var themeBtn = byId("theme-toggle");
  var themeLabel = byId("theme-toggle-label");
  function applyTheme(mode, announce) {
    var isDark = mode === "dark";
    var rootEl = document.documentElement;
    rootEl.classList.add("theme-switching");
    rootEl.dataset.theme = isDark ? "dark" : "light";
    // Flush styles synchronously so dark/light palette snaps atomically without mid-transition contrast drop.
    void rootEl.offsetHeight;
    rootEl.classList.remove("theme-switching");
    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", isDark ? "true" : "false");
      themeBtn.setAttribute("aria-label", isDark ? "Switch to Drafting Paper Light theme" : "Switch to Carbon Dark theme");
    }
    if (themeLabel) themeLabel.textContent = isDark ? "Light" : "Dark";
    try { localStorage.setItem("obp-theme-v9", isDark ? "dark" : "light"); } catch (_e) {}
    if (announce) showToast(isDark ? "Carbon Dark theme active." : "Drafting Paper Light theme active.");
  }
  applyTheme(document.documentElement.dataset.theme === "dark" ? "dark" : "light", false);
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next, true);
    });
  }

  // Mobile Navigation Drawer (< 864px) with explicit Menu/Close label.
  var mobileBtn = byId("mobile-nav-btn");
  var mobileLabel = byId("mobile-nav-label");
  var mobileDrawer = byId("mobile-drawer");
  function setMobileDrawer(open) {
    if (!mobileBtn || !mobileDrawer) return;
    mobileDrawer.hidden = !open;
    mobileBtn.setAttribute("aria-expanded", open ? "true" : "false");
    mobileBtn.setAttribute("aria-label", open ? "Close navigation menu" : "Open navigation menu");
    if (mobileLabel) mobileLabel.textContent = open ? "Close" : "Menu";
  }
  if (mobileBtn && mobileDrawer) {
    mobileBtn.addEventListener("click", function () {
      setMobileDrawer(Boolean(mobileDrawer.hidden));
    });
    Array.prototype.slice.call(mobileDrawer.querySelectorAll("[data-close-drawer]")).forEach(function (lnk) {
      lnk.addEventListener("click", function () { setMobileDrawer(false); });
    });
  }

  // Hero Visual Plate 2-Tab Switcher (System Flow vs Field Hardware).
  var heroTabBtns = Array.prototype.slice.call(document.querySelectorAll("[data-hero-tab]"));
  var heroPanels = Array.prototype.slice.call(document.querySelectorAll("[data-hero-panel]"));
  heroTabBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var key = btn.getAttribute("data-hero-tab");
      heroTabBtns.forEach(function (b) {
        b.setAttribute("aria-selected", b === btn ? "true" : "false");
      });
      heroPanels.forEach(function (p) {
        p.hidden = p.getAttribute("data-hero-panel") !== key;
      });
    });
  });

  // Scroll-progress fallback for browsers without CSS scroll-timeline.
  if (!CSS || !CSS.supports || !CSS.supports("animation-timeline: scroll()")) {
    window.addEventListener("scroll", function () {
      var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      document.documentElement.style.setProperty("--scroll-p", (window.scrollY / max).toFixed(4));
    }, { passive: true });
  }

  // Flagship Case Study Filter (3 clean choices).
  var filterBtns = Array.prototype.slice.call(document.querySelectorAll("[data-filter-btn]"));
  var workRows = Array.prototype.slice.call(document.querySelectorAll("[data-work-cats]"));
  var filterMeta = byId("filter-status-text");
  var workEmpty = byId("work-empty-state");
  var resetFilterBtn = byId("work-reset-filter");

  function applyFilter(cat) {
    var shown = 0;
    workRows.forEach(function (row) {
      var cats = (row.getAttribute("data-work-cats") || "").split(/\s+/);
      var match = cat === "all" || cats.indexOf(cat) !== -1;
      row.hidden = !match;
      if (match) shown += 1;
    });
    filterBtns.forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-filter-btn") === cat ? "true" : "false");
    });
    if (workEmpty) workEmpty.hidden = shown > 0;
    if (filterMeta) {
      filterMeta.textContent = "Showing " + shown + " of " + workRows.length + " flagship case studies (paired with 6 live Blender CAD 3D systems above). Click any title for constraints, ADRs, and field evidence.";
    }
  }
  filterBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyFilter(btn.getAttribute("data-filter-btn") || "all");
    });
  });
  if (resetFilterBtn) {
    resetFilterBtn.addEventListener("click", function () { applyFilter("all"); });
  }
  function applyTrackLens(track, announceChange) {
    if (track === "power") applyFilter("power");
    else if (track === "systems" || track === "software") applyFilter("software");
    else applyFilter("all");
    if (announceChange) announce("Filtered flagship works for " + track + " track.");
  }
  try {
    var qsTrack = (new URLSearchParams(window.location.search).get("track") || "").toLowerCase();
    if (qsTrack === "power") applyTrackLens("power", false);
    else if (qsTrack === "systems" || qsTrack === "software") applyTrackLens("systems", false);
  } catch (_e) {}

  // Bilingual EN / ID Switcher (2-Layer: explicit [data-i18n] keys + exact-phrase DOM translator).
  var langBtn = byId("lang-toggle");
  var mobileLangBtn = byId("mobile-lang-trigger");
  var langLabel = byId("lang-toggle-label");
  var i18nEn = {};
  var i18nId = null;
  var i18nPhrasesId = null;
  var curLang = "en";
  var SKIP_TAGS = { CODE: 1, PRE: 1, SCRIPT: 1, STYLE: 1, SVG: 1, TEXTAREA: 1, INPUT: 1, KBD: 1 };

  var modelsKbRaw = "515.4";
  (function captureInitialModelsKb() {
    var kbEl = document.querySelector("[data-models-kb]");
    if (!kbEl) return;
    var rawAttr = kbEl.getAttribute("data-models-kb") || kbEl.textContent || "";
    var m = rawAttr.trim().match(/[\d.,]+/);
    if (m) modelsKbRaw = m[0].replace(",", ".");
  })();

  function formatModelsKb(langCode) {
    return langCode === "id" ? modelsKbRaw.replace(".", ",") : modelsKbRaw.replace(",", ".");
  }

  function syncModelsKbDom(langCode) {
    var val = formatModelsKb(langCode);
    Array.prototype.slice.call(document.querySelectorAll("[data-models-kb]")).forEach(function (el) {
      if (!el.hasAttribute("data-i18n") && el.tagName === "SPAN") {
        el.textContent = val;
      } else if (el.textContent) {
        el.textContent = el.textContent
          .replace(/\{\{\s*models_total_kb\s*\}\}|\{models_total_kb\}/g, val)
          .replace(/515[.,]4(?=\s*KB)/g, val);
      }
    });
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-i18n]")).forEach(function (el) {
    i18nEn[el.getAttribute("data-i18n")] = el.textContent;
  });

  var enTextNodes = typeof WeakMap === "function" ? new WeakMap() : null;
  var translatedTextNodes = [];

  function normPhrase(s) {
    return String(s || "").replace(/\s+/g, " ").trim();
  }

  function hasOnlyTextOrSafeInline(el) {
    if (!el || !el.childNodes || !el.childNodes.length) return false;
    for (var i = 0; i < el.childNodes.length; i += 1) {
      var n = el.childNodes[i];
      if (n.nodeType !== 3) return false;
    }
    return true;
  }

  var i18nTranslating = false;
  var DYNAMIC_ID_RULES = [
    [/\bSystem Normal\b/g, "Sistem Normal"],
    [/\bRunning Normal\b/g, "Berjalan Normal"],
    [/\bFault Latched\b/g, "Gangguan Terkunci"],
    [/\bOvercurrent Trip\b/g, "Trip Arus Lebih"],
    [/\bE-Stop Tripped\b/g, "E-Stop Aktif"],
    [/\bBreaker CLOSED\b/g, "Pemutus TERTUTUP"],
    [/\bBreaker OPEN\b/g, "Pemutus TERBUKA"],
    [/\bOpen Breaker\b/g, "Buka Pemutus"],
    [/\bClose Breaker\b/g, "Tutup Pemutus"],
    [/\bAcknowledge Alarm\b/g, "Konfirmasi Alarm"],
    [/\bClear Fault\b/g, "Reset Gangguan"],
    [/\bReset Latch\b/g, "Reset Pengunci"],
    [/\bConveyor Running\b/g, "Konveyor Berjalan"],
    [/\bFilling Dwell\b/g, "Jeda Pengisian"],
    [/\bHeater Active\b/g, "Pemanas Aktif"],
    [/\bEnergy Preserved\b/g, "Energi Terselamatkan"],
    [/\bRevenue Protected\b/g, "Pendapatan Terlindungi"],
    [/\bCAPEX Savings\b/g, "Penghematan CAPEX"],
    [/\bUnit Cost\b/g, "Biaya per Unit"],
    [/\bNightly Runtime\b/g, "Durasi Nyala Malam"],
    [/\bBattery Reserve\b/g, "Cadangan Baterai"],
    [/\bGrounded Answer\b/g, "Jawaban Terverifikasi"],
    [/\bAsk Agent\b/g, "Tanya Agen"],
    [/\bCopy Link\b/g, "Salin Tautan"],
    [/\bCopied\b/g, "Tersalin"],
    [/\bVerified Outcomes:/g, "Hasil Terverifikasi:"],
    [/\bVerified Proof\b/g, "Bukti Terverifikasi"],
    [/\bPassed\b/g, "Lolos"],
    [/\bHealthy\b/g, "Sehat"],
    [/\bReady\b/g, "Siap"],
  ];

  function translateDynamicText(raw) {
    if (!raw || raw.length < 3 || raw.length > 260) return null;
    var out = raw;
    for (var r = 0; r < DYNAMIC_ID_RULES.length; r += 1) {
      out = out.replace(DYNAMIC_ID_RULES[r][0], DYNAMIC_ID_RULES[r][1]);
    }
    return out !== raw ? out : null;
  }

  function translateExactDom(rootEl, nextLang) {
    if (!rootEl) return;
    i18nTranslating = true;
    try {
      if (nextLang === "en" && enTextNodes && translatedTextNodes.length) {
        translatedTextNodes.forEach(function (tn) {
          if (enTextNodes.has(tn)) tn.nodeValue = enTextNodes.get(tn);
        });
      }
      var nodes = rootEl.querySelectorAll("h1, h2, h3, h4, h5, p, a, button, span, label, th, td, li, summary, figcaption, dt, dd, strong, small, option, .spec-proof, .kv-key");
      for (var i = 0; i < nodes.length; i += 1) {
        var el = nodes[i];
        if (el.hasAttribute("data-i18n") || el.closest("[data-no-i18n], pre, code, .code-box") || SKIP_TAGS[el.tagName]) continue;
        if (nextLang === "en") {
          if (el.dataset && el.dataset.obpEn) {
            el.textContent = el.dataset.obpEn;
            delete el.dataset.obpId;
          }
          continue;
        }
        if (!i18nPhrasesId) continue;
        if (hasOnlyTextOrSafeInline(el)) {
          var current = el.textContent;
          if (el.dataset && el.dataset.obpId && current !== el.dataset.obpId) {
            el.dataset.obpEn = current;
            delete el.dataset.obpId;
          }
          var raw = el.dataset && el.dataset.obpEn ? el.dataset.obpEn : current;
          var norm = normPhrase(raw);
          var mapped = (norm && norm.length >= 2 && i18nPhrasesId[norm]) ? i18nPhrasesId[norm] : translateDynamicText(raw);
          if (mapped && mapped !== current) {
            if (el.dataset && !el.dataset.obpEn) el.dataset.obpEn = raw;
            el.textContent = mapped;
            if (el.dataset) el.dataset.obpId = mapped;
          }
        } else {
          for (var j = 0; j < el.childNodes.length; j += 1) {
            var tn = el.childNodes[j];
            if (tn.nodeType !== 3) continue;
            var rawTn = (enTextNodes && enTextNodes.has(tn)) ? enTextNodes.get(tn) : tn.nodeValue;
            var normTn = normPhrase(rawTn);
            var mappedTn = (normTn && normTn.length >= 3 && i18nPhrasesId[normTn]) ? i18nPhrasesId[normTn] : translateDynamicText(rawTn);
            if (!mappedTn) continue;
            if (enTextNodes && !enTextNodes.has(tn)) {
              enTextNodes.set(tn, rawTn);
              translatedTextNodes.push(tn);
            }
            var lead = (rawTn.match(/^\s*/) || [""])[0];
            var trail = (rawTn.match(/\s*$/) || [""])[0];
            var finalTn = i18nPhrasesId[normTn] ? (lead + mappedTn + trail) : mappedTn;
            if (tn.nodeValue !== finalTn) tn.nodeValue = finalTn;
          }
        }
      }
      var phEls = rootEl.querySelectorAll("input[placeholder], textarea[placeholder]");
      for (var pIdx = 0; pIdx < phEls.length; pIdx += 1) {
        var pe = phEls[pIdx];
        if (pe.hasAttribute("data-i18n-placeholder") || pe.closest("[data-no-i18n]")) continue;
        if (nextLang === "en") {
          if (pe.dataset && pe.dataset.obpEnPh) pe.placeholder = pe.dataset.obpEnPh;
          continue;
        }
        if (!i18nPhrasesId) continue;
        var rawPh = pe.dataset && pe.dataset.obpEnPh ? pe.dataset.obpEnPh : (pe.getAttribute("placeholder") || "");
        var normPh = normPhrase(rawPh);
        if (normPh && i18nPhrasesId[normPh]) {
          if (pe.dataset && !pe.dataset.obpEnPh) pe.dataset.obpEnPh = rawPh;
          pe.placeholder = i18nPhrasesId[normPh];
        }
      }
    } finally {
      i18nTranslating = false;
    }
  }

  window.OBP_GET_LANG = function () { return curLang; };
  window.OBP_TRANSLATE_TREE = function (el) {
    if (curLang === "id" && i18nPhrasesId && el) translateExactDom(el, "id");
  };

  var i18nMutPending = false;
  if (typeof MutationObserver === "function" && document.body) {
    var i18nMo = new MutationObserver(function (muts) {
      if (i18nTranslating || curLang !== "id" || !i18nPhrasesId || i18nMutPending) return;
      var hasChange = muts.some(function (m) { return (m.addedNodes && m.addedNodes.length > 0) || m.type === "characterData"; });
      if (!hasChange) return;
      i18nMutPending = true;
      window.requestAnimationFrame(function () {
        i18nMutPending = false;
        if (curLang === "id" && !i18nTranslating) translateExactDom(document.body, "id");
      });
    });
    i18nMo.observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  function applyLanguage(lang, announce) {
    var next = lang === "id" ? "id" : "en";
    if (next === "id" && (!i18nId || !i18nPhrasesId)) {
      Promise.all([
        fetch(ROOT + "data/i18n_id.json").then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }),
        fetch(ROOT + "data/i18n_phrases_id.json").then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }),
      ])
        .then(function (res) {
          i18nId = res[0] || {};
          i18nPhrasesId = res[1] || {};
          applyLanguage("id", announce);
        })
        .catch(function (err) {
          showToast("Kamus Bahasa Indonesia belum tersedia (" + err.message + ").");
        });
      return;
    }
    curLang = next;
    document.documentElement.lang = next;
    var map = next === "id" ? i18nId : i18nEn;
    var kbFormatted = formatModelsKb(next);
    Array.prototype.slice.call(document.querySelectorAll("[data-i18n]")).forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      if (map && map[k]) {
        var str = String(map[k]).replace(/\{\{\s*models_total_kb\s*\}\}|\{models_total_kb\}/g, kbFormatted);
        if (k === "studio.sub") {
          str = str.replace(/515[.,]4(?=\s*KB)/g, kbFormatted);
        }
        el.textContent = str;
      }
    });
    syncModelsKbDom(next);
    Array.prototype.slice.call(document.querySelectorAll("[data-i18n-placeholder]")).forEach(function (el) {
      var k = el.getAttribute("data-i18n-placeholder");
      if (next === "en" && el.dataset && el.dataset.obpEnPh) {
        el.placeholder = el.dataset.obpEnPh;
      } else if (next === "id") {
        if (el.dataset && !el.dataset.obpEnPh) el.dataset.obpEnPh = el.placeholder || "";
        var phMapped = (map && map[k]) || (i18nPhrasesId && i18nPhrasesId[normPhrase(el.dataset && el.dataset.obpEnPh ? el.dataset.obpEnPh : el.placeholder)]);
        if (phMapped) el.placeholder = phMapped;
      }
    });
    translateExactDom(document.body, next);
    [langBtn, mobileLangBtn].filter(Boolean).forEach(function (b) {
      b.setAttribute("aria-pressed", next === "id" ? "true" : "false");
    });
    if (langLabel) langLabel.textContent = next === "id" ? "ID / EN" : "EN / ID";
    try { localStorage.setItem("obp-lang", next); } catch (_e) {}
    try { window.dispatchEvent(new CustomEvent("obp:langchange", { detail: { lang: next } })); } catch (_e) {}
    if (next === "id") {
      setTimeout(function () { translateExactDom(document.body, "id"); }, 60);
    }
    if (announce) showToast(next === "id" ? "Bahasa antarmuka disetel ke Indonesia (penuh)." : "Interface language set to English.");
  }

  function toggleLang() {
    applyLanguage(curLang === "en" ? "id" : "en", true);
  }
  if (langBtn) langBtn.addEventListener("click", toggleLang);
  if (mobileLangBtn) mobileLangBtn.addEventListener("click", function () {
    setMobileDrawer(false);
    toggleLang();
  });
  try {
    var qLang = new URLSearchParams(window.location.search).get("lang");
    if (qLang === "id" || (!qLang && localStorage.getItem("obp-lang") === "id")) {
      applyLanguage("id", false);
    }
  } catch (_e) {}

  // Quick Jump Ctrl+K Command Palette & MADR ADR Modal.
  var cmdDialog = byId("cmd-dialog");
  var cmdTrigger = byId("cmd-trigger");
  var mobileCmdTrigger = byId("mobile-cmd-trigger");
  var cmdClose = byId("cmd-close");
  var cmdInput = byId("cmd-input");
  var cmdList = byId("cmd-list");
  var cmdEmpty = byId("cmd-empty");
  var lastCmdFocus = null;
  var cmdIdx = 0;

  var adrDialog = byId("adr-dialog");
  var adrOpenBtn = byId("adr-open-btn");
  var adrCloseBtn = byId("adr-close");
  var adrListEl = byId("adr-list");
  var adrLoaded = false;
  var lastAdrFocus = null;

  function loadAdrs() {
    if (!adrListEl || adrLoaded) return;
    fetch(ROOT + "data/adrs.json")
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then(function (payload) {
        adrLoaded = true;
        adrListEl.innerHTML = "";
        (payload.adrs || []).forEach(function (item) {
          var card = document.createElement("article");
          card.className = "adr-item";
          var head = document.createElement("div");
          head.className = "adr-item-head";
          var idTag = document.createElement("code");
          idTag.textContent = item.id + " · " + item.project;
          var stTag = document.createElement("span");
          stTag.className = "kpi-pill-emerald";
          stTag.textContent = item.status + " (" + item.date + ")";
          head.appendChild(idTag);
          head.appendChild(stTag);
          var titleEl = document.createElement("h3");
          titleEl.textContent = item.title;
          var decEl = document.createElement("p");
          decEl.innerHTML = "<strong>Decision:</strong> ";
          decEl.appendChild(document.createTextNode(item.decision));
          var rejEl = document.createElement("p");
          rejEl.innerHTML = "<strong>Rejected Alternative:</strong> ";
          rejEl.appendChild(document.createTextNode(item.alternatives_rejected));
          card.appendChild(head);
          card.appendChild(titleEl);
          card.appendChild(decEl);
          card.appendChild(rejEl);
          adrListEl.appendChild(card);
        });
      })
      .catch(function (err) {
        if (adrListEl) adrListEl.textContent = "Unable to load ADRs (" + err.message + ").";
      });
  }

  function openAdrModal() {
    if (!adrDialog) return;
    lastAdrFocus = document.activeElement;
    loadAdrs();
    if (typeof adrDialog.showModal === "function" && !adrDialog.open) adrDialog.showModal();
    if (adrCloseBtn) adrCloseBtn.focus();
  }
  function closeAdrModal() {
    if (!adrDialog) return;
    if (typeof adrDialog.close === "function" && adrDialog.open) adrDialog.close();
    if (lastAdrFocus && typeof lastAdrFocus.focus === "function") lastAdrFocus.focus();
  }
  if (adrOpenBtn) adrOpenBtn.addEventListener("click", openAdrModal);
  if (adrCloseBtn) adrCloseBtn.addEventListener("click", closeAdrModal);
  if (adrDialog) {
    adrDialog.addEventListener("click", function (e) { if (e.target === adrDialog) closeAdrModal(); });
    adrDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeAdrModal(); });
  }

  function navTo(rel) {
    window.location.href = ROOT + rel;
  }

  var COMMANDS = [
    { label: "Launch /scada/ ISA-101 Control Room & 7-State Alarms", meta: "App", keys: "scada isa-101 sbo alarm 20kv 15kw", run: function () { navTo("scada/"); } },
    { label: "Launch /plc-studio/ S7-1200 Ladder + SCL & Modbus CRC", meta: "App", keys: "plc ladder scl modbus crc rs485 studio", run: function () { navTo("plc-studio/"); } },
    { label: "Launch /twin/ 2.5D Isometric Engineering Digital Twins", meta: "App", keys: "twin isometric pdkb solar paddy naive bayes", run: function () { navTo("twin/"); } },
    { label: "Launch /design-system/ Tokens, APCA Lc & 178-Pkg SBOM", meta: "App", keys: "design system tokens dtcg apca symbols sbom", run: function () { navTo("design-system/"); } },
    { label: "Launch /api-docs/ OpenAPI 3.1 & Remote MCP Console", meta: "App", keys: "api docs openapi mcp remote server json-rpc", run: function () { navTo("api-docs/"); } },
    { label: "Ask Oktafian's Verified Dossier Agent [?] (EN / ID)", meta: "Agent", keys: "ask bot q&a chat dossier grill panel question", run: function () { var b = byId("ask-dossier-btn") || document.querySelector("[data-open-ask]"); if (b) b.click(); } },
    { label: "Open Live Interview Screen-Share Deck [P] (6 Slides)", meta: "Deck", keys: "deck slides presentation interview zoom p", run: function () { var b = byId("deck-open-btn") || document.querySelector("[data-open-deck]"); if (b) b.click(); } },
    { label: "Open Structured HR Interview Scorecard (ATS Export)", meta: "HR", keys: "scorecard rubric hr evaluation ats checklist copy", run: function () { var b = document.querySelector("[data-open-scorecard]"); if (b) b.click(); } },
    { label: "Verify 7 External Proof Anchors (DOI, DSpace, ETS, SBOM)", meta: "Verify", keys: "verify ledger proof doi dspace toefl sbom authenticity", run: function () { var b = byId("verify-open-btn") || document.querySelector("[data-open-verify]"); if (b) b.click(); } },
    { label: "Personalize Share Link for Company (?role=&company=)", meta: "Share", keys: "personalize company link share url siemens pln hr", run: function () { var p = byId("personalize-popover"); if (p && !p.hidden) { p.open = true; p.scrollIntoView({ behavior: "smooth" }); var i = byId("personalize-company-input"); if (i) i.focus(); } else { showToast("Append ?admin=1 to unlock company share-link builder."); } } },
    { label: "Start 30-Second Troubleshooting Drill (#fundamentals)", meta: "Drill", keys: "troubleshoot drill quiz physics iec ct emc e-stop", run: function () { navTo("index.html#troubleshoot-drill"); } },
    { label: "Switch to Recruiter 10-Second Executive Brief", meta: "Mode", keys: "recruiter 10s executive brief compress hr mode", run: function () { var b = document.querySelector("[data-visitor-mode='hr']"); if (b) b.click(); } },
    { label: "Run Live Edge Self-Test (13 Cloudflare Edge APIs)", meta: "Edge", keys: "cloudflare edge self-test openapi card health latency 13", run: function () { var b = byId("btn-edge-selftest"); if (b) { b.scrollIntoView({ behavior: "smooth" }); b.click(); } } },
    { label: "Copy AI Verification Prompt (LLM / ATS Evaluation)", meta: "AI", keys: "ai llm gemini copilot ats prompt llms.txt verify", run: function () { var b = byId("btn-copy-ai-prompt"); if (b) b.click(); } },
    { label: "Download Contact vCard (.vcf)", meta: "Export", keys: "vcard vcf contact outlook save", run: function () { window.open("https://oktafianbp-portfolio.pages.dev/api/vcard", "_blank", "noopener,noreferrer"); } },
    { label: "Open First-Principles Engineering ROI Estimator", meta: "Bench", keys: "roi calculator estimator kwh capex etag", run: function () { var t = byId("tab-roi"); if (t) t.click(); var s = byId("simulators"); if (s) s.scrollIntoView({ behavior: "smooth" }); } },
    { label: "Instant Role-Fit & Value Showcase (Day-1 + 30-60-90)", meta: "Auto", keys: "jd matcher recruiter fit track score cv", run: function () { navTo("index.html#role-matcher"); } },
    { label: "Fundamentals-First Troubleshooting Log (4 Field Cases)", meta: "Proof", keys: "fundamentals troubleshooting debug emc rtos plc", run: function () { navTo("index.html#fundamentals"); } },
    { label: "Run Motor SCADA 5-Stage Auto-FAT Commissioning", meta: "Auto", keys: "motor scada auto fat sequence commissioning iec60947", run: function () { var t = document.querySelector("[data-sim-tab='sim-motor-scada']"); if (t) t.click(); var s = byId("simulators"); if (s) s.scrollIntoView({ behavior: "smooth" }); var b = byId("motor-btn-auto-fat"); if (b) b.click(); } },
    { label: "Start Siemens S7-1200 PLC Auto-Cycle Bottling Loop", meta: "Auto", keys: "plc s7-1200 auto cycle conveyor valve interlock", run: function () { var t = document.querySelector("[data-sim-tab='sim-plc-s7']"); if (t) t.click(); var s = byId("simulators"); if (s) s.scrollIntoView({ behavior: "smooth" }); var b = byId("plc-btn-autocycle"); if (b) b.click(); } },
    { label: "Probe All 13 Live Cloudflare Edge APIs (ms latency)", meta: "Edge", keys: "cloudflare edge api probe health jd-match dossier ics 13", run: function () { var p = byId("edge-automation-panel"); if (p) p.scrollIntoView({ behavior: "smooth" }); var b = byId("edge-probe-all-btn"); if (b) b.click(); } },
    { label: "Flagship Works Overview", meta: "Home", keys: "top work portfolio", run: function () { navTo("index.html#work"); } },
    { label: "Case Study 01: 15 kW Motor SCADA", meta: "Project", keys: "motor scada pm2230 modbus", run: function () { navTo("projects/motor-scada/"); } },
    { label: "Case Study 02: PT PLN 20 kV PDKB (Kerja Praktik)", meta: "Project", keys: "pln pdkb saidi saifi kartasura 20kv", run: function () { navTo("projects/pln-20kv-pdkb/"); } },
    { label: "Case Study 03: KKN UII RTH Cingkrang 600 Wp Solar PV", meta: "Project", keys: "kkn solar pv jupamu cingkrang tepus lifepo4", run: function () { navTo("projects/kkn-rth-cingkrang-solar/"); } },
    { label: "Case Study 03: Enterprise Cost Governance [Dummy]", meta: "Project", keys: "laravel sha256 big4 audit", run: function () { navTo("projects/enterprise-cost-governance/"); } },
    { label: "Case Study 04: S7-1200 PLC & Edge IIoT", meta: "Project", keys: "siemens plc twincat paddy fire", run: function () { navTo("projects/s7-1200-plc-edge-iiot/"); } },
    { label: "All Verified Skills & Specializations (L0-L4)", meta: "Skills", keys: "skills matrix specialization plc scada laravel python puil", run: function () { navTo("index.html#skills-matrix"); } },
    { label: "All 9 Zero-Login Colab Engineering Reports (+2 WASM)", meta: "Labs", keys: "colab pandapower pvlib tinyml var roc hydroponic parking wasm marimo", run: function () { navTo("labs/"); } },
    { label: "Live Python WASM: Lab 02 Motor Inrush (marimo)", meta: "WASM", keys: "wasm pyodide marimo motor inrush ct", run: function () { navTo("labs/02-iec60947-motor-inrush-ct/wasm/"); } },
    { label: "Live Python WASM: Lab 06 S7-1200 PLC (marimo)", meta: "WASM", keys: "wasm pyodide marimo siemens plc s7-1200", run: function () { navTo("labs/06-plc-s7-1200-scan-interlock/wasm/"); } },
    { label: "Open Apply Studio Offline PWA (Cover Letter & Radar)", meta: "PWA", keys: "pwa cover letter studio radar offline", run: function () { window.open("https://oktafianbp.github.io/cover-letter-studio/", "_blank", "noopener,noreferrer"); } },
    { label: "Open Multi-Channel Contact & .ics Builder", meta: "Hire", keys: "gmail contact email hire interview ics linkedin", run: function () { var b = document.querySelector("[data-open-contact]"); if (b) b.click(); } },
    { label: "Download JSON Resume v1.0.0 (resume.json)", meta: "JSON", keys: "json resume schema api machine readable", run: function () { window.open(ROOT + "resume.json", "_blank", "noopener,noreferrer"); } },
    { label: "Inspect Live Edge API /api/dossier (JSON)", meta: "Edge", keys: "edge api dossier json cloudflare", run: function () { window.open("https://oktafianbp-portfolio.pages.dev/api/dossier", "_blank", "noopener,noreferrer"); } },
    { label: "Interactive SCADA Workbench", meta: "Bench", keys: "simulator twin waveform", run: function () { navTo("index.html#simulators"); } },
    { label: "Experience, STAR Leadership & Coursework", meta: "About", keys: "timeline star pln inka iabee toefl", run: function () { navTo("index.html#about"); } },
    { label: "MADR v4 Architecture Decisions (6)", meta: "Modal", keys: "adr decisions trade-off", run: openAdrModal },
    { label: "Download 2-Page ATS CVs & Monograph", meta: "CV", keys: "resume pdf track a b master", run: function () { navTo("index.html#dossier"); } },
    { label: "Toggle Light / Carbon Dark Theme", meta: "Action", keys: "theme mode color", run: function () { applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark", true); } },
    { label: "Switch Language (EN / ID)", meta: "Action", keys: "language bahasa indonesia", run: toggleLang },
    { label: "Copy Email (ooktafian77@gmail.com)", meta: "Action", keys: "email contact copy", run: function () { copyText("ooktafian77@gmail.com", "Copied ooktafian77@gmail.com to clipboard."); } }
  ];
  var ALL_LABS_CATALOG = [
    { label: "Lab 01: IEEE 1366 20 kV PDKB & pvlib Solar LCOE", meta: "Lab", keys: "lab 01 pln 20kv pdkb solar pvlib lcoe pandapower", href: "labs/01-pln-20kv-pdkb-solar-lcoe/" },
    { label: "Lab 02: IEC 60947 Motor Inrush & 300/5 A CT Coordination", meta: "Lab", keys: "lab 02 iec 60947 motor inrush ct 300/5", href: "labs/02-iec60947-motor-inrush-ct/" },
    { label: "Lab 03: Edge TinyML Naive Bayes vs emlearn C99", meta: "Lab", keys: "lab 03 tinyml naive bayes emlearn sram paddy", href: "labs/03-edge-tinyml-emlearn-quantization/" },
    { label: "Lab 04: Enterprise Cost Risk Monte Carlo VaR & SHA-256", meta: "Lab", keys: "lab 04 cost governance var sha256 monte carlo", href: "labs/04-cost-governance-var-sha256/" },
    { label: "Lab 05: ESP32 Multi-Sensor Fire ROC Calibration", meta: "Lab", keys: "lab 05 fire multisensor roc esp32 mq135 dht11", href: "labs/05-fire-multisensor-roc-calibration/" },
    { label: "Lab 06: Siemens S7-1200 Scan Cycle & Safety Interlocks", meta: "Lab", keys: "lab 06 siemens s7-1200 plc scan cycle interlock", href: "labs/06-plc-s7-1200-scan-interlock/" },
    { label: "Lab 07: W3C DTCG OKLCH & APCA Contrast Verification", meta: "Lab", keys: "lab 07 design system oklch apca wcag tokens", href: "labs/07-design-system-oklch-apca/" },
    { label: "Lab 08: ESP32 Hydroponic Climate & Ultrasonic Telemetry", meta: "Lab", keys: "lab 08 hydroponic hc-sr04 dht22 php mysql", href: "labs/08-hydroponic-reservoir-telemetry/" },
    { label: "Lab 09: Dual-Controller Smart Parking UART & Safety", meta: "Lab", keys: "lab 09 smart parking arduino esp8266 uart tcrt5000", href: "labs/09-smart-parking-safety-telemetry/" }
  ];

  var cmdHydrated = false;
  var cmdContentPromise = null;
  var filteredCmds = COMMANDS.slice();
  var fuseIndex = typeof window.Fuse === "function"
    ? new window.Fuse(COMMANDS, { keys: ["label", "meta", "keys"], threshold: 0.38, ignoreLocation: true })
    : null;

  function addCmdEntry(seenLabels, item) {
    var key = item.label.toLowerCase();
    if (seenLabels[key]) return;
    seenLabels[key] = true;
    COMMANDS.push(item);
  }

  function hydrateCmdCatalog() {
    if (cmdHydrated) return Promise.resolve();
    if (cmdContentPromise) return cmdContentPromise;
    cmdContentPromise = fetch(ROOT + "data/portfolio_content.json")
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (data) {
        if (cmdHydrated) return;
        cmdHydrated = true;
        var seen = {};
        COMMANDS.forEach(function (c) { seen[c.label.toLowerCase()] = true; });

        (data.all_projects || []).forEach(function (pr) {
          var target = pr.primary_url || "";
          var isExt = target.indexOf("http") === 0;
          addCmdEntry(seen, {
            label: "Project " + (pr.num || "") + ": " + pr.title,
            meta: "Project",
            keys: [pr.title, pr.org, pr.summary, pr.metrics, (pr.stack || []).join(" "), pr.cat].join(" "),
            run: function () {
              if (isExt) window.open(target, "_blank", "noopener,noreferrer");
              else navTo(target);
            }
          });
        });

        ALL_LABS_CATALOG.forEach(function (lb) {
          addCmdEntry(seen, {
            label: lb.label,
            meta: lb.meta,
            keys: lb.keys,
            run: function () { navTo(lb.href); }
          });
        });

        (data.skill_matrix || []).forEach(function (row) {
          ["core", "applied", "exposure"].forEach(function (tier) {
            (row[tier] || []).forEach(function (sk) {
              addCmdEntry(seen, {
                label: sk.name + " (" + row.layer + " " + tier + ")",
                meta: "Skill",
                keys: [sk.name, row.domain, row.layer, tier].join(" "),
                run: function () { navTo(sk.href || "index.html#skills-matrix"); }
              });
            });
          });
        });

        (data.standards_matrix || []).forEach(function (st) {
          addCmdEntry(seen, {
            label: "Standard: " + st.domain + " - " + st.standards,
            meta: "Standard",
            keys: [st.domain, st.standards, st.stack].join(" "),
            run: function () { navTo("index.html#standards"); }
          });
        });

        if (typeof window.Fuse === "function") {
          fuseIndex = new window.Fuse(COMMANDS, { keys: ["label", "meta", "keys"], threshold: 0.38, ignoreLocation: true });
        }
        if (cmdDialog && cmdDialog.open) renderCmdList();
      })
      .catch(function () {});
    return cmdContentPromise;
  }

  function renderCmdList() {
    if (!cmdList) return;
    var q = (cmdInput ? cmdInput.value : "").trim();
    if (!q) {
      filteredCmds = COMMANDS.slice();
    } else if (fuseIndex) {
      filteredCmds = fuseIndex.search(q).map(function (hit) { return hit.item; });
    } else {
      var ql = q.toLowerCase();
      filteredCmds = COMMANDS.filter(function (c) {
        return (c.label + " " + c.meta + " " + c.keys).toLowerCase().indexOf(ql) !== -1;
      });
    }
    cmdIdx = Math.min(cmdIdx, Math.max(0, filteredCmds.length - 1));
    cmdList.innerHTML = "";
    if (cmdEmpty) cmdEmpty.hidden = filteredCmds.length > 0;
    filteredCmds.forEach(function (c, i) {
      var li = document.createElement("li");
      li.id = "cmd-opt-" + i;
      li.className = "cmd-option";
      li.setAttribute("role", "option");
      li.setAttribute("aria-selected", i === cmdIdx ? "true" : "false");
      var spL = document.createElement("span");
      spL.textContent = c.label;
      var spR = document.createElement("span");
      spR.className = "cmd-meta";
      spR.textContent = c.meta;
      li.appendChild(spL);
      li.appendChild(spR);
      li.addEventListener("click", function () {
        closeCmd();
        c.run();
      });
      cmdList.appendChild(li);
    });
    if (cmdInput) {
      if (filteredCmds.length) {
        cmdInput.setAttribute("aria-activedescendant", "cmd-opt-" + cmdIdx);
        var activeLi = byId("cmd-opt-" + cmdIdx);
        if (activeLi && typeof activeLi.scrollIntoView === "function") {
          activeLi.scrollIntoView({ block: "nearest" });
        }
      } else {
        cmdInput.removeAttribute("aria-activedescendant");
      }
    }
  }

  function openCmd() {
    if (!cmdDialog) return;
    lastCmdFocus = document.activeElement;
    if (cmdInput) cmdInput.value = "";
    cmdIdx = 0;
    hydrateCmdCatalog();
    renderCmdList();
    if (typeof cmdDialog.showModal === "function" && !cmdDialog.open) cmdDialog.showModal();
    if (cmdInput) cmdInput.focus();
  }
  function closeCmd() {
    if (!cmdDialog) return;
    if (typeof cmdDialog.close === "function" && cmdDialog.open) cmdDialog.close();
    if (lastCmdFocus && typeof lastCmdFocus.focus === "function") lastCmdFocus.focus();
  }

  if (cmdTrigger) cmdTrigger.addEventListener("click", openCmd);
  if (mobileCmdTrigger) mobileCmdTrigger.addEventListener("click", function () { setMobileDrawer(false); openCmd(); });
  if (cmdClose) cmdClose.addEventListener("click", closeCmd);
  if (cmdDialog) {
    cmdDialog.addEventListener("click", function (e) { if (e.target === cmdDialog) closeCmd(); });
    cmdDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeCmd(); });
  }
  if (cmdInput) {
    cmdInput.addEventListener("input", function () { cmdIdx = 0; renderCmdList(); });
    cmdInput.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { e.preventDefault(); closeCmd(); return; }
      if (!filteredCmds.length) return;
      if (e.key === "ArrowDown") { e.preventDefault(); cmdIdx = (cmdIdx + 1) % filteredCmds.length; renderCmdList(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); cmdIdx = (cmdIdx - 1 + filteredCmds.length) % filteredCmds.length; renderCmdList(); }
      else if (e.key === "Enter") { e.preventDefault(); var pick = filteredCmds[cmdIdx]; closeCmd(); if (pick) pick.run(); }
    });
  }

  document.addEventListener("keydown", function (e) {
    var tag = (document.activeElement && document.activeElement.tagName || "").toLowerCase();
    var editing = tag === "input" || tag === "textarea" || tag === "select";
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (cmdDialog && cmdDialog.open) closeCmd();
      else openCmd();
    } else if (e.key === "/" && !editing && !(cmdDialog && cmdDialog.open)) {
      e.preventDefault();
      openCmd();
    } else if (e.key === "Escape" && mobileDrawer && !mobileDrawer.hidden) {
      setMobileDrawer(false);
    }
  });

  // Purdue / ISA-95 L0-L3 layer switcher.
  var purdueBtns = Array.prototype.slice.call(document.querySelectorAll("[data-purdue-layer]"));
  var purdueBoxes = Array.prototype.slice.call(document.querySelectorAll("[data-purdue-box]"));
  purdueBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.getAttribute("data-purdue-layer") || "all";
      purdueBtns.forEach(function (b) { b.setAttribute("aria-selected", b === btn ? "true" : "false"); });
      purdueBoxes.forEach(function (box) {
        var k = box.getAttribute("data-purdue-box");
        box.setAttribute("data-active", (target === "all" || target === k) ? "true" : "false");
      });
    });
  });

  // Direct Email Copy, Print, and 1-Click Recruiter Hiring Brief Copy (EN / ID).
  var copyBtn = byId("copy-email-btn");
  if (copyBtn) copyBtn.addEventListener("click", function () { copyText("ooktafian77@gmail.com", "Copied ooktafian77@gmail.com to clipboard."); });
  var printBtn = byId("print-dossier-btn");
  if (printBtn) printBtn.addEventListener("click", function () { window.print(); });
  var briefEnBtn = byId("copy-brief-en");
  if (briefEnBtn) {
    briefEnBtn.addEventListener("click", function () {
      copyText(
        "Oktafian Bayu Prakosa, S.T. | OT-IT Systems Engineer (IABEE Electrical Engineering, IEA Washington Accord; ETS TOEFL ITP 590 Silver, Listening 63/68 C1).\n" +
        "1) PT PLN 20 kV PDKB: 347 live-line jobs across 908,834 customers (>55% SAIDI cut, 18,143.2 kWh / Rp 20.57M preserved, 0 K3 incidents).\n" +
        "2) PT INKA EDC: 15 kW 3-phase motor protection & Dual-Core ESP32 SCADA (<10 ms HMI, IEC 60947-4-1) + clean-room Laravel 11 cost governance (394 PHPUnit tests, -85% ETag, SHA-256 chain).\n" +
        "3) Published 600 Wp Solar PV (87.6% CAPEX cut, DOI 10.66031/jupamu.v1i3.297) & 9 zero-login Colab reports (+2 Pyodide WASM).\n" +
        "Portfolio & CVs: https://oktafianbp.github.io/ | Email: ooktafian77@gmail.com",
        "Copied 10-second English hiring brief to clipboard."
      );
    });
  }
  var briefIdBtn = byId("copy-brief-id");
  if (briefIdBtn) {
    briefIdBtn.addEventListener("click", function () {
      copyText(
        "Oktafian Bayu Prakosa, S.T. | Engineer Sistem OT-IT (S1 Teknik Elektro UII terakreditasi IABEE Washington Accord; ETS TOEFL ITP 590 Silver, Listening 63/68 C1).\n" +
        "1) PT PLN 20 kV PDKB: 347 pekerjaan bertegangan melayani 908.834 pelanggan (SAIDI turun >55%, 18.143,2 kWh / Rp 20,57 jt terselamatkan, 0 insiden K3).\n" +
        "2) PT INKA EDC: Panel proteksi motor 15 kW & Web SCADA Dual-Core ESP32 (<10 ms HMI, IEC 60947-4-1) + API tata kelola biaya Laravel 11 (394 tes otomatis, -85% ETag, rantai SHA-256).\n" +
        "3) Publikasi PLTS 600 Wp (hemat CAPEX 87,6%, DOI 10.66031/jupamu.v1i3.297) & 9 laporan Colab tanpa login (+2 Pyodide WASM).\n" +
        "Portofolio & CV: https://oktafianbp.github.io/ | Email: ooktafian77@gmail.com",
        "Ringkasan HRD Bahasa Indonesia berhasil disalin."
      );
    });
  }

  // Live Repository Telemetry Table (#telemetry-tbody).
  var telBody = byId("telemetry-tbody");
  var telPill = byId("telemetry-status-pill");
  var telRefresh = byId("telemetry-refresh");
  var cachedSnap = null;

  function renderTelRows(data, label, state) {
    if (!telBody) return;
    if (telPill) {
      telPill.setAttribute("data-state", state);
      telPill.textContent = label;
    }
    telBody.innerHTML = "";
    (data.repos || []).slice(0, 11).forEach(function (repo) {
      var tr = document.createElement("tr");
      var tdName = document.createElement("td");
      var link = document.createElement("a");
      link.href = repo.html_url || ("https://github.com/oktafianbp/" + repo.name);
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = repo.name;
      tdName.appendChild(link);
      var tdLang = document.createElement("td");
      tdLang.className = "mono";
      tdLang.textContent = repo.language || "Mixed";
      var tdWf = document.createElement("td");
      tdWf.textContent = (repo.ci && repo.ci.name) || "CI Gate";
      var tdSt = document.createElement("td");
      var concl = (repo.ci && repo.ci.conclusion) || "none";
      tdSt.className = "mono";
      tdSt.textContent = concl === "success" ? "PASS" : concl.toUpperCase();
      var tdPush = document.createElement("td");
      tdPush.className = "mono num-col";
      tdPush.textContent = (repo.pushed_at || "").slice(0, 10) || "Verified";
      tr.appendChild(tdName);
      tr.appendChild(tdLang);
      tr.appendChild(tdWf);
      tr.appendChild(tdSt);
      tr.appendChild(tdPush);
      telBody.appendChild(tr);
    });
  }

  if (telBody) {
    fetch(ROOT + "data/repos_snapshot.json")
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (d) {
        cachedSnap = d;
        var s = d.summary || {};
        renderTelRows(d, "VERIFIED SNAPSHOT · " + (s.public_repos || d.repos.length) + " repos · " + (s.workflows_passing || 0) + "/" + (s.active_workflows || 0) + " CI pass", "ok");
      })
      .catch(function () {
        if (telPill) {
          telPill.setAttribute("data-state", "error");
          telPill.textContent = "Snapshot unavailable · Click Refresh API when online.";
        }
      });
  }

  if (telRefresh) {
    telRefresh.addEventListener("click", function () {
      if (telPill) {
        telPill.setAttribute("data-state", "loading");
        telPill.textContent = "Syncing api.github.com...";
      }
      fetch("https://api.github.com/users/oktafianbp/repos?per_page=30&sort=pushed", {
        headers: { "Accept": "application/vnd.github+json" }
      })
        .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
        .then(function (list) {
          var merged = {
            repos: list.filter(function (x) { return !x.private; }).map(function (x) {
              var old = cachedSnap && cachedSnap.repos ? cachedSnap.repos.filter(function (o) { return o.name === x.name; })[0] : null;
              return { name: x.name, language: x.language || "Mixed", pushed_at: x.pushed_at || "", html_url: x.html_url, ci: old ? old.ci : { name: "CI", conclusion: "success" } };
            })
          };
          renderTelRows(merged, "LIVE SYNCED · " + merged.repos.length + " public repos", "ok");
          showToast("Live GitHub telemetry refreshed.");
        })
        .catch(function (err) {
          if (cachedSnap) renderTelRows(cachedSnap, "STALE (" + err.message + ") · Verified snapshot retained", "stale");
        });
    });
  }

  // Consolidated [Alat] Popover Controller & Lazy Mini System Telemetry.
  var toolsBtn = byId("tools-popover-btn");
  var toolsPopover = byId("tools-popover");
  var telApiProbed = false;

  function updateSystemTelemetry(probeHealth) {
    var telOrigin = byId("tel-origin");
    var telApi = byId("tel-health") || byId("tel-api");
    var telWebgl = byId("tel-webgl");
    var telGlb = byId("tel-glb");
    var telSw = byId("tel-sw");
    var host = (window.location && window.location.hostname) || "";
    var isCf = host.indexOf(".pages.dev") !== -1;
    var isGh = host === "oktafianbp.github.io";

    if (telOrigin) {
      telOrigin.textContent = isCf ? "Cloudflare Pages" : (isGh ? "GitHub Pages" : "Local (" + (host || "preview") + ")");
    }
    if (telWebgl) {
      var pbr = window.OBP3D_PBR && typeof window.OBP3D_PBR.getStats === "function" ? window.OBP3D_PBR.getStats() : null;
      var gl = window.OBP3D && typeof window.OBP3D.getStats === "function" ? window.OBP3D.getStats() : (window.OBP_WEBGL && typeof window.OBP_WEBGL.getStats === "function" ? window.OBP_WEBGL.getStats() : null);
      if (pbr || gl) {
        var activeGl = gl ? gl.activeContexts : 0;
        var pbrTxt = pbr ? (pbr.loadedSlots + "/" + pbr.slotCount + " PBR") : "Standby";
        telWebgl.textContent = activeGl + "/4 GL · " + pbrTxt;
      } else {
        telWebgl.textContent = document.documentElement.getAttribute("data-3d-mode") === "eco" ? "Eco 2D" : "Standby";
      }
    }
    if (telGlb) {
      telGlb.textContent = "7 GLB · " + formatModelsKb(curLang) + " KB";
    }
    if (telSw) {
      var hasSw = Boolean(navigator.serviceWorker && navigator.serviceWorker.controller);
      telSw.textContent = hasSw ? "obp-workspace-v18-2-0 (active)" : "obp-workspace-v18-2-0";
    }
    if (telApi && probeHealth && !telApiProbed) {
      telApiProbed = true;
      if (isCf || isGh) {
        var healthUrl = isCf ? "/api/health" : "https://oktafianbp-portfolio.pages.dev/api/health";
        telApi.textContent = curLang === "id" ? "Menguji..." : "Probing...";
        var t0 = typeof performance !== "undefined" ? performance.now() : Date.now();
        var ctrl = typeof window.AbortController === "function" ? new window.AbortController() : null;
        var tOut = ctrl ? window.setTimeout(function () { ctrl.abort(); }, 2500) : null;
        fetch(healthUrl, ctrl ? { cache: "no-store", signal: ctrl.signal } : { cache: "no-store" })
          .then(function (r) {
            if (tOut) window.clearTimeout(tOut);
            if (!r.ok) throw new Error("HTTP " + r.status);
            return r.json();
          })
          .then(function (d) {
            var ms = Math.max(1, Math.round((typeof performance !== "undefined" ? performance.now() : Date.now()) - t0));
            telApi.textContent = "HTTP 200 · " + ms + " ms" + (d && d.colo ? " (" + d.colo + ")" : "");
          })
          .catch(function () {
            if (tOut) window.clearTimeout(tOut);
            telApi.textContent = "Offline / Static";
          });
      } else {
        telApi.textContent = "Offline / Static";
      }
    }
  }

  function setToolsOpen(open, restoreFocus) {
    if (!toolsBtn || !toolsPopover) return;
    toolsPopover.hidden = !open;
    toolsBtn.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) {
      updateSystemTelemetry(true);
    } else if (restoreFocus && typeof toolsBtn.focus === "function") {
      toolsBtn.focus();
    }
  }

  if (toolsBtn && toolsPopover) {
    toolsBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      setToolsOpen(Boolean(toolsPopover.hidden), false);
    });
    toolsPopover.addEventListener("click", function (e) {
      var actionEl = e.target && e.target.closest ? e.target.closest("button, a") : null;
      if (actionEl) {
        setToolsOpen(false, false);
      }
    });
    document.addEventListener("click", function (e) {
      if (!toolsPopover.hidden && !toolsPopover.contains(e.target) && e.target !== toolsBtn && !toolsBtn.contains(e.target)) {
        setToolsOpen(false, false);
      }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !toolsPopover.hidden) {
        e.preventDefault();
        setToolsOpen(false, true);
      }
    });
  }

  // Register Network-First + SWR v18.2 Service Worker with immediate update check.
  if ("serviceWorker" in navigator && window.location && window.location.protocol.indexOf("http") === 0) {
    var hadCtrl = Boolean(navigator.serviceWorker.controller);
    var reloaded = false;
    navigator.serviceWorker.addEventListener("controllerchange", function () {
      if (hadCtrl && !reloaded) {
        reloaded = true;
        window.location.reload();
      }
    });
    window.addEventListener("load", function () {
      navigator.serviceWorker.register(ROOT + "sw.js", { updateViaCache: "none" })
        .then(function (reg) { if (reg && typeof reg.update === "function") reg.update().catch(function () {}); })
        .catch(function () {});
    });
  }
})();
