/* Oktafian Bayu Prakosa v13.0 "Oktafian Industrial OS" - 60s Audio Brief, Geo-Framing & Grill-Me Technical Panel */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };

  /* 1. Geo-Smart Edge Framing Pill (Cloudflare request.cf.country) */
  var geoPill = byId("geo-framing-pill");
  if (geoPill) {
    var apiBase = (window.location && window.location.hostname.indexOf(".pages.dev") !== -1)
      ? ""
      : "https://oktafianbp-portfolio.pages.dev";
    fetch(apiBase + "/api/edge-telemetry")
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.geo_framing) return;
        var isId = document.documentElement.lang === "id";
        geoPill.textContent = (d.colo ? "CF " + d.colo + " · " : "") + (isId ? d.geo_framing.badge_id : d.geo_framing.badge_en);
      })
      .catch(function () { /* keep static fallback */ });
  }

  /* 2. 60-Second Dual-Language Audio Executive Brief Player (Mute-by-Default + Synced Transcript) */
  var BRIEF_SCRIPTS = {
    "power-en": [
      "00-12s: Oktafian Bayu Prakosa, S.T. is an IABEE Washington Accord Electrical Engineer focused on power protection and PLC/SCADA.",
      "12-26s: At PT PLN UP3 Surakarta, he assisted energized 20 kV PDKB fieldwork with zero K3 incidents across 347 jobs saving 18,143.2 kWh.",
      "26-42s: At PT INKA EDC, he commissioned a 15 kW compressor SCADA panel (300/5 A CTs, 29.49 A trip, 7.0 s DOL debounce, < 10 ms FreeRTOS HMI).",
      "42-60s: Paired with Siemens S7-1200 NC E-Stop interlocks and ETS TOEFL 590 (Listening C1), open /scada/ or /plc-studio/ to inspect live.",
    ],
    "power-id": [
      "00-12d: Oktafian Bayu Prakosa, S.T., lulusan Teknik Elektro UII terakreditasi IABEE Washington Accord, spesialis proteksi daya dan PLC/SCADA.",
      "12-26d: Di PT PLN UP3 Surakarta, mendampingi inspeksi jaringan 20 kV bertegangan tanpa insiden K3 (347 proyek PDKB, 18.143,2 kWh terselamatkan).",
      "26-42d: Di PT INKA EDC, membangun panel SCADA motor 15 kW dengan CT 300/5 A, trip >= 29,49 A, debounce DOL 7,0 detik, dan FreeRTOS < 10 ms.",
      "42-60d: Terverifikasi interlock PLC S7-1200 E-Stop NC dan TOEFL ITP 590 (Listening C1). Uji langsung melalui aplikasi /scada/ dan /plc-studio/.",
    ],
    "systems-en": [
      "00-12s: On the OT-IT and Enterprise Software track, Oktafian combines ESP32 FreeRTOS firmware, TinyML, and audited Laravel 11 backends.",
      "12-26s: At PT INKA EDC, he co-architected a 6-division cost governance API with ISO 37001 SoD (22 personas), SHA-256 chains, and -85% ETag 304 cuts.",
      "26-42s: Clean-room patterns are validated by 394 tests (>6,255 assertions), HTTP 409 OCC locks, CycloneDX 1.6 SBOM (0 CVEs), and 11 Edge APIs.",
      "42-60s: Defended his UII Solar 4G LTE + Gaussian Naive Bayes thesis at 93.34% field accuracy (n=50). Explore /api-docs/ or POST /api/mcp.",
    ],
    "systems-id": [
      "00-12d: Pada jalur OT-IT dan Perangkat Lunak Enterprise, Oktafian memadukan firmware ESP32 FreeRTOS, TinyML, dan backend Laravel 11 teraudit.",
      "12-26d: Di PT INKA EDC, merancang platform biaya 6 divisi berbasis ISO 37001 SoD (22 peran), rantai audit SHA-256, dan efisiensi ETag 304 sebesar 85%.",
      "26-42d: Pola clean-room divalidasi 394 tes otomatis (>6.255 asersi), kunci HTTP 409/422, CycloneDX 1.6 SBOM (0 CVE), serta server Remote MCP.",
      "42-60d: Skripsi UII Solar 4G LTE + Gaussian Naive Bayes mencapai akurasi 93,34% (n=50). Buka /api-docs/ untuk mencoba seluruh endpoint secara langsung.",
    ],
  };

  var audioTrack = "power";
  var audioLang = "en";
  var audioCueIdx = 0;
  var audioTimer = null;
  var audioPlaying = false;

  function renderAudioCues() {
    var box = byId("audio-transcript-box");
    if (!box) return;
    var key = audioTrack + "-" + audioLang;
    var lines = BRIEF_SCRIPTS[key] || BRIEF_SCRIPTS["power-en"];
    box.innerHTML = "";
    lines.forEach(function (txt, idx) {
      var sp = document.createElement("span");
      sp.className = "audio-cue-line" + (idx === audioCueIdx ? " is-active" : "");
      sp.textContent = txt;
      box.appendChild(sp);
    });
    var bars = document.querySelectorAll("#audio-wave-svg rect");
    bars.forEach(function (r, bi) {
      var activeBar = bi < Math.round(((audioCueIdx + 1) / lines.length) * bars.length);
      r.setAttribute("fill", activeBar ? "#5EEAD4" : "#334155");
    });
  }

  function stopBrief() {
    audioPlaying = false;
    if (audioTimer) { window.clearInterval(audioTimer); audioTimer = null; }
    if (window.speechSynthesis && typeof window.speechSynthesis.cancel === "function") {
      try { window.speechSynthesis.cancel(); } catch (_e) { /* noop */ }
    }
    var playBtn = byId("audio-play-btn");
    if (playBtn) {
      playBtn.setAttribute("aria-pressed", "false");
      playBtn.textContent = "Play 60s Brief";
    }
  }

  function startBrief() {
    stopBrief();
    audioPlaying = true;
    var playBtn = byId("audio-play-btn");
    if (playBtn) {
      playBtn.setAttribute("aria-pressed", "true");
      playBtn.textContent = "Pause Brief";
    }
    var key = audioTrack + "-" + audioLang;
    var lines = BRIEF_SCRIPTS[key] || BRIEF_SCRIPTS["power-en"];
    renderAudioCues();
    if (window.speechSynthesis && typeof window.SpeechSynthesisUtterance === "function") {
      try {
        var u = new window.SpeechSynthesisUtterance(lines.join(" "));
        u.lang = audioLang === "id" ? "id-ID" : "en-US";
        u.rate = 1.02;
        window.speechSynthesis.speak(u);
      } catch (_e) { /* timed transcript continues cleanly */ }
    }
    audioTimer = window.setInterval(function () {
      audioCueIdx = (audioCueIdx + 1) % lines.length;
      renderAudioCues();
      if (audioCueIdx === 0 && !audioPlaying) stopBrief();
    }, 3800);
  }

  if (byId("audio-play-btn")) {
    byId("audio-play-btn").addEventListener("click", function () {
      if (audioPlaying) stopBrief();
      else startBrief();
    });
    document.querySelectorAll("[data-audio-track]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        document.querySelectorAll("[data-audio-track]").forEach(function (b) { b.classList.remove("is-active"); });
        btn.classList.add("is-active");
        audioTrack = btn.getAttribute("data-audio-track") || "power";
        audioCueIdx = 0;
        if (audioPlaying) startBrief(); else renderAudioCues();
      });
    });
    document.querySelectorAll("[data-audio-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        document.querySelectorAll("[data-audio-lang]").forEach(function (b) { b.classList.remove("is-active"); });
        btn.classList.add("is-active");
        audioLang = btn.getAttribute("data-audio-lang") || "en";
        audioCueIdx = 0;
        if (audioPlaying) startBrief(); else renderAudioCues();
      });
    });
    if (byId("audio-wave-svg")) {
      byId("audio-wave-svg").addEventListener("click", function (e) {
        var rect = this.getBoundingClientRect();
        var ratio = Math.max(0, Math.min(0.99, (e.clientX - rect.left) / (rect.width || 1)));
        audioCueIdx = Math.floor(ratio * 4);
        renderAudioCues();
      });
    }
    renderAudioCues();
  }

  /* 3. Ask Dialog Mode Switcher: Ask Verified Dossier vs Grill Me (Panel Interview) */
  var GRILL_BANK = {
    pln: [
      {
        q: "How do you prove PDKB live-line fieldwork prevented real losses without inflating incomplete baseline rows?",
        a: "Out of the PT PLN UP3 Surakarta management-approved dataset covering 347 PDKB jobs across ~908k customers, incomplete historical feeder outage rows were explicitly quarantined from baseline math. Confirmed results remain 18,143.197 kWh saved, Rp 20.57M tariff revenue preserved, >55% SAIDI reduction, and 0 K3 incidents during PEPARNAS XVII standby.",
        trap: "Follow-up Check: Compare IEEE 1366 E_safe = sqrt(3)*V*I*cos(phi)*t directly in the /twin/ Scene A calculator.",
        href: "twin/",
      },
      {
        q: "Why choose LiFePO4 600 Wp off-grid lighting in Gunung Kidul instead of extending 220 VAC overhead lines?",
        a: "Grid extension to scattered RTH poles cost Rp 2,036,000/unit vs Rp 253,000/unit off-grid LiFePO4 (87.6% CAPEX cut, JUPAMU DOI 10.66031/jupamu.v1i3.297), delivering 20-36 hr reserve over 11-12 hr/night LDR control.",
        trap: "Follow-up Check: Inspect the JUPAMU time-of-day dispatch curve in Lab 01.",
        href: "labs/01-pln-20kv-pdkb-solar-lcoe/",
      },
    ],
    automation: [
      {
        q: "Why did you replace 50/5 A CTs with 300/5 A on a 15 kW motor, and how do you avoid nuisance DOL trips?",
        a: "Nominal steady-state current is 25.64 A, but Direct-On-Line startup pulls 6x-7x inrush (~180 A), saturating 50/5 A CTs. Using 300/5 A Class 0.5 CTs preserves linearity paired with a 7.0 s startup debounce before sustained trip >= 29.49 A (115% In) latched to NVS.",
        trap: "Follow-up Check: Inject Locked Rotor vs DOL Start inside /scada/ Control Room.",
        href: "scada/",
      },
      {
        q: "How does your S7-1200 bottling PLC stay safe if an emergency-stop conductor snaps in the field?",
        a: "ADR-0003 wires %I0.1 E-Stop as Normally Closed (NC) on Rung 0 so wire breakage de-energizes actuators immediately, while Conveyor %Q0.0 and Fill Valve %Q0.1 carry mutual exclusion contacts (0 overlaps in 10,000 scans).",
        trap: "Follow-up Check: Toggle %I0.1 OFF in /plc-studio/ Step-by-Step Ladder Debugger.",
        href: "plc-studio/",
      },
    ],
    backend: [
      {
        q: "What stops a privileged user from mutating an already-approved quotation row directly in SQL?",
        a: "Every approval state transition computes SHA-256(prev_hash || canonical_payload || actor_role || utc_ts) verified in O(1) memory, backed by ISO 37001 Segregation of Duties across 22 personas, InnoDB lockForUpdate() rejecting 63/64 race conflicts with HTTP 409, HTTP 422 immutability locks, and 394 automated tests.",
        trap: "Follow-up Check: Tamper one row inside Lab 04 Web Crypto SHA-256 Verifier.",
        href: "labs/04-cost-governance-var-sha256/",
      },
      {
        q: "Why build a stateless MCP server + OpenAPI 3.1 + CycloneDX 1.6 SBOM into a candidate portfolio?",
        a: "It lets technical leads and AI tools verify facts deterministically (0% hallucination, 178 SBOM components with 0 CVEs) in /api-docs/ and POST /api/mcp rather than trusting unverified PDF buzzwords.",
        trap: "Follow-up Check: Run live tools/list in /api-docs/ or inspect /design-system/#sbom.",
        href: "api-docs/",
      },
    ],
    hrbp: [
      {
        q: "How can an MNC team be confident in Oktafian's engineering accreditation, English, and availability?",
        a: "B.Eng. Electrical Engineering from Universitas Islam Indonesia is BAN-PT Unggul & IABEE accredited (Full Signatory Washington Accord), backed by Official ETS TOEFL ITP 590 Silver (Cert. 1507638, Listening 63/68 C1), immediate full-time availability from Madiun, and proven zero-incident K3 shift standby.",
        trap: "Follow-up Check: Open 7 External Proof Anchors or Recruiter 10s Brief.",
        href: "index.html#role-matcher",
      },
    ],
  };

  function renderGrillQuestion(persona) {
    var out = byId("grill-out");
    if (!out) return;
    var root = (document.body && document.body.getAttribute("data-root")) || "";
    var list = GRILL_BANK[persona] || GRILL_BANK.pln;
    out.innerHTML = "";
    list.forEach(function (item) {
      var card = document.createElement("div");
      card.className = "ask-msg";
      var qh = document.createElement("strong");
      qh.textContent = "Panel Question: " + item.q;
      var ap = document.createElement("p");
      ap.style.margin = "6px 0";
      ap.textContent = "Verified Defense: " + item.a;
      var tr = document.createElement("p");
      tr.className = "coursework-note";
      tr.style.margin = "4px 0 8px";
      tr.textContent = item.trap;
      var lnk = document.createElement("a");
      lnk.className = "ask-cite-link";
      lnk.href = root + item.href;
      lnk.textContent = "Inspect Live Proof ->";
      card.appendChild(qh);
      card.appendChild(ap);
      card.appendChild(tr);
      card.appendChild(lnk);
      out.appendChild(card);
    });
  }

  var btnQaMode = byId("ask-mode-qa");
  var btnGrillMode = byId("ask-mode-grill");
  var grillBox = byId("grill-panel-box");
  var qaChips = byId("ask-quick-chips");
  var qaThread = byId("ask-thread");
  var qaForm = byId("ask-form");

  if (btnQaMode && btnGrillMode && grillBox) {
    btnQaMode.addEventListener("click", function () {
      btnQaMode.classList.add("is-active");
      btnQaMode.setAttribute("aria-selected", "true");
      btnGrillMode.classList.remove("is-active");
      btnGrillMode.setAttribute("aria-selected", "false");
      grillBox.hidden = true;
      if (qaChips) qaChips.hidden = false;
      if (qaThread) qaThread.hidden = false;
      if (qaForm) qaForm.hidden = false;
    });
    btnGrillMode.addEventListener("click", function () {
      btnGrillMode.classList.add("is-active");
      btnGrillMode.setAttribute("aria-selected", "true");
      btnQaMode.classList.remove("is-active");
      btnQaMode.setAttribute("aria-selected", "false");
      grillBox.hidden = false;
      if (qaChips) qaChips.hidden = true;
      if (qaThread) qaThread.hidden = true;
      if (qaForm) qaForm.hidden = true;
      renderGrillQuestion((byId("grill-persona-select") && byId("grill-persona-select").value) || "pln");
    });
    if (byId("grill-persona-select")) {
      byId("grill-persona-select").addEventListener("change", function () {
        renderGrillQuestion(this.value);
      });
    }
  }
})();
