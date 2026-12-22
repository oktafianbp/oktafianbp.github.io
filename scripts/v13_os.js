/* Oktafian Bayu Prakosa - 60s Bilingual Executive Audio Brief Controller */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };

  /* 1. Compact Optional 60s Audio Toggle */
  var audioExpandBtn = byId("audio-expand-btn");
  var audioBriefBar = byId("audio-brief-bar");
  if (audioExpandBtn && audioBriefBar) {
    audioExpandBtn.addEventListener("click", function () {
      var willOpen = audioBriefBar.hidden;
      audioBriefBar.hidden = !willOpen;
      audioExpandBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
    });
  }

  /* 2. 60-Second Dual-Language Audio Executive Brief Player (Mute-by-Default + Synced Transcript) */
  var BRIEF_SCRIPTS = {
    "power-en": [
      "00-12s: Oktafian Bayu Prakosa, S.T. is an IABEE Washington Accord Electrical Engineer focused on power protection and PLC/SCADA.",
      "12-26s: At PT PLN (Persero), he assisted energized 20 kV PDKB fieldwork with zero HSE/K3 incidents (Window A: -53.4% SAIDI, -68.4% SAIFI).",
      "26-42s: At PT INKA (Persero), he wired and bench-tested a 15 kW motor SCADA panel (300/5 A CTs, custom 7.0 s debounce, 500 ms Core 1 guard, 10 ms Core 0 HMI).",
      "42-60s: Paired with Siemens S7-1200 NC E-Stop interlocks and ETS TOEFL 590 (Listening C1), open /scada/ or /plc-studio/ to inspect live.",
    ],
    "power-id": [
      "00-12d: Oktafian Bayu Prakosa, S.T., lulusan Teknik Elektro UII terakreditasi IABEE Washington Accord, spesialis proteksi daya dan PLC/SCADA.",
      "12-26d: Di PT PLN (Persero), mendampingi inspeksi jaringan 20 kV bertegangan tanpa insiden HSE/K3 (Jendela A: SAIDI -53,4%, SAIFI -68,4%).",
      "26-42d: Di PT INKA (Persero), merakit dan menguji bangku panel SCADA motor 15 kW (CT 300/5 A, tunda 7,0 dtk, Core 1 500 ms, HMI Core 0 10 ms).",
      "42-60d: Terverifikasi interlock PLC S7-1200 E-Stop NC dan TOEFL ITP 590 (Listening C1). Uji langsung melalui aplikasi /scada/ dan /plc-studio/.",
    ],
    "systems-en": [
      "00-12s: On the OT-IT and Enterprise Software track, Oktafian combines ESP32 FreeRTOS firmware, TinyML, and audited Laravel 11 backends.",
      "12-26s: At PT INKA (Persero), he co-architected a multi-division cost governance API with RBAC Segregation of Duties, SHA-256 chains, and -85% ETag 304 cuts.",
      "26-42s: Audited enterprise patterns are validated by 394 tests (> 6,255 assertions), HTTP 409 OCC locks, CycloneDX 1.6 SBOM (0 CVEs), and 13 Edge APIs.",
      "42-60s: Defended his UII Solar 4G LTE + Gaussian Naive Bayes thesis at 93.34% field accuracy (n=50). Explore /api-docs/ or POST /api/mcp.",
    ],
    "systems-id": [
      "00-12d: Pada jalur OT-IT dan Perangkat Lunak Enterprise, Oktafian memadukan firmware ESP32 FreeRTOS, TinyML, dan backend Laravel 11 teraudit.",
      "12-26d: Di PT INKA (Persero), merancang platform biaya multi-divisi berbasis RBAC Segregation of Duties, rantai audit SHA-256, dan efisiensi ETag 304 sebesar 85%.",
      "26-42d: Pola enterprise teraudit divalidasi 394 tes otomatis (> 6.255 asersi), kunci HTTP 409/422, CycloneDX 1.6 SBOM (0 CVE), serta server Remote MCP.",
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
      playBtn.textContent = document.documentElement.lang === "id" ? "Putar Ringkasan 60d" : "Play 60s Brief";
    }
  }

  function startBrief() {
    stopBrief();
    audioPlaying = true;
    var playBtn = byId("audio-play-btn");
    if (playBtn) {
      playBtn.setAttribute("aria-pressed", "true");
      playBtn.textContent = document.documentElement.lang === "id" ? "Jeda Ringkasan" : "Pause Brief";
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
    try {
      var spAudio = new URLSearchParams(window.location.search || "");
      var qAudioTrack = (spAudio.get("track") || "").toLowerCase();
      if (qAudioTrack === "systems" || qAudioTrack === "software") {
        var sysAudioBtn = document.querySelector('[data-audio-track="systems"], [data-audio-track="software"]');
        if (sysAudioBtn) {
          document.querySelectorAll("[data-audio-track]").forEach(function (b) { b.classList.remove("is-active"); });
          sysAudioBtn.classList.add("is-active");
          audioTrack = sysAudioBtn.getAttribute("data-audio-track") || "systems";
          audioCueIdx = 0;
          renderAudioCues();
        }
      }
    } catch (_e) {}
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
        a: "From the PT PLN (Persero) internship reliability dataset, February lacked a no-PDKB SAIDI baseline so we explicitly locked uniform Window A (Jan + Mar-Jun, 5 complete months): aggregate SAIDI fell 53.4% and SAIFI fell 68.4% with 0 HSE/K3 incidents during PEPARNAS XVII standby. Cumulative kWh and unit count remain qualitative until reconciled against the signed report.",
        trap: "Follow-up Check: Inspect the Window A IEEE 1366 breakdown directly in /twin/ Scene A and Lab 01.",
        href: "twin/",
      },
      {
        q: "What did the RTH Cingkrang community-service solar lighting study measure?",
        a: "As co-author (JUPAMU 1(3), DOI 10.66031/jupamu.v1i3.297), we evaluated six solar-powered LED lighting points at RTH Cingkrang, Gunung Kidul over roughly one week of testing: lamps operated ~11 to 12 h per night and shorter on overcast days. Earlier overstated cost/capacity claims were retired after primary-source audit.",
        trap: "Follow-up Check: Inspect the nighttime LED simulation and primary paper notes in Lab 01.",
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
        a: "Every approval state transition computes SHA-256(prev_hash || canonical_payload || actor_role || utc_ts) verified in O(1) memory, backed by role-based Segregation of Duties (RBAC) across multi-tier roles, InnoDB lockForUpdate() rejecting 63/64 race conflicts with HTTP 409, HTTP 422 immutability locks, and 394 automated tests.",
        trap: "Follow-up Check: Tamper one row inside Lab 04 Web Crypto SHA-256 Verifier.",
        href: "labs/04-cost-governance-var-sha256/",
      },
      {
        q: "Why build a stateless MCP server + OpenAPI 3.1 + CycloneDX 1.6 SBOM into a candidate portfolio?",
        a: "It lets technical leads and AI tools verify facts deterministically (deterministic verification, 32 SBOM components with 0 CVEs) in /api-docs/ and POST /api/mcp rather than trusting unverified PDF buzzwords.",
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
      card.className = "ask-msg ask-msg-agent";
      var isId = document.documentElement.lang === "id";
      var qh = document.createElement("strong");
      qh.textContent = (isId ? "Pertanyaan Panel: " : "Panel Question: ") + item.q;
      var ap = document.createElement("p");
      ap.style.margin = "6px 0";
      ap.textContent = (isId ? "Pembuktian Terverifikasi: " : "Verified Defense: ") + item.a;
      var tr = document.createElement("p");
      tr.className = "coursework-note";
      tr.style.margin = "4px 0 8px";
      tr.textContent = item.trap;
      var lnk = document.createElement("a");
      lnk.className = "ask-cite-link";
      lnk.href = root + item.href;
      lnk.textContent = isId ? "Periksa Bukti Live ->" : "Inspect Live Proof ->";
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

  /* 4. Interactive Animated Role Live Demonstrator (Section 00B) */
  var ROLE_DEMOS = {
    power: {
      kicker: "INTERACTIVE DEMO // 20 KV PDKB LIVE-LINE BYPASS",
      href: "twin/",
      cta: "Open 2.5D Grid Twin ->",
      states: [
        {
          id: "pdkb",
          label: "PDKB Live-Line (Active)",
          badge: "CUSTOMER LOAD ENERGIZED · ZERO OUTAGE",
          tone: "#5EEAD4",
          lineColor: "#5EEAD4",
          kpis: [
            { l: "Window A SAIDI", v: "-53.4% (5 mo)" },
            { l: "Window A SAIFI", v: "-68.4% (5 mo)" },
            { l: "HSE / K3", v: "0 Incidents" },
          ],
          nodes: ["20 kV Feeder", "PDKB Shunt", "Load Energized"],
          flow: "Bypass bridge active: live PMT/LBS maintenance maintaining 20 kV continuity with 0 unplanned outages (Window A: -53.4% SAIDI).",
        },
        {
          id: "outage",
          label: "Conventional Outage",
          badge: "FEEDER DE-ENERGIZED · DOWNTIME LOSS",
          tone: "#F59E0B",
          lineColor: "#F59E0B",
          kpis: [
            { l: "Window A SAIDI", v: "98.75 min/cust" },
            { l: "Window A SAIFI", v: "7.15 freq" },
            { l: "Status", v: "Planned Outage" },
          ],
          nodes: ["20 kV Breaker", "Switch OPEN", "Feeder OFF"],
          flow: "Conventional maintenance forces upstream breaker trip, interrupting critical feeder continuity.",
        },
      ],
    },
    automation: {
      kicker: "INTERACTIVE DEMO // S7-1200 SCAN & FAIL-SAFE INTERLOCK",
      href: "plc-studio/",
      cta: "Open PLC Studio ->",
      states: [
        {
          id: "fill",
          label: "Bottle Arrives (Photoelectric)",
          badge: "SCAN <= 2 MS · 5 S FILL DWELL ACTIVE",
          tone: "#5EEAD4",
          lineColor: "#5EEAD4",
          kpis: [
            { l: "Conveyor Drive", v: "HOLD (OFF)" },
            { l: "Fill Valve (5 s)", v: "OPEN (ON)" },
            { l: "Tank Heater", v: "ON (< 63 \u00b0C)" },
          ],
          nodes: ["NC E-Stop OK", "S7-1200 CPU", "Fill Valve ON"],
          flow: "Photoelectric sensor pauses Conveyor Drive and opens the 5 s Fill Valve inside 1 deterministic scan cycle.",
        },
        {
          id: "estop",
          label: "Break Hardwired NC E-Stop",
          badge: "WIRE-BREAK DETECTED · SAFE HALT LATCHED",
          tone: "#FCA5A5",
          lineColor: "#FCA5A5",
          kpis: [
            { l: "Conveyor Drive", v: "SAFE OFF" },
            { l: "Fill Valve", v: "SAFE OFF" },
            { l: "Fault Beacon", v: "STROBE ON" },
          ],
          nodes: ["NC E-Stop Open", "OB1 Halts All", "Fault Beacon"],
          flow: "Break-to-open hardwired NC E-Stop drops Conveyor Drive and Fill Valve before latch evaluation and latches the fault beacon.",
        },
      ],
    },
    datacenter: {
      kicker: "INTERACTIVE DEMO // DUAL-CORE FREERTOS SCADA BUS",
      href: "scada/",
      cta: "Open Web SCADA ->",
      states: [
        {
          id: "nominal",
          label: "Normal Run (25.64 A)",
          badge: "CORE 1 (500 MS) ISOLATED FROM CORE 0 HMI",
          tone: "#5EEAD4",
          lineColor: "#5EEAD4",
          kpis: [
            { l: "Line Current", v: "25.64 A (I_n)" },
            { l: "PT100 Stator", v: "68.4 \u00b0C < 100.0 \u00b0C" },
            { l: "Web HMI", v: "< 10 ms Push" },
          ],
          nodes: ["PM2230 RS485", "Core 1 Guard", "Core 0 < 10 ms"],
          flow: "300/5 A CTs + 3-wire PT100 poll cleanly every 500 ms on Core 1 while Core 0 serves live SCADA WebSockets.",
        },
        {
          id: "inrush",
          label: "6x DOL Inrush (4.5s)",
          badge: "7.0 S DEBOUNCE HOLD · NO NUISANCE TRIP",
          tone: "#F59E0B",
          lineColor: "#F59E0B",
          kpis: [
            { l: "Startup Peak", v: "153.8 A (4.5 s)" },
            { l: "Timer Guard", v: "4.5 s < 7.0 s" },
            { l: "Fuji SC-N2", v: "40 A AC-3 Closed" },
          ],
          nodes: ["153.8 A Surge", "7.0 s Debounce", "Hold Online"],
          flow: "Class 0.5 CTs avoid saturation during DOL startup; 7.0 s debounce suppresses false trip cleanly.",
        },
        {
          id: "trip",
          label: "31.2 A Trip (>7.0s)",
          badge: "OVERCURRENT >= 29.49 A · NVS FAULT LATCHED",
          tone: "#FCA5A5",
          lineColor: "#FCA5A5",
          kpis: [
            { l: "Sustained Fault", v: "31.2 A >= 29.49 A" },
            { l: "Contactor", v: "OPEN (Tripped)" },
            { l: "Brownout Guard", v: "NVS Latch OK" },
          ],
          nodes: ["EL817 5kV Opto", "Trip Coil OFF", "NVS Locked"],
          flow: "Core 1 opens Fuji SC-N2 40 A AC-3 (Ith 60 A) via 5 kV EL817 optocouplers and commits persistent NVS lockout.",
        },
      ],
    },
    software: {
      kicker: "INTERACTIVE DEMO // HTTP 304 ETAG & 394-TEST PIPELINE",
      href: "api-docs/",
      cta: "Open API Console ->",
      states: [
        {
          id: "etag",
          label: "HTTP 304 ETag (-85%)",
          badge: "CONDITIONAL CACHE HIT · VERIFIED PAYLOAD CUT",
          tone: "#5EEAD4",
          lineColor: "#5EEAD4",
          kpis: [
            { l: "LAN Payload", v: "15% (-85% cut)" },
            { l: "CI Suite", v: "394 Tests 100%" },
            { l: "Assertions", v: "> 6,255 Checks" },
          ],
          nodes: ["Client If-Match", "Laravel 11", "304 Minimal"],
          flow: "Conditional ETag headers trim 85% redundant factory JSON transfers across multi-division estimators.",
        },
        {
          id: "full",
          label: "Uncached 200 JSON",
          badge: "BASELINE FULL PAYLOAD · 100% BODY SIZE",
          tone: "#F59E0B",
          lineColor: "#F59E0B",
          kpis: [
            { l: "LAN Payload", v: "100% Baseline" },
            { l: "Concurrency", v: "HTTP 409 OCC" },
            { l: "Rate Guard", v: "OWASP Top 10" },
          ],
          nodes: ["GET /api/v1", "MySQL 8.0 BOM", "100% JSON"],
          flow: "Full uncached serialization pushes all multi-division BOM + FX tables on initial tender sync.",
        },
      ],
    },
    risk: {
      kicker: "INTERACTIVE DEMO // RBAC governance SHA-256 TAMPER AUDIT CHAIN",
      href: "labs/04-cost-governance-var-sha256/",
      cta: "Open Crypto Lab 04 ->",
      states: [
        {
          id: "valid",
          label: "Verified Chain",
          badge: "ALL 3 APPROVAL BLOCKS HASH-SEALED",
          tone: "#5EEAD4",
          lineColor: "#5EEAD4",
          kpis: [
            { l: "Access Model", v: "Multi-Tier RBAC" },
            { l: "Sign-Off Seal", v: "SHA-256 Valid" },
            { l: "Audit Integrity", v: "0 Mismatches" },
          ],
          nodes: ["#1 Eng BOM OK", "#2 Fin FX OK", "#3 Exec Seal OK"],
          flow: "Sequential SHA-256 chaining binds Engineering BOM, Finance FX VaR, and Executive tender approval.",
        },
        {
          id: "tamper",
          label: "1-Bit Tamper (Blk #2)",
          badge: "HASH MISMATCH DETECTED · SIGN-OFF BLOCKED",
          tone: "#FCA5A5",
          lineColor: "#FCA5A5",
          kpis: [
            { l: "Block #2", v: "Edited +0.01" },
            { l: "Chain Check", v: "FAIL (Broken)" },
            { l: "Guardrail", v: "Sign-Off Denied" },
          ],
          nodes: ["#1 Eng BOM OK", "#2 Tampered!", "#3 REJECTED"],
          flow: "A single-bit change in Logistics/Finance invalidates downstream SHA-256 seal before executive sign-off.",
        },
      ],
    },
  };

  function buildDemoSvg(st) {
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 420 74");
    svg.setAttribute("class", "role-demo-svg");
    svg.setAttribute("aria-hidden", "true");

    [
      { x1: 112, x2: 152 },
      { x1: 268, x2: 308 },
    ].forEach(function (seg) {
      var bg = document.createElementNS(ns, "line");
      bg.setAttribute("x1", String(seg.x1));
      bg.setAttribute("y1", "37");
      bg.setAttribute("x2", String(seg.x2));
      bg.setAttribute("y2", "37");
      bg.setAttribute("stroke", "#2A3744");
      bg.setAttribute("stroke-width", "3");
      svg.appendChild(bg);

      var pulse = document.createElementNS(ns, "line");
      pulse.setAttribute("x1", String(seg.x1));
      pulse.setAttribute("y1", "37");
      pulse.setAttribute("x2", String(seg.x2));
      pulse.setAttribute("y2", "37");
      pulse.setAttribute("stroke", st.lineColor);
      pulse.setAttribute("stroke-width", "2.5");
      pulse.setAttribute("stroke-dasharray", "6 5");
      pulse.setAttribute("class", "role-demo-flow");
      svg.appendChild(pulse);
    });

    st.nodes.forEach(function (label, idx) {
      var x = 8 + idx * 148;
      var g = document.createElementNS(ns, "g");
      var r = document.createElementNS(ns, "rect");
      r.setAttribute("x", String(x));
      r.setAttribute("y", "16");
      r.setAttribute("width", "108");
      r.setAttribute("height", "42");
      r.setAttribute("rx", "6");
      r.setAttribute("fill", "#161C24");
      r.setAttribute("stroke", idx === 2 ? st.lineColor : "#334155");
      r.setAttribute("stroke-width", idx === 2 ? "1.6" : "1.2");
      var t = document.createElementNS(ns, "text");
      t.setAttribute("x", String(x + 54));
      t.setAttribute("y", "41");
      t.setAttribute("text-anchor", "middle");
      t.setAttribute("fill", idx === 2 ? st.tone : "#F3F5F7");
      t.setAttribute("font-size", "10.5");
      t.setAttribute("font-family", "monospace");
      t.setAttribute("font-weight", "700");
      t.textContent = label;
      g.appendChild(r);
      g.appendChild(t);
      svg.appendChild(g);
    });

    return svg;
  }

  function initRoleLiveDemo() {
    var mount = byId("role-live-demo");
    if (!mount) return;
    var root = (document.body && document.body.getAttribute("data-root")) || "";
    var currentRole = "power";
    var currentIdx = 0;

    function render() {
      var cfg = ROLE_DEMOS[currentRole] || ROLE_DEMOS.power;
      var st = cfg.states[currentIdx] || cfg.states[0];
      mount.innerHTML = "";

      var head = document.createElement("div");
      head.className = "role-demo-head";
      var k = document.createElement("span");
      k.className = "role-demo-kicker mono";
      k.textContent = cfg.kicker;
      var b = document.createElement("span");
      b.className = "role-demo-badge mono";
      b.style.color = st.tone;
      b.textContent = st.badge;
      head.appendChild(k);
      head.appendChild(b);

      var controls = document.createElement("div");
      controls.className = "role-demo-controls";
      cfg.states.forEach(function (opt, idx) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "app-btn-dark" + (idx === currentIdx ? " is-active" : "");
        btn.setAttribute("aria-pressed", idx === currentIdx ? "true" : "false");
        btn.setAttribute("data-role-demo-opt", opt.id);
        btn.textContent = opt.label;
        btn.addEventListener("click", function () {
          currentIdx = idx;
          render();
        });
        controls.appendChild(btn);
      });

      var kpis = document.createElement("div");
      kpis.className = "role-demo-kpis";
      st.kpis.forEach(function (kp) {
        var box = document.createElement("div");
        box.className = "role-demo-kpi";
        var lbl = document.createElement("span");
        lbl.className = "mono";
        lbl.textContent = kp.l;
        var val = document.createElement("strong");
        val.className = "mono";
        val.style.color = st.tone;
        val.textContent = kp.v;
        box.appendChild(lbl);
        box.appendChild(val);
        kpis.appendChild(box);
      });

      var foot = document.createElement("div");
      foot.className = "role-demo-foot";
      var txt = document.createElement("p");
      txt.className = "role-demo-desc";
      txt.textContent = st.flow;
      var lnk = document.createElement("a");
      lnk.className = "ask-cite-link";
      lnk.style.color = "#5EEAD4";
      lnk.href = root + cfg.href;
      lnk.textContent = cfg.cta;
      foot.appendChild(txt);
      foot.appendChild(lnk);

      mount.appendChild(head);
      mount.appendChild(controls);
      mount.appendChild(buildDemoSvg(st));
      mount.appendChild(kpis);
      mount.appendChild(foot);
      if (window.OBP_TRANSLATE_TREE) window.OBP_TRANSLATE_TREE(mount);
    }

    Array.prototype.slice.call(document.querySelectorAll("[data-jd-preset]")).forEach(function (btn) {
      btn.addEventListener("click", function () {
        var nextRole = btn.getAttribute("data-jd-preset") || "power";
        if (nextRole !== currentRole) {
          currentRole = nextRole;
          currentIdx = 0;
          render();
        }
      });
    });

    window.addEventListener("obp:langchange", function () {
      render();
    });

    var activePreset = document.querySelector('[data-jd-preset][aria-pressed="true"]');
    if (activePreset) {
      currentRole = activePreset.getAttribute("data-jd-preset") || "power";
    }
    render();
  }

  initRoleLiveDemo();

  window.addEventListener("obp:langchange", function (ev) {
    var nextL = (ev && ev.detail && ev.detail.lang) || document.documentElement.lang || "en";
    audioLang = nextL === "id" ? "id" : "en";
    document.querySelectorAll("[data-audio-lang]").forEach(function (b) {
      b.classList.toggle("is-active", b.getAttribute("data-audio-lang") === audioLang);
    });
    var playBtn = byId("audio-play-btn");
    if (playBtn) {
      playBtn.textContent = audioPlaying
        ? (audioLang === "id" ? "Jeda Ringkasan" : "Pause Brief")
        : (audioLang === "id" ? "Putar Ringkasan 60d" : "Play 60s Brief");
    }
    renderAudioCues();
    var grillOut = byId("grill-out");
    if (grillOut && byId("grill-panel-box") && !byId("grill-panel-box").hidden) {
      renderGrillQuestion((byId("grill-persona-select") && byId("grill-persona-select").value) || "pln");
      if (window.OBP_TRANSLATE_TREE) window.OBP_TRANSLATE_TREE(grillOut);
    }
  });
})();
