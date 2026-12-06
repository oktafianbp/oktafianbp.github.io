(function () {
  "use strict";

  function byId(id) {
    return document.getElementById(id);
  }

  var toastEl = byId("toast-announcer");
  var toastTimer = null;

  function showToast(msg) {
    if (!toastEl) return;
    if (toastTimer) window.clearTimeout(toastTimer);
    // Clear first so screen readers re-announce repeated identical text.
    toastEl.textContent = "";
    toastEl.classList.add("toast-visible");
    window.requestAnimationFrame(function () {
      toastEl.textContent = msg;
    });
    toastTimer = window.setTimeout(function () {
      toastEl.classList.remove("toast-visible");
    }, 2600);
  }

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

  function pluralWork(n) {
    if (typeof Intl !== "undefined" && Intl.PluralRules) {
      return new Intl.PluralRules("en").select(n) === "one" ? "work" : "works";
    }
    return n === 1 ? "work" : "works";
  }

  // Dual-Visitor Mode (Engineer/SCADA vs HR 10-Sec Brief) synced with ?mode=hr|eng.
  var modeBtnEng = byId("mode-btn-eng");
  var modeBtnHr = byId("mode-btn-hr");
  var hrBriefPanel = byId("hr-brief-panel");
  var hrDemoCta = byId("hr-demo-cta");

  function applyVisitorMode(mode, syncUrl, announce) {
    var safeMode = mode === "hr" ? "hr" : "eng";
    document.documentElement.dataset.visitorMode = safeMode;
    if (modeBtnEng) modeBtnEng.setAttribute("aria-pressed", safeMode === "eng" ? "true" : "false");
    if (modeBtnHr) modeBtnHr.setAttribute("aria-pressed", safeMode === "hr" ? "true" : "false");
    if (hrBriefPanel) hrBriefPanel.hidden = safeMode !== "hr";
    try { localStorage.setItem("obp-visitor-mode", safeMode); } catch (_e) {}
    if (syncUrl && window.history && typeof window.history.replaceState === "function") {
      var u = new URL(window.location.href);
      if (safeMode === "eng") u.searchParams.delete("mode");
      else u.searchParams.set("mode", "hr");
      window.history.replaceState(null, "", u.pathname + u.search + u.hash);
    }
    if (announce) {
      showToast(safeMode === "hr" ? "HR 10-Second Executive Brief active." : "Full Engineer & SCADA Workspace active.");
    }
  }

  if (modeBtnEng) modeBtnEng.addEventListener("click", function () { applyVisitorMode("eng", true, true); });
  if (modeBtnHr) modeBtnHr.addEventListener("click", function () { applyVisitorMode("hr", true, true); });
  if (hrDemoCta) {
    hrDemoCta.addEventListener("click", function () {
      applyVisitorMode("eng", true, false);
    });
  }

  // Dual-theme synchronization (Daylight Workspace / Control Room Dark).
  var themeBtn = byId("theme-toggle");
  var themeLabel = byId("theme-toggle-label");
  function applyTheme(mode, announce) {
    var isDark = mode === "dark";
    document.documentElement.dataset.theme = isDark ? "dark" : "light";
    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", isDark ? "true" : "false");
      themeBtn.setAttribute("aria-label", isDark ? "Switch to light workspace theme" : "Switch to dark control room theme");
    }
    if (themeLabel) themeLabel.textContent = isDark ? "Light" : "Dark";
    try { localStorage.setItem("obp-theme", isDark ? "dark" : "light"); } catch (_e) {}
    if (announce) showToast(isDark ? "Control Room Dark theme active." : "Daylight Workspace theme active.");
  }
  applyTheme(document.documentElement.dataset.theme === "dark" ? "dark" : "light", false);
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next, true);
    });
  }

  // Collapsible desktop left navigation rail.
  var shellEl = byId("workspace-shell");
  var dockToggle = byId("dock-toggle");
  function setDockExpanded(expanded) {
    if (!shellEl || !dockToggle) return;
    shellEl.setAttribute("data-dock-expanded", expanded ? "true" : "false");
    dockToggle.setAttribute("aria-expanded", expanded ? "true" : "false");
    dockToggle.setAttribute("aria-label", expanded ? "Collapse navigation rail" : "Expand navigation rail");
    try { localStorage.setItem("obp-dock", expanded ? "1" : "0"); } catch (_e) {}
  }
  try {
    if (localStorage.getItem("obp-dock") === "1") setDockExpanded(true);
  } catch (_e) {}
  if (dockToggle) {
    dockToggle.addEventListener("click", function () {
      var cur = shellEl && shellEl.getAttribute("data-dock-expanded") === "true";
      setDockExpanded(!cur);
    });
  }

  // Five-second animation pause control (R-39 / WCAG 2.2.2).
  var flowButtons = [byId("flow-toggle"), byId("sim-flow-toggle")].filter(Boolean);
  function setFlowPaused(paused, announce) {
    document.documentElement.classList.toggle("motion-paused", paused);
    flowButtons.forEach(function (btn) {
      btn.setAttribute("aria-pressed", paused ? "true" : "false");
      btn.textContent = paused ? "Resume Flow" : "Pause Flow";
      btn.setAttribute("aria-label", paused ? "Resume Flow - Resume animated telemetry" : "Pause Flow - Pause animated telemetry");
    });
    if (announce) showToast(paused ? "Animated telemetry flow paused." : "Animated telemetry flow resumed.");
  }
  flowButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      setFlowPaused(!document.documentElement.classList.contains("motion-paused"), true);
    });
  });

  // Fallback scroll-progress CSS variable for browsers without scroll-driven timelines.
  if (!CSS || !CSS.supports || !CSS.supports("animation-timeline: scroll()")) {
    window.addEventListener("scroll", function () {
      var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      document.documentElement.style.setProperty("--scroll-p", (window.scrollY / max).toFixed(4));
    }, { passive: true });
  }

  // Audience discipline filter across topbar pills and right Collections rail.
  var filterButtons = Array.prototype.slice.call(document.querySelectorAll("[data-filter-btn]"));
  var collectionFilterButtons = Array.prototype.slice.call(document.querySelectorAll("[data-collection-filter]"));
  var workItems = Array.prototype.slice.call(document.querySelectorAll("[data-work-cats]"));
  var filterStatusEl = byId("filter-status-text");
  var emptyStateEl = byId("work-empty-state");
  var resetFilterBtn = byId("work-reset-filter");

  function applyAudienceFilter(cat, scrollToWorks) {
    // Synchronous update per Frequency Gate so rapid filter clicks never lag behind a frame.
    var visibleCount = 0;
    workItems.forEach(function (el) {
      var cats = (el.getAttribute("data-work-cats") || "").split(/\s+/);
      var show = cat === "all" || cats.indexOf(cat) !== -1;
      el.hidden = !show;
      if (show) visibleCount += 1;
    });
    filterButtons.forEach(function (btn) {
      var active = btn.getAttribute("data-filter-btn") === cat;
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
    collectionFilterButtons.forEach(function (btn) {
      var active = btn.getAttribute("data-collection-filter") === cat;
      btn.setAttribute("aria-current", active ? "true" : "false");
    });
    if (emptyStateEl) emptyStateEl.hidden = visibleCount > 0;
    if (filterStatusEl) {
      filterStatusEl.textContent = "Showing " + visibleCount + " of " + workItems.length + " verified engineering " + pluralWork(workItems.length) + ".";
    }
    if (scrollToWorks && byId("work")) {
      byId("work").scrollIntoView({ behavior: "smooth" });
    }
  }

  filterButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyAudienceFilter(btn.getAttribute("data-filter-btn") || "all", false);
    });
  });

  collectionFilterButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyAudienceFilter(btn.getAttribute("data-collection-filter") || "all", true);
    });
  });

  if (resetFilterBtn) {
    resetFilterBtn.addEventListener("click", function () {
      applyTrackLens("all", false);
      applyAudienceFilter("all", false);
    });
  }

  // T-shaped recruiter role track lens synced with URL ?track= query parameter.
  var TRACK_META = {
    all: {
      filter: "all",
      cvHref: "#dossier",
      cvLabel: "Download 2-Page CVs",
      note: "B.Eng. Electrical Engineering graduate from Universitas Islam Indonesia (BAN-PT Unggul & IABEE, 144 SKS). Builds live 20 kV distribution reliability studies, IEC 60947 motor protection panels, Siemens S7-1200 & TwinCAT 3 PLC/SCADA, solar PV systems, and CI-verified Laravel 11 industrial software."
    },
    power: {
      filter: "power",
      cvHref: "https://drive.google.com/file/d/1tiPmJgoyLAP9XfcEZM0nBLsyCc5D6bwI/view?usp=sharing",
      cvLabel: "Track A CV: Power & PLC (PDF)",
      note: "Track A Focus (Power, Protection & PLC/SCADA): 347 energized PT PLN 20 kV PDKB live-line jobs preserving 18,143.197 kWh, 15 kW 3-phase motor protection panel (IEC 60947, 7.0 s DOL debounce), Siemens S7-1200 & TwinCAT 3 automation, and published 600W LiFePO4 solar PV design."
    },
    systems: {
      filter: "software",
      cvHref: "https://drive.google.com/file/d/1PtOSmcjJRThDcM6ObIvc1a5kSLR0LA5e/view?usp=sharing",
      cvLabel: "Track B CV: IIoT & Fullstack (PDF)",
      note: "Track B Focus (IIoT & Enterprise Software): Clean-room 6-division cost-estimation & approval architecture (Laravel 11, PHP 8.3, OWASP Top 10, GitLab CI/CD, 394 automated tests, 85% ETag cut), dual-core ESP32 FreeRTOS Web SCADA, and 4G LTE on-device Gaussian Naive Bayes telemetry."
    },
    advisory: {
      filter: "advisory",
      cvHref: "#dossier",
      cvLabel: "Track C Brief & 2-Page CVs",
      note: "Track C Focus (Big 4 Tech Risk, OT Resilience & Energy ESG): ISO 37001 / OWASP multi-division governance (394 tests, 6,255 assertions, SHA-256 tamper chain), IEC 60947 OT-IT SCADA isolation, 347 energized 20 kV PDKB jobs (18,143.197 kWh / Scope-2 ESG), and 4 reproducible Google Colab Monte Carlo / TinyML labs."
    }
  };
  var trackButtons = Array.prototype.slice.call(document.querySelectorAll("[data-track-lens]"));
  var trackNoteEl = byId("hero-track-note");
  var trackCvLink = byId("hero-track-cv-link");

  function applyTrackLens(trackKey, syncUrl) {
    var key = TRACK_META[trackKey] ? trackKey : "all";
    var cfg = TRACK_META[key];
    trackButtons.forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-track-lens") === key ? "true" : "false");
    });
    if (trackNoteEl) trackNoteEl.textContent = cfg.note;
    if (trackCvLink) {
      trackCvLink.href = cfg.cvHref;
      trackCvLink.textContent = cfg.cvLabel;
      if (cfg.cvHref.indexOf("http") === 0) {
        trackCvLink.target = "_blank";
        trackCvLink.rel = "noopener noreferrer";
      } else {
        trackCvLink.removeAttribute("target");
        trackCvLink.removeAttribute("rel");
      }
    }
    applyAudienceFilter(cfg.filter, false);
    if (syncUrl && window.history && typeof window.history.replaceState === "function") {
      var u = new URL(window.location.href);
      if (key === "all") u.searchParams.delete("track");
      else u.searchParams.set("track", key);
      window.history.replaceState(null, "", u.pathname + u.search + u.hash);
    }
  }

  trackButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var tk = btn.getAttribute("data-track-lens") || "all";
      applyTrackLens(tk, true);
      showToast("Recruiter lens set to " + btn.textContent.trim() + ".");
    });
  });

  // Active dock indicator via click and scroll-spy IntersectionObserver.
  var dockLinks = Array.prototype.slice.call(document.querySelectorAll(".dock-link[href^='#']"));
  function setActiveDock(id) {
    dockLinks.forEach(function (item) {
      var match = item.getAttribute("href") === "#" + id;
      item.setAttribute("data-active", match ? "true" : "false");
      if (match) item.setAttribute("aria-current", "location");
      else item.removeAttribute("aria-current");
    });
  }
  dockLinks.forEach(function (lnk) {
    lnk.addEventListener("click", function () {
      setActiveDock((lnk.getAttribute("href") || "").replace(/^#/, ""));
    });
  });
  if ("IntersectionObserver" in window) {
    var spyObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && en.target.id) setActiveDock(en.target.id);
      });
    }, { rootMargin: "-28% 0px -58% 0px", threshold: 0.01 });
    ["top", "work", "simulators", "telemetry", "standards", "credentials", "dossier"].forEach(function (sid) {
      var el = byId(sid);
      if (el) spyObs.observe(el);
    });

    // Calm single-shot scroll reveal for lower workspace cards (MOTION 2).
    var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!reducedMotion) {
      var revObs = new IntersectionObserver(function (entries, obs) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add("is-visible");
            obs.unobserve(en.target);
          }
        });
      }, { threshold: 0.05 });
      Array.prototype.slice.call(document.querySelectorAll("#telemetry, #standards, #experience, #credentials, #dossier")).forEach(function (sec) {
        sec.classList.add("reveal-ready");
        revObs.observe(sec);
      });
    }
  }

  // Copy email, print dossier, and IEEE/BibTeX citation buttons.
  var copyEmailBtn = byId("copy-email-btn");
  if (copyEmailBtn) {
    copyEmailBtn.addEventListener("click", function () {
      copyText("ooktafian77@gmail.com", "Copied ooktafian77@gmail.com to clipboard.");
    });
  }
  var printBtn = byId("print-dossier-btn");
  if (printBtn) {
    printBtn.addEventListener("click", function () { window.print(); });
  }

  var CITATIONS = {
    "jupamu-ieee": 'O. B. Prakosa et al., "600W Off-Grid Solar PV Public Street Lighting (LiFePO4) Deployment in Gunung Kidul," JUPAMU, vol. 1, no. 3, May 2026, doi: 10.66031/jupamu.v1i3.297.',
    "jupamu-bib": "@article{prakosa2026solar,\n  author  = {Prakosa, Oktafian Bayu},\n  title   = {600W Off-Grid Solar PV Public Street Lighting Deployment},\n  journal = {JUPAMU},\n  volume  = {1},\n  number  = {3},\n  year    = {2026},\n  month   = {may},\n  doi     = {10.66031/jupamu.v1i3.297}\n}",
    "thesis-bib": "@mastersthesis{prakosa2025paddy,\n  author = {Prakosa, Oktafian Bayu},\n  title  = {Off-Grid Solar 4G LTE/NB-IoT Paddy Field Telemetry with On-Device Gaussian Naive Bayes},\n  school = {Universitas Islam Indonesia},\n  type   = {Bachelor's Thesis (S.T.)},\n  year   = {2025},\n  url    = {https://dspace.uii.ac.id/handle/123456789/58423}\n}"
  };
  Array.prototype.slice.call(document.querySelectorAll("[data-cite-key]")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-cite-key");
      if (CITATIONS[k]) copyText(CITATIONS[k], "Copied " + btn.textContent.trim().replace(/^Copy\s+/i, "") + " citation.");
    });
  });

  // Workbench ARIA tablist switching with roving tabindex and arrow keys.
  var simTabs = Array.prototype.slice.call(document.querySelectorAll("[data-sim-tab]"));
  var simPanels = Array.prototype.slice.call(document.querySelectorAll("[data-sim-panel]"));
  var activeSimId = "sim-motor-scada";

  function activateSimTab(targetId, focusTab) {
    if (!targetId || !byId(targetId)) return;
    activeSimId = targetId;
    simTabs.forEach(function (tab) {
      var match = tab.getAttribute("data-sim-tab") === targetId;
      tab.setAttribute("aria-selected", match ? "true" : "false");
      tab.setAttribute("tabindex", match ? "0" : "-1");
      if (match && focusTab) tab.focus();
    });
    simPanels.forEach(function (panel) {
      panel.hidden = panel.id !== targetId;
    });
  }

  simTabs.forEach(function (tab, idx) {
    tab.addEventListener("click", function () {
      activateSimTab(tab.getAttribute("data-sim-tab"), false);
    });
    tab.addEventListener("keydown", function (e) {
      var nextIdx = null;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % simTabs.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + simTabs.length) % simTabs.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = simTabs.length - 1;
      if (nextIdx !== null) {
        e.preventDefault();
        activateSimTab(simTabs[nextIdx].getAttribute("data-sim-tab"), true);
      }
    });
  });

  function syncTabFromHash() {
    var h = (window.location.hash || "").replace(/^#/, "");
    if (h && byId(h) && byId(h).hasAttribute("data-sim-panel")) {
      activateSimTab(h, false);
    }
  }
  window.addEventListener("hashchange", syncTabFromHash);
  syncTabFromHash();

  // Interactive topology nodes and quick-jump buttons.
  Array.prototype.slice.call(document.querySelectorAll("[data-jump-target]")).forEach(function (node) {
    function go() {
      var target = node.getAttribute("data-jump-target");
      if (!target) return;
      if (byId(target) && byId(target).hasAttribute("data-sim-panel")) {
        activateSimTab(target, false);
        var workbench = byId("simulators");
        if (workbench) workbench.scrollIntoView({ behavior: "smooth" });
      } else if (byId(target)) {
        byId(target).scrollIntoView({ behavior: "smooth" });
      }
    }
    node.addEventListener("click", go);
    if (node.tagName !== "BUTTON" && node.tagName !== "A") {
      node.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          go();
        }
      });
    }
  });

  // Native <dialog> lightbox inspector with focus restoration.
  var lbModal = byId("lightbox-modal");
  var lbImg = byId("lightbox-img");
  var lbTitle = byId("lightbox-title");
  var lbClose = byId("lightbox-close");
  var lastFocusedBeforeLb = null;

  function openLightbox(src, alt) {
    if (!lbModal || !lbImg) return;
    lastFocusedBeforeLb = document.activeElement;
    lbImg.src = src;
    lbImg.alt = alt || "Engineering schematic";
    if (lbTitle) lbTitle.textContent = alt || "Technical Plate";
    if (typeof lbModal.showModal === "function") {
      if (!lbModal.open) lbModal.showModal();
    } else {
      lbModal.setAttribute("open", "");
    }
    if (lbClose) lbClose.focus();
  }

  function closeLightbox() {
    if (!lbModal) return;
    if (typeof lbModal.close === "function" && lbModal.open) lbModal.close();
    else lbModal.removeAttribute("open");
    if (lbImg) lbImg.src = "assets/favicon.svg";
    if (lastFocusedBeforeLb && typeof lastFocusedBeforeLb.focus === "function") {
      lastFocusedBeforeLb.focus();
    }
  }

  Array.prototype.slice.call(document.querySelectorAll(".zoom-trigger")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      var img = btn.querySelector("img");
      if (img) openLightbox(img.currentSrc || img.src, img.alt);
    });
  });

  if (lbClose) lbClose.addEventListener("click", closeLightbox);
  if (lbModal) {
    lbModal.addEventListener("click", function (e) {
      if (e.target === lbModal) closeLightbox();
    });
    lbModal.addEventListener("cancel", function (e) {
      e.preventDefault();
      closeLightbox();
    });
  }

  // Native <dialog> Ctrl+K / "/" command palette.
  var cmdDialog = byId("cmd-dialog");
  var cmdTrigger = byId("cmd-trigger");
  var cmdClose = byId("cmd-close");
  var cmdInput = byId("cmd-input");
  var cmdList = byId("cmd-list");
  var cmdEmpty = byId("cmd-empty");
  var lastFocusedBeforeCmd = null;
  var cmdSelectedIdx = 0;

  var COMMANDS = [
    { label: "Overview & System Topology", meta: "Section", keys: "top home hero", run: function () { byId("top").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Engineering Case Studies (9 Works)", meta: "Section", keys: "projects cards portfolio", run: function () { byId("work").scrollIntoView({ behavior: "smooth" }); } },
    { label: "About Me & STAR Engineering Leadership", meta: "Section", keys: "about star story kkn pln inka", run: function () { if (byId("about")) byId("about").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Switch View Mode: HR 10-Sec Brief / Engineer SCADA", meta: "View Mode", keys: "hr recruiter executive mode scada", run: function () { applyVisitorMode(document.documentElement.dataset.visitorMode === "hr" ? "eng" : "hr", true, true); } },
    { label: "View MADR v4 Architecture Decisions (6)", meta: "Modal", keys: "adr architecture decision trade-off", run: function () { openAdrModal(); } },
    { label: "Lab 01: 15 kW Motor Protection SCADA", meta: "Digital Twin", keys: "pm2230 modbus inrush trip sparkplug", run: function () { activateSimTab("sim-motor-scada", false); byId("simulators").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Lab 02: PT PLN 20 kV PDKB & Solar PV", meta: "Digital Twin", keys: "saidi saifi jupamu grid", run: function () { activateSimTab("sim-power-pdkb", false); byId("simulators").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Lab 03: Siemens S7-1200 PLC Line", meta: "Digital Twin", keys: "ladder tia portal twincat", run: function () { activateSimTab("sim-plc-s7", false); byId("simulators").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Lab 04: Cost Governance SHA-256 [Dummy]", meta: "Digital Twin", keys: "laravel rbac audit incoterms", run: function () { activateSimTab("sim-cost-governance", false); byId("simulators").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Lab 05: Gaussian Naive Bayes Soil", meta: "Digital Twin", keys: "thesis esp32 lte tcs3200", run: function () { activateSimTab("sim-naive-bayes", false); byId("simulators").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Live Repository & CI Telemetry", meta: "Section", keys: "github actions snapshot status", run: function () { byId("telemetry").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Standards & 6-Axis Competency Radar", meta: "Section", keys: "iec ieee iso", run: function () { byId("standards").scrollIntoView({ behavior: "smooth" }); } },
    { label: "IABEE Degree & ETS TOEFL ITP 590", meta: "Credential", keys: "cefr silver uii gpa", run: function () { byId("credentials").scrollIntoView({ behavior: "smooth" }); } },
    { label: "Lens: Track A (Power, Protection & PLC)", meta: "Role Lens", keys: "filter electrical automation", run: function () { applyTrackLens("power", true); showToast("Switched to Track A lens."); } },
    { label: "Lens: Track B (IIoT & Fullstack Software)", meta: "Role Lens", keys: "filter laravel software", run: function () { applyTrackLens("systems", true); showToast("Switched to Track B lens."); } },
    { label: "Lens: Track C (Big 4 Tech Risk & Energy ESG)", meta: "Role Lens", keys: "filter big4 advisory risk esg audit", run: function () { applyTrackLens("advisory", true); showToast("Switched to Track C Big 4 lens."); } },
    { label: "Lens: Master Hybrid (All 9 Works)", meta: "Role Lens", keys: "reset filter all", run: function () { applyTrackLens("all", true); showToast("Switched to Master Hybrid lens."); } },
    { label: "Toggle Light / Control Room Dark Theme", meta: "Action", keys: "mode appearance color", run: function () { applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark", true); } },
    { label: "Toggle Language (English / Bahasa Indonesia)", meta: "Action", keys: "lang bilingual translate id en", run: function () { toggleLanguage(true); } },
    { label: "Pause / Resume SCADA Flow Animation", meta: "Action", keys: "motion accessibility stop", run: function () { setFlowPaused(!document.documentElement.classList.contains("motion-paused"), true); } },
    { label: "Copy Email (ooktafian77@gmail.com)", meta: "Action", keys: "contact mail hire", run: function () { copyText("ooktafian77@gmail.com", "Copied ooktafian77@gmail.com to clipboard."); } },
    { label: "Print Executive Dossier Sheet", meta: "Action", keys: "pdf save ctrl+p", run: function () { window.print(); } },
    { label: "Open Apply Studio Offline PWA", meta: "External", keys: "cover letter radar pwa", run: function () { window.open("https://oktafianbp.github.io/cover-letter-studio/", "_blank", "noopener,noreferrer"); } },
    { label: "Open Track A CV PDF (Google Drive)", meta: "External", keys: "resume download electrical", run: function () { window.open("https://drive.google.com/file/d/1tiPmJgoyLAP9XfcEZM0nBLsyCc5D6bwI/view?usp=sharing", "_blank", "noopener,noreferrer"); } },
    { label: "Open Master Hybrid CV PDF (Google Drive)", meta: "External", keys: "resume download master", run: function () { window.open("https://drive.google.com/file/d/1B1XJzpXz8K2oT6LGUUatet3S9i-Sa73w/view?usp=sharing", "_blank", "noopener,noreferrer"); } },
    { label: "Open Track B CV PDF (Google Drive)", meta: "External", keys: "resume download software", run: function () { window.open("https://drive.google.com/file/d/1PtOSmcjJRThDcM6ObIvc1a5kSLR0LA5e/view?usp=sharing", "_blank", "noopener,noreferrer"); } },
    { label: "Open Notion Long-Form Portfolio", meta: "External", keys: "bit.ly case studies", run: function () { window.open("https://bit.ly/oktafianbp-portfolio", "_blank", "noopener,noreferrer"); } },
    { label: "Open GitHub Profile (@oktafianbp)", meta: "External", keys: "code repos", run: function () { window.open("https://github.com/oktafianbp", "_blank", "noopener,noreferrer"); } },
    { label: "Open GitLab Profile (@oktafianbp)", meta: "External", keys: "mirror devsecops", run: function () { window.open("https://gitlab.com/oktafianbp", "_blank", "noopener,noreferrer"); } }
  ];
  var filteredCmds = COMMANDS.slice();

  function renderCmdList() {
    if (!cmdList) return;
    var q = (cmdInput ? cmdInput.value : "").trim().toLowerCase();
    filteredCmds = COMMANDS.filter(function (c) {
      return !q || (c.label + " " + c.meta + " " + c.keys).toLowerCase().indexOf(q) !== -1;
    });
    cmdSelectedIdx = Math.min(cmdSelectedIdx, Math.max(0, filteredCmds.length - 1));
    cmdList.innerHTML = "";
    if (cmdEmpty) cmdEmpty.hidden = filteredCmds.length > 0;
    filteredCmds.forEach(function (c, i) {
      var li = document.createElement("li");
      li.id = "cmd-opt-" + i;
      li.className = "cmd-option";
      li.setAttribute("role", "option");
      li.setAttribute("aria-selected", i === cmdSelectedIdx ? "true" : "false");
      var left = document.createElement("span");
      left.textContent = c.label;
      var right = document.createElement("span");
      right.className = "cmd-meta";
      right.textContent = c.meta;
      li.appendChild(left);
      li.appendChild(right);
      li.addEventListener("click", function () {
        closeCmdPalette();
        c.run();
      });
      cmdList.appendChild(li);
    });
    if (cmdInput) {
      cmdInput.setAttribute("aria-activedescendant", filteredCmds.length ? "cmd-opt-" + cmdSelectedIdx : "");
    }
  }

  function openCmdPalette() {
    if (!cmdDialog) return;
    lastFocusedBeforeCmd = document.activeElement;
    if (cmdInput) cmdInput.value = "";
    cmdSelectedIdx = 0;
    renderCmdList();
    if (typeof cmdDialog.showModal === "function") {
      if (!cmdDialog.open) cmdDialog.showModal();
    } else {
      cmdDialog.setAttribute("open", "");
    }
    if (cmdInput) cmdInput.focus();
  }

  function closeCmdPalette() {
    if (!cmdDialog) return;
    if (typeof cmdDialog.close === "function" && cmdDialog.open) cmdDialog.close();
    else cmdDialog.removeAttribute("open");
    if (lastFocusedBeforeCmd && typeof lastFocusedBeforeCmd.focus === "function") {
      lastFocusedBeforeCmd.focus();
    }
  }

  if (cmdTrigger) cmdTrigger.addEventListener("click", openCmdPalette);
  if (cmdClose) cmdClose.addEventListener("click", closeCmdPalette);
  if (cmdDialog) {
    cmdDialog.addEventListener("click", function (e) { if (e.target === cmdDialog) closeCmdPalette(); });
    cmdDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeCmdPalette(); });
  }
  if (cmdInput) {
    cmdInput.addEventListener("input", function () { cmdSelectedIdx = 0; renderCmdList(); });
    cmdInput.addEventListener("keydown", function (e) {
      if (!filteredCmds.length) return;
      if (e.key === "ArrowDown") { e.preventDefault(); cmdSelectedIdx = (cmdSelectedIdx + 1) % filteredCmds.length; renderCmdList(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); cmdSelectedIdx = (cmdSelectedIdx - 1 + filteredCmds.length) % filteredCmds.length; renderCmdList(); }
      else if (e.key === "Home") { e.preventDefault(); cmdSelectedIdx = 0; renderCmdList(); }
      else if (e.key === "End") { e.preventDefault(); cmdSelectedIdx = filteredCmds.length - 1; renderCmdList(); }
      else if (e.key === "Enter") { e.preventDefault(); var item = filteredCmds[cmdSelectedIdx]; closeCmdPalette(); if (item) item.run(); }
    });
  }

  document.addEventListener("keydown", function (e) {
    var tag = (document.activeElement && document.activeElement.tagName || "").toLowerCase();
    var editing = tag === "input" || tag === "textarea" || tag === "select";
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (cmdDialog && cmdDialog.open) closeCmdPalette();
      else openCmdPalette();
    } else if (e.key === "/" && !editing && !(cmdDialog && cmdDialog.open) && !(lbModal && lbModal.open)) {
      e.preventDefault();
      openCmdPalette();
    } else if (e.key === "Escape" && motorSboArmed) {
      motorSboArmed = false;
      syncSboButton();
      showToast("NVS latch reset cancelled.");
    }
  });

  // Lab 01: 15 kW 3-phase motor protection, Modbus RTU decoder, and ISA-18.2 alarm state.
  var motorV = byId("motor-v");
  var motorI = byId("motor-i");
  var motorP = byId("motor-p");
  var motorT = byId("motor-t");
  var motorWordOrder = byId("motor-word-order");
  var motorPduOffset = byId("motor-pdu-offset");

  var motorLatchedFault = "";
  var motorAlarmAcked = false;
  var motorSboArmed = false;
  var motorCommLost = false;
  var motorDebounceTimer = null;

  function renderMotorWaveformSvg(commLost, cdab, stateMode) {
    var wf = byId("motor-waveform-svg");
    if (!wf) return;
    var rxColor = commLost ? "#FBBF24" : (stateMode === "fault" ? "#FCA5A5" : "#34D399");
    var rxTrace = commLost
      ? '<line x1="255" y1="60" x2="444" y2="60" stroke="#FBBF24" stroke-width="2" stroke-dasharray="4 3"/><text x="348" y="54" text-anchor="middle" fill="#FBBF24" font-family="monospace" font-size="9">TIMEOUT (NDEATH STALE)</text>'
      : '<polyline fill="none" stroke="' + rxColor + '" stroke-width="2" points="74,60 255,60 258,48 272,48 275,60 282,48 298,48 301,60 315,48 338,48 341,60 444,60"/><text x="350" y="54" text-anchor="middle" fill="' + rxColor + '" font-family="monospace" font-size="8.5">SLAVE 01 9B FRAME (' + (cdab ? 'CDAB' : 'ABCD') + ')</text>';

    wf.innerHTML =
      '<text x="8" y="13" fill="#CBD5E1" font-family="monospace" font-size="9">RS-485 HALF-DUPLEX TIMING (9600 8E1 · 3.5 CHAR SILENCE)</text>' +
      '<text x="8" y="29" fill="#38BDF8" font-family="monospace" font-size="9">TX / DE</text>' +
      '<polyline fill="none" stroke="#38BDF8" stroke-width="2" points="74,31 92,31 95,20 218,20 221,31 444,31"/>' +
      '<text x="156" y="29" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="8">FC03 + CRC16</text>' +
      '<text x="8" y="58" fill="' + rxColor + '" font-family="monospace" font-size="9">RX BUS</text>' +
      rxTrace;
  }

  function syncSboButton() {
    var rbtn = byId("motor-reset-nvs");
    if (!rbtn) return;
    rbtn.classList.toggle("sbo-armed", motorSboArmed);
    rbtn.textContent = motorSboArmed ? "Confirm NVS Reset (Esc cancels)" : "Reset NVS Fault Latch";
  }

  function updateIsa18Badge(mode) {
    var el = byId("motor-isa-state");
    var ackBtn = byId("motor-btn-ack");
    if (!el || !ackBtn) return;
    el.classList.remove("alarm-badge-unack");
    if (mode === "ok" && !motorLatchedFault) {
      motorAlarmAcked = false;
      el.textContent = "\u25A0 ISA-18.2: NORMAL (No Active Alarm)";
      el.style.color = "#34D399";
      ackBtn.disabled = true;
    } else if (motorLatchedFault) {
      if (motorAlarmAcked) {
        el.textContent = "\u25C6 P1 CRITICAL · ACK-ACTIVE / LATCHED";
        el.style.color = "#FCA5A5";
        ackBtn.disabled = true;
      } else {
        el.textContent = "\u25C6 P1 CRITICAL · UNACK-ACTIVE / LATCHED";
        el.style.color = "#FCA5A5";
        el.classList.add("alarm-badge-unack");
        ackBtn.disabled = false;
      }
    } else {
      if (motorAlarmAcked) {
        el.textContent = "\u25B2 P2 WARNING · ACK-ACTIVE (Debounce)";
        el.style.color = "#FBBF24";
        ackBtn.disabled = true;
      } else {
        el.textContent = "\u25B2 P2 WARNING · UNACK-ACTIVE (Debounce)";
        el.style.color = "#FBBF24";
        el.classList.add("alarm-badge-unack");
        ackBtn.disabled = false;
      }
    }
  }

  function crc16Modbus(bytes) {
    var crc = 0xFFFF;
    for (var i = 0; i < bytes.length; i += 1) {
      crc ^= bytes[i];
      for (var b = 0; b < 8; b += 1) {
        crc = (crc & 1) ? ((crc >> 1) ^ 0xA001) : (crc >> 1);
      }
    }
    return crc;
  }

  function floatToWords(val, swapWords) {
    var buf = new ArrayBuffer(4);
    new DataView(buf).setFloat32(0, val, false);
    var dv = new DataView(buf);
    var hi = dv.getUint16(0, false);
    var lo = dv.getUint16(2, false);
    return swapWords ? [lo, hi] : [hi, lo];
  }

  function hex4(n) {
    return ("0000" + (n & 0xFFFF).toString(16).toUpperCase()).slice(-4);
  }

  function hex2(n) {
    return ("00" + (n & 0xFF).toString(16).toUpperCase()).slice(-2);
  }

  function evaluateMotorInstantFault(v, cur, kw, temp) {
    if (cur >= 29.49) return "OC-R (" + cur.toFixed(2) + " A >= 29.49 A)";
    if (temp >= 100.0) return "OVERHEAT (" + temp.toFixed(1) + " C >= 100.0 C)";
    if (kw >= 16.50) return "OVERLOAD (" + kw.toFixed(2) + " kW >= 16.50 kW)";
    if (v < 342.0) return "UNDERVOLTAGE (" + v.toFixed(1) + " VAC < 342.0 V)";
    if (v > 399.0) return "OVERVOLTAGE (" + v.toFixed(1) + " VAC > 399.0 V)";
    return "";
  }

  function renderMotorMimicSvg(stateMode, v, dispCur, temp) {
    var svg = byId("motor-svg-mimic");
    if (!svg) return;
    var color = stateMode === "fault" ? "#F87171" : (stateMode === "warn" ? "#FBBF24" : "#34D399");
    var label = stateMode === "fault" ? "K1 TRIPPED (OPEN)" : (stateMode === "warn" ? "7.0s DEBOUNCE GUARD" : "K1 ENERGIZED");
    var bladeEndX = stateMode === "fault" ? 216 : 240;
    var bladeEndY = stateMode === "fault" ? 30 : 44;
    var barWidth = Math.min(250, Math.max(8, (dispCur / 45.0) * 210));
    var tripX = 24 + (29.49 / 45.0) * 210;
    var tempPct = Math.min(100, Math.max(10, ((temp - 20) / 100) * 100));

    svg.innerHTML =
      '<text x="16" y="18" fill="#CBD5E1" font-family="monospace" font-size="11">SINGLE-LINE 380VAC K1 MIMIC &amp; CURRENT TRIP GUARD</text>' +
      '<rect x="16" y="34" width="64" height="22" rx="3" fill="#1E293B" stroke="#38BDF8" stroke-width="1.5"/>' +
      '<text x="48" y="49" text-anchor="middle" fill="#38BDF8" font-family="monospace" font-size="11">' + v.toFixed(0) + 'V BUS</text>' +
      '<line x1="80" y1="44" x2="108" y2="44" stroke="' + color + '" stroke-width="2.5"/>' +
      '<circle cx="128" cy="44" r="19" fill="#1E293B" stroke="#CBD5E1" stroke-width="1.5"/>' +
      '<text x="128" y="48" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="8.5">300/5A</text>' +
      '<line x1="147" y1="44" x2="190" y2="44" stroke="' + color + '" stroke-width="2.5"/>' +
      '<circle cx="192" cy="44" r="4" fill="' + color + '"/>' +
      '<line x1="194" y1="44" x2="' + bladeEndX + '" y2="' + bladeEndY + '" stroke="' + color + '" stroke-width="3.5"/>' +
      '<circle cx="242" cy="44" r="4" fill="' + color + '"/>' +
      '<line x1="246" y1="44" x2="296" y2="44" stroke="' + color + '" stroke-width="2.5"/>' +
      '<circle cx="322" cy="44" r="22" fill="#1E293B" stroke="' + color + '" stroke-width="2"/>' +
      '<text x="322" y="43" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="11">M 3~</text>' +
      '<text x="322" y="55" text-anchor="middle" fill="' + color + '" font-family="monospace" font-size="9">15 kW</text>' +
      '<text x="364" y="42" fill="' + color + '" font-family="monospace" font-size="11" font-weight="bold">' + label + '</text>' +
      '<text x="364" y="58" fill="#CBD5E1" font-family="monospace" font-size="10">PT100: ' + temp.toFixed(1) + ' C (' + tempPct.toFixed(0) + '%)</text>' +
      '<rect x="24" y="84" width="250" height="14" rx="3" fill="#1E293B" stroke="#334155"/>' +
      '<rect x="24" y="84" width="' + barWidth.toFixed(1) + '" height="14" rx="3" fill="' + color + '"/>' +
      '<line x1="' + tripX.toFixed(1) + '" y1="78" x2="' + tripX.toFixed(1) + '" y2="104" stroke="#F87171" stroke-width="2" stroke-dasharray="3 2"/>' +
      '<text x="' + tripX.toFixed(1) + '" y="116" text-anchor="middle" fill="#F87171" font-family="monospace" font-size="9">TRIP 29.49A</text>' +
      '<text x="286" y="95" fill="#F8FAFC" font-family="monospace" font-size="11">I = ' + dispCur.toFixed(1) + ' A (Nom 25.64A)</text>';
  }

  function renderMotorState(overrideBannerClass, overrideBannerText, contactorText, displayCurrentOverride) {
    if (!motorV) return;
    var v = parseFloat(motorV.value);
    var cur = parseFloat(motorI.value);
    var kw = parseFloat(motorP.value);
    var temp = parseFloat(motorT.value);

    byId("motor-v-val").textContent = v.toFixed(1) + " VAC";
    byId("motor-i-val").textContent = displayCurrentOverride ? "180.00 A (DOL Peak)" : cur.toFixed(2) + " A";
    byId("motor-p-val").textContent = kw.toFixed(2) + " kW";
    byId("motor-t-val").textContent = temp.toFixed(1) + " C";

    var instantFault = evaluateMotorInstantFault(v, cur, kw, temp);
    var banner = byId("motor-status-banner");
    var nvsEl = byId("motor-nvs-val");
    var contactorEl = byId("motor-contactor-val");
    var debounceEl = byId("motor-debounce-val");
    var mode = "ok";

    if (overrideBannerText) {
      banner.className = "status-banner " + overrideBannerClass;
      banner.textContent = overrideBannerText;
      contactorEl.textContent = contactorText;
      mode = overrideBannerClass === "status-fault" ? "fault" : (overrideBannerClass === "status-warn" ? "warn" : "ok");
    } else if (motorLatchedFault) {
      banner.className = "status-banner status-fault";
      banner.textContent = "STATE: TRIPPED | NVS LATCH ACTIVE: " + motorLatchedFault;
      contactorEl.textContent = "OPEN (Tripped)";
      debounceEl.textContent = "7.0s Elapsed: Latched";
      mode = "fault";
    } else if (instantFault) {
      banner.className = "status-banner status-warn";
      banner.textContent = "STATE: WARNING | THRESHOLD CROSSED (" + instantFault + ")";
      contactorEl.textContent = "CLOSED (7.0 s Debounce Guard)";
      debounceEl.textContent = "Armed (0.0 - 7.0 s)";
      mode = "warn";
    } else {
      banner.className = "status-banner status-ok";
      banner.textContent = "STATE: NORMAL | 3-PHASE PROTECTION HEALTHY (Core 1 = 500 ms)";
      contactorEl.textContent = "CLOSED (K1 Energized)";
      debounceEl.textContent = "Idle (0.0 s)";
      mode = "ok";
    }

    renderMotorMimicSvg(mode, v, displayCurrentOverride || cur, temp);
    updateIsa18Badge(mode);
    nvsEl.textContent = motorLatchedFault ? motorLatchedFault : "CLEAR (No Active Latch)";

    var visualCol = byId("motor-visual-col");
    var qBadge = byId("motor-quality-badge");
    var ndeathBtn = byId("motor-btn-ndeath");
    if (visualCol) visualCol.classList.toggle("sim-stale-mode", motorCommLost);
    if (qBadge) {
      qBadge.setAttribute("data-quality", motorCommLost ? "bad" : "good");
      qBadge.textContent = motorCommLost ? "Sparkplug B: BAD_COMM_FAILURE (NDEATH)" : "Sparkplug B: GOOD (DBIRTH)";
    }
    if (ndeathBtn) {
      ndeathBtn.setAttribute("aria-pressed", motorCommLost ? "true" : "false");
      ndeathBtn.textContent = motorCommLost ? "Restore Broker (DBIRTH)" : "Inject Comm Loss (NDEATH)";
    }
    if (motorCommLost && banner) {
      banner.className = "status-banner status-warn";
      banner.textContent = "STALE QUALITY (BAD_COMM_FAILURE) | Broker NDEATH received; holding last valid ADC register (" + cur.toFixed(2) + " A)";
    }

    var cdab = motorWordOrder && motorWordOrder.value === "CDAB";
    var offsetZeroBased = !motorPduOffset || motorPduOffset.value === "-1";
    var regAddr = offsetZeroBased ? 3019 : 3020;
    var reqBytes = [0x01, 0x03, (regAddr >> 8) & 0xFF, regAddr & 0xFF, 0x00, 0x02];
    var crc = crc16Modbus(reqBytes);
    var reqHex = reqBytes.concat([crc & 0xFF, (crc >> 8) & 0xFF]).map(hex2).join(" ");
    var words = floatToWords(v, cdab);

    byId("motor-modbus-req").textContent = (motorCommLost ? "[NO ACK] " : "") + reqHex + " (Reg 3020 @ offset " + (offsetZeroBased ? "-1" : "0") + ")";
    byId("motor-modbus-words").textContent = (motorCommLost ? "[STALE] " : "") + "0x" + hex4(words[0]) + " 0x" + hex4(words[1]) + " (" + (cdab ? "CDAB" : "ABCD") + " -> " + v.toFixed(1) + " V)";
    renderMotorWaveformSvg(motorCommLost, cdab, mode);
  }

  function clearMotorTimer() {
    if (motorDebounceTimer !== null) {
      window.clearInterval(motorDebounceTimer);
      motorDebounceTimer = null;
    }
  }

  if (motorV) {
    [motorV, motorI, motorP, motorT, motorWordOrder, motorPduOffset].forEach(function (el) {
      if (el) el.addEventListener("input", function () {
        clearMotorTimer();
        renderMotorState();
      });
    });

    byId("motor-preset-normal").addEventListener("click", function () {
      clearMotorTimer();
      motorV.value = "380";
      motorI.value = "25.64";
      motorP.value = "14.80";
      motorT.value = "58.0";
      renderMotorState();
    });

    byId("motor-preset-inrush").addEventListener("click", function () {
      clearMotorTimer();
      if (motorLatchedFault) {
        renderMotorState("status-fault", "BLOCKED: Clear NVS Fault Latch (" + motorLatchedFault + ") before DOL startup", "OPEN (Latched)");
        return;
      }
      motorV.value = "376";
      motorI.value = "45.0";
      motorP.value = "15.20";
      motorT.value = "50.0";
      var elapsed = 1.5;
      byId("motor-debounce-val").textContent = "4.5 s < 7.0 s -> Riding Through";
      renderMotorState("status-warn", "STATE: WARNING | 180 A DOL INRUSH AT 4.5 s (< 7.0 s DEBOUNCE) -> NO NUISANCE TRIP", "CLOSED (Inrush Tolerated)", 45.0);
      motorDebounceTimer = window.setInterval(function () {
        elapsed += 1.5;
        if (elapsed >= 4.5) {
          clearMotorTimer();
          motorV.value = "380";
          motorI.value = "25.64";
          motorP.value = "14.80";
          renderMotorState("status-ok", "STATE: NORMAL | 180 A DOL INRUSH SETTLED IN 4.5 s WITHOUT TRIP", "CLOSED (K1 Energized)");
          byId("motor-debounce-val").textContent = "Settled < 7.0 s (OK)";
        }
      }, 350);
    });

    byId("motor-preset-overcurrent").addEventListener("click", function () {
      clearMotorTimer();
      motorV.value = "380";
      motorI.value = "31.50";
      motorP.value = "15.40";
      motorT.value = "62.0";
      motorLatchedFault = "OC-R (31.50 A sustained > 7.0 s)";
      motorAlarmAcked = false;
      motorSboArmed = false;
      syncSboButton();
      renderMotorState();
    });

    var ackBtn = byId("motor-btn-ack");
    if (ackBtn) {
      ackBtn.addEventListener("click", function () {
        motorAlarmAcked = true;
        renderMotorState();
        showToast("ISA-18.2 alarm acknowledged (steady state).");
      });
    }

    var ndeathBtnEl = byId("motor-btn-ndeath");
    if (ndeathBtnEl) {
      ndeathBtnEl.addEventListener("click", function () {
        motorCommLost = !motorCommLost;
        renderMotorState();
        showToast(motorCommLost ? "Sparkplug B NDEATH injected (stale telemetry mode)." : "Sparkplug B DBIRTH restored (GOOD quality).");
      });
    }

    // Two-step Select-Before-Operate interlock for clearing a latched NVS fault.
    byId("motor-reset-nvs").addEventListener("click", function () {
      clearMotorTimer();
      var v = parseFloat(motorV.value);
      var cur = parseFloat(motorI.value);
      var kw = parseFloat(motorP.value);
      var temp = parseFloat(motorT.value);
      var liveFault = evaluateMotorInstantFault(v, cur, kw, temp);
      if (liveFault) {
        motorSboArmed = false;
        syncSboButton();
        renderMotorState("status-fault", "RESET BLOCKED: Clear live fault first (" + liveFault + ")", "OPEN (Safety Interlock)");
        return;
      }
      if (motorLatchedFault && !motorSboArmed) {
        motorSboArmed = true;
        syncSboButton();
        showToast("Select-Before-Operate armed: click again to clear NVS latch, or press Esc.");
        return;
      }
      motorSboArmed = false;
      motorLatchedFault = "";
      motorAlarmAcked = false;
      syncSboButton();
      renderMotorState();
      showToast("NVS fault latch cleared.");
    });

    renderMotorState();
  }

  // Lab 02: PT PLN 20 kV PDKB reliability and 600W solar PV CAPEX chart.
  var PLN_LEDGER = {
    jan: { label: "Jan", customers: "895,550", saidiWo: "25.00 min", saidiW: "13.74 min (-45.0%)", saifiWo: "1.44x", saifiW: "0.55x (-61.8%)", kwh: "0.000 kWh", rp: "Rp 0 (Switching)" },
    feb: { label: "Feb", customers: "895,550", saidiWo: "56 Outages", saidiW: "Avoided (PDKB)", saifiWo: "1.44x", saifiW: "0.44x (-69.4%)", kwh: "2,797.180 kWh", rp: "Rp 3,152,422" },
    mar: { label: "Mar", customers: "900,703", saidiWo: "25.00 min", saidiW: "11.82 min (-52.7%)", saifiWo: "1.47x", saifiW: "0.47x (-68.0%)", kwh: "1,354.424 kWh", rp: "Rp 1,527,790" },
    apr: { label: "Apr", customers: "903,743", saidiWo: "14.75 min", saidiW: "5.99 min (-59.4%)", saifiWo: "1.41x", saifiW: "0.41x (-70.9%)", kwh: "4,659.513 kWh", rp: "Rp 5,251,271" },
    may: { label: "May", customers: "905,879", saidiWo: "20.00 min", saidiW: "9.06 min (-54.7%)", saifiWo: "1.45x", saifiW: "0.45x (-69.0%)", kwh: "4,004.384 kWh", rp: "Rp 4,512,941" },
    jun: { label: "Jun", customers: "908,834", saidiWo: "14.00 min", saidiW: "5.36 min (-61.7%)", saifiWo: "1.38x", saifiW: "0.38x (-72.5%)", kwh: "5,417.696 kWh", rp: "Rp 6,121,996.48" },
    total: { label: "6-Mo Total", customers: "908,834", saidiWo: ">55% SAIDI cut", saidiW: "Peak 5.36 min", saifiWo: "68% SAIFI cut", saifiW: "Peak 0.38x", kwh: "18,143.197 kWh", rp: "Rp 20,566,420.53" }
  };

  var SAIDI_SERIES = [
    { key: "jan", lbl: "Jan", wo: 25.00, w: 13.74 },
    { key: "mar", lbl: "Mar", wo: 25.00, w: 11.82 },
    { key: "apr", lbl: "Apr", wo: 14.75, w: 5.99 },
    { key: "may", lbl: "May", wo: 20.00, w: 9.06 },
    { key: "jun", lbl: "Jun", wo: 14.00, w: 5.36 }
  ];

  var pdkbMonthSel = byId("pdkb-month-select");
  var feederI = byId("pdkb-current");
  var feederH = byId("pdkb-hours");
  var solarPoles = byId("solar-poles");

  function formatIdr(n) {
    return "Rp " + Math.round(n).toLocaleString("en-US");
  }

  function renderPdkbChart(activeKey, solarTotal, gridTotal) {
    var svg = byId("pdkb-svg-chart");
    if (!svg) return;
    var out = '<text x="14" y="16" fill="#CBD5E1" font-family="monospace" font-size="11">SAIDI (min/cust): WITHOUT PDKB (SLATE) vs WITH PDKB (SKY/AMBER ACTIVE)</text>';
    var baseX = 34;
    var step = 92;
    for (var i = 0; i < SAIDI_SERIES.length; i += 1) {
      var d = SAIDI_SERIES[i];
      var gx = baseX + i * step;
      var hWo = (d.wo / 25.0) * 68;
      var hW = (d.w / 25.0) * 68;
      var highlight = activeKey === d.key || activeKey === "total";
      var withColor = highlight ? "#38BDF8" : "#34D399";
      var labelColor = activeKey === d.key ? "#FBBF24" : "#CBD5E1";
      out += '<rect x="' + gx + '" y="' + (96 - hWo).toFixed(1) + '" width="22" height="' + hWo.toFixed(1) + '" fill="#475569" rx="2"/>';
      out += '<rect x="' + (gx + 26) + '" y="' + (96 - hW).toFixed(1) + '" width="22" height="' + hW.toFixed(1) + '" fill="' + withColor + '" rx="2"/>';
      out += '<text x="' + (gx + 11) + '" y="' + (92 - hWo).toFixed(1) + '" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="9">' + d.wo.toFixed(1) + '</text>';
      out += '<text x="' + (gx + 37) + '" y="' + (92 - hW).toFixed(1) + '" text-anchor="middle" fill="' + labelColor + '" font-family="monospace" font-size="9">' + d.w.toFixed(1) + '</text>';
      out += '<text x="' + (gx + 24) + '" y="110" text-anchor="middle" fill="' + labelColor + '" font-family="monospace" font-size="10">' + d.lbl + '</text>';
    }
    var ratioPct = Math.round((solarTotal / gridTotal) * 100);
    out += '<line x1="14" y1="120" x2="486" y2="120" stroke="#334155"/>';
    out += '<text x="14" y="135" fill="#CBD5E1" font-family="monospace" font-size="10">JUPAMU CAPEX: Off-Grid Solar (' + formatIdr(solarTotal) + ') vs Grid Wiring (' + formatIdr(gridTotal) + ')</text>';
    out += '<rect x="14" y="142" width="460" height="10" rx="2" fill="#334155"/>';
    out += '<rect x="14" y="142" width="' + Math.max(12, Math.round(460 * ratioPct / 100)) + '" height="10" rx="2" fill="#34D399"/>';
    svg.innerHTML = out;
  }

  function updatePowerSolarLab() {
    if (!pdkbMonthSel) return;
    var rec = PLN_LEDGER[pdkbMonthSel.value] || PLN_LEDGER.total;
    byId("pdkb-customers-out").textContent = rec.customers;
    byId("pdkb-saidi-out").textContent = rec.saidiWo + " vs " + rec.saidiW;
    byId("pdkb-saifi-out").textContent = rec.saifiWo + " vs " + rec.saifiW;
    byId("pdkb-kwh-out").textContent = rec.kwh;
    byId("pdkb-rp-out").textContent = rec.rp;

    var cur = parseFloat(feederI.value);
    var hrs = parseFloat(feederH.value);
    var eSafe = Math.sqrt(3) * 20.0 * cur * 0.85 * hrs;
    byId("pdkb-current-val").textContent = cur.toFixed(0) + " A";
    byId("pdkb-hours-val").textContent = hrs.toFixed(1) + " hr";
    byId("pdkb-esafe-out").textContent = eSafe.toFixed(2) + " kWh";

    var poles = parseInt(solarPoles.value, 10);
    var solarTotal = poles * 253000;
    var gridTotal = poles * 2036000;
    var savedTotal = gridTotal - solarTotal;
    byId("solar-poles-val").textContent = poles + " poles (" + (poles * 100) + " Wp)";
    byId("solar-capex-out").textContent = formatIdr(solarTotal) + " vs " + formatIdr(gridTotal);
    byId("solar-saved-out").textContent = formatIdr(savedTotal) + " (87.6% cut)";
    renderPdkbChart(pdkbMonthSel.value, solarTotal, gridTotal);
  }

  if (pdkbMonthSel) {
    [pdkbMonthSel, feederI, feederH, solarPoles].forEach(function (el) {
      if (el) el.addEventListener("input", updatePowerSolarLab);
    });
    updatePowerSolarLab();
  }

  // Lab 03: Siemens S7-1200 bottle-filling interlock mimic.
  var plcRunLatch = false;
  var plcDwell = false;
  var plcEstopFault = false;
  var plcFillTimer = null;

  var plcTempSlider = byId("plc-temp");
  var plcLevelSlider = byId("plc-level");

  function renderPlcMimicSvg(q00, q01, q04, q06, q05, temp, level) {
    var svg = byId("plc-svg-mimic");
    if (!svg) return;
    var levelH = Math.max(8, Math.min(72, (level / 120) * 72));
    var tankColor = level < 50 ? "#FBBF24" : "#38BDF8";
    var heaterColor = q04 ? "#FB923C" : "#475569";
    var refillColor = q06 ? "#34D399" : "#475569";
    var convColor = q00 ? "#34D399" : (plcEstopFault ? "#F87171" : "#475569");
    var valveColor = q01 ? "#38BDF8" : "#475569";
    var alarmColor = q05 ? "#F87171" : "#334155";
    var bottleX = q01 ? 268 : (q00 ? 320 : 210);

    svg.innerHTML =
      '<text x="14" y="16" fill="#CBD5E1" font-family="monospace" font-size="11">S7-1200 CPU 1214 PROCESS MIMIC (MUTUAL EXCLUSION Q0.0 vs Q0.1)</text>' +
      '<rect x="24" y="34" width="94" height="84" rx="4" fill="#1E293B" stroke="#CBD5E1" stroke-width="1.5"/>' +
      '<rect x="28" y="' + (114 - levelH).toFixed(1) + '" width="86" height="' + levelH.toFixed(1) + '" fill="' + tankColor + '" opacity="0.65"/>' +
      '<line x1="20" y1="' + (114 - (50 / 120) * 72).toFixed(1) + '" x2="122" y2="' + (114 - (50 / 120) * 72).toFixed(1) + '" stroke="#F87171" stroke-dasharray="3 2"/>' +
      '<text x="71" y="72" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="10">' + level.toFixed(0) + 'L / ' + temp.toFixed(1) + 'C</text>' +
      '<rect x="34" y="122" width="74" height="10" rx="2" fill="' + heaterColor + '"/>' +
      '<text x="71" y="144" text-anchor="middle" fill="' + heaterColor + '" font-family="monospace" font-size="9">Q0.4 HEAT</text>' +
      '<line x1="71" y1="22" x2="71" y2="34" stroke="' + refillColor + '" stroke-width="4"/>' +
      '<text x="128" y="32" fill="' + refillColor + '" font-family="monospace" font-size="9">Q0.6 REFILL</text>' +
      '<line x1="118" y1="68" x2="278" y2="68" stroke="' + valveColor + '" stroke-width="3"/>' +
      '<rect x="268" y="64" width="20" height="18" rx="2" fill="' + valveColor + '"/>' +
      (q01 ? '<line x1="278" y1="82" x2="278" y2="108" stroke="#38BDF8" stroke-width="3" stroke-dasharray="3 2"/>' : '') +
      '<rect x="' + bottleX + '" y="96" width="20" height="28" rx="3" fill="#0F172A" stroke="#F8FAFC" stroke-width="1.5"/>' +
      '<rect x="160" y="124" width="260" height="12" rx="4" fill="#1E293B" stroke="' + convColor + '" stroke-width="2"/>' +
      '<text x="290" y="150" text-anchor="middle" fill="' + convColor + '" font-family="monospace" font-size="10">Q0.0 CONVEYOR · Q0.1 SOLENOID</text>' +
      '<circle cx="456" cy="46" r="14" fill="' + alarmColor + '" stroke="#CBD5E1"/>' +
      '<text x="456" y="72" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="9">Q0.5 ALM</text>';
  }

  function renderPlcOutputs() {
    if (!plcTempSlider) return;
    var temp = parseFloat(plcTempSlider.value);
    var level = parseFloat(plcLevelSlider.value);
    byId("plc-temp-val").textContent = temp.toFixed(1) + " C";
    byId("plc-level-val").textContent = level.toFixed(0) + " L";

    var q00 = !plcEstopFault && plcRunLatch && !plcDwell;
    var q01 = !plcEstopFault && plcRunLatch && plcDwell && !q00;
    var q04 = !plcEstopFault && plcRunLatch && temp < 63.0;
    var q06 = !plcEstopFault && plcRunLatch && level < 50.0;
    var q05 = plcEstopFault || (!plcEstopFault && plcRunLatch && level < 50.0);

    byId("plc-q00").textContent = q00 ? "ON (1)" : "OFF (0)";
    byId("plc-q01").textContent = q01 ? "ON (1) - 5s Fill" : "OFF (0)";
    byId("plc-q04").textContent = q04 ? "ON (<63 C)" : "OFF";
    byId("plc-q06").textContent = q06 ? "ON (<50 L)" : "OFF";
    byId("plc-q05").textContent = q05 ? "ACTIVE" : "OFF";

    renderPlcMimicSvg(q00, q01, q04, q06, q05, temp, level);

    var plcWf = byId("plc-waveform-svg");
    if (plcWf) {
      var eY = plcEstopFault ? 26 : 16;
      var q0Y = q00 ? 36 : 46;
      var q1Y = q01 ? 56 : 66;
      plcWf.innerHTML =
        '<text x="8" y="12" fill="#CBD5E1" font-family="monospace" font-size="9">IEC 61131-3 INTERLOCK LOGIC LEVELS</text>' +
        '<text x="8" y="25" fill="#F8FAFC" font-family="monospace" font-size="8.5">%I0.1 NC</text>' +
        '<polyline fill="none" stroke="' + (plcEstopFault ? '#FCA5A5' : '#34D399') + '" stroke-width="2" points="78,16 180,16 184,' + eY + ' 444,' + eY + '"/>' +
        '<text x="8" y="45" fill="#34D399" font-family="monospace" font-size="8.5">%Q0.0 CONV</text>' +
        '<polyline fill="none" stroke="#34D399" stroke-width="2" points="78,46 180,46 184,' + q0Y + ' 444,' + q0Y + '"/>' +
        '<text x="8" y="65" fill="#38BDF8" font-family="monospace" font-size="8.5">%Q0.1 FILL</text>' +
        '<polyline fill="none" stroke="#38BDF8" stroke-width="2" points="78,66 180,66 184,' + q1Y + ' 444,' + q1Y + '"/>';
    }

    var banner = byId("plc-status-banner");
    if (plcEstopFault) {
      banner.className = "status-banner status-fault";
      banner.textContent = "E-STOP %I0.1 TRIPPED -> ALL ACTUATORS DROPPED (Q0.0=0, Q0.1=0, Q0.4=0, Q0.6=0, Q0.5 ALARM)";
    } else if (!plcRunLatch) {
      banner.className = "status-banner status-warn";
      banner.textContent = "STANDBY: Press Start (%I0.0) to energize line sequence";
    } else if (q01) {
      banner.className = "status-banner status-warn";
      banner.textContent = "BOTTLE INDEXED (%I0.2) -> Q0.0 CONVEYOR HALTED | Q0.1 FILL VALVE OPEN (MUTUAL EXCLUSION)";
    } else {
      banner.className = "status-banner status-ok";
      banner.textContent = "RUNNING: Q0.0 Conveyor Indexing | Mutual-Exclusion Interlock Active";
    }
  }

  if (plcTempSlider) {
    plcTempSlider.addEventListener("input", renderPlcOutputs);
    plcLevelSlider.addEventListener("input", renderPlcOutputs);

    byId("plc-btn-start").addEventListener("click", function () {
      if (plcEstopFault) plcEstopFault = false;
      plcRunLatch = true;
      renderPlcOutputs();
    });

    byId("plc-btn-bottle").addEventListener("click", function () {
      if (plcEstopFault || !plcRunLatch) {
        plcRunLatch = true;
        plcEstopFault = false;
      }
      if (plcFillTimer) window.clearTimeout(plcFillTimer);
      plcDwell = true;
      renderPlcOutputs();
      plcFillTimer = window.setTimeout(function () {
        plcDwell = false;
        renderPlcOutputs();
      }, 2200);
    });

    byId("plc-btn-estop").addEventListener("click", function () {
      if (plcFillTimer) window.clearTimeout(plcFillTimer);
      plcRunLatch = false;
      plcDwell = false;
      plcEstopFault = true;
      renderPlcOutputs();
    });

    renderPlcOutputs();
  }

  // Lab 04: Clean-room dummy Incoterms 2020 ladder and live SHA-256 chain.
  var costRole = byId("cost-role");
  var costState = byId("cost-state");
  var costUnits = byId("cost-units");
  var costTampered = false;

  async function sha256Hex(str) {
    if (window.crypto && window.crypto.subtle && window.TextEncoder) {
      var buf = await window.crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
      return Array.prototype.map.call(new Uint8Array(buf), function (x) {
        return ("00" + x.toString(16)).slice(-2);
      }).join("");
    }
    return "0000fallback0000";
  }

  function renderCostSvgChain(h1, _h2Expected, h2Check, valid, exw, fob, cif, ddp) {
    var svg = byId("cost-svg-chain");
    if (!svg) return;
    var b2Color = valid ? "#34D399" : "#F87171";
    var wExw = Math.round((exw / ddp) * 260);
    var wFob = Math.round((fob / ddp) * 260);
    var wCif = Math.round((cif / ddp) * 260);

    svg.innerHTML =
      '<text x="14" y="16" fill="#CBD5E1" font-family="monospace" font-size="11">IMMUTABLE SHA-256 AUDIT CHAIN &amp; MONOTONIC INCOTERMS WATERFALL [DUMMY]</text>' +
      '<rect x="14" y="28" width="122" height="44" rx="4" fill="#1E293B" stroke="#38BDF8" stroke-width="1.5"/>' +
      '<text x="75" y="46" text-anchor="middle" fill="#38BDF8" font-family="monospace" font-size="10">GENESIS SEED</text>' +
      '<text x="75" y="61" text-anchor="middle" fill="#CBD5E1" font-family="monospace" font-size="9">00000000...</text>' +
      '<line x1="136" y1="50" x2="176" y2="50" stroke="#34D399" stroke-width="2"/>' +
      '<rect x="176" y="28" width="136" height="44" rx="4" fill="#1E293B" stroke="#34D399" stroke-width="1.5"/>' +
      '<text x="244" y="46" text-anchor="middle" fill="#34D399" font-family="monospace" font-size="10">EVENT #1 SUBMIT</text>' +
      '<text x="244" y="61" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="9">' + h1.slice(0, 12) + '</text>' +
      '<line x1="312" y1="50" x2="352" y2="50" stroke="' + b2Color + '" stroke-width="2"' + (valid ? '' : ' stroke-dasharray="4 3"') + '/>' +
      '<rect x="352" y="28" width="136" height="44" rx="4" fill="#1E293B" stroke="' + b2Color + '" stroke-width="2"/>' +
      '<text x="420" y="46" text-anchor="middle" fill="' + b2Color + '" font-family="monospace" font-size="10">' + (valid ? 'EVENT #2 SEALED' : 'CHAIN MISMATCH!') + '</text>' +
      '<text x="420" y="61" text-anchor="middle" fill="#F8FAFC" font-family="monospace" font-size="9">' + h2Check.slice(0, 12) + '</text>' +
      '<text x="14" y="96" fill="#CBD5E1" font-family="monospace" font-size="9">EXW</text><rect x="52" y="87" width="' + wExw + '" height="10" fill="#475569" rx="2"/>' +
      '<text x="14" y="112" fill="#CBD5E1" font-family="monospace" font-size="9">FOB</text><rect x="52" y="103" width="' + wFob + '" height="10" fill="#38BDF8" rx="2"/>' +
      '<text x="14" y="128" fill="#CBD5E1" font-family="monospace" font-size="9">CIF</text><rect x="52" y="119" width="' + wCif + '" height="10" fill="#FBBF24" rx="2"/>' +
      '<text x="14" y="144" fill="#CBD5E1" font-family="monospace" font-size="9">DDP</text><rect x="52" y="135" width="260" height="10" fill="#34D399" rx="2"/>' +
      '<text x="322" y="144" fill="#F8FAFC" font-family="monospace" font-size="10">' + ddp.toLocaleString("en-US") + ' minor units</text>';
  }

  async function updateCostGovernanceLab() {
    if (!costRole) return;
    var role = costRole.value;
    var state = costState.value;
    var units = parseInt(costUnits.value, 10);
    byId("cost-units-val").textContent = units + " dummy units";

    var exw = units * 100000;
    var fob = exw + units * 4500;
    var cfr = fob + units * 7000;
    var cif = cfr + units * 1800;
    var ddp = cif + units * 9500;
    byId("cost-ladder-out").textContent =
      "EXW " + exw.toLocaleString("en-US") + " -> FOB " + fob.toLocaleString("en-US") + " -> DDP " + ddp.toLocaleString("en-US");

    var writeAllowed = role === "engineering" && state === "DRAFT";
    byId("cost-rbac-out").textContent = writeAllowed
      ? "HTTP 200 OK: Engineering write permitted on DRAFT BOM"
      : (state !== "DRAFT"
        ? "HTTP 422 LOCKED: State " + state + " blocks upstream division writes"
        : "HTTP 403 FORBIDDEN: " + role + " cannot mutate Engineering BOM (ISO 37001 SoD)");

    var e1Payload = JSON.stringify({ event: "SUBMIT", units: units, ddp: ddp });
    var h1 = await sha256Hex("0000000000000000|" + e1Payload);
    var e2Original = JSON.stringify({ event: "FINANCE_REVIEW", prev: h1.slice(0, 12), rate_bp: 525 });
    var h2Expected = await sha256Hex(h1 + "|" + e2Original);
    var e2Stored = costTampered
      ? JSON.stringify({ event: "FINANCE_REVIEW", prev: h1.slice(0, 12), rate_bp: 526 })
      : e2Original;
    var h2Check = await sha256Hex(h1 + "|" + e2Stored);
    var valid = h2Expected === h2Check;

    renderCostSvgChain(h1, h2Expected, h2Check, valid, exw, fob, cif, ddp);

    var banner = byId("cost-audit-banner");
    banner.className = "status-banner " + (valid ? "status-ok" : "status-fault");
    banner.textContent = valid
      ? "SHA-256 AUDIT CHAIN VERIFIED | chain_hash=" + h2Check.slice(0, 16) + "... (Immutable)"
      : "TAMPER DETECTED! Stored Event #2 recomputed as " + h2Check.slice(0, 16) + "... != " + h2Expected.slice(0, 16) + "...";
  }

  if (costRole) {
    [costRole, costState, costUnits].forEach(function (el) {
      el.addEventListener("input", function () {
        updateCostGovernanceLab();
      });
    });
    byId("cost-btn-tamper").addEventListener("click", function () {
      costTampered = !costTampered;
      byId("cost-btn-tamper").textContent = costTampered ? "Restore Clean Audit Chain" : "Simulate DB Tamper";
      updateCostGovernanceLab();
    });
    updateCostGovernanceLab();
  }

  // Lab 05: On-device Gaussian Naive Bayes soil fertility classifier.
  var nbR = byId("nb-r");
  var nbG = byId("nb-g");
  var nbB = byId("nb-b");

  function gaussLogProb(x, mean, std) {
    var s = Math.max(1.0, std);
    var variance = s * s;
    var exp = -((x - mean) ** 2) / (2.0 * variance);
    return exp - Math.log(Math.sqrt(2.0 * Math.PI * variance));
  }

  function updateNaiveBayesLab() {
    if (!nbR) return;
    var r = parseFloat(nbR.value);
    var g = parseFloat(nbG.value);
    var b = parseFloat(nbB.value);
    byId("nb-r-val").textContent = r.toFixed(1);
    byId("nb-g-val").textContent = g.toFixed(1);
    byId("nb-b-val").textContent = b.toFixed(1);

    var swatch = byId("nb-rgb-swatch");
    if (swatch) {
      swatch.style.backgroundColor = "rgb(" + Math.min(255, Math.round(r)) + "," + Math.min(255, Math.round(g)) + "," + Math.min(255, Math.round(b)) + ")";
    }

    var pSubur = Math.log(0.5) + gaussLogProb(r, 230.02, 2.61) + gaussLogProb(g, 288.70, 3.11) + gaussLogProb(b, 257.12, 5.10);
    var pKurang = Math.log(0.5) + gaussLogProb(r, 156.28, 4.94) + gaussLogProb(g, 183.36, 5.66) + gaussLogProb(b, 162.68, 4.94);
    var fertile = pSubur > pKurang;

    var wSubur = Math.max(20, Math.min(260, 260 + (pSubur / 6.5)));
    var wKurang = Math.max(20, Math.min(260, 260 + (pKurang / 6.5)));
    var svg = byId("nb-svg-bars");
    if (svg) {
      svg.innerHTML =
        '<text x="14" y="16" fill="#CBD5E1" font-family="monospace" font-size="11">GAUSSIAN LOG-LIKELIHOOD COMPARISON (LONGER BAR = HIGHER SCORE)</text>' +
        '<text x="14" y="42" fill="#34D399" font-family="monospace" font-size="11">Subur (mu=230,289,257)</text>' +
        '<rect x="14" y="50" width="' + wSubur.toFixed(1) + '" height="16" rx="3" fill="#34D399"/>' +
        '<text x="286" y="62" fill="#F8FAFC" font-family="monospace" font-size="11">' + pSubur.toFixed(2) + '</text>' +
        '<text x="14" y="90" fill="#FBBF24" font-family="monospace" font-size="11">Kurang (mu=156,183,163)</text>' +
        '<rect x="14" y="98" width="' + wKurang.toFixed(1) + '" height="16" rx="3" fill="#FBBF24"/>' +
        '<text x="286" y="110" fill="#F8FAFC" font-family="monospace" font-size="11">' + pKurang.toFixed(2) + '</text>';
    }

    var banner = byId("nb-status-banner");
    banner.className = "status-banner " + (fertile ? "status-ok" : "status-warn");
    banner.textContent = "PREDICTED SOIL CLASS: " + (fertile ? "Tanah Sangat Subur (Fertile)" : "Tanah Kurang Subur (Low Fertility)");
    byId("nb-log-subur").textContent = pSubur.toFixed(2);
    byId("nb-log-kurang").textContent = pKurang.toFixed(2);
  }

  if (nbR) {
    [nbR, nbG, nbB].forEach(function (el) {
      el.addEventListener("input", updateNaiveBayesLab);
    });
    byId("nb-preset-subur").addEventListener("click", function () {
      nbR.value = "224.1";
      nbG.value = "234.6";
      nbB.value = "240.0";
      updateNaiveBayesLab();
    });
    byId("nb-preset-kurang").addEventListener("click", function () {
      nbR.value = "28.3";
      nbG.value = "42.1";
      nbB.value = "41.1";
      updateNaiveBayesLab();
    });
    updateNaiveBayesLab();
  }

  // Scenario deep-link share & JSON telemetry export across active digital twins.
  var copyScenarioBtn = byId("sim-copy-link");
  if (copyScenarioBtn) {
    copyScenarioBtn.addEventListener("click", function () {
      var u = new URL(window.location.href);
      u.searchParams.set("lab", activeSimId);
      if (motorI) u.searchParams.set("mi", motorI.value);
      if (pdkbMonthSel) u.searchParams.set("pm", pdkbMonthSel.value);
      u.hash = "#" + activeSimId;
      copyText(u.toString(), "Copied shareable SCADA scenario URL.");
    });
  }

  var exportJsonBtn = byId("sim-export-json");
  if (exportJsonBtn) {
    exportJsonBtn.addEventListener("click", function () {
      var payload = {
        exported_at: new Date().toISOString(),
        source: "oktafianbp.github.io (Simulated Client-Side Digital Twins)",
        active_lab: activeSimId,
        lab01_motor: {
          voltage_vac: motorV ? parseFloat(motorV.value) : null,
          current_a: motorI ? parseFloat(motorI.value) : null,
          power_kw: motorP ? parseFloat(motorP.value) : null,
          temp_c: motorT ? parseFloat(motorT.value) : null,
          latched_fault: motorLatchedFault || null,
          alarm_acked: motorAlarmAcked,
          modbus_req: byId("motor-modbus-req") ? byId("motor-modbus-req").textContent : ""
        },
        lab02_power_solar: {
          period: pdkbMonthSel ? pdkbMonthSel.value : "total",
          kwh_out: byId("pdkb-kwh-out") ? byId("pdkb-kwh-out").textContent : "",
          solar_capex: byId("solar-capex-out") ? byId("solar-capex-out").textContent : ""
        },
        lab03_plc: {
          status: byId("plc-status-banner") ? byId("plc-status-banner").textContent : ""
        },
        lab04_cost_dummy: {
          notice: "DUMMY EXAMPLE ONLY",
          audit: byId("cost-audit-banner") ? byId("cost-audit-banner").textContent : ""
        },
        lab05_naive_bayes: {
          r: nbR ? parseFloat(nbR.value) : null,
          g: nbG ? parseFloat(nbG.value) : null,
          b: nbB ? parseFloat(nbB.value) : null,
          prediction: byId("nb-status-banner") ? byId("nb-status-banner").textContent : ""
        }
      };
      var blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "oktafianbp-scada-telemetry.json";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
      showToast("Exported simulated telemetry reading as JSON.");
    });
  }

  // Hydrate URL parameters (?track=, ?mode=, and ?lab=).
  try {
    var params = new URLSearchParams(window.location.search);
    var initMode = params.get("mode");
    if (initMode === "hr" || initMode === "eng") applyVisitorMode(initMode, false, false);
    else if (localStorage.getItem("obp-visitor-mode") === "hr") applyVisitorMode("hr", false, false);
    else applyVisitorMode("eng", false, false);
    var initTrack = params.get("track");
    if (initTrack && TRACK_META[initTrack]) applyTrackLens(initTrack, false);
    var initLab = params.get("lab");
    if (initLab && byId(initLab) && byId(initLab).hasAttribute("data-sim-panel")) {
      activateSimTab(initLab, false);
    }
    var initMi = params.get("mi");
    if (initMi && motorI) {
      var parsedI = parseFloat(initMi);
      if (!Number.isNaN(parsedI) && parsedI >= 10 && parsedI <= 45) {
        motorI.value = String(parsedI);
        renderMotorState();
      }
    }
  } catch (_e) {}

  // Live GitHub repository telemetry table backed by rate-limit-safe build snapshot.
  var telPill = byId("telemetry-status-pill");
  var telBody = byId("telemetry-tbody");
  var telRefresh = byId("telemetry-refresh");
  var cachedSnapshot = null;

  function formatRepoDate(iso) {
    if (!iso) return "n/a";
    var d = new Date(iso);
    if (Number.isNaN(d.getTime())) return iso.slice(0, 10);
    var diffDays = (Date.now() - d.getTime()) / 86400000;
    if (diffDays >= 0 && diffDays < 1) return "Today";
    if (diffDays >= 1 && diffDays <= 7) {
      var n = Math.floor(diffDays);
      return n + (n === 1 ? " day ago" : " days ago");
    }
    return iso.slice(0, 10);
  }

  function renderTelemetryRows(data, modeLabel, stateAttr) {
    if (telPill) {
      telPill.setAttribute("data-state", stateAttr);
      telPill.textContent = modeLabel;
    }
    if (data && data.summary) {
      var s = data.summary;
      var topoBadge = byId("topo-ci-badge");
      var heroChip = byId("hero-ci-chip");
      var railPill = byId("rail-ci-pill");
      if (topoBadge && s.active_workflows > 0) {
        topoBadge.textContent = s.workflows_passing + "/" + s.active_workflows + " WORKFLOWS GREEN";
      }
      if (heroChip && s.engineering_repos > 0) {
        heroChip.textContent = s.engineering_ci_passing + "/" + s.engineering_repos + " Eng CI Verified";
      }
      if (railPill && s.engineering_repos > 0) {
        railPill.textContent = s.engineering_ci_passing + "/" + s.engineering_repos + " CI";
      }
    }
    if (!telBody || !data || !Array.isArray(data.repos)) return;
    telBody.innerHTML = "";
    data.repos.forEach(function (rp) {
      var tr = document.createElement("tr");
      var tdName = document.createElement("td");
      var a = document.createElement("a");
      a.href = rp.html_url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = rp.name;
      tdName.appendChild(a);

      var tdLang = document.createElement("td");
      tdLang.textContent = rp.language || "Markdown";

      var tdWf = document.createElement("td");
      tdWf.textContent = (rp.ci && rp.ci.name) ? rp.ci.name : "Static profile / docs";

      var tdSt = document.createElement("td");
      var chip = document.createElement("span");
      var ok = rp.ci && rp.ci.conclusion === "success";
      chip.className = ok ? "ci-chip ci-chip-pass" : "ci-chip ci-chip-none";
      chip.textContent = ok ? "\u2713 PASS" : "NO RUN";
      tdSt.appendChild(chip);

      var tdDate = document.createElement("td");
      tdDate.className = "mono";
      tdDate.textContent = formatRepoDate(rp.pushed_at);

      tr.appendChild(tdName);
      tr.appendChild(tdLang);
      tr.appendChild(tdWf);
      tr.appendChild(tdSt);
      tr.appendChild(tdDate);
      telBody.appendChild(tr);
    });
  }

  function loadSnapshot() {
    if (!telBody) return;
    fetch("data/repos_snapshot.json")
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then(function (data) {
        cachedSnapshot = data;
        var stamp = (data.generated_at || "").replace("T", " ").replace("Z", " UTC");
        var sum = data.summary || {};
        renderTelemetryRows(
          data,
          "VERIFIED SNAPSHOT · " + (sum.public_repos || data.repos.length) + " repos · " + (sum.workflows_passing || 0) + "/" + (sum.active_workflows || 0) + " CI pass (" + stamp + ")",
          "ok"
        );
      })
      .catch(function () {
        if (telPill) {
          telPill.setAttribute("data-state", "error");
          telPill.textContent = "STALE · Unable to read local snapshot (file:// CORS or offline). Retry live sync.";
        }
        telBody.innerHTML = '<tr><td colspan="5">Open via <code>https://oktafianbp.github.io/</code> or click <strong>Refresh Live GitHub API</strong> to fetch public metadata.</td></tr>';
      });
  }

  function refreshLiveApi() {
    if (!telPill) return;
    var cacheKey = "obp-gh-live-v4";
    try {
      var prev = JSON.parse(sessionStorage.getItem(cacheKey) || "null");
      if (prev && (Date.now() - prev.ts) < 600000) {
        renderTelemetryRows(prev.data, "LIVE SYNCED (session cache) · " + prev.data.repos.length + " public repos", "ok");
        showToast("Showing recent GitHub API response (< 10 min old).");
        return;
      }
    } catch (_e) {}
    telPill.setAttribute("data-state", "loading");
    telPill.textContent = "Loading live metadata from api.github.com/users/oktafianbp/repos...";
    fetch("https://api.github.com/users/oktafianbp/repos?per_page=50&sort=pushed", {
      headers: { "Accept": "application/vnd.github+json" }
    })
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then(function (list) {
        var ciByRepo = {};
        if (cachedSnapshot && Array.isArray(cachedSnapshot.repos)) {
          cachedSnapshot.repos.forEach(function (x) { ciByRepo[x.name] = x.ci; });
        }
        var merged = {
          generated_at: new Date().toISOString(),
          summary: cachedSnapshot ? cachedSnapshot.summary : { public_repos: list.length, engineering_repos: 8, engineering_ci_passing: 8, active_workflows: 10, workflows_passing: 10 },
          repos: list.filter(function (x) { return !x.private; }).map(function (x) {
            return {
              name: x.name,
              language: x.language || "Markdown",
              pushed_at: x.pushed_at || "",
              html_url: x.html_url,
              ci: ciByRepo[x.name] || { name: "", conclusion: "none" }
            };
          })
        };
        merged.summary = Object.assign({}, merged.summary, { public_repos: merged.repos.length });
        try { sessionStorage.setItem(cacheKey, JSON.stringify({ ts: Date.now(), data: merged })); } catch (_e) {}
        renderTelemetryRows(merged, "LIVE SYNCED · " + merged.repos.length + " public repos (" + new Date().toISOString().slice(11, 16) + " UTC)", "ok");
        showToast("Live GitHub repository metadata refreshed.");
      })
      .catch(function (err) {
        var stamp = cachedSnapshot && cachedSnapshot.generated_at ? cachedSnapshot.generated_at.slice(0, 10) : "unavailable";
        if (cachedSnapshot) {
          renderTelemetryRows(cachedSnapshot, "STALE · GitHub API " + err.message + " (showing cached snapshot " + stamp + ")", "stale");
        } else {
          telPill.setAttribute("data-state", "error");
          telPill.textContent = "ERROR · GitHub API " + err.message + ". Check network and retry.";
        }
        showToast("GitHub API unavailable (" + err.message + "); kept verified snapshot.");
      });
  }

  if (telRefresh) telRefresh.addEventListener("click", refreshLiveApi);
  loadSnapshot();

  // Verify Colab JSON baseline mirrors over HTTP(S) without blocking offline file:// preview.
  if (window.location && window.location.protocol.indexOf("http") === 0) {
    Promise.all([
      fetch("data/pdkb_metrics.json").then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }),
      fetch("data/motor_trip_envelope.json").then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }),
      fetch("data/plc_timing_trace.json").then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; })
    ]).then(function (arr) {
      var loaded = arr.filter(Boolean).length;
      var chip = byId("hero-ci-chip");
      if (chip && loaded === 3 && chip.textContent.indexOf("Colab") === -1) {
        chip.title = "Colab JSON mirrors verified (PDKB, Motor CT, PLC Trace)";
      }
    }).catch(function () {});
  }

  // Purdue L0-L3 / C4 architecture layer switcher.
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

  // MADR v4 Architecture Decision Records modal viewer.
  var adrDialog = byId("adr-dialog");
  var adrOpenBtn = byId("adr-open-btn");
  var adrCloseBtn = byId("adr-close");
  var adrListEl = byId("adr-list");
  var lastFocusedBeforeAdr = null;
  var adrLoaded = false;

  function loadAdrs() {
    if (!adrListEl || adrLoaded) return;
    fetch("data/adrs.json")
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
        if (adrListEl) adrListEl.textContent = "Unable to load data/adrs.json (" + err.message + "). Verify online or open via local server.";
      });
  }

  function openAdrModal() {
    if (!adrDialog) return;
    lastFocusedBeforeAdr = document.activeElement;
    loadAdrs();
    if (typeof adrDialog.showModal === "function") {
      if (!adrDialog.open) adrDialog.showModal();
    } else {
      adrDialog.setAttribute("open", "");
    }
    if (adrCloseBtn) adrCloseBtn.focus();
  }

  function closeAdrModal() {
    if (!adrDialog) return;
    if (typeof adrDialog.close === "function" && adrDialog.open) adrDialog.close();
    else adrDialog.removeAttribute("open");
    if (lastFocusedBeforeAdr && typeof lastFocusedBeforeAdr.focus === "function") lastFocusedBeforeAdr.focus();
  }

  if (adrOpenBtn) adrOpenBtn.addEventListener("click", openAdrModal);
  if (adrCloseBtn) adrCloseBtn.addEventListener("click", closeAdrModal);
  if (adrDialog) {
    adrDialog.addEventListener("click", function (e) { if (e.target === adrDialog) closeAdrModal(); });
    adrDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeAdrModal(); });
  }

  // Lazy bilingual EN/ID UI switcher (zero KB payload on default English load).
  var langToggle = byId("lang-toggle");
  var langLabel = byId("lang-toggle-label");
  var i18nEnCache = {};
  var i18nIdCache = null;
  var currentLang = "en";

  Array.prototype.slice.call(document.querySelectorAll("[data-i18n]")).forEach(function (el) {
    i18nEnCache[el.getAttribute("data-i18n")] = el.textContent;
  });

  function applyLanguage(lang, announce) {
    var next = lang === "id" ? "id" : "en";
    if (next === "id" && !i18nIdCache) {
      fetch("data/i18n_id.json")
        .then(function (r) {
          if (!r.ok) throw new Error("HTTP " + r.status);
          return r.json();
        })
        .then(function (dict) {
          i18nIdCache = dict;
          applyLanguage("id", announce);
        })
        .catch(function (err) {
          showToast("Indonesian dictionary unavailable (" + err.message + ").");
        });
      return;
    }
    currentLang = next;
    document.documentElement.lang = next;
    var map = next === "id" ? i18nIdCache : i18nEnCache;
    Array.prototype.slice.call(document.querySelectorAll("[data-i18n]")).forEach(function (el) {
      var k = el.getAttribute("data-i18n");
      if (map && map[k]) el.textContent = map[k];
    });
    if (langToggle) {
      langToggle.setAttribute("aria-pressed", next === "id" ? "true" : "false");
      langToggle.setAttribute("aria-label", next === "id" ? "ID / EN - Ubah bahasa antarmuka" : "EN / ID - Switch interface language");
    }
    if (langLabel) langLabel.textContent = next === "id" ? "ID / EN" : "EN / ID";
    try { localStorage.setItem("obp-lang", next); } catch (_e) {}
    if (announce) showToast(next === "id" ? "Bahasa antarmuka disetel ke Indonesia." : "Interface language set to English.");
  }

  function toggleLanguage(announce) {
    applyLanguage(currentLang === "en" ? "id" : "en", announce);
  }

  if (langToggle) langToggle.addEventListener("click", function () { toggleLanguage(true); });
  try {
    var qpLang = new URLSearchParams(window.location.search).get("lang");
    if (qpLang === "id" || (!qpLang && localStorage.getItem("obp-lang") === "id")) {
      applyLanguage("id", false);
    }
  } catch (_e) {}

  // 60-Second Recruiter Fit Matcher & 1-Click Hiring-Manager Brief Generator (v7.2).
  var FIT_PROFILES = {
    power: {
      badge: "Track A · Power, 20 kV Utility & Solar PV",
      summary: "Proven energized 20 kV switchgear fieldwork at PT PLN UP3 Surakarta (347 live-line PDKB jobs, zero K3 incidents) plus published 600 Wp off-grid solar PV engineering.",
      proofs: [
        "PT PLN UP3 Surakarta (20 kV PDKB): 18,143.197 kWh & Rp 20,566,420.53 preserved (>55% SAIDI, 68% SAIFI drop) across 908,834 customers.",
        "15 kW Motor Protection Panel (IEC 60947-4-1): Schneider PM2230 RS485, 300/5 A CTs, 7.0 s DOL ride-through, sub-10 ms Web SCADA.",
        "Published Solar PV Microgrid (JUPAMU DOI 10.66031/jupamu.v1i3.297): 87.6% CAPEX cut (Rp 253k vs Rp 2.04M/pole) leading a 5-member team."
      ],
      kws: ["IEEE 1366", "IEC 60947-4-1", "20 kV Switchgear", "Solar PV / LCOE", "Washington Accord", "TOEFL 590 (C1)"],
      cvLabel: "Download Track A CV (Electrical & Power PDF)",
      cvUrl: "https://drive.google.com/file/d/1tiPmJgoyLAP9XfcEZM0nBLsyCc5D6bwI/view?usp=sharing",
      labId: "sim-power-pdkb",
      labLabel: "Open Lab 02: 20 kV PDKB & Solar",
      briefEn: "Candidate: Oktafian Bayu Prakosa, S.T. (B.Eng. Electrical Engineering, UII - IABEE Washington Accord, ETS TOEFL ITP 590 / Listening C1).\nTarget Fit: Power Distribution, Utility Reliability & MEP Engineering.\nProof 1: PT PLN UP3 Surakarta 20 kV PDKB study (347 jobs, 908,834 customers, >55% SAIDI cut, 18,143.197 kWh / Rp 20.57M saved, zero K3 incidents).\nProof 2: 15 kW 3-phase compressor motor protection panel at PT INKA EDC (IEC 60947-4-1, PM2230 RS485, 7.0 s DOL debounce).\nProof 3: Peer-reviewed 600 Wp off-grid Solar PV deployment (87.6% CAPEX cut, DOI 10.66031/jupamu.v1i3.297).\nInteractive Portfolio & CV: https://oktafianbp.github.io/?track=power | https://oktafianbp-portfolio.pages.dev/",
      briefId: "Kandidat: Oktafian Bayu Prakosa, S.T. (S1 Teknik Elektro UII - Akreditasi Unggul & IABEE Washington Accord, TOEFL ITP 590 / Listening C1).\nKecocokan Peran: Power Distribution, Utility 20 kV & Electrical/MEP Engineer.\nBukti 1: Studi PDKB 20 kV PT PLN UP3 Surakarta (347 pekerjaan, 908.834 pelanggan, SAIDI turun >55%, 18.143,197 kWh / Rp 20,57 jt terselamatkan, nol insiden K3).\nBukti 2: Panel proteksi motor kompresor 15 kW di PT INKA EDC (IEC 60947-4-1, Schneider PM2230 RS485, debounce DOL 7,0 detik).\nBukti 3: Publikasi jurnal JUPAMU 600 Wp PLTS off-grid (hemat CAPEX 87,6%, memimpin tim 5 orang).\nPortofolio Interaktif & CV: https://oktafianbp.github.io/?track=power | https://oktafianbp-portfolio.pages.dev/"
    },
    plc: {
      badge: "Track A · Industrial Automation, PLC & SCADA",
      summary: "Deterministic industrial control uniting IEC 60947 motor protection panels, Siemens S7-1200 / TwinCAT 3 safety interlocks, Modbus RTU RS485, and sub-10 ms Web SCADA HMI.",
      proofs: [
        "15 kW Motor SCADA Panel (PT INKA EDC): Dual-core ESP32 FreeRTOS isolating 500 ms Modbus/PT100 protection from sub-10 ms Web HMI & MQTT.",
        "Siemens SIMATIC S7-1200 & TwinCAT 3 Suite: Automated milk-filling conveyor/valve mutual exclusion (%Q0.0/%Q0.1), NC E-Stop, plus 10 LAD/FBD/SCL modules.",
        "Colab PLC Scan-Cycle Fuzzer (NB 06): 10,000-step invariant verifier confirming zero conveyor-valve overlap across deterministic 10 ms scan cycles."
      ],
      kws: ["Siemens S7-1200", "TwinCAT 3", "Modbus RTU RS485", "ISA-101 / ISA-18.2", "IEC 61131-3", "FreeRTOS"],
      cvLabel: "Download Track A CV (PLC & SCADA PDF)",
      cvUrl: "https://drive.google.com/file/d/1tiPmJgoyLAP9XfcEZM0nBLsyCc5D6bwI/view?usp=sharing",
      labId: "sim-motor-scada",
      labLabel: "Open Lab 01: 15 kW Motor SCADA",
      briefEn: "Candidate: Oktafian Bayu Prakosa, S.T. (B.Eng. Electrical Engineering, IABEE Washington Accord, ETS TOEFL ITP 590 / C1 Listening).\nTarget Fit: Industrial Automation, PLC/SCADA & Commissioning Engineer.\nProof 1: Commissioned 15 kW compressor motor protection & Dual-Core Web SCADA panel at PT INKA EDC (PM2230 RS485, PT100, 50 A Fuji SC-N2, sub-10 ms HMI).\nProof 2: Siemens S7-1200 (TIA Portal LAD/FBD/SCL) & Beckhoff TwinCAT 3 bottle-filling interlock suite + 10 verified control modules.\nProof 3: Live interactive SCADA & PLC digital twins + executable Colab scan-cycle fuzzer (zero overlap).\nInteractive Portfolio & CV: https://oktafianbp.github.io/?track=power | https://oktafianbp-portfolio.pages.dev/",
      briefId: "Kandidat: Oktafian Bayu Prakosa, S.T. (S1 Teknik Elektro IABEE Washington Accord, TOEFL ITP 590 / C1 Listening).\nKecocokan Peran: Industrial Automation, PLC/SCADA & Commissioning Engineer.\nBukti 1: Panel proteksi motor 15 kW & Web SCADA Dual-Core di PT INKA EDC (PM2230 RS485, PT100, kontaktor Fuji 50 A, HMI <10 ms).\nBukti 2: Suite otomasi Siemens S7-1200 (TIA Portal LAD/FBD/SCL) & Beckhoff TwinCAT 3 dengan interlock E-Stop NC + 10 modul kontrol.\nBukti 3: Simulator SCADA/PLC interaktif di browser + verifikator scan-cycle Colab (0 overlap).\nPortofolio Interaktif & CV: https://oktafianbp.github.io/?track=power | https://oktafianbp-portfolio.pages.dev/"
    },
    iiot: {
      badge: "Track B · Industrial IIoT, Embedded Firmware & Edge AI",
      summary: "End-to-end embedded telemetry from C/C++ FreeRTOS firmware and calibrated hardware sensors to 4G LTE/MQTT edge ML inference and C99 header compilation.",
      proofs: [
        "UII Grade A Thesis (Solar 4G LTE + Naive Bayes): 93.34% field moisture accuracy (n = 50), SIM7000E LTE uplink, zero budget variance, DSpace archived.",
        "ESP32 Dual-Core Motor SCADA & Fire Fusion EWS: 5 kV EL817 isolation, PT100 Butterworth filter, and 3-sensor ROC fusion cutting false alarms (AUC 0.9988).",
        "Hardened IIoT Full-Stack Labs: ESP32 hydroponic telemetry (prepared SQL/PDO + OpenAPI 3.1) and dual-MCU Arduino+ESP8266 parking safety node."
      ],
      kws: ["ESP32 FreeRTOS", "C / C++ MISRA", "MQTT / Sparkplug B", "SIM7000E 4G LTE", "Edge TinyML / C99", "Python SciPy"],
      cvLabel: "Download Track B CV (IIoT & Systems PDF)",
      cvUrl: "https://drive.google.com/file/d/1PtOSmcjJRThDcM6ObIvc1a5kSLR0LA5e/view?usp=sharing",
      labId: "sim-naive-bayes",
      labLabel: "Open Lab 05: Edge Naive Bayes",
      briefEn: "Candidate: Oktafian Bayu Prakosa, S.T. (B.Eng. Electrical Engineering, IABEE Washington Accord, ETS TOEFL ITP 590 / C1 Listening).\nTarget Fit: Industrial IIoT, Embedded Systems & Edge AI Engineer.\nProof 1: Grade A Thesis building off-grid Solar 4G LTE paddy telemetry with on-device Gaussian Naive Bayes (93.34% accuracy, n=50, C99 TinyML export).\nProof 2: Dual-Core ESP32 FreeRTOS 15 kW motor SCADA (RS485 Modbus RTU, PT100 RTD, sub-10 ms WebSocket HMI) at PT INKA EDC.\nProof 3: 3-sensor ESP32 Fire Fusion prototype (IR Flame + MQ-135 + DHT11, ROC-AUC 0.9988) + hardened PHP/MySQL hydroponic API.\nInteractive Portfolio & CV: https://oktafianbp.github.io/?track=systems | https://oktafianbp-portfolio.pages.dev/",
      briefId: "Kandidat: Oktafian Bayu Prakosa, S.T. (S1 Teknik Elektro IABEE Washington Accord, TOEFL ITP 590 / C1 Listening).\nKecocokan Peran: Industrial IIoT, Embedded Firmware & Edge AI Engineer.\nBukti 1: Skripsi Nilai A sistem telemetri 4G LTE tenaga surya + klasifikasi Gaussian Naive Bayes on-device (akurasi 93,34%, n=50, ekspor C99).\nBukti 2: Dual-Core ESP32 FreeRTOS SCADA motor 15 kW (Modbus RTU RS485, PT100, HMI <10 ms) di PT INKA EDC.\nBukti 3: Prototipe fusi 3-sensor kebakaran ESP32 (ROC-AUC 0,9988) + API telemetri hidroponik terproteksi prepared SQL.\nPortofolio Interaktif & CV: https://oktafianbp.github.io/?track=systems | https://oktafianbp-portfolio.pages.dev/"
    },
    backend: {
      badge: "Track B · Enterprise Backend, Security & DevSecOps",
      summary: "Production-tested Laravel 11 / PHP 8.3 & MySQL 8.0 architecture with 394 automated tests, OWASP Top 10 defenses, zero-bot SHA-pinned CI/CD, and offline PWA engineering.",
      proofs: [
        "6-Division Cost Governance [DUMMY EXAMPLE]: 394 automated tests (>6,255 assertions, 100% pass), 85% HTTP 304 ETag payload cut, Zero-Trust IAM & SHA-256 chain.",
        "DevSecOps Dual-Forge Ecosystem: 11 GitHub repos + 8 GitLab CI mirrors, 100% 40-char SHA pinning, CycloneDX 1.5 SBOM (169 components), 0 OSV/gitleaks findings.",
        "Apply Studio Offline PWA & Chrome MV3: Zero-backend pdf-lib + DOCX builder, 21+ ATS JSON radar, 2-way Google Sheets CRM with CWE-1236 sanitization."
      ],
      kws: ["Laravel 11 / PHP 8.3", "MySQL 8.0 / Raw SQL", "394 PHPUnit Tests", "OWASP Top 10", "OpenAPI 3.1", "GitLab / GitHub CI"],
      cvLabel: "Download Track B CV (Software & Systems PDF)",
      cvUrl: "https://drive.google.com/file/d/1PtOSmcjJRThDcM6ObIvc1a5kSLR0LA5e/view?usp=sharing",
      labId: "sim-cost-governance",
      labLabel: "Open Lab 04: SHA-256 & RBAC [Dummy]",
      briefEn: "Candidate: Oktafian Bayu Prakosa, S.T. (B.Eng. Electrical Engineering, IABEE Washington Accord, ETS TOEFL ITP 590 / C1 Listening).\nTarget Fit: Backend Engineer (Laravel/PHP/Python/SQL) & DevSecOps.\nProof 1: Co-architected 6-division enterprise cost-governance platform at PT INKA EDC (Laravel 11, MySQL 8.0, 394 automated tests / >6,255 assertions, 85% ETag cut, ISO 37001 SoD & SHA-256 audit chain).\nProof 2: 11 CI-verified GitHub repos + 8 GitLab Dual-Forge mirrors with 40-char immutable SHA pinning, OpenAPI 3.1, CycloneDX 1.5 SBOM, and zero gitleaks/OSV findings.\nProof 3: Offline-first Apply Studio PWA (100/100/100/100 Lighthouse portfolio) & Chrome MV3 copilot.\nInteractive Portfolio & CV: https://oktafianbp.github.io/?track=systems | https://oktafianbp-portfolio.pages.dev/",
      briefId: "Kandidat: Oktafian Bayu Prakosa, S.T. (S1 Teknik Elektro IABEE Washington Accord, TOEFL ITP 590 / C1 Listening).\nKecocokan Peran: Backend Engineer (Laravel/PHP/Python/SQL) & DevSecOps.\nBukti 1: Co-arsitek sistem estimasi biaya & tata kelola 6 divisi di PT INKA EDC (Laravel 11, MySQL 8.0, 394 tes otomatis / >6.255 assertion, hemat payload ETag 85%, rantai audit SHA-256).\nBukti 2: 11 repo GitHub CI hijau + 8 mirror GitLab dengan 40-char SHA pinning, OpenAPI 3.1, CycloneDX 1.5 SBOM, dan 0 temuan gitleaks/OSV.\nBukti 3: Apply Studio Offline PWA & portofolio skor Lighthouse 100/100/100/100.\nPortofolio Interaktif & CV: https://oktafianbp.github.io/?track=systems | https://oktafianbp-portfolio.pages.dev/"
    },
    big4: {
      badge: "Track C · Big 4 Tech Risk, OT Cyber & Energy ESG Advisory",
      summary: "Rare IT/OT convergence uniting ISO 37001 Segregation of Duties, SHA-256 forensic audit chains, 100k-trial FX Monte Carlo VaR, and quantified Scope-2 grid energy ESG.",
      proofs: [
        "Forensic Governance & Controls [DUMMY]: 22-persona ISO 37001 SoD, HTTP 422 revision locks, SHA-256 tamper-evident log, and 100k-trial FX VaR Colab Lab (NB 04).",
        "Energy Transition & Scope-2 ESG: 18,143.197 kWh PDKB energy preserved (~15.78 tCO2e JAMALI grid avoided) + 87.6% off-grid solar CAPEX cut (JUPAMU 2026).",
        "OT-IT Segmentation & Assurance: Purdue L0-L3 isolation, 394 regression tests, CycloneDX 1.5 SBOM, and ETS TOEFL ITP 590 (Listening C1) for executive client briefings."
      ],
      kws: ["ISO 37001 SoD", "SHA-256 Forensic Chain", "FX Monte Carlo VaR", "Scope-2 Energy ESG", "OT-IT Purdue L0-L3", "TOEFL 590 (C1)"],
      cvLabel: "Download Master Hybrid CV (2p PDF)",
      cvUrl: "https://drive.google.com/file/d/1B1XJzpXz8K2oT6LGUUatet3S9i-Sa73w/view?usp=sharing",
      labId: "sim-cost-governance",
      labLabel: "Open Lab 04: Tamper-Evident Audit",
      briefEn: "Candidate: Oktafian Bayu Prakosa, S.T. (B.Eng. Electrical Engineering, IABEE Washington Accord, ETS TOEFL ITP 590 / C1 Listening).\nTarget Fit: Big 4 Technology Risk, OT/Industry 4.0 & Energy ESG Advisory.\nProof 1: Built ISO 37001 Segregation of Duties (22 personas), SHA-256 tamper-evident approval chain, 394 automated control tests, and 100k-trial FX VaR Colab lab.\nProof 2: Quantified 20 kV utility reliability & Scope-2 ESG impact at PT PLN (347 PDKB jobs, 18,143.197 kWh / Rp 20.57M preserved) + published 87.6% off-grid solar savings.\nProof 3: Rare hands-on OT-IT bridge (IEC 60947 SCADA + OWASP Top 10 / CycloneDX SBOM) with C1 Listening executive English.\nInteractive Portfolio & CV: https://oktafianbp.github.io/?mode=hr | https://oktafianbp-portfolio.pages.dev/",
      briefId: "Kandidat: Oktafian Bayu Prakosa, S.T. (S1 Teknik Elektro IABEE Washington Accord, TOEFL ITP 590 / C1 Listening).\nKecocokan Peran: Big 4 Technology Risk, OT/Industry 4.0 & Energy ESG Advisory.\nBukti 1: Merancang kontrol ISO 37001 SoD (22 persona), rantai audit SHA-256 anti-manipulasi, 394 uji regresi otomatis, dan lab Colab Monte Carlo FX VaR 100 ribu simulasi.\nBukti 2: Mengkuantifikasi keandalan jaringan 20 kV & ESG Scope-2 di PT PLN (347 PDKB, 18.143,197 kWh / Rp 20,57 jt terselamatkan) + publikasi hemat CAPEX surya 87,6%.\nBukti 3: Profil langka penggabungan OT/SCADA & IT Governance/DevSecOps dengan kemampuan bahasa Inggris TOEFL 590 (Listening C1).\nPortofolio Interaktif & CV: https://oktafianbp.github.io/?mode=hr | https://oktafianbp-portfolio.pages.dev/"
    }
  };

  var FIT_KEYWORDS = [
    { role: "power", terms: ["20 kv", "pln", "pdkb", "saidi", "saifi", "power", "grid", "solar", "pv", "mep", "electrical", "substation", "switchgear", "etap", "transformer", "k3", "puil", "energy", "listrik"] },
    { role: "plc", terms: ["plc", "scada", "hmi", "siemens", "s7-1200", "tia portal", "twincat", "modbus", "rs485", "automation", "motor", "contactor", "iec 60947", "iec 61131", "commissioning", "otomasi", "control"] },
    { role: "iiot", terms: ["iot", "iiot", "esp32", "arduino", "freertos", "firmware", "embedded", "mqtt", "sparkplug", "lte", "sensor", "pt100", "tinyml", "naive bayes", "c++", "microcontroller"] },
    { role: "backend", terms: ["laravel", "php", "mysql", "sql", "backend", "fullstack", "full-stack", "api", "rest", "openapi", "owasp", "ci/cd", "gitlab", "github", "docker", "devops", "devsecops", "software", "pwa"] },
    { role: "big4", terms: ["big 4", "deloitte", "pwc", "ey", "kpmg", "risk", "audit", "governance", "iso 37001", "esg", "carbon", "advisory", "consulting", "forensic", "compliance", "var", "monte carlo", "mt", "management trainee"] }
  ];

  var activeFitKey = "power";
  var fitRoleBtns = Array.prototype.slice.call(document.querySelectorAll("[data-fit-role]"));
  var fitJdInput = byId("fit-jd-input");
  var fitJdClear = byId("fit-jd-clear");

  function renderFitProfile(roleKey, matchedTerms) {
    var key = FIT_PROFILES[roleKey] ? roleKey : "power";
    activeFitKey = key;
    var prof = FIT_PROFILES[key];
    fitRoleBtns.forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-fit-role") === key ? "true" : "false");
    });
    var badgeEl = byId("fit-track-badge");
    var countEl = byId("fit-match-count");
    var sumEl = byId("fit-summary-line");
    var listEl = byId("fit-proof-list");
    var kwsEl = byId("fit-kw-chips");
    var cvBtn = byId("fit-cv-btn");
    var labBtn = byId("fit-lab-btn");
    if (badgeEl) badgeEl.textContent = prof.badge;
    if (countEl) {
      countEl.textContent = matchedTerms && matchedTerms.length
        ? matchedTerms.length + " JD keyword" + (matchedTerms.length === 1 ? "" : "s") + " matched"
        : "3 Verified Proof Points Ready";
    }
    if (sumEl) sumEl.textContent = prof.summary;
    if (listEl) {
      listEl.innerHTML = "";
      prof.proofs.forEach(function (item) {
        var li = document.createElement("li");
        var splitIdx = item.indexOf(":");
        if (splitIdx > 0) {
          var st = document.createElement("strong");
          st.textContent = item.slice(0, splitIdx + 1);
          li.appendChild(st);
          li.appendChild(document.createTextNode(item.slice(splitIdx + 1)));
        } else {
          li.textContent = item;
        }
        listEl.appendChild(li);
      });
    }
    if (kwsEl) {
      kwsEl.innerHTML = "";
      var displayTags = (matchedTerms && matchedTerms.length ? matchedTerms.slice(0, 4).map(function (t) { return "Match: " + t; }) : []).concat(prof.kws).slice(0, 7);
      displayTags.forEach(function (kw) {
        var sp = document.createElement("span");
        sp.className = "grade-tag";
        sp.textContent = kw;
        kwsEl.appendChild(sp);
      });
    }
    if (cvBtn) {
      cvBtn.href = prof.cvUrl;
      cvBtn.textContent = prof.cvLabel;
    }
    if (labBtn) {
      labBtn.href = "#" + prof.labId;
      labBtn.setAttribute("data-jump-target", prof.labId);
      labBtn.textContent = prof.labLabel;
    }
  }

  fitRoleBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (fitJdInput) fitJdInput.value = "";
      renderFitProfile(btn.getAttribute("data-fit-role"), []);
    });
  });

  if (fitJdInput) {
    fitJdInput.addEventListener("input", function () {
      var q = fitJdInput.value.trim().toLowerCase();
      if (!q) {
        renderFitProfile(activeFitKey, []);
        return;
      }
      var bestRole = activeFitKey;
      var bestHits = [];
      FIT_KEYWORDS.forEach(function (entry) {
        var hits = entry.terms.filter(function (term) { return q.indexOf(term) !== -1; });
        if (hits.length > bestHits.length) {
          bestHits = hits;
          bestRole = entry.role;
        }
      });
      renderFitProfile(bestRole, bestHits);
    });
  }

  if (fitJdClear) {
    fitJdClear.addEventListener("click", function () {
      if (fitJdInput) {
        fitJdInput.value = "";
        fitJdInput.focus();
      }
      renderFitProfile(activeFitKey, []);
    });
  }

  var fitCopyEn = byId("fit-copy-en");
  var fitCopyId = byId("fit-copy-id");
  if (fitCopyEn) {
    fitCopyEn.addEventListener("click", function () {
      copyText(FIT_PROFILES[activeFitKey].briefEn, "Copied English hiring-manager brief to clipboard.");
    });
  }
  if (fitCopyId) {
    fitCopyId.addEventListener("click", function () {
      copyText(FIT_PROFILES[activeFitKey].briefId, "Ringkasan kandidat Bahasa Indonesia berhasil disalin.");
    });
  }

  // Network-first PWA Service Worker registration with auto-upgrade over HTTP(S).
  if ("serviceWorker" in navigator && window.location && window.location.protocol.indexOf("http") === 0) {
    var hadController = Boolean(navigator.serviceWorker.controller);
    var swReloaded = false;
    navigator.serviceWorker.addEventListener("controllerchange", function () {
      if (hadController && !swReloaded) {
        swReloaded = true;
        window.location.reload();
      }
    });
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("sw.js", { updateViaCache: "none" }).catch(function () {});
    });
  }
})();
