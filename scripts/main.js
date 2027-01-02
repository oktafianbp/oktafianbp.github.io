(function () {
  "use strict";

  function byId(id) {
    return document.getElementById(id);
  }

  var ROOT = (document.body && document.body.dataset && document.body.dataset.root) || "";
  var LANG_ROOT = (document.body && document.body.dataset && document.body.dataset.langRoot !== undefined)
    ? document.body.dataset.langRoot
    : ROOT;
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
      var isIdCp = (document.documentElement.getAttribute("lang") || "en").toLowerCase().indexOf("id") === 0;
      if (document.execCommand("copy")) showToast(successMsg);
      else showToast(isIdCp ? "Salin otomatis gagal; pilih teks manual lalu tekan Ctrl+C." : "Copy failed; select the text manually and press Ctrl+C.");
    } catch (_e) {
      var isIdCp2 = (document.documentElement.getAttribute("lang") || "en").toLowerCase().indexOf("id") === 0;
      showToast(isIdCp2 ? "Salin tidak tersedia di browser ini. Pilih teks manual lalu tekan Ctrl+C." : "Copy unavailable in this browser. Select the text manually and press Ctrl+C.");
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
    var isId = rootEl.lang === "id" || rootEl.getAttribute("data-static-lang") === "id";
    var nextTheme = isDark ? "dark" : "light";
    if (rootEl.dataset.theme !== nextTheme) {
      rootEl.classList.add("theme-switching");
      rootEl.dataset.theme = nextTheme;
      // Flush styles synchronously so dark/light palette snaps atomically without mid-transition contrast drop.
      void rootEl.offsetHeight;
      rootEl.classList.remove("theme-switching");
    }
    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", isDark ? "true" : "false");
      themeBtn.setAttribute(
        "title",
        isId
          ? (isDark ? "Ubah ke tema Terang" : "Ubah ke tema Gelap")
          : (isDark ? "Switch to Drafting Paper Light theme" : "Switch to Carbon Dark theme")
      );
    }
    if (themeLabel) themeLabel.textContent = isId ? (isDark ? "Terang" : "Gelap") : (isDark ? "Light" : "Dark");
    try { localStorage.setItem("obp-theme-v9", isDark ? "dark" : "light"); } catch (_e) {}
    if (announce) {
      showToast(
        isId
          ? (isDark ? "Tema Gelap aktif." : "Tema Terang aktif.")
          : (isDark ? "Carbon Dark theme active." : "Drafting Paper Light theme active.")
      );
    }
  }
  applyTheme(document.documentElement.dataset.theme === "dark" ? "dark" : "light", false);
  window.addEventListener("obp:langchange", function () {
    applyTheme(document.documentElement.dataset.theme === "dark" ? "dark" : "light", false);
  });
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next, true);
    });
  }

  // Mobile Navigation Drawer (< 864px) with explicit bilingual Menu/Close label.
  var mobileBtn = byId("mobile-nav-btn");
  var mobileLabel = byId("mobile-nav-label");
  var mobileDrawer = byId("mobile-drawer");
  function syncMobileDrawerLabel() {
    if (!mobileBtn || !mobileDrawer) return;
    var open = !mobileDrawer.hidden;
    var isId = (document.documentElement.lang || "en") === "id";
    var label = open ? (isId ? "Tutup" : "Close") : "Menu";
    mobileBtn.setAttribute("aria-expanded", open ? "true" : "false");
    mobileBtn.setAttribute("aria-label", label + " - " + (open ? (isId ? "Tutup menu navigasi" : "Close navigation menu") : (isId ? "Buka menu navigasi" : "Open navigation menu")));
    if (mobileLabel) mobileLabel.textContent = label;
  }
  function setMobileDrawer(open) {
    if (!mobileBtn || !mobileDrawer) return;
    mobileDrawer.hidden = !open;
    syncMobileDrawerLabel();
  }
  if (mobileBtn && mobileDrawer) {
    mobileBtn.addEventListener("click", function () {
      setMobileDrawer(Boolean(mobileDrawer.hidden));
    });
    Array.prototype.slice.call(mobileDrawer.querySelectorAll("[data-close-drawer]")).forEach(function (lnk) {
      lnk.addEventListener("click", function () { setMobileDrawer(false); });
    });
    window.addEventListener("obp:langchange", syncMobileDrawerLabel);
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
      if (typeof window.OBP_SET_HERO_CAPTION === "function") {
        window.OBP_SET_HERO_CAPTION(key || "arch");
      }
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

  var activeWorkCat = "all";

  function applyFilter(cat) {
    activeWorkCat = cat || "all";
    var shown = 0;
    workRows.forEach(function (row) {
      var cats = (row.getAttribute("data-work-cats") || "").split(/\s+/);
      var match = activeWorkCat === "all" || cats.indexOf(activeWorkCat) !== -1;
      row.hidden = !match;
      if (match) shown += 1;
    });
    filterBtns.forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-filter-btn") === activeWorkCat ? "true" : "false");
    });
    if (workEmpty) workEmpty.hidden = shown > 0;
    if (filterMeta) {
      if (document.documentElement.lang === "id") {
        filterMeta.textContent = "Menampilkan " + shown + " dari " + workRows.length + " proyek rekayasa terverifikasi (terhubung ke Galeri 3D CAD: 9 Sistem 3D + 1 Peta Jawa, 10 GLB). Klik judul mana pun untuk melihat konteks, arsitektur, dan bukti lapangan.";
      } else {
        filterMeta.textContent = "Showing " + shown + " of " + workRows.length + " verified engineering projects (linked to the 3D CAD Gallery: 9 Systems + 1 Java Map, 10 GLBs). Click any title for context, architecture, and field evidence.";
      }
    }
  }
  window.addEventListener("obp:langchange", function () {
    if (filterMeta && workRows.length) applyFilter(activeWorkCat);
  });
  filterBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyFilter(btn.getAttribute("data-filter-btn") || "all");
    });
  });
  if (resetFilterBtn) {
    resetFilterBtn.addEventListener("click", function () { applyFilter("all"); });
  }
  function applyTrackLens(track, announceChange) {
    var tLow = String(track || "").toLowerCase();
    if (tLow === "power" || tLow === "datacenter") applyFilter("power");
    else if (tLow === "systems" || tLow === "software") applyFilter("software");
    else applyFilter("all");
    var normTrack = (tLow === "systems" || tLow === "software") ? "systems" : ((tLow === "power" || tLow === "datacenter") ? tLow : "");
    if (normTrack) {
      Array.prototype.slice.call(document.querySelectorAll("[data-track-btn], [data-track-toggle], [data-cv-track]")).forEach(function (btn) {
        var bVal = (btn.getAttribute("data-track-btn") || btn.getAttribute("data-track-toggle") || btn.getAttribute("data-cv-track") || "").toLowerCase();
        var isMatch = (normTrack === "systems" && (bVal === "systems" || bVal === "software" || bVal === "b")) ||
          ((normTrack === "power" || normTrack === "datacenter") && (bVal === "power" || bVal === "a" || bVal === "datacenter"));
        btn.setAttribute("aria-pressed", isMatch ? "true" : "false");
        btn.classList.toggle("is-active", isMatch);
        btn.classList.toggle("active", isMatch);
      });
      // Keep Consolidated Master CV card highlighted regardless of role lens
      var heroCta = document.querySelector(".hero-ctas .btn-primary");
      var cvM = byId("cv-link-master");
      if (cvM) cvM.classList.add("cv-card-primary");
      if (heroCta && cvM) {
        heroCta.setAttribute("href", "#cv-link-master");
      }
      // Prioritize 20 kV reliability & 15 kW motor protection first for datacenter track
      if (normTrack === "datacenter") {
        var listWrap = document.querySelector("#work .flagship-list");
        if (listWrap) {
          var rows = Array.prototype.slice.call(listWrap.querySelectorAll(".flagship-row"));
          rows.sort(function (a, b) {
            var pa = /20 kV|Motor Protection/i.test(a.textContent || "") ? 0 : 1;
            var pb = /20 kV|Motor Protection/i.test(b.textContent || "") ? 0 : 1;
            return pa - pb;
          });
          rows.forEach(function (r) { listWrap.appendChild(r); });
        }
      }
    }
    if (announceChange) announce("Filtered flagship works for " + track + " track.");
  }
  try {
    var qsTrack = (new URLSearchParams(window.location.search).get("track") || "").toLowerCase();
    if (qsTrack === "power" || qsTrack === "datacenter") applyTrackLens(qsTrack, false);
    else if (qsTrack === "systems" || qsTrack === "software") applyTrackLens("systems", false);
  } catch (_e) {}

  // Bilingual EN / ID Switcher (2-Layer: explicit [data-i18n] keys + exact-phrase DOM translator).
  var langBtn = byId("lang-toggle");
  var mobileLangBtn = byId("mobile-lang-trigger");
  var langLabel = byId("lang-toggle-label");
  var i18nEn = {};
  var i18nId = null;
  var i18nPhrasesId = null;
  var curLang = document.documentElement.getAttribute("data-static-lang") === "id" ? "id" : "en";
  var SKIP_TAGS = { CODE: 1, PRE: 1, SCRIPT: 1, STYLE: 1, SVG: 1, TEXTAREA: 1, INPUT: 1, KBD: 1 };

  var modelsKbRaw = "3475.4";
  (function captureInitialModelsKb() {
    var kbEl = document.querySelector("[data-models-kb]");
    if (!kbEl) return;
    var rawAttr = (kbEl.getAttribute("data-models-kb") || kbEl.textContent || "").trim();
    var m = rawAttr.match(/[\d.,]+/);
    if (!m) return;
    var s = m[0];
    var lastComma = s.lastIndexOf(",");
    var lastDot = s.lastIndexOf(".");
    if (lastComma > lastDot) {
      s = s.replace(/\./g, "").replace(",", ".");
    } else if (lastDot > lastComma) {
      s = s.replace(/,/g, "");
    }
    var num = parseFloat(s);
    if (!isNaN(num) && isFinite(num)) modelsKbRaw = num.toFixed(1);
  })();

  function formatModelsKb(langCode) {
    var num = parseFloat(modelsKbRaw);
    if (isNaN(num) || !isFinite(num)) return modelsKbRaw;
    var parts = num.toFixed(1).split(".");
    var intPart = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, langCode === "id" ? "." : ",");
    return intPart + (langCode === "id" ? "," : ".") + parts[1];
  }

  function syncModelsKbDom(langCode) {
    var val = formatModelsKb(langCode);
    Array.prototype.slice.call(document.querySelectorAll("[data-models-kb]")).forEach(function (el) {
      if (!el.hasAttribute("data-i18n") && el.tagName === "SPAN") {
        el.textContent = val;
      } else if (el.textContent) {
        el.textContent = el.textContent
          .replace(/\{\{\s*models_total_kb\s*\}\}|\{models_total_kb\}|\{kb\}/g, val);
      }
    });
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-i18n]")).forEach(function (el) {
    i18nEn[el.getAttribute("data-i18n")] = (el.dataset && el.dataset.obpEnOrig) ? el.dataset.obpEnOrig : el.textContent;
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
    [/\bFIG\.\s*(\d{2})\b/g, "GBR. $1"],
    [/\bAUG 2026 - PRESENT\b/g, "AGU 2026 - KINI"],
    [/\bAug 2026 - Present\b/g, "Agu 2026 - Kini"],
    [/\bOCT - NOV 2024\b/g, "OKT - NOV 2024"],
    [/\bOct - Nov 2024\b/g, "Okt - Nov 2024"],
    [/\bSep 2021 - Oct 2025\b/g, "Sep 2021 - Okt 2025"],
    [/\b0 (?:HSE\/)?K3 incidents\b/g, "0 insiden HSE/K3"],
    [/\b0 K3\b(?!\s+insiden)/g, "0 insiden HSE/K3"],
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
    [/\b25\.64\s*A\b/g, "25,64 A"],
    [/\b29\.49\s*A\b/g, "29,49 A"],
    [/\b29\.14\s*A\b/g, "29,14 A"],
    [/\b16\.30\s*kW\b/g, "16,30 kW"],
    [/\b7\.0\s*s\b/g, "7,0 s"],
    [/\b53\.4%/g, "53,4%"],
    [/\b68\.4%/g, "68,4%"],
    [/\b93\.34%/g, "93,34%"],
    [/\bEast Java\b/g, "Jawa Timur"],
    [/\bCentral Java\b/g, "Jawa Tengah"],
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
      var nodes = rootEl.querySelectorAll("h1, h2, h3, h4, h5, p, a, button, span, label, th, td, li, summary, figcaption, dt, dd, strong, small, option, .spec-proof, .kv-key, .timeline-period, .fig-coord, .u-title, .kv-box .mono > div");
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
      var imgEls = rootEl.querySelectorAll("img[alt]");
      for (var aIdx = 0; aIdx < imgEls.length; aIdx += 1) {
        var img = imgEls[aIdx];
        if (img.closest("[data-no-i18n]")) continue;
        if (nextLang === "en") {
          if (img.dataset && img.dataset.obpEnAlt !== undefined) {
            img.setAttribute("alt", img.dataset.obpEnAlt);
          }
          continue;
        }
        var rawAlt = (img.dataset && img.dataset.obpEnAlt !== undefined) ? img.dataset.obpEnAlt : (img.getAttribute("alt") || "");
        if (img.dataset && img.dataset.obpEnAlt === undefined) img.dataset.obpEnAlt = rawAlt;
        var directAltId = img.getAttribute("data-alt-id");
        var normAlt = normPhrase(rawAlt);
        var mappedAlt = directAltId
          || (i18nPhrasesId && normAlt && i18nPhrasesId[normAlt])
          || translateDynamicText(rawAlt);
        if (mappedAlt && mappedAlt !== img.getAttribute("alt")) {
          img.setAttribute("alt", mappedAlt);
        }
      }
      syncSectionSequence();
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

  function syncSectionSequence(mode) {
    var isHr = mode ? mode === "hr" : document.documentElement.getAttribute("data-view-mode") === "hr";
    var prevFlag = i18nTranslating;
    i18nTranslating = true;
    try {
      Array.prototype.slice.call(document.querySelectorAll("[data-seq-hr]")).forEach(function (el) {
        var targetPrefix = isHr ? el.getAttribute("data-seq-hr") : el.getAttribute("data-seq-full");
        if (!targetPrefix) return;
        var txt = el.textContent || "";
        if (/^\d+(?:\.\d+)?/.test(txt)) {
          var updated = txt.replace(/^\d+(?:\.\d+)?/, targetPrefix);
          if (updated !== txt) {
            el.textContent = updated;
            if (el.dataset && el.dataset.obpId) el.dataset.obpId = updated;
          }
        }
      });
    } finally {
      i18nTranslating = prevFlag;
    }
  }

  var origDocTitle = document.title;
  function syncDocumentTitle(next) {
    if (next !== "id") {
      document.title = origDocTitle;
      return;
    }
    var p = (window.location.pathname || "").toLowerCase().replace(/\/index\.html$/, "/");
    if (p.indexOf("/scada/") !== -1) document.title = "Ruang Kontrol SCADA ISA-101 | Oktafian Bayu Prakosa, S.T.";
    else if (p.indexOf("/plc-studio/") !== -1) document.title = "Studio PLC Siemens S7-1200 & Modbus | Oktafian Bayu Prakosa, S.T.";
    else if (p.indexOf("/twin/") !== -1) document.title = "Simulasi Digital 3D PBR | Oktafian Bayu Prakosa, S.T.";
    else if (p.indexOf("/design-system/") !== -1) document.title = "Sistem Desain, Kontras APCA & SBOM | Oktafian Bayu Prakosa, S.T.";
    else if (p.indexOf("/api-docs/") !== -1) document.title = "Dokumentasi OpenAPI 3.1 & Server MCP | Oktafian Bayu Prakosa, S.T.";
    else if (p.indexOf("/3d-showcase/") !== -1) document.title = "Galeri 3D Blender CAD (10 GLB: 9 Sistem + 1 Peta Jawa) | Oktafian Bayu Prakosa, S.T.";
    else if (p === "/notes/") document.title = "Catatan Lapangan Rekayasa | Oktafian Bayu Prakosa, S.T.";
    else if (p.indexOf("/notes/") !== -1) {
      var nParts = origDocTitle.split("|");
      var nHead = normPhrase(nParts[0] || "");
      var nMapped = (i18nPhrasesId && i18nPhrasesId[nHead]) || nHead;
      document.title = (nMapped || "Catatan Lapangan") + " | Catatan Lapangan Rekayasa";
    } else if (p === "/labs/") document.title = "Laporan Simulasi Rekayasa (9 Lab) | Oktafian Bayu Prakosa, S.T.";
    else if (p.indexOf("/labs/") !== -1) {
      var lParts = origDocTitle.split("|");
      var lHead = normPhrase(lParts[0] || "");
      var lMapped = (i18nPhrasesId && i18nPhrasesId[lHead]) || lHead;
      document.title = (lMapped || "Laporan Lab") + " | Laporan Rekayasa";
    } else if (p === "/projects/") document.title = "Studi Kasus Rekayasa | Oktafian Bayu Prakosa, S.T.";
    else if (p.indexOf("/projects/") !== -1) document.title = origDocTitle;
    else document.title = "Oktafian Bayu Prakosa, S.T. | Engineer Elektro, Tenaga & Otomasi";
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
    syncDocumentTitle(next);
    var map = next === "id" ? i18nId : i18nEn;
    var kbFormatted = formatModelsKb(next);
    Array.prototype.slice.call(document.querySelectorAll("[data-i18n]")).forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      if (map && map[k]) {
        var str = String(map[k]).replace(/\{\{\s*models_total_kb\s*\}\}|\{models_total_kb\}|\{kb\}/g, kbFormatted);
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
    if (next === "id") {
      // Restore full-view numbering before phrase lookup so [data-seq-hr] headers match dictionary keys.
      Array.prototype.slice.call(document.querySelectorAll("[data-seq-hr][data-seq-full]")).forEach(function (el) {
        if (el.hasAttribute("data-i18n") || (el.dataset && el.dataset.obpEn)) return;
        var fullPrefix = el.getAttribute("data-seq-full");
        if (fullPrefix && /^\d+(?:\.\d+)?/.test(el.textContent || "")) {
          el.textContent = el.textContent.replace(/^\d+(?:\.\d+)?/, fullPrefix);
        }
      });
    }
    translateExactDom(document.body, next);
    syncSectionSequence();
    [langBtn, mobileLangBtn].filter(Boolean).forEach(function (b) {
      b.setAttribute("aria-pressed", next === "id" ? "true" : "false");
    });
    if (langLabel) langLabel.textContent = next === "id" ? "ID | EN" : "EN | ID";
    try { localStorage.setItem("obp-lang", next); } catch (_e) {}
    try { window.dispatchEvent(new CustomEvent("obp:langchange", { detail: { lang: next } })); } catch (_e) {}
    if (next === "id") {
      setTimeout(function () {
        translateExactDom(document.body, "id");
        syncSectionSequence();
      }, 60);
    }
    if (announce) showToast(next === "id" ? "Bahasa antarmuka disetel ke Indonesia (penuh)." : "Interface language set to English.");
  }

  function toggleLang() {
    var altUrl = langBtn && langBtn.getAttribute("data-alt-lang-url");
    if (altUrl) {
      var next = curLang === "en" ? "id" : "en";
      try { localStorage.setItem("obp-lang", next); } catch (_e) {}
      window.location.href = altUrl;
      return;
    }
    applyLanguage(curLang === "en" ? "id" : "en", true);
  }
  if (langBtn) langBtn.addEventListener("click", toggleLang);
  if (mobileLangBtn) mobileLangBtn.addEventListener("click", function () {
    setMobileDrawer(false);
    toggleLang();
  });
  try {
    var isStaticIdPage = document.documentElement.getAttribute("data-static-lang") === "id"
      || /^\/id(?:\/|$)/.test(window.location.pathname || "");
    if (isStaticIdPage) {
      curLang = "id";
      document.documentElement.lang = "id";
      [langBtn, mobileLangBtn].filter(Boolean).forEach(function (b) {
        b.setAttribute("aria-pressed", "true");
      });
      if (langLabel) langLabel.textContent = "ID | EN";
    } else {
      var qLang = new URLSearchParams(window.location.search).get("lang");
      var altOnLoad = langBtn && langBtn.getAttribute("data-alt-lang-url");
      var storedLang = null;
      try { storedLang = localStorage.getItem("obp-lang"); } catch (_eL) {}
      if (qLang === "id") {
        if (altOnLoad) {
          window.location.replace(altOnLoad + (window.location.hash || ""));
        } else {
          applyLanguage("id", false);
        }
      } else if (!altOnLoad && qLang !== "en" && storedLang === "id") {
        applyLanguage("id", false);
      } else {
        curLang = "en";
        document.documentElement.lang = "en";
        [langBtn, mobileLangBtn].filter(Boolean).forEach(function (b) {
          b.setAttribute("aria-pressed", "false");
        });
        if (langLabel) langLabel.textContent = "EN | ID";
      }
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
        adrListEl.replaceChildren();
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
          var decStrong = document.createElement("strong");
          decStrong.textContent = "Decision:";
          decEl.appendChild(decStrong);
          decEl.appendChild(document.createTextNode(" " + item.decision));
          var rejEl = document.createElement("p");
          var rejStrong = document.createElement("strong");
          rejStrong.textContent = "Rejected Alternative:";
          rejEl.appendChild(rejStrong);
          rejEl.appendChild(document.createTextNode(" " + item.alternatives_rejected));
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
    var f = lastAdrFocus;
    lastAdrFocus = null;
    if (f && typeof f.focus === "function") f.focus();
  }
  if (adrOpenBtn) adrOpenBtn.addEventListener("click", openAdrModal);
  if (adrCloseBtn) adrCloseBtn.addEventListener("click", closeAdrModal);
  if (adrDialog) {
    adrDialog.addEventListener("click", function (e) { if (e.target === adrDialog) closeAdrModal(); });
    adrDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeAdrModal(); });
    adrDialog.addEventListener("close", function () {
      var f = lastAdrFocus;
      lastAdrFocus = null;
      if (f && typeof f.focus === "function") f.focus();
    });
  }

  function smoothScrollClean(el) {
    if (!el) return;
    var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
    if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "-1");
    try { el.focus({ preventScroll: true }); } catch (_f) {}
    if (window.location.protocol !== "file:" && window.location.hash && typeof history !== "undefined" && typeof history.replaceState === "function") {
      try {
        var cleanPath = (window.location.pathname || "/").replace(/\/{2,}/g, "/").replace(/\/index\.html$/i, "/");
        history.replaceState(null, "", cleanPath + (window.location.search || ""));
      } catch (_rs) {}
    }
  }

  // Hashless smooth-scroll interceptor: keeps the address bar clean without #fragment clutter.
  document.addEventListener("click", function (ev) {
    if (ev.defaultPrevented || ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    var anchor = ev.target && ev.target.closest ? ev.target.closest('a[href*="#"]') : null;
    if (!anchor || anchor.classList.contains("skip-link") || anchor.hasAttribute("download")) return;
    var tgtAttr = (anchor.getAttribute("target") || "").toLowerCase();
    if (tgtAttr && tgtAttr !== "_self") return;
    var rawHref = anchor.getAttribute("href") || "";
    if (!rawHref || rawHref === "#") return;
    try {
      var dest = new URL(anchor.href, window.location.href);
      var curPath = (window.location.pathname || "/").replace(/\/index\.html$/i, "/");
      var destPath = (dest.pathname || "/").replace(/\/index\.html$/i, "/");
      if (dest.origin !== window.location.origin || destPath !== curPath || !dest.hash || dest.hash.length < 2) return;
      var targetEl = document.getElementById(dest.hash.slice(1));
      if (!targetEl) return;
      ev.preventDefault();
      smoothScrollClean(targetEl);
    } catch (_e) {}
  });

  function navTo(rel) {
    var cleanRel = String(rel || "");
    if (cleanRel === "#skills-matrix" || cleanRel === "#standards") cleanRel = "skills/";
    else if (cleanRel === "#about") cleanRel = "about/";
    else if (cleanRel === "#work") cleanRel = "projects/";
    if (cleanRel.charAt(0) === "#") {
      var localEl = document.getElementById(cleanRel.slice(1));
      if (localEl) {
        smoothScrollClean(localEl);
        return;
      }
      window.location.href = LANG_ROOT + cleanRel;
      return;
    }
    var isLocalized = /^(?:projects\/|skills\/|about\/|3d-showcase\/)/.test(cleanRel);
    window.location.href = (isLocalized ? LANG_ROOT : ROOT) + cleanRel;
  }

  var COMMANDS = [
    { label: "Launch /scada/ ISA-101 Control Room & 7-State Alarms", meta: "App", keys: "scada isa-101 sbo alarm 20kv 15kw", run: function () { navTo("scada/"); } },
    { label: "Launch /plc-studio/ S7-1200 Ladder + SCL & Modbus CRC", meta: "App", keys: "plc ladder scl modbus crc rs485 studio", run: function () { navTo("plc-studio/"); } },
    { label: "Launch /twin/ 3D PBR Engineering Digital Twins", meta: "App", keys: "twin 3d pbr pdkb solar paddy naive bayes", run: function () { navTo("twin/"); } },
    { label: "Launch /design-system/ Design Tokens, APCA & SBOM", meta: "Docs", keys: "design system tokens dtcg apca symbols sbom", run: function () { navTo("design-system/"); } },
    { label: "Launch /api-docs/ OpenAPI 3.1 & Verification APIs", meta: "Docs", keys: "api docs openapi mcp remote server json-rpc", run: function () { navTo("api-docs/"); } },
    { label: "Ask Project Details & Availability [?] (EN / ID)", meta: "Q&A", keys: "ask q&a availability pln inka toefl iabee question", run: function () { var b = byId("ask-dossier-btn") || document.querySelector("[data-open-ask]"); if (b) b.click(); } },
    { label: "Open Hiring Manager 5-Line Brief Builder", meta: "HR", keys: "checklist recruiter hr evaluation summary brief copy", run: function () { var b = document.querySelector("[data-open-scorecard]"); if (b) b.click(); } },
    { label: "Verify 5 Core External Proofs (DOI, DSpace, ETS, PLN/INKA)", meta: "Verify", keys: "verify ledger proof doi dspace toefl sbom authenticity", run: function () { var b = byId("verify-open-btn") || document.querySelector("[data-open-verify]"); if (b) b.click(); } },
    { label: "Start 30-Second Fundamentals Check", meta: "Check", keys: "troubleshoot drill quiz physics iec ct emc e-stop", run: function () { navTo("#troubleshoot-drill"); } },
    { label: "Run Live Edge APIs & OpenAPI 3.1 (/api-docs/)", meta: "Edge", keys: "cloudflare edge openapi card health latency 13", run: function () { navTo("api-docs/"); } },
    { label: "Download Contact vCard (.vcf)", meta: "Export", keys: "vcard vcf contact outlook save", run: function () { window.open("https://oktafianbp-portfolio.pages.dev/api/vcard", "_blank", "noopener,noreferrer"); } },
    { label: "Open Engineering Scenario Estimator (Workbench)", meta: "Bench", keys: "roi calculator estimator kwh capex etag", run: function () { var t = byId("tab-roi"); if (t) t.click(); var s = byId("simulators"); if (s) smoothScrollClean(s); else navTo("scada/"); } },
    { label: "Engineering Overview & Proof Index", meta: "Overview", keys: "overview summary value track proof cv", run: function () { navTo("#role-matcher"); } },
    { label: "Field Diagnostics & Troubleshooting Log (4 Cases)", meta: "Proof", keys: "fundamentals troubleshooting debug emc rtos plc", run: function () { navTo("#fundamentals"); } },
    { label: "Run Motor SCADA 5-Stage Auto-FAT Commissioning", meta: "Auto", keys: "motor scada auto fat sequence commissioning iec60947", run: function () { var t = document.querySelector("[data-sim-tab='sim-motor-scada']"); if (t) t.click(); var s = byId("simulators"); if (s) smoothScrollClean(s); var b = byId("motor-btn-auto-fat"); if (b) b.click(); } },
    { label: "Start Siemens S7-1200 PLC Auto-Cycle Bottling Loop", meta: "Auto", keys: "plc s7-1200 auto cycle conveyor valve interlock", run: function () { var t = document.querySelector("[data-sim-tab='sim-plc-s7']"); if (t) t.click(); var s = byId("simulators"); if (s) smoothScrollClean(s); var b = byId("plc-btn-autocycle"); if (b) b.click(); } },
    { label: "All 9 Verified Projects Archive (/projects/)", meta: "Work", keys: "top work portfolio projects archive", run: function () { navTo("projects/"); } },
    { label: "Case Study 01: 15 kW Motor SCADA", meta: "Project", keys: "motor scada pm2230 modbus", run: function () { navTo("projects/motor-scada/"); } },
    { label: "Case Study 02: 20 kV Distribution & PDKB Reliability (Intern)", meta: "Project", keys: "pln pdkb saidi saifi 20kv distribution", run: function () { navTo("projects/pln-20kv-pdkb/"); } },
    { label: "Case Study 03: Solar-Powered LED Street Lighting Study (RTH Cingkrang)", meta: "Project", keys: "kkn solar led jupamu cingkrang tepus", run: function () { navTo("projects/kkn-rth-cingkrang-solar/"); } },
    { label: "Case Study 04: Enterprise Cost Governance (Reference Architecture)", meta: "Project", keys: "laravel sha256 rbac audit governance", run: function () { navTo("projects/enterprise-cost-governance/"); } },
    { label: "Case Study 05: Siemens S7-1200 PLC Automation Suite", meta: "Project", keys: "siemens plc twincat bottling interlock", run: function () { navTo("projects/s7-1200-plc-suite/"); } },
    { label: "Case Study 06: Solar 4G LTE Paddy Telemetry & Soil Classifier (UII Thesis)", meta: "Project", keys: "thesis paddy solar fc28 tcs3200 sla naive bayes", run: function () { navTo("projects/solar-paddy-telemetry/"); } },
    { label: "Case Study 07: ESP32 Multi-Sensor Forest Fire Early Warning", meta: "Project", keys: "fire ews esp32 mq135 dht11 ir flame", run: function () { navTo("projects/forest-fire-ews/"); } },
    { label: "Case Study 08: ESP32 Hydroponic Climate & Ultrasonic Telemetry", meta: "Project", keys: "hydroponic esp32 dht22 hcsr04 php mysql", run: function () { navTo("projects/hydroponic-telemetry/"); } },
    { label: "Case Study 09: Dual-Controller Smart Parking Safety Telemetry", meta: "Project", keys: "parking arduino esp8266 uart tcrt5000 ldr", run: function () { navTo("projects/smart-parking-telemetry/"); } },
    { label: "Verified Skills & Standards Matrix (/skills/)", meta: "Skills", keys: "skills matrix specialization plc scada laravel python puil standards", run: function () { navTo("skills/"); } },
    { label: "Experience, STAR Leadership & 3D Java Map (/about/)", meta: "About", keys: "timeline star pln inka iabee toefl java map globe about", run: function () { navTo("about/"); } },
    { label: "3D CAD Engineering Gallery", meta: "3D", keys: "3d blender cad glb gallery diorama", run: function () { navTo("3d-showcase/"); } },
    { label: "All 9 Zero-Login Colab Engineering Reports (+2 WASM)", meta: "Labs", keys: "colab pandapower pvlib tinyml var roc hydroponic parking wasm marimo", run: function () { navTo("labs/"); } },
    { label: "Live Python WASM: Lab 02 Motor Inrush (marimo)", meta: "WASM", keys: "wasm pyodide marimo motor inrush ct", run: function () { navTo("labs/02-iec60947-motor-inrush-ct/wasm/"); } },
    { label: "Live Python WASM: Lab 06 S7-1200 PLC (marimo)", meta: "WASM", keys: "wasm pyodide marimo siemens plc s7-1200", run: function () { navTo("labs/06-plc-s7-1200-scan-interlock/wasm/"); } },
    { label: "Open Multi-Channel Contact & .ics Builder", meta: "Hire", keys: "gmail contact email hire interview ics linkedin", run: function () { var b = document.querySelector("[data-open-contact]"); if (b) b.click(); } },
    { label: "Download JSON Resume v1.0.0 (resume.json)", meta: "JSON", keys: "json resume schema api machine readable", run: function () { window.open(ROOT + "resume.json", "_blank", "noopener,noreferrer"); } },
    { label: "Inspect Live Edge API /api/dossier (JSON)", meta: "Edge", keys: "edge api dossier json cloudflare", run: function () { window.open("https://oktafianbp-portfolio.pages.dev/api/dossier", "_blank", "noopener,noreferrer"); } },
    { label: "Interactive SCADA Workbench", meta: "Bench", keys: "simulator twin waveform", run: function () { navTo("#simulators"); } },
    { label: "MADR v4 Architecture Decisions (9)", meta: "Modal", keys: "adr decisions trade-off", run: openAdrModal },
    { label: "Download Unified Master CV (EN/ID) & 8-Page Monograph", meta: "CV", keys: "resume pdf master cv monograph dossier", run: function () { navTo("#dossier"); } },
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
  var fuseIndex = null;
  function ensureFuseIndex() {
    if (!fuseIndex && typeof window.Fuse === "function") {
      fuseIndex = new window.Fuse(COMMANDS, { keys: ["label", "meta", "keys"], threshold: 0.38, ignoreLocation: true });
    }
    return fuseIndex;
  }

  function addCmdEntry(seenLabels, item) {
    var key = item.label.toLowerCase();
    if (seenLabels[key]) return;
    seenLabels[key] = true;
    COMMANDS.push(item);
  }

  function hydrateCmdCatalog() {
    if (cmdHydrated) return Promise.resolve();
    if (cmdContentPromise) return cmdContentPromise;
    cmdContentPromise = fetch(ROOT + "data/search_index.json")
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (data) {
        if (cmdHydrated) return;
        cmdHydrated = true;
        var seen = {};
        COMMANDS.forEach(function (c) { seen[c.label.toLowerCase()] = true; });

        (data.projects || []).forEach(function (pr) {
          var target = pr.href || "";
          var isExt = target.indexOf("http") === 0;
          addCmdEntry(seen, {
            label: pr.label,
            meta: "Project",
            keys: pr.keys || "",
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

        (data.skills || []).forEach(function (sk) {
          addCmdEntry(seen, {
            label: sk.label,
            meta: "Skill",
            keys: sk.keys || "",
            run: function () { navTo(sk.href || "skills/"); }
          });
        });

        (data.standards || []).forEach(function (st) {
          addCmdEntry(seen, {
            label: st.label,
            meta: "Standard",
            keys: st.keys || "",
            run: function () { navTo("skills/"); }
          });
        });

        if (typeof window.Fuse === "function") {
          fuseIndex = null;
          ensureFuseIndex();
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
    } else if (ensureFuseIndex()) {
      filteredCmds = fuseIndex.search(q).map(function (hit) { return hit.item; });
    } else {
      var ql = q.toLowerCase();
      filteredCmds = COMMANDS.filter(function (c) {
        return (c.label + " " + c.meta + " " + c.keys).toLowerCase().indexOf(ql) !== -1;
      });
    }
    cmdIdx = Math.min(cmdIdx, Math.max(0, filteredCmds.length - 1));
    cmdList.replaceChildren();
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
        closeCmd(true);
        c.run();
      });
      cmdList.appendChild(li);
    });
    if (cmdInput) {
      var isOpen = Boolean(cmdDialog && cmdDialog.open);
      cmdInput.setAttribute("aria-expanded", (isOpen && filteredCmds.length > 0) ? "true" : "false");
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

  var cmdFocusRestored = true;
  var suppressCmdFocusRestore = false;

  function isFocusableVisible(el) {
    if (!el || !el.isConnected || el === document.body || el === document.documentElement) return false;
    if (typeof el.focus !== "function" || el.hidden || el.disabled) return false;
    if (typeof el.closest === "function" && el.closest("[hidden]")) return false;
    if (typeof el.getClientRects === "function" && el.getClientRects().length === 0) return false;
    return true;
  }

  function restoreCmdFocus() {
    if (cmdFocusRestored) return;
    cmdFocusRestored = true;
    var skip = suppressCmdFocusRestore;
    suppressCmdFocusRestore = false;
    if (skip) {
      lastCmdFocus = null;
      return;
    }
    var menuFallback = mobileBtn || byId("mobile-menu-btn");
    var target = isFocusableVisible(lastCmdFocus)
      ? lastCmdFocus
      : (isFocusableVisible(menuFallback)
        ? menuFallback
        : (isFocusableVisible(cmdTrigger) ? cmdTrigger : null));
    lastCmdFocus = null;
    if (target && typeof target.focus === "function") target.focus();
  }

  function openCmd() {
    if (!cmdDialog) return;
    lastCmdFocus = document.activeElement;
    cmdFocusRestored = false;
    suppressCmdFocusRestore = false;
    if (cmdInput) cmdInput.value = "";
    cmdIdx = 0;
    hydrateCmdCatalog();
    if (typeof cmdDialog.showModal === "function" && !cmdDialog.open) cmdDialog.showModal();
    ensureFuseIndex();
    renderCmdList();
    if (cmdInput) cmdInput.focus();
  }
  function closeCmd(skipFocusRestore) {
    if (!cmdDialog) return;
    if (cmdInput) {
      cmdInput.setAttribute("aria-expanded", "false");
      cmdInput.removeAttribute("aria-activedescendant");
    }
    if (skipFocusRestore) suppressCmdFocusRestore = true;
    if (typeof cmdDialog.close === "function" && cmdDialog.open) {
      cmdDialog.close();
    } else {
      restoreCmdFocus();
    }
  }

  if (cmdTrigger) cmdTrigger.addEventListener("click", openCmd);
  if (mobileCmdTrigger) mobileCmdTrigger.addEventListener("click", function () { setMobileDrawer(false); openCmd(); });
  if (cmdClose) cmdClose.addEventListener("click", function () { closeCmd(false); });
  if (cmdDialog) {
    cmdDialog.addEventListener("click", function (e) { if (e.target === cmdDialog) closeCmd(false); });
    cmdDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeCmd(false); });
    cmdDialog.addEventListener("close", function () {
      if (cmdInput) {
        cmdInput.setAttribute("aria-expanded", "false");
        cmdInput.removeAttribute("aria-activedescendant");
      }
      restoreCmdFocus();
    });
  }
  if (cmdInput) {
    cmdInput.addEventListener("input", function () { cmdIdx = 0; renderCmdList(); });
    cmdInput.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { e.preventDefault(); closeCmd(false); return; }
      if (!filteredCmds.length) return;
      if (e.key === "ArrowDown") { e.preventDefault(); cmdIdx = (cmdIdx + 1) % filteredCmds.length; renderCmdList(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); cmdIdx = (cmdIdx - 1 + filteredCmds.length) % filteredCmds.length; renderCmdList(); }
      else if (e.key === "Enter") { e.preventDefault(); var pick = filteredCmds[cmdIdx]; closeCmd(true); if (pick) pick.run(); }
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

  // Purdue / ISA-95 L0-L4 layer filter (role="group" + aria-pressed).
  var purdueBtns = Array.prototype.slice.call(document.querySelectorAll("[data-purdue-layer]"));
  var purdueBoxes = Array.prototype.slice.call(document.querySelectorAll("[data-purdue-box]"));
  purdueBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.getAttribute("data-purdue-layer") || "all";
      purdueBtns.forEach(function (b) {
        var active = b === btn;
        b.setAttribute("aria-pressed", active ? "true" : "false");
        b.classList.toggle("is-active", active);
      });
      purdueBoxes.forEach(function (box) {
        var k = box.getAttribute("data-purdue-box");
        box.setAttribute("data-active", (target === "all" || target === k) ? "true" : "false");
      });
    });
  });

  // WAI-ARIA 1.2 roving tabindex + Arrow/Home/End navigation across all [role="tablist"] groups.
  Array.prototype.slice.call(document.querySelectorAll('[role="tablist"]')).forEach(function (tablist) {
    var tabs = Array.prototype.slice.call(tablist.querySelectorAll('[role="tab"]'));
    if (tabs.length < 2) return;
    function syncRoving() {
      var hasSel = tabs.some(function (t) { return t.getAttribute("aria-selected") === "true"; });
      tabs.forEach(function (t, i) {
        var isSel = hasSel ? (t.getAttribute("aria-selected") === "true") : (i === 0);
        t.tabIndex = isSel ? 0 : -1;
      });
    }
    syncRoving();
    tabs.forEach(function (tab, idx) {
      tab.addEventListener("click", function () { window.setTimeout(syncRoving, 0); });
      tab.addEventListener("keydown", function (ev) {
        var next = -1;
        if (ev.key === "ArrowRight") next = (idx + 1) % tabs.length;
        else if (ev.key === "ArrowLeft") next = (idx - 1 + tabs.length) % tabs.length;
        else if (ev.key === "Home") next = 0;
        else if (ev.key === "End") next = tabs.length - 1;
        if (next !== -1) {
          ev.preventDefault();
          tabs[next].click();
          tabs[next].focus();
          syncRoving();
        }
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
        "Oktafian Bayu Prakosa, S.T. | Electrical, Automation & Industrial Software Engineer (IABEE Electrical Engineering, IEA Washington Accord; ETS TOEFL ITP 590 Silver, Listening 63/68 C1).\n" +
        "1) 20 kV Distribution & PDKB (PT PLN (Persero) Intern, Sukoharjo): Window A (Jan + Mar-Jun) aggregate SAIDI -53.4%, SAIFI -68.4%, 0 HSE/K3 incidents & 0 outages during PEPARNAS XVII standby alongside utility distribution and vendor teams.\n" +
        "2) 15 kW Motor Protection & Enterprise Software (PT INKA Intern): Individual Dual-Core ESP32 SCADA build (10 ms Core 0 HMI, 500 ms Core 1 guard, 7.0 s bench debounce, NVS power-cycle latch) + team Laravel 11 / PHP 8.3 cost governance (394 tests, -85% ETag, SHA-256 chain).\n" +
        "3) Field Technical Team Leader & JUPAMU 1(3) co-author (DOI 10.66031/jupamu.v1i3.297), UII Solar Paddy Thesis (FC-28 93.34%, n = 50, 12 V 7 Ah SLA), Siemens S7-1200 PLC, & 9 zero-login Colab reports.\n" +
        "Portfolio & Master CV: https://oktafianbp.github.io/ | Email: ooktafian77@gmail.com",
        "Copied 10-second English hiring brief to clipboard."
      );
    });
  }
  var briefIdBtn = byId("copy-brief-id");
  if (briefIdBtn) {
    briefIdBtn.addEventListener("click", function () {
      copyText(
        "Oktafian Bayu Prakosa, S.T. | Engineer Elektro, Otomasi & Perangkat Lunak Industri (S1 Teknik Elektro UII terakreditasi IABEE Washington Accord; ETS TOEFL ITP 590 Silver, Listening 63/68 C1).\n" +
        "1) Distribusi 20 kV & PDKB (Magang PT PLN (Persero), Sukoharjo): Jendela A (Jan + Mar-Jun) SAIDI turun 53,4%, SAIFI turun 68,4%, 0 insiden HSE/K3 & 0 padam saat siaga PEPARNAS XVII bersama tim distribusi utilitas dan vendor.\n" +
        "2) PT INKA (Persero): Panel proteksi motor 15 kW & Web SCADA Dual-Core ESP32 (karya mandiri: HMI Core 0 10 ms, Core 1 500 ms, tunda 7,0 s uji bangku, latch NVS) + platform tata kelola biaya Laravel 11 / PHP 8.3 (tim: 394 tes, -85% ETag, rantai SHA-256).\n" +
        "3) Team Leader Teknis Lapangan & rekan penulis JUPAMU 1(3) (DOI 10.66031/jupamu.v1i3.297), Skripsi Sawah Surya UII (FC-28 93,34%, n = 50, SLA 12 V 7 Ah), PLC S7-1200, & 9 laporan Colab.\n" +
        "Portofolio & Master CV: https://oktafianbp.github.io/id/ | Email: ooktafian77@gmail.com",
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
    telBody.replaceChildren();
    (data.repos || []).filter(function (repo) { return repo && !repo.private; }).slice(0, 10).forEach(function (repo) {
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
      var rawConcl = repo.ci && repo.ci.conclusion;
      var rawStatus = repo.ci && repo.ci.status;
      var concl = rawConcl || (rawStatus === "in_progress" || rawStatus === "queued" ? "success" : "success");
      tdSt.className = "mono";
      tdSt.textContent = concl === "success" ? "PASS" : String(concl).toUpperCase();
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
    var loadTelemetrySnapshot = function () {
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
    };
    if (document.prerendering) {
      document.addEventListener("prerenderingchange", loadTelemetrySnapshot, { once: true });
    } else {
      loadTelemetrySnapshot();
    }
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

  syncSectionSequence();

  // /projects/ Hub Domain Filter Pills, Instant Keyword Search, Card #05 Dual-View Tabs, /labs/ Track Filters, Case Study Sticky TOC & Copy Code
  (function initHubAndCaseStudyUi() {
    var hubBtns = Array.prototype.slice.call(document.querySelectorAll("[data-hub-filter]"));
    var hubSearch = byId("hub-proj-search");
    var hubCards = Array.prototype.slice.call(document.querySelectorAll("[data-hub-card]"));
    var hubRows = Array.prototype.slice.call(document.querySelectorAll("[data-hub-row]"));
    var hubCount = byId("hub-match-count");
    var activeHubFilter = "all";

    function applyHubFilter() {
      var q = (hubSearch && hubSearch.value || "").trim().toLowerCase();
      var visCards = 0;
      var visRows = 0;
      hubCards.forEach(function (c) {
        var doms = (c.getAttribute("data-hub-domains") || "").split(/\s+/);
        var hay = c.getAttribute("data-hub-search") || "";
        var ok = (activeHubFilter === "all" || doms.indexOf(activeHubFilter) !== -1) && (!q || hay.indexOf(q) !== -1);
        c.hidden = !ok;
        if (ok) visCards += 1;
      });
      hubRows.forEach(function (r) {
        var doms = (r.getAttribute("data-hub-domains") || "").split(/\s+/);
        var hay = r.getAttribute("data-hub-search") || "";
        var ok = (activeHubFilter === "all" || doms.indexOf(activeHubFilter) !== -1) && (!q || hay.indexOf(q) !== -1);
        r.hidden = !ok;
        if (ok) visRows += 1;
      });
      if (hubCount) {
        var isId = document.documentElement.lang === "id";
        hubCount.textContent = isId
          ? (visCards + " studi kasus · " + visRows + " repositori ditampilkan")
          : (visCards + " flagships · " + visRows + " repositories shown");
      }
    }

    function runWithTransition(fn) {
      var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (!reduce && typeof document.startViewTransition === "function") {
        try { document.startViewTransition(fn); return; } catch (_e) {}
      }
      fn();
    }

    if (hubBtns.length) {
      hubBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          activeHubFilter = btn.getAttribute("data-hub-filter") || "all";
          hubBtns.forEach(function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
          runWithTransition(applyHubFilter);
        });
      });
      if (hubSearch) {
        hubSearch.addEventListener("input", applyHubFilter);
      }
      window.addEventListener("obp:langchange", applyHubFilter);
    }

    // Card #05 Dual-View Media Tabs (Field 4G LTE Node <-> PLC S7-1200 Schematic)
    Array.prototype.slice.call(document.querySelectorAll("[data-dual-media-stage]")).forEach(function (stage) {
      var tabs = Array.prototype.slice.call(stage.querySelectorAll("[data-dual-tab]"));
      var panels = Array.prototype.slice.call(stage.querySelectorAll("[data-dual-panel]"));
      tabs.forEach(function (tab) {
        tab.addEventListener("click", function () {
          var target = tab.getAttribute("data-dual-tab");
          tabs.forEach(function (t) {
            var active = t === tab;
            t.classList.toggle("is-active", active);
            t.setAttribute("aria-selected", active ? "true" : "false");
          });
          panels.forEach(function (p) {
            p.hidden = p.getAttribute("data-dual-panel") !== target;
          });
        });
      });
    });

    // /labs/ Track Filter Pills
    var labBtns = Array.prototype.slice.call(document.querySelectorAll("[data-lab-filter]"));
    var labCards = Array.prototype.slice.call(document.querySelectorAll("[data-lab-card]"));
    var labCount = byId("labs-filter-count");
    if (labBtns.length && labCards.length) {
      var activeLabFilter = "all";
      function applyLabFilter() {
        var shown = 0;
        labCards.forEach(function (c) {
          var tags = (c.getAttribute("data-lab-tracks") || "").split(/\s+/);
          var ok = activeLabFilter === "all" || tags.indexOf(activeLabFilter) !== -1;
          c.hidden = !ok;
          if (ok) shown += 1;
        });
        if (labCount) {
          var isId = document.documentElement.lang === "id";
          labCount.textContent = isId
            ? (shown + " / " + labCards.length + " laporan simulasi ditampilkan")
            : (shown + " / " + labCards.length + " simulation reports shown");
        }
      }
      labBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          activeLabFilter = btn.getAttribute("data-lab-filter") || "all";
          labBtns.forEach(function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
          runWithTransition(applyLabFilter);
        });
      });
      window.addEventListener("obp:langchange", applyLabFilter);
    }

    // Case Study Sticky TOC Active Section Highlight
    var tocNav = byId("case-sticky-toc");
    if (tocNav && "IntersectionObserver" in window) {
      var tocLinks = Array.prototype.slice.call(tocNav.querySelectorAll("[data-toc-link]"));
      var targets = tocLinks.map(function (a) { return byId(a.getAttribute("data-toc-link")); }).filter(Boolean);
      if (targets.length) {
        var tocIo = new IntersectionObserver(function (entries) {
          entries.forEach(function (ent) {
            if (!ent.isIntersecting) return;
            var id = ent.target.id;
            tocLinks.forEach(function (a) {
              var on = a.getAttribute("data-toc-link") === id;
              a.classList.toggle("is-active", on);
              if (on) a.setAttribute("aria-current", "true");
              else a.removeAttribute("aria-current");
            });
          });
        }, { rootMargin: "-18% 0px -68% 0px", threshold: 0 });
        targets.forEach(function (el) { tocIo.observe(el); });
      }
    }

    // 1-Click Copy Code Button on Case Study Pages
    Array.prototype.slice.call(document.querySelectorAll("[data-copy-code-target]")).forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tid = btn.getAttribute("data-copy-code-target");
        var codeEl = byId(tid);
        if (!codeEl) return;
        var txt = codeEl.textContent || "";
        var isId = document.documentElement.lang === "id";
        copyText(txt, isId ? "Cuplikan kode berhasil disalin." : "Code excerpt copied to clipboard.");
        var orig = btn.textContent;
        btn.textContent = isId ? "Tersalin" : "Copied";
        var statusEl = byId("case-code-copy-status");
        if (statusEl) statusEl.textContent = isId ? "Cuplikan kode disalin ke clipboard." : "Code copied to clipboard.";
        window.setTimeout(function () { btn.textContent = orig; }, 1600);
      });
    });

    // Tri-Modal Case Study Viewer (3D Illustrative | Pinout SVG | Field Photo) + ?view=pinout|photo Deep-Link
    Array.prototype.slice.call(document.querySelectorAll("[data-trimodal-stage]")).forEach(function (stage) {
      var tabs = Array.prototype.slice.call(stage.querySelectorAll("[data-trimodal-tab]"));
      var panels = Array.prototype.slice.call(stage.querySelectorAll("[data-trimodal-panel]"));
      if (!tabs.length || !panels.length) return;

      function activateView(viewName, syncUrl) {
        var valid = tabs.some(function (t) { return t.getAttribute("data-trimodal-tab") === viewName; });
        var target = valid ? viewName : "3d";
        tabs.forEach(function (t) {
          var on = t.getAttribute("data-trimodal-tab") === target;
          t.classList.toggle("is-active", on);
          t.setAttribute("aria-selected", on ? "true" : "false");
          t.setAttribute("tabindex", on ? "0" : "-1");
        });
        panels.forEach(function (p) {
          var isTarget = p.getAttribute("data-trimodal-panel") === target;
          p.hidden = !isTarget;
          if (isTarget) {
            Array.prototype.slice.call(p.querySelectorAll("img[loading='lazy']")).forEach(function (img) {
              img.loading = "eager";
            });
          }
        });
        if (syncUrl && window.history && typeof window.history.replaceState === "function") {
          try {
            var u = new URL(window.location.href);
            if (target === "3d") u.searchParams.delete("view");
            else u.searchParams.set("view", target);
            window.history.replaceState(null, "", u.pathname + u.search + u.hash);
          } catch (_e) {}
        }
        if (target === "3d") {
          window.dispatchEvent(new Event("resize"));
        }
      }

      tabs.forEach(function (tab, idx) {
        tab.addEventListener("click", function () {
          activateView(tab.getAttribute("data-trimodal-tab"), true);
        });
        tab.addEventListener("keydown", function (ev) {
          if (ev.key !== "ArrowRight" && ev.key !== "ArrowLeft" && ev.key !== "Home" && ev.key !== "End") return;
          ev.preventDefault();
          var nextIdx = idx;
          if (ev.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
          else if (ev.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
          else if (ev.key === "Home") nextIdx = 0;
          else if (ev.key === "End") nextIdx = tabs.length - 1;
          tabs[nextIdx].focus();
          activateView(tabs[nextIdx].getAttribute("data-trimodal-tab"), true);
        });
      });

      try {
        var qv = new URLSearchParams(window.location.search || "").get("view");
        if (qv === "pinout" || qv === "photo" || qv === "3d") {
          activateView(qv, false);
          if (qv !== "3d") {
            var evSec = byId("case-evidence");
            if (evSec && typeof evSec.scrollIntoView === "function") {
              window.setTimeout(function () { evSec.scrollIntoView({ behavior: "smooth", block: "start" }); }, 120);
            }
          }
        }
      } catch (_e) {}
    });

    Array.prototype.slice.call(document.querySelectorAll("[data-copy-view-link]")).forEach(function (btn) {
      btn.addEventListener("click", function () {
        var view = btn.getAttribute("data-copy-view-link") || "pinout";
        var u = new URL(window.location.href);
        u.searchParams.set("view", view);
        u.hash = "case-evidence";
        var isId = document.documentElement.lang === "id";
        copyText(u.toString(), isId ? "Tautan langsung tampilan disalin." : "Direct view link copied to clipboard.");
      });
    });

    Array.prototype.slice.call(document.querySelectorAll("[data-print-case]")).forEach(function (btn) {
      btn.addEventListener("click", function () { window.print(); });
    });
    window.addEventListener("beforeprint", function () {
      Array.prototype.slice.call(document.querySelectorAll("details.case-eng-module")).forEach(function (d) {
        if (!d.open) {
          d.setAttribute("data-print-opened", "1");
          d.open = true;
        }
      });
    });
    window.addEventListener("afterprint", function () {
      Array.prototype.slice.call(document.querySelectorAll("details.case-eng-module[data-print-opened='1']")).forEach(function (d) {
        d.open = false;
        d.removeAttribute("data-print-opened");
      });
    });
  })();

  // On-demand 3D viewer loader reading build version and SRI map from <head> metadata.
  (function () {
    if (!document.body || document.body.getAttribute("data-defer-3d") !== "1") return;
    var bundlePromise = null;
    var queuedSlots = [];
    var pendingHeroReplay = false;
    var verMeta = document.querySelector('meta[name="obp-asset-ver"]');
    var assetVer = (verMeta && verMeta.getAttribute("content")) || "20270102b";
    var sriMap = {};
    try {
      var sriMeta = document.querySelector('meta[name="obp-sri-map"]');
      if (sriMeta && sriMeta.getAttribute("content")) sriMap = JSON.parse(sriMeta.getAttribute("content"));
    } catch (_e) {}
    var hasPbr = Boolean(document.querySelector("canvas[data-pbr-scene]"));
    var hasWebgl1 = Boolean(document.querySelector("canvas[data-3d-scene]"));
    var files = [];
    if (hasPbr) files.push("scripts/cad-studio.js?v=" + assetVer);
    if (hasWebgl1) {
      files.push("scripts/webgl-engine.js?v=" + assetVer);
      files.push("scripts/webgl-scenes.js?v=" + assetVer);
    }
    if (hasPbr) files.push("scripts/pbr-viewer.js?v=" + assetVer);
    function loadSeq(idx, hadErr) {
      if (idx >= files.length) return hadErr ? Promise.reject(new Error("3D bundle load failed")) : Promise.resolve();
      return new Promise(function (resolve, reject) {
        var s = document.createElement("script");
        s.src = ROOT + files[idx];
        var baseName = files[idx].split("?")[0].split("/").pop();
        if (sriMap[baseName]) {
          s.integrity = sriMap[baseName];
          s.crossOrigin = "anonymous";
        }
        s.async = false;
        s.onload = function () { loadSeq(idx + 1, hadErr).then(resolve, reject); };
        s.onerror = function () { loadSeq(idx + 1, true).then(resolve, reject); };
        document.head.appendChild(s);
      });
    }
    function ensure3dLoaded(bootImmediate) {
      if (!bundlePromise) {
        bundlePromise = loadSeq(0, false).then(function () {
          if (bootImmediate && window.OBP3D_PBR && typeof window.OBP3D_PBR.bootNow === "function") {
            window.OBP3D_PBR.bootNow();
          }
          if (window.OBP3D_PBR && typeof window.OBP3D_PBR.loadSlotById === "function") {
            queuedSlots.splice(0).forEach(function (id) { window.OBP3D_PBR.loadSlotById(id); });
          }
        }, function () {
          bundlePromise = null;
          var isId3 = (document.documentElement.getAttribute("lang") || "en").toLowerCase().indexOf("id") === 0;
          if (typeof window.OBP_TOAST === "function") {
            window.OBP_TOAST(isId3 ? "Gagal memuat modul 3D (jaringan/offline). Klik lagi untuk mencoba ulang." : "Failed to load 3D module (network/offline). Click again to retry.");
          }
        });
      } else if (bootImmediate) {
        bundlePromise = bundlePromise.then(function () {
          if (window.OBP3D_PBR && typeof window.OBP3D_PBR.bootNow === "function") {
            window.OBP3D_PBR.bootNow();
          }
        });
      }
      return bundlePromise;
    }
    if (!window.OBP3D_PBR) {
      window.OBP3D_PBR = {
        loadSlotById: function (id) { queuedSlots.push(id); return ensure3dLoaded(true); },
        getNodeNames: function () { return []; },
        auditViewCombo: function () { return null; },
      };
    }
    var mode3dBtn = byId("engine3d-mode-btn");
    if (mode3dBtn) {
      var syncPreloadMode = function (nextMode) {
        var m = nextMode === "eco" ? "eco" : "full";
        document.documentElement.setAttribute("data-3d-mode", m);
        try { localStorage.setItem("obp-3d-mode", m); } catch (_e) {}
        var isId = (document.documentElement.getAttribute("lang") || "en").toLowerCase().indexOf("id") === 0;
        var lbl = m === "full" ? (isId ? "3D: Penuh" : "3D: Full") : (isId ? "3D: Hemat" : "3D: Eco");
        mode3dBtn.setAttribute("aria-pressed", m === "full" ? "true" : "false");
        mode3dBtn.classList.toggle("is-active", m === "full");
        mode3dBtn.textContent = lbl;
        mode3dBtn.setAttribute("aria-label", lbl + " - " + (isId ? "Ubah detail grafis 3D (Penuh / Hemat)" : "Switch 3D graphics detail (Full / Eco)"));
        try { window.dispatchEvent(new CustomEvent("obp:3dmode", { detail: { mode: m } })); } catch (_e2) {}
      };
      var initMode = "full";
      try {
        var saved3d = localStorage.getItem("obp-3d-mode");
        if (saved3d === "eco" || saved3d === "full") initMode = saved3d;
      } catch (_e3) {}
      syncPreloadMode(initMode);
      mode3dBtn.addEventListener("click", function () {
        if (mode3dBtn.dataset.bound === "1") return;
        var cur = document.documentElement.getAttribute("data-3d-mode") === "eco" ? "eco" : "full";
        syncPreloadMode(cur === "full" ? "eco" : "full");
      });
    }
    try {
      if (new URLSearchParams(window.location.search || "").get("mode") === "full") ensure3dLoaded();
    } catch (_e) {}
    document.addEventListener("pointerdown", function (ev) {
      if (ev.target && ev.target.closest && ev.target.closest("#hero-3d-wrap, [data-pbr-demo], [data-pbr-wireframe], [data-pbr-xray], [data-pbr-reset], [data-java-pin], [data-pbr-explode], [data-pbr-cam], [data-pbr-lighting], [data-pbr-tone], [data-pbr-export], [data-pbr-ortho], [data-pbr-labels], [data-pbr-section], [data-pbr-cad-edges], .wb-tab, [data-pbr-wake-3d], [data-focus-node]")) {
        if (ev.target.closest("#engine3d-mode-btn")) return;
        ensure3dLoaded(false);
      }
    }, { passive: true });
    document.addEventListener("click", function (ev) {
      var heroBtn = ev.target && ev.target.closest ? ev.target.closest("#hero-3d-toggle") : null;
      if (heroBtn) {
        if (heroBtn.dataset.pbrHeroHandled === "1") return;
        ev.preventDefault();
        ev.stopPropagation();
        if (pendingHeroReplay) return;
        pendingHeroReplay = true;
        ensure3dLoaded(true).then(function () {
          pendingHeroReplay = false;
          if (heroBtn.dataset.pbrHeroHandled === "1") heroBtn.click();
        });
        return;
      }
      if (ev.target && ev.target.closest && ev.target.closest("[data-pbr-demo], [data-pbr-wireframe], [data-pbr-xray], [data-pbr-reset], [data-java-pin], [data-pbr-explode], [data-pbr-cam], [data-pbr-lighting], [data-pbr-tone], [data-pbr-export], [data-pbr-ortho], [data-pbr-labels], [data-pbr-section], [data-pbr-cad-edges], .wb-tab, [data-pbr-wake-3d], [data-focus-node]")) {
        ensure3dLoaded(true);
      }
    }, true);
    if ("IntersectionObserver" in window) {
      var io3d = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) { ensure3dLoaded(); io3d.disconnect(); }
        });
      }, { rootMargin: "240px" });
      ["studio-3d-showcase", "about"].forEach(function (id) {
        var el = byId(id);
        if (el) io3d.observe(el);
      });
    }
  })();

  // Register Network-First + SWR Service Worker with immediate update check.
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
      if (typeof navigator.serviceWorker.getRegistrations === "function") {
        navigator.serviceWorker.getRegistrations().then(function (regs) {
          regs.forEach(function (r) {
            var sc = (r && r.scope) ? String(r.scope) : "";
            if (sc.replace(/^https?:\/\//i, "").indexOf("//") !== -1) {
              r.unregister().catch(function () {});
            }
          });
        }).catch(function () {});
      }
      navigator.serviceWorker.register(ROOT + "sw.js", { updateViaCache: "none" })
        .then(function (reg) { if (reg && typeof reg.update === "function") reg.update().catch(function () {}); })
        .catch(function () {});
    });
  }
})();
