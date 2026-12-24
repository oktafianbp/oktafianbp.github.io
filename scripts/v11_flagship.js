(function () {
  "use strict";

  function byId(id) {
    return document.getElementById(id);
  }

  var ROOT = (document.body && document.body.dataset && document.body.dataset.root) || "";

  function toast(msg) {
    if (typeof window.OBPToast === "function") window.OBPToast(msg);
  }

  function copyStr(text, msg) {
    if (typeof window.OBPCopyText === "function") window.OBPCopyText(text, msg);
    else if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { toast(msg); }).catch(function () {});
    }
  }

  function trace(code, detail) {
    if (typeof window.OBPTraceLog === "function") window.OBPTraceLog(code, detail);
  }

  function prefersReduced() {
    return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  // Grounded Q&A Dossier Agent (#ask-dialog) backed 100% by data/dossier_qa.json.
  var askDialog = byId("ask-dialog");
  var askCloseBtn = byId("ask-close");
  var askThread = byId("ask-thread");
  var askForm = byId("ask-form");
  var askInput = byId("ask-input");
  var askKbPromise = null;
  var askLastFocus = null;

  function loadQaKb() {
    if (askKbPromise) return askKbPromise;
    askKbPromise = fetch(ROOT + "data/dossier_qa.json")
      .then(function (r) { return r.ok ? r.json() : { intents: [] }; })
      .catch(function () { return { intents: [] }; });
    return askKbPromise;
  }

  function detectIndonesian(q) {
    return /\b(apa|apakah|bagaimana|mengapa|kenapa|berapa|dimana|di mana|kapan|siapa|yang|untuk|dengan|dan|atau|skripsi|kelistrikan|perusahaan|siap|bisa|tidak|punya)\b/i.test(q || "");
  }

  function appendAskMessage(role, badgeText, bodyText, citations, followups) {
    if (!askThread) return;
    var item = document.createElement("article");
    item.className = "ask-msg ask-msg-" + role;
    if (badgeText) {
      var hd = document.createElement("div");
      hd.className = "ask-msg-badge mono";
      hd.textContent = badgeText;
      item.appendChild(hd);
    }
    var p = document.createElement("p");
    p.className = "ask-msg-text";
    p.textContent = bodyText;
    item.appendChild(p);
    if (citations && citations.length) {
      var row = document.createElement("div");
      row.className = "ask-citations";
      citations.forEach(function (c) {
        var a = document.createElement("a");
        a.className = "ask-cite-link";
        a.href = c.ext ? c.href : (ROOT + String(c.href || "").replace(/^\/+/, ""));
        a.textContent = c.label + " ->";
        if (c.ext) {
          a.target = "_blank";
          a.rel = "noopener noreferrer";
        } else if (a.href.indexOf("#") !== -1) {
          a.addEventListener("click", function () { closeAskModal(); });
        }
        row.appendChild(a);
      });
      item.appendChild(row);
    }
    if (followups && followups.length) {
      var fwrap = document.createElement("div");
      fwrap.className = "ask-followups";
      var flbl = document.createElement("span");
      flbl.className = "ask-followup-lbl mono";
      flbl.textContent = "Next question:";
      fwrap.appendChild(flbl);
      followups.forEach(function (fq) {
        var fb = document.createElement("button");
        fb.type = "button";
        fb.className = "ask-followup-btn";
        fb.textContent = fq.label + " ->";
        fb.addEventListener("click", function () { runAskQuery(fq.query); });
        fwrap.appendChild(fb);
      });
      item.appendChild(fwrap);
    }
    askThread.appendChild(item);
    askThread.scrollTop = askThread.scrollHeight;
  }

  var STOP_ASK_RE = /^(?:what|when|where|which|who|whom|whose|why|how|does|have|has|had|with|from|this|that|they|their|about|could|would|should|into|only|more|oktafian|bayu|prakosa|apakah|bagaimana|mengapa|kenapa|berapa|kapan|dimana|siapa|bisa|dapat|untuk|dengan|yang|adalah|dari|pada|atau|tidak|saja|juga|dalam|tentang|punya|sudah)$/i;

  function scoreQaIntent(low, tokens, intent) {
    var sc = 0;
    (intent.keywords || []).forEach(function (kw) {
      if (low.indexOf(kw) !== -1) sc += kw.indexOf(" ") !== -1 ? 5 : 3;
    });
    var hay = (intent.q_en + " " + intent.q_id + " " + intent.a_en + " " + intent.a_id).toLowerCase();
    tokens.forEach(function (t) {
      if (t.length >= 4 && !STOP_ASK_RE.test(t) && hay.indexOf(t) !== -1) sc += 1;
    });
    return sc;
  }

  function runAskQuery(rawQ) {
    var q = String(rawQ || "").trim();
    if (!q || !askThread) return;
    appendAskMessage("user", "YOU ASKED", q, null);
    var isId = detectIndonesian(q);
    var t0 = typeof performance !== "undefined" ? performance.now() : 0;

    loadQaKb().then(function (kb) {
      var intents = Array.isArray(kb.intents) ? kb.intents : [];
      var low = q.toLowerCase();
      var tokens = low.split(/[^a-z0-9./-]+/).filter(Boolean);
      var best = null;
      var bestScore = 0;
      intents.forEach(function (it) {
        var s = scoreQaIntent(low, tokens, it);
        if (s > bestScore) { bestScore = s; best = it; }
      });
      var ms = t0 ? Math.max(0.2, performance.now() - t0).toFixed(1) : "1.0";

      if (!best || bestScore < 3) {
        var fallbackTxt = isId
          ? "Topik tersebut berada di luar data terverifikasi (CV, PT PLN, PT INKA (Persero), Skripsi UII, DOI JUPAMU). Agar tidak mengarang fakta, silakan hubungi ooktafian77@gmail.com langsung atau pilih pertanyaan teknis di atas."
          : "That topic is outside Oktafian's verified CV, PT PLN, PT INKA (Persero), UII Thesis, and JUPAMU DOI records. Rather than guessing, please email ooktafian77@gmail.com directly or click one of the verified starter questions above.";
        appendAskMessage(
          "agent",
          "GROUNDED GUARDRAIL · OUT OF RECORD · " + ms + " ms",
          fallbackTxt,
          [
            { label: "Download 2p ATS CVs", href: "index.html#dossier" },
            { label: "Verify 7 Proof Anchors", href: "index.html#role-matcher" }
          ]
        );
        trace("ASK_GUARDRAIL", "no_match q=" + q.slice(0, 32));
        return;
      }

      var useId = isId || document.documentElement.lang === "id";
      var ans = useId ? best.a_id : best.a_en;
      var byIdMap = {};
      intents.forEach(function (x) { byIdMap[x.id] = x; });
      var fups = (best.followups || []).map(function (fid) {
        var target = byIdMap[fid];
        if (!target) return null;
        var qTxt = useId ? target.q_id : target.q_en;
        var shortTxt = qTxt.length > 52 ? qTxt.slice(0, 49) + "..." : qTxt;
        return { label: shortTxt, query: qTxt };
      }).filter(Boolean).slice(0, 3);
      appendAskMessage(
        "agent",
        "VERIFIED DATA · " + ms + " ms",
        ans,
        best.citations || [],
        fups
      );
      trace("ASK_MATCH", "intent=" + best.id + " score=" + bestScore);
    });
  }

  function openAskModal() {
    if (!askDialog) return;
    askLastFocus = document.activeElement;
    if (askThread && askThread.children.length === 0) {
        askThread.children.length === 0 && appendAskMessage(
        "agent",
        document.documentElement.lang === "id"
          ? "DOSSIER TERVERIFIKASI SIAP · 45 TOPIK TERGROUNDING"
          : "VERIFIED DOSSIER READY · 45 GROUNDED TOPICS",
        document.documentElement.lang === "id"
          ? "Ajukan pertanyaan (EN atau ID) mengenai proyek PT PLN 20 kV PDKB, SCADA Motor 15 kW PT INKA, PLC Siemens S7-1200, API Laravel 11 / SHA-256, Skripsi Solar 4G LTE UII, TOEFL 590, atau kesiapan penempatan."
          : "Ask any question in English or Bahasa Indonesia about Oktafian's PT PLN 20 kV PDKB work, PT INKA 15 kW Motor SCADA, Siemens S7-1200 PLC, Laravel 11 / SHA-256 governance, UII Solar 4G LTE thesis, TOEFL 590, or availability.",
        [{ label: document.documentElement.lang === "id" ? "Lihat Semua 9 Proyek Terverifikasi" : "All 9 Verified Projects", href: "index.html#work" }]
      );
    }
    if (typeof askDialog.showModal === "function" && !askDialog.open) askDialog.showModal();
    if (askInput) askInput.focus();
  }

  function closeAskModal() {
    if (!askDialog) return;
    if (typeof askDialog.close === "function" && askDialog.open) askDialog.close();
    if (askLastFocus && typeof askLastFocus.focus === "function") askLastFocus.focus();
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-open-ask], #ask-dossier-btn, #mobile-ask-trigger")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (btn.hasAttribute("data-ask-q")) return;
      var drawer = byId("mobile-drawer");
      if (drawer && !drawer.hidden) {
        var mbtn = byId("mobile-nav-btn");
        if (mbtn) mbtn.click();
      }
      openAskModal();
    });
  });
  if (askCloseBtn) askCloseBtn.addEventListener("click", closeAskModal);
  if (askDialog) {
    askDialog.addEventListener("click", function (e) { if (e.target === askDialog) closeAskModal(); });
    askDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeAskModal(); });
  }
  if (askForm && askInput) {
    askForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var q = askInput.value.trim();
      if (!q) return;
      askInput.value = "";
      runAskQuery(q);
    });
  }
  Array.prototype.slice.call(document.querySelectorAll("[data-ask-q]")).forEach(function (chip) {
    chip.addEventListener("click", function () {
      openAskModal();
      runAskQuery(chip.getAttribute("data-ask-q") || chip.textContent);
    });
  });

  // Structured 30-60-90 Day Engineering Ramp-Up Tabs inside 00B.
  var RAMP_PLANS = {
    power: {
      headline: "Structured 90-Day Engineering Onboarding Blueprint (Power & 20 kV Protection)",
      steps: [
        { lead: "Days 1-30 (Audit & Safety):", body: "Master plant SLD/P&ID drawings, K3 lock-out/tag-out procedures, switchgear relay settings, and feeder load baselines." },
        { lead: "Days 31-60 (Build & Verify):", body: "Execute PM/PDKB inspections, ETAP/pandapower coordination checks, and CT burden verification without unscheduled outages." },
        { lead: "Days 61-90 (Commission & Scale):", body: "Deliver quantified SAIDI/SAIFI & energy-preservation reporting alongside handover-ready Diataxis maintenance runbooks." }
      ]
    },
    automation: {
      headline: "Structured 90-Day Engineering Onboarding Blueprint (PLC / SCADA & Controls)",
      steps: [
        { lead: "Days 1-30 (I/O & Interlocks):", body: "Audit PLC I/O tag tables, hardwired NC E-Stop safety paths, RS-485/Modbus register maps, and HMI alarm priorities." },
        { lead: "Days 31-60 (Logic & FAT):", body: "Program deterministic LAD/FBD/SCL sequences, run mutual-exclusion interlock sweeps (0 overlaps), and isolate noisy power/signal wiring." },
        { lead: "Days 61-90 (SAT & Operator Training):", body: "Complete Factory/Site Acceptance Tests, ISA-18.2 alarm rationalization, and clear troubleshooting runbooks for shift technicians." }
      ]
    },
    datacenter: {
      headline: "Structured 90-Day Engineering Onboarding Blueprint (Data Center Critical Infrastructure)",
      steps: [
        { lead: "Days 1-30 (Critical Flow & SOP):", body: "Learn redundant MV/LV power paths, BMS/EPMS Modbus points, chiller/compressor thermal envelopes, and escalation runbooks." },
        { lead: "Days 31-60 (Telemetry & Drills):", body: "Validate stale-quality comms alarms, CT/PT100 sensor health, and incident shift-handover checklists under 100% K3 compliance." },
        { lead: "Days 61-90 (Uptime Optimization):", body: "Contribute preventive capacity trend analysis and zero-downtime maintenance execution across 24/7 facility shifts." }
      ]
    },
    software: {
      headline: "Structured 90-Day Engineering Onboarding Blueprint (IIoT & Enterprise Full-Stack)",
      steps: [
        { lead: "Days 1-30 (Schema & Tests):", body: "Map API contracts, ACID boundaries, existing CI gates, and hardware-to-cloud telemetry queues before shipping feature code." },
        { lead: "Days 31-60 (Harden & Optimize):", body: "Ship tested modules (PHPUnit/Playwright), enforce OWASP Top 10:2025 guards, and cut payload/latency via ETag or RTOS core pinning." },
        { lead: "Days 61-90 (Observability & Release):", body: "Deliver SHA-pinned CI/CD reproducibility, CycloneDX SBOM compliance, and clean Diataxis architecture documentation." }
      ]
    },
    risk: {
      headline: "Structured 90-Day Engineering Onboarding Blueprint (OT Governance & Technology Risk)",
      steps: [
        { lead: "Days 1-30 (Control Mapping):", body: "Baseline Purdue L0-L4 zone boundaries, role-based Segregation of Duties (RBAC) matrices, and IEEE 1366 utility reliability pipelines." },
        { lead: "Days 31-60 (Audit & Evidence):", body: "Verify cryptographic ledger integrity, HTTP 409/422 approval gates, and SBOM/CVE supply-chain compliance across teams." },
        { lead: "Days 61-90 (Executive Reporting):", body: "Present defensible board-ready risk findings uniting physical OT constraints with measurable financial/compliance controls." }
      ]
    }
  };

  var valTabBtns = Array.prototype.slice.call(document.querySelectorAll("[data-val-tab]"));
  var valPanels = Array.prototype.slice.call(document.querySelectorAll("[data-val-panel]"));
  var rampHeadlineEl = byId("val-ramp-headline");
  var rampListEl = byId("val-ramp-list");

  var activeRampRole = "power";
  var RAMP_PLANS_ID = {
    power: {
      headline: "Cetak Biru Onboarding Rekayasa 90 Hari (Daya Listrik & Proteksi 20 kV)",
      steps: [
        { lead: "Hari 1-30 (Audit & Keselamatan K3):", body: "Menguasai gambar SLD/P&ID pabrik, prosedur lock-out/tag-out K3, setelan relai proteksi switchgear, dan baseline beban penyulang." },
        { lead: "Hari 31-60 (Uji & Verifikasi):", body: "Menjalankan inspeksi PM/PDKB, simulasi koordinasi ETAP/pandapower, serta verifikasi beban CT tanpa pemadaman tak terencana." },
        { lead: "Hari 61-90 (Komisioning & Skala):", body: "Menyajikan laporan SAIDI/SAIFI dan penghematan energi terukur disertai SOP pemeliharaan Diataxis siap serah terima." }
      ]
    },
    automation: {
      headline: "Cetak Biru Onboarding Rekayasa 90 Hari (PLC / SCADA & Otomasi)",
      steps: [
        { lead: "Hari 1-30 (Tabel I/O & Interlock):", body: "Mengaudit peta alamat I/O PLC, jalur pengaman hardware E-Stop NC, peta register Modbus RS-485, serta prioritas alarm HMI." },
        { lead: "Hari 31-60 (Logika & FAT):", body: "Memprogram sekuens LAD/FBD/SCL deterministik, menguji interlock saling kunci / mutual exclusion (0 tumpang-tindih), dan memisahkan jalur kabel daya/sinyal." },
        { lead: "Hari 61-90 (SAT & Operator):", body: "Menuntaskan Factory/Site Acceptance Tests, rasionalisasi alarm ISA-18.2, dan panduan troubleshooting shift operator." }
      ]
    },
    datacenter: {
      headline: "Cetak Biru Onboarding Rekayasa 90 Hari (Infrastruktur Kritis Data Center)",
      steps: [
        { lead: "Hari 1-30 (Aliran Kritis & SOP):", body: "Mempelajari jalur daya redundan MV/LV, titik Modbus BMS/EPMS, amplop termal chiller/kompresor, serta SOP eskalasi." },
        { lead: "Hari 31-60 (Telemetri & Simulasi):", body: "Memvalidasi alarm kualitas komunikasi, kesehatan sensor CT/PT100, serta daftar serah-terima shift berstandar 100% K3." },
        { lead: "Hari 61-90 (Optimasi Uptime):", body: "Berkontribusi pada analisis tren kapasitas preventif dan eksekusi pemeliharaan tanpa downtime di shift 24/7." }
      ]
    },
    software: {
      headline: "Cetak Biru Onboarding Rekayasa 90 Hari (IIoT & Enterprise Full-Stack)",
      steps: [
        { lead: "Hari 1-30 (Skema & Tes):", body: "Memetakan kontrak API, batas transaksi ACID, gate CI berjalan, serta antrean telemetri hardware-to-cloud." },
        { lead: "Hari 31-60 (Keamanan & Optimasi):", body: "Merilis modul teruji (PHPUnit/Playwright), menerapkan kontrol OWASP Top 10:2025, dan memangkas latensi lewat ETag/pinning core RTOS." },
        { lead: "Hari 61-90 (Observabilitas & Rilis):", body: "Menjaga reproduktibilitas CI/CD bertanda SHA, kepatuhan SBOM CycloneDX, serta dokumentasi arsitektur Diataxis." }
      ]
    },
    risk: {
      headline: "Cetak Biru Onboarding Rekayasa 90 Hari (Tata Kelola & Risiko Teknologi OT)",
      steps: [
        { lead: "Hari 1-30 (Pemetaan Kontrol):", body: "Menetapkan batas zona Purdue L0-L4, matriks Segregation of Duties RBAC governance, dan jalur data keandalan IEEE 1366." },
        { lead: "Hari 31-60 (Audit & Bukti):", body: "Memverifikasi integritas buku besar kriptografi SHA-256, kunci persetujuan HTTP 409/422, serta kepatuhan SBOM/CVE lintas tim." },
        { lead: "Hari 61-90 (Laporan Eksekutif):", body: "Menyampaikan temuan risiko teraudit yang menyatukan batasan fisik OT dengan kontrol finansial dan kepatuhan terukur." }
      ]
    }
  };

  function renderRampPlan(roleKey) {
    activeRampRole = roleKey || activeRampRole || "power";
    var isId = document.documentElement.lang === "id";
    var rp = (isId ? RAMP_PLANS_ID[activeRampRole] : RAMP_PLANS[activeRampRole]) || RAMP_PLANS[activeRampRole] || RAMP_PLANS.power;
    if (rampHeadlineEl) rampHeadlineEl.textContent = rp.headline;
    if (rampListEl) {
      rampListEl.innerHTML = "";
      rp.steps.forEach(function (st) {
        var li = document.createElement("li");
        var b = document.createElement("strong");
        b.textContent = st.lead + " ";
        li.appendChild(b);
        li.appendChild(document.createTextNode(st.body));
        rampListEl.appendChild(li);
      });
    }
  }

  valTabBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var k = btn.getAttribute("data-val-tab");
      valTabBtns.forEach(function (b) { b.setAttribute("aria-selected", b === btn ? "true" : "false"); });
      valPanels.forEach(function (p) { p.hidden = p.getAttribute("data-val-panel") !== k; });
    });
  });

  Array.prototype.slice.call(document.querySelectorAll("[data-jd-preset]")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      renderRampPlan(btn.getAttribute("data-jd-preset") || "power");
    });
  });
  window.addEventListener("obp:langchange", function () {
    renderRampPlan(activeRampRole);
    if (deckDialog && deckDialog.open) renderDeckSlide(deckIdx);
    if (askThread && window.OBP_TRANSLATE_TREE) window.OBP_TRANSLATE_TREE(askThread);
  });
  renderRampPlan("power");

  // 1-Click Recruiter Forward Actions (.vcf vCard fallback + Slack/WA Card + AI Verification Prompt).
  var btnCopySlack = byId("btn-copy-slack");
  if (btnCopySlack) {
    btnCopySlack.addEventListener("click", function () {
      var track = (byId("jd-out-track") && byId("jd-out-track").textContent) || "ELECTRICAL, POWER & AUTOMATION ENGINEER";
      var head = (byId("val-headline") && byId("val-headline").textContent) || "";
      var cvUrl = (byId("jd-out-cv") && byId("jd-out-cv").href) || "https://oktafianbp.github.io/#dossier";
      var msg =
        "*Candidate Recommendation: Oktafian Bayu Prakosa, S.T.*\n" +
        "*Track:* " + track + "\n" +
        "*Credentials:* B.Eng. UII (IABEE Washington Accord, GPA 3.20/4.00) | ETS TOEFL ITP 590 (Listening C1)\n" +
        "*Fit Highlight:* " + head + "\n" +
        "*2-Page CV PDF:* " + cvUrl + "\n" +
        "*Interactive Proofs & 9 Colab Labs:* https://oktafianbp.github.io/\n" +
        "*Direct Email:* ooktafian77@gmail.com";
      copyStr(msg, "Copied formatted Slack / Teams / WhatsApp candidate card.");
      trace("FORWARD_CARD", "Copied HR Slack/WA packet");
    });
  }

  var btnAiPrompt = byId("btn-copy-ai-prompt");
  if (btnAiPrompt) {
    btnAiPrompt.addEventListener("click", function () {
      var prompt =
        "Evaluate candidate Oktafian Bayu Prakosa, S.T. objectively for our open engineering role using ONLY verified data from:\n" +
        "1) https://oktafianbp.github.io/llms-full.txt\n" +
        "2) https://oktafianbp.github.io/resume.json\n" +
        "3) https://oktafianbp-portfolio.pages.dev/api/dossier\n" +
        "List verified technical evidence (PT PLN 20 kV PDKB, PT INKA 15 kW Motor SCADA, Siemens S7-1200 PLC, Laravel 394-test governance, JUPAMU DOI, UII 4G LTE thesis), identify any gaps honestly, and suggest 3 technical interview questions.";
      copyStr(prompt, "Copied AI Verification Prompt for AI Assistants / LLMs.");
      trace("AI_PROMPT_COPY", "Copied external LLM verification prompt");
    });
  }

  // Interactive Before vs After Fault & Impact Split-Slider (#compare-lab).
  var COMPARE_SCENARIOS = {
    motor: {
      delta: "Core 1 Modbus 500 ms deterministic / Core 0 Web HMI 10 ms tick",
      before: {
        tag: "BEFORE · NAIVE SINGLE-LOOP + 50/5 A CT",
        title: "Blocking Network Stalls & CT Burden/ALF Saturation Risk at 180 A DOL (Sim)",
        stats: ["Blocking Wi-Fi/TCP stalls on single loop", "50/5 A CT burden/ALF saturation risk (Sim)", "220 VAC EMI garbles RS-485"],
        svg: '<rect x="14" y="20" width="236" height="44" rx="6" fill="#450A0A" stroke="#F87171"/><text x="132" y="46" text-anchor="middle" fill="#FECACA" font-family="monospace" font-size="12">BLOCKING HTTP + MODBUS LOOP</text><polyline fill="none" stroke="#FCA5A5" stroke-width="2" points="16,96 72,96 86,74 102,112 120,76 142,108 184,96 246,96"/><text x="16" y="128" fill="#FECACA" font-family="monospace" font-size="11">180 A INRUSH -> SATURATION RISK (SIM)</text>'
      },
      after: {
        tag: "AFTER · DUAL-CORE ESP32 + 300/5 A CLASS 0.5 + 5 kV EL817",
        title: "Core 1 Modbus 500 ms Deterministic & Core 0 Web HMI 10 ms Tick",
        stats: ["10 ms Core 0 Web HMI / 500 ms Core 1", "300/5 A (1.67x vs 180 A; < 10% In caveat)", "7.0 s Bench Debounce + NVS Latch"],
        svg: '<rect x="14" y="20" width="112" height="44" rx="6" fill="#064E3B" stroke="#34D399"/><text x="70" y="46" text-anchor="middle" fill="#D1FAE5" font-family="monospace" font-size="11">CORE 1: 500 ms</text><rect x="138" y="20" width="112" height="44" rx="6" fill="#0B5D4E" stroke="#5EEAD4"/><text x="194" y="46" text-anchor="middle" fill="#FFFFFF" font-family="monospace" font-size="11">CORE 0: 10 ms</text><polyline fill="none" stroke="#34D399" stroke-width="2.2" points="16,104 54,104 68,78 96,94 148,96 246,96"/><text x="16" y="128" fill="#5EEAD4" font-family="monospace" font-size="11">AS-BUILT 25.64 A · TRIP @ 29.49 A</text>'
      }
    },
    pln: {
      delta: "Reliability (Window A: Jan + Mar-Jun): SAIDI -53.4% & SAIFI -68.4% · 0 HSE/K3 incidents",
      before: {
        tag: "BEFORE · SCHEDULED 20 kV FEEDER SHUTDOWN",
        title: "Planned Blackouts Across Regional 20 kV Distribution Feeders",
        stats: ["SAIDI: 14.00-25.00 min/cust", "SAIFI: 1.38-1.47x interruptions", "Zero continuity on disconnected load"],
        svg: '<rect x="18" y="34" width="210" height="24" rx="4" fill="#7F1D1D" stroke="#F87171"/><text x="123" y="50" text-anchor="middle" fill="#FECACA" font-family="monospace" font-size="11">SAIDI NO-PDKB: 98.75 min (5-mo)</text><rect x="18" y="72" width="196" height="24" rx="4" fill="#7F1D1D" stroke="#F87171"/><text x="116" y="88" text-anchor="middle" fill="#FECACA" font-family="monospace" font-size="11">SAIFI NO-PDKB: 7.15 (5-mo)</text><text x="18" y="124" fill="#FECACA" font-family="monospace" font-size="11">PLANNED DE-ENERGIZED BLACKOUT</text>'
      },
      after: {
        tag: "AFTER · 20 kV PDKB LIVE-LINE (WINDOW A · 0 HSE/K3 INCIDENTS)",
        title: "Energized Maintenance Preserving 20 kV Feeder Continuity",
        stats: ["-53.4% SAIDI (Window A)", "-68.4% SAIFI (Window A)", "0 outages (ULTG/UP3/vendor standby)"],
        svg: '<rect x="18" y="34" width="98" height="24" rx="4" fill="#0B5D4E" stroke="#34D399"/><text x="124" y="50" fill="#5EEAD4" font-family="monospace" font-size="11">PDKB: 45.97 min (-53.4%)</text><rect x="18" y="72" width="62" height="24" rx="4" fill="#0B5D4E" stroke="#34D399"/><text x="88" y="88" fill="#5EEAD4" font-family="monospace" font-size="11">SAIFI: 2.26 (-68.4%)</text><text x="18" y="124" fill="#5EEAD4" font-family="monospace" font-size="11">WINDOW A (5 MO) · 0 HSE/K3</text>'
      }
    },
    audit: {
      delta: "Governance: Float drift -> 394 automated tests, SHA-256 chain & -85% ETag",
      before: {
        tag: "BEFORE · MANUAL SPREADSHEETS + IEEE-754 FLOAT",
        title: "Silent Overwrites, Rounding Drift & Unverified Approval State",
        stats: ["IEEE-754 multi-car rounding drift", "Mutable updated_at overwrites", "Full payload re-downloads"],
        svg: '<rect x="16" y="32" width="224" height="32" rx="5" fill="#450A0A" stroke="#F87171"/><text x="128" y="52" text-anchor="middle" fill="#FECACA" font-family="monospace" font-size="11">UNHASHED ROW -> SILENT MUTATION</text><text x="16" y="92" fill="#FECACA" font-family="monospace" font-size="11">NO RBAC SEGREGATION LOCK</text><text x="16" y="120" fill="#FECACA" font-family="monospace" font-size="11">0.0001 FLOAT DRIFT X 2,000 UNITS</text>'
      },
      after: {
        tag: "AFTER · LARAVEL 11 ACID + SHA-256 CHAIN + HTTP 409/422",
        title: "Immutable Cryptographic Audit Trail & 394 Passing Tests",
        stats: ["O(1) SHA-256 tamper proof", "HTTP 409 OCC + HTTP 422 Lock", "-85% HTTP 304 ETag bandwidth"],
        svg: '<rect x="16" y="32" width="66" height="32" rx="5" fill="#0B5D4E" stroke="#34D399"/><text x="49" y="52" text-anchor="middle" fill="#D1FAE5" font-family="monospace" font-size="10">GENESIS</text><line x1="82" y1="48" x2="100" y2="48" stroke="#34D399" stroke-width="2"/><rect x="100" y="32" width="66" height="32" rx="5" fill="#0B5D4E" stroke="#34D399"/><text x="133" y="52" text-anchor="middle" fill="#D1FAE5" font-family="monospace" font-size="10">SHA-256</text><line x1="166" y1="48" x2="184" y2="48" stroke="#34D399" stroke-width="2"/><rect x="184" y="32" width="66" height="32" rx="5" fill="#064E3B" stroke="#5EEAD4"/><text x="217" y="52" text-anchor="middle" fill="#5EEAD4" font-family="monospace" font-size="10">SEALED</text><text x="16" y="120" fill="#5EEAD4" font-family="monospace" font-size="11">394 PHPUNIT TESTS (&gt;6,255 ASSERTS)</text>'
      }
    }
  };

  var COMPARE_SCENARIOS_ID = {
    motor: {
      delta: "Modbus Core 1 deterministik 500 ms / Web HMI Core 0 tick 10 ms",
      before: {
        tag: "SEBELUM · LOOP TUNGGAL + CT 50/5 A",
        title: "Hambatan Jaringan Memblokir & Risiko Saturasi Burden/ALF CT pada Start DOL 180 A (Sim)",
        stats: ["Hambatan blokir Wi-Fi/TCP loop tunggal", "Risiko saturasi burden/ALF CT 50/5 A (Sim)", "EMI 220 VAC mengganggu RS-485"],
        svg: COMPARE_SCENARIOS.motor.before.svg
      },
      after: {
        tag: "SESUDAH · ESP32 DUAL-CORE + CT 300/5 A KELAS 0,5 + EL817 5 kV",
        title: "Modbus Core 1 Deterministik 500 ms & Web HMI Core 0 Tick 10 ms",
        stats: ["HMI Web Core 0 10 ms / Core 1 500 ms", "CT 300/5 A (1,67x vs 180 A; catatan < 10% In)", "Debounce Bangku 7,0 dtk + Latch NVS"],
        svg: COMPARE_SCENARIOS.motor.after.svg
      }
    },
    pln: {
      delta: "Keandalan (Jendela A: Jan + Mar-Jun): SAIDI -53,4% & SAIFI -68,4% · 0 insiden HSE/K3",
      before: {
        tag: "SEBELUM · PEMADAMAN PENYULANG 20 kV TERJADWAL",
        title: "Pemadaman Terencana pada Penyulang Distribusi 20 kV Regional",
        stats: ["SAIDI: 14,00-25,00 mnt/plg", "SAIFI: 1,38-1,47x gangguan", "Nol kontinuitas saat penyulang padam"],
        svg: COMPARE_SCENARIOS.pln.before.svg
      },
      after: {
        tag: "SESUDAH · PDKB 20 kV BERTEGANGAN (JENDELA A · 0 INSIDEN HSE/K3)",
        title: "Pemeliharaan Bertegangan Menjaga Kontinuitas Penyulang 20 kV",
        stats: ["-53,4% SAIDI (Jendela A)", "-68,4% SAIFI (Jendela A)", "0 padam (siaga ULTG/UP3/vendor)"],
        svg: COMPARE_SCENARIOS.pln.after.svg
      }
    },
    audit: {
      delta: "Tata Kelola: Drift float -> 394 tes otomatis, rantai SHA-256 & ETag -85%",
      before: {
        tag: "SEBELUM · SPREADSHEET MANUAL + FLOAT IEEE-754",
        title: "Timpa Senyap, Drift Pembulatan & Status Persetujuan Tanpa Bukti",
        stats: ["Drift pembulatan float multi-gerbong", "Timpa kolom updated_at tanpa jejak", "Unduh ulang payload penuh"],
        svg: COMPARE_SCENARIOS.audit.before.svg
      },
      after: {
        tag: "SESUDAH · LARAVEL 11 ACID + RANTAI SHA-256 + HTTP 409/422",
        title: "Jejak Audit Kriptografi & 394 Tes Otomatis Lulus",
        stats: ["Verifikasi rantai SHA-256 O(1)", "HTTP 409 OCC + Kunci HTTP 422", "Hemat bandwidth HTTP 304 ETag -85%"],
        svg: COMPARE_SCENARIOS.audit.after.svg
      }
    }
  };

  var cmpStage = byId("compare-stage");
  var cmpBefore = byId("compare-before-layer");
  var cmpAfter = byId("compare-after-layer");
  var cmpRange = byId("compare-range");
  var cmpPct = byId("compare-pct-val");
  var cmpDelta = byId("compare-delta-badge");
  var cmpBtns = Array.prototype.slice.call(document.querySelectorAll("[data-cmp-case]"));

  var activeCompareKey = "motor";
  function localizeCmpSvg(svgStr) {
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    if (!isId) return svgStr;
    return svgStr
      .replace("BLOCKING HTTP + MODBUS LOOP", "LOOP HTTP + MODBUS MEMBLOKIR")
      .replace("180 A INRUSH -> SATURATION RISK (SIM)", "INRUSH 180 A -> RISIKO SATURASI (SIM)")
      .replace("AS-BUILT 25.64 A · TRIP @ 29.49 A", "AS-BUILT 25,64 A · TRIP @ 29,49 A")
      .replace("SAIDI NO-PDKB: 98.75 min (5-mo)", "SAIDI TANPA PDKB: 98,75 mnt (5 bln)")
      .replace("SAIFI NO-PDKB: 7.15 (5-mo)", "SAIFI TANPA PDKB: 7,15 (5 bln)")
      .replace("PLANNED DE-ENERGIZED BLACKOUT", "PEMADAMAN TERJADWAL TANPA PDKB")
      .replace("PDKB: 45.97 min (-53.4%)", "PDKB: 45,97 mnt (-53,4%)")
      .replace("SAIFI: 2.26 (-68.4%)", "SAIFI: 2,26 (-68,4%)")
      .replace("WINDOW A (5 MO) · 0 HSE/K3", "JENDELA A (5 BLN) · 0 K3")
      .replace("UNHASHED ROW -> SILENT MUTATION", "BARIS TANPA HASH -> MUTASI SENYAP")
      .replace("NO RBAC SEGREGATION LOCK", "TANPA KUNCI PEMISAHAN RBAC")
      .replace("0.0001 FLOAT DRIFT X 2,000 UNITS", "DRIFT FLOAT 0,0001 X 2.000 UNIT")
      .replace("394 PHPUNIT TESTS (&gt;6,255 ASSERTS)", "394 TES PHPUNIT (&gt;6.255 ASERSI)");
  }

  function renderCompareCard(layerEl, data, sideClass) {
    if (!layerEl) return;
    layerEl.innerHTML =
      '<div class="cmp-card ' + sideClass + '">' +
        '<span class="cmp-tag mono">' + data.tag + '</span>' +
        '<h4>' + data.title + '</h4>' +
        '<div class="cmp-stats mono">' + data.stats.map(function (s) { return "<span>" + s + "</span>"; }).join("") + '</div>' +
        '<svg class="cmp-svg" viewBox="0 0 264 140" role="img" aria-label="' + data.title + '">' + localizeCmpSvg(data.svg) + '</svg>' +
      '</div>';
  }

  function loadCompareCase(key) {
    activeCompareKey = key || "motor";
    var isId = (typeof window.OBP_GET_LANG === "function" ? window.OBP_GET_LANG() : document.documentElement.lang) === "id";
    var pool = isId ? COMPARE_SCENARIOS_ID : COMPARE_SCENARIOS;
    var sc = pool[activeCompareKey] || pool.motor;
    renderCompareCard(cmpBefore, sc.before, "cmp-before");
    renderCompareCard(cmpAfter, sc.after, "cmp-after");
    if (cmpDelta) cmpDelta.textContent = sc.delta;
  }
  window.addEventListener("obp:langchange", function () {
    if (cmpStage) loadCompareCase(activeCompareKey);
  });

  function setCompareSplit(pct) {
    var v = Math.max(5, Math.min(95, Number(pct) || 52));
    if (cmpStage) cmpStage.style.setProperty("--split", v + "%");
    if (cmpRange && Number(cmpRange.value) !== v) cmpRange.value = String(v);
    if (cmpPct) cmpPct.textContent = v + "%";
  }

  if (cmpStage && cmpRange) {
    cmpBtns.forEach(function (b) {
      b.addEventListener("click", function () {
        var k = b.getAttribute("data-cmp-case") || "motor";
        cmpBtns.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        loadCompareCase(k);
        trace("COMPARE_CASE", "case=" + k);
      });
    });
    cmpRange.addEventListener("input", function () { setCompareSplit(cmpRange.value); });
    var dragging = false;
    function updateDrag(clientX) {
      var rect = cmpStage.getBoundingClientRect();
      if (!rect.width) return;
      var pct = Math.round(((clientX - rect.left) / rect.width) * 100);
      setCompareSplit(pct);
    }
    cmpStage.addEventListener("pointerdown", function (e) { dragging = true; updateDrag(e.clientX); });
    window.addEventListener("pointermove", function (e) { if (dragging) updateDrag(e.clientX); });
    window.addEventListener("pointerup", function () { dragging = false; });
    loadCompareCase("motor");
    setCompareSplit(52);
  }

  // Interactive Engineering Scenario Estimator (Workbench Tab 06 #sim-roi-estimator, Simulation).
  var roiBaselineSaidi = byId("roi-baseline-saidi");
  var roiLampW = byId("roi-lamp-w");
  var roiPoles = byId("roi-solar-poles");
  var roiReqs = byId("roi-etag-reqs");

  function updateRoiEstimator() {
    if (!roiBaselineSaidi || !roiLampW || !roiPoles || !roiReqs) return;
    var baseSaidi = parseFloat(roiBaselineSaidi.value);
    var lampW = parseFloat(roiLampW.value);
    var poles = parseInt(roiPoles.value, 10);
    var reqs = parseInt(roiReqs.value, 10);

    if (byId("roi-baseline-saidi-val")) byId("roi-baseline-saidi-val").textContent = baseSaidi.toFixed(1) + " min";
    if (byId("roi-lamp-w-val")) byId("roi-lamp-w-val").textContent = lampW.toFixed(0) + " W";
    if (byId("roi-solar-poles-val")) byId("roi-solar-poles-val").textContent = poles + " points";
    if (byId("roi-etag-reqs-val")) byId("roi-etag-reqs-val").textContent = reqs.toLocaleString("en-US") + " reqs";

    // Window A empirical SAIDI ratio (-53.45%) + exploratory 11.5 h night LED energy + 85% HTTP 304 ETag bandwidth cut.
    var saidiSaved = baseSaidi * 0.5345;
    var nightKwh = (poles * lampW * 11.5) / 1000.0;
    var monthlyKwh = nightKwh * 30.0;
    var bwSavedMb = Math.round((reqs * 10 * 0.85) / 1024);

    if (byId("roi-kwh-out")) byId("roi-kwh-out").textContent = saidiSaved.toFixed(1) + " min/cust (-53.4%)";
    if (byId("roi-pln-rp-out")) byId("roi-pln-rp-out").textContent = nightKwh.toFixed(2) + " kWh / night";
    if (byId("roi-solar-rp-out")) byId("roi-solar-rp-out").textContent = monthlyKwh.toFixed(1) + " kWh / mo (Sim)";
    if (byId("roi-bw-out")) byId("roi-bw-out").textContent = bwSavedMb.toLocaleString("en-US") + " MB / mo (-85%)";
  }

  if (roiBaselineSaidi) {
    [roiBaselineSaidi, roiLampW, roiPoles, roiReqs].forEach(function (el) { el.addEventListener("input", updateRoiEstimator); });
    var roiReset = byId("roi-preset-pln");
    if (roiReset) {
      roiReset.addEventListener("click", function () {
        roiBaselineSaidi.value = "98.8"; roiLampW.value = "20"; roiPoles.value = "6"; roiReqs.value = "50000";
        updateRoiEstimator();
        toast("Reset Scenario Estimator to Window A / 6-point LED / ETag defaults.");
      });
    }
    var roiCopy = byId("roi-copy-summary");
    if (roiCopy) {
      roiCopy.addEventListener("click", function () {
        var txt =
          "Engineering Scenario Estimate (Simulation based on Window A SAIDI -53.4%, 11.5 h LED duty, HTTP 304 ETag):\n" +
          "- 20 kV PDKB SAIDI Avoided: " + byId("roi-kwh-out").textContent + "\n" +
          "- Exploratory Night LED Load: " + byId("roi-pln-rp-out").textContent + " (" + byId("roi-solar-rp-out").textContent + ")\n" +
          "- API HTTP 304 ETag: " + byId("roi-bw-out").textContent + "\n" +
          "Interactive Workbench: https://oktafianbp.github.io/#sim-roi-estimator";
        copyStr(txt, "Copied Scenario Estimate summary to clipboard.");
      });
    }
    updateRoiEstimator();
  }

  // Live Interview Screen-Share Deck (#deck-dialog, 6 slides, key 'P').
  var deckDialog = byId("deck-dialog");
  var deckStage = byId("deck-stage");
  var deckDots = byId("deck-dots");
  var deckPrev = byId("deck-prev-btn");
  var deckNext = byId("deck-next-btn");
  var deckClose = byId("deck-close-btn");
  var deckCounter = byId("deck-counter");
  var deckLastFocus = null;
  var deckIdx = 0;

  var DECK_SLIDES = [
    {
      kicker: "SLIDE 01 · EXECUTIVE POSITIONING",
      title: "Oktafian Bayu Prakosa, S.T. | Electrical, Power & Automation Engineer",
      summary: "Bridges 20 kV utility reliability & IEC 60947 motor protection hardware with CI-verified Laravel 11 software governance.",
      stats: [
        "Universitas Islam Indonesia (BAN-PT Unggul & IABEE Washington Accord, GPA 3.20/4.00)",
        "ETS TOEFL ITP 590 Silver (Cert. No. 1507638 · Listening 63/68 CEFR C1)",
        "11 Public CI-Verified GitHub Repos · 9 Colab Labs (+2 Python WASM) · Immediate Onboarding"
      ],
      jumpLabel: "Open 2-Page ATS CVs",
      jumpId: "dossier"
    },
    {
      kicker: "SLIDE 02 · 15 kW MOTOR PROTECTION & SCADA",
      title: "15 kW 3-Phase Motor Protection & Dual-Core FreeRTOS Web SCADA",
      summary: "Eliminated 200-800 ms Wi-Fi polling stalls and 180 A DOL CT saturation in factory air-compressor protection.",
      stats: [
        "Core 1: 500 ms Schneider PM2230 RS-485 Modbus RTU + SPI MAX31865 PT100 + NVS latch",
        "Core 0: < 10 ms WebSocket SCADA HMI + SoftAP fallback + ThingsBoard MQTT",
        "300/5 A Class 0.5 CTs (vs 50/5 A), 7.0 s DOL debounce (25.64 A -> >= 29.49 A trip), 5 kV EL817 optos"
      ],
      jumpLabel: "Jump to Live Auto-FAT Twin",
      simTab: "sim-motor-scada",
      simAction: "motor-btn-auto-fat"
    },
    {
      kicker: "SLIDE 03 · PT PLN UTILITY DISTRIBUTION & JUPAMU 2026",
      title: "20 kV PDKB Utility Operations & RTH Cingkrang Solar LED Study",
      summary: "Assisted live 20 kV switchgear inspections (0 HSE/K3 incidents) and co-authored a community-service study on six solar-powered LED lighting points.",
      stats: [
        "PT PLN 20 kV PDKB (Window A: Jan + Mar-Jun): -53.4% aggregate SAIDI & -68.4% SAIFI",
        "Zero HSE/K3 safety incidents and zero outages during PEPARNAS XVII national standby",
        "Co-authored JUPAMU 1(3) (DOI 10.66031/jupamu.v1i3.297): 6 solar LED points, ~11-12 h/night (~1-week test)"
      ],
      jumpLabel: "Open 20 kV & Solar Explorer",
      simTab: "sim-power-pdkb"
    },
    {
      kicker: "SLIDE 04 · INDUSTRIAL PLC & SCADA AUTOMATION",
      title: "Siemens SIMATIC S7-1200 (TIA Portal) & Beckhoff TwinCAT 3",
      summary: "Fail-safe hardware NC Emergency Stop design and mutual-exclusion production sequencing.",
      stats: [
        "10 LAD/FBD/SCL modules on CPU 1214 DC/DC/DC + TwinCAT 3 Structured Text",
        "Automated bottle-filling interlock (%Q0.0 Conveyor vs %Q0.1 5 s Fill Valve = 0 overlap states)",
        "Verified across 10,000 simulated Python scan cycles (Simulation) + in-browser Pyodide WASM fuzzer"
      ],
      jumpLabel: "Jump to Live PLC Auto-Cycle",
      simTab: "sim-plc-s7",
      simAction: "plc-btn-autocycle"
    },
    {
      kicker: "SLIDE 05 · ENTERPRISE GOVERNANCE & EDGE IIOT",
      title: "Multi-Division Cost API (394 Tests) & 4G LTE Solar Telemetry Thesis (93.34%)",
      summary: "Anonymized RBAC governance / SHA-256 audit architecture alongside low-power embedded field telemetry.",
      stats: [
        "Laravel 11 / MySQL 8.0: RBAC Segregation of Duties, HTTP 409/422, SHA-256 chain, -85% ETag",
        "394 PHPUnit tests (> 6,255 assertions, 100% pass) + 29 smoke checks (anonymized NDA-safe samples)",
        "UII Thesis (2-person team): 2.2 m Solar 4G LTE (12 V 7 Ah SLA + PWM SCC), FC-28 93.34% (n = 50, mean error 6.66%)"
      ],
      jumpLabel: "Inspect SHA-256 Tamper Twin",
      simTab: "sim-cost-governance"
    },
    {
      kicker: "SLIDE 06 · FIRST PRINCIPLES & NEXT STEPS",
      title: "Why Hiring Oktafian Delivers Value From Day 1",
      summary: "Disciplined engineer who masters physics, safety interlocks, and deterministic IEC/IEEE verification gates.",
      stats: [
        "Dual-Origin Cloudflare Pages + 13 Edge APIs (D1 + Turnstile + Remote MCP) + 40-char SHA CI + 0 CVEs",
        "100% honest records backed by external DOI, DSpace, ETS TOEFL, and live CI proofs",
        "Immediately available · Shift-ready · Indonesia Nationwide & Global Relocation"
      ],
      jumpLabel: "Open Contact / .ics / D1 Inbox",
      openContact: true
    }
  ];

  function renderDeckSlide(index) {
    deckIdx = (index + DECK_SLIDES.length) % DECK_SLIDES.length;
    var sl = DECK_SLIDES[deckIdx];
    if (deckCounter) deckCounter.textContent = (deckIdx + 1) + " / " + DECK_SLIDES.length;
    if (deckStage) {
      deckStage.innerHTML = "";
      var card = document.createElement("article");
      card.className = "deck-slide-card";
      var k = document.createElement("span"); k.className = "ask-badge mono"; k.textContent = sl.kicker;
      var h = document.createElement("h3"); h.textContent = sl.title;
      var p = document.createElement("p"); p.className = "deck-lead"; p.textContent = sl.summary;
      var ul = document.createElement("ul"); ul.className = "deck-bullets";
      sl.stats.forEach(function (st) {
        var li = document.createElement("li"); li.textContent = st; ul.appendChild(li);
      });
      var foot = document.createElement("div"); foot.className = "deck-slide-actions";
      var act = document.createElement("button");
      act.type = "button";
      act.className = "btn btn-primary btn-sm";
      act.textContent = sl.jumpLabel + " ->";
      act.addEventListener("click", function () {
        closeDeckModal();
        if (sl.openContact) {
          var cbtn = document.querySelector("[data-open-contact]");
          if (cbtn) cbtn.click();
          return;
        }
        if (sl.simTab) {
          var tb = document.querySelector('[data-sim-tab="' + sl.simTab + '"]');
          if (tb) tb.click();
          var bench = byId("simulators");
          if (bench) bench.scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth" });
          if (sl.simAction) {
            var ab = byId(sl.simAction);
            if (ab) ab.click();
          }
          return;
        }
        if (sl.jumpId && byId(sl.jumpId)) {
          byId(sl.jumpId).scrollIntoView({ behavior: prefersReduced() ? "auto" : "smooth" });
        }
      });
      foot.appendChild(act);
      card.appendChild(k); card.appendChild(h); card.appendChild(p); card.appendChild(ul); card.appendChild(foot);
      deckStage.appendChild(card);
    }
    if (deckDots) {
      Array.prototype.slice.call(deckDots.querySelectorAll("button")).forEach(function (d, i) {
        d.setAttribute("aria-selected", i === deckIdx ? "true" : "false");
      });
    }
  }

  function openDeckModal() {
    if (!deckDialog) return;
    deckLastFocus = document.activeElement;
    if (deckDots && deckDots.children.length === 0) {
      DECK_SLIDES.forEach(function (_s, i) {
        var dot = document.createElement("button");
        dot.type = "button";
        dot.role = "tab";
        dot.className = "deck-dot-btn mono";
        dot.textContent = "0" + (i + 1);
        dot.setAttribute("aria-label", "Go to slide " + (i + 1));
        dot.addEventListener("click", function () { renderDeckSlide(i); });
        deckDots.appendChild(dot);
      });
    }
    renderDeckSlide(deckIdx);
    if (typeof deckDialog.showModal === "function" && !deckDialog.open) deckDialog.showModal();
    if (deckStage) deckStage.focus();
    trace("DECK_OPEN", "slide=" + (deckIdx + 1));
  }

  function closeDeckModal() {
    if (!deckDialog) return;
    if (typeof deckDialog.close === "function" && deckDialog.open) deckDialog.close();
    if (deckLastFocus && typeof deckLastFocus.focus === "function" && !deckLastFocus.closest("[hidden]")) {
      deckLastFocus.focus();
    } else {
      var toolsBtn = byId("tools-popover-btn");
      if (toolsBtn && typeof toolsBtn.focus === "function") toolsBtn.focus();
    }
  }

  Array.prototype.slice.call(document.querySelectorAll("[data-open-deck], #deck-open-btn, #mobile-deck-trigger")).forEach(function (btn) {
    btn.addEventListener("click", function () {
      var drawer = byId("mobile-drawer");
      if (drawer && !drawer.hidden) {
        var mbtn = byId("mobile-nav-btn");
        if (mbtn) mbtn.click();
      }
      openDeckModal();
    });
  });
  if (deckPrev) deckPrev.addEventListener("click", function () { renderDeckSlide(deckIdx - 1); });
  if (deckNext) deckNext.addEventListener("click", function () { renderDeckSlide(deckIdx + 1); });
  if (deckClose) deckClose.addEventListener("click", closeDeckModal);
  if (deckDialog) {
    deckDialog.addEventListener("click", function (e) { if (e.target === deckDialog) closeDeckModal(); });
    deckDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeDeckModal(); });
    deckDialog.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); renderDeckSlide(deckIdx + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); renderDeckSlide(deckIdx - 1); }
      else if (e.key >= "1" && e.key <= "6") { renderDeckSlide(parseInt(e.key, 10) - 1); }
    });
  }

  // External Proof Authenticity Ledger Modal (#verify-dialog).
  var verifyDialog = byId("verify-dialog");
  var verifyClose = byId("verify-close-btn");
  var verifyLastFocus = null;

  function openVerifyModal() {
    if (!verifyDialog) return;
    verifyLastFocus = document.activeElement;
    if (typeof verifyDialog.showModal === "function" && !verifyDialog.open) verifyDialog.showModal();
    if (verifyClose) verifyClose.focus();
    trace("VERIFY_LEDGER", "Opened 7 external proof anchors");
  }
  function closeVerifyModal() {
    if (!verifyDialog) return;
    if (typeof verifyDialog.close === "function" && verifyDialog.open) verifyDialog.close();
    if (verifyLastFocus && typeof verifyLastFocus.focus === "function") verifyLastFocus.focus();
  }
  Array.prototype.slice.call(document.querySelectorAll("[data-open-verify], #verify-open-btn")).forEach(function (b) {
    b.addEventListener("click", openVerifyModal);
  });
  if (verifyClose) verifyClose.addEventListener("click", closeVerifyModal);
  if (verifyDialog) {
    verifyDialog.addEventListener("click", function (e) { if (e.target === verifyDialog) closeVerifyModal(); });
    verifyDialog.addEventListener("cancel", function (e) { e.preventDefault(); closeVerifyModal(); });
  }

  // Tactile 1px Pointer-Tracked Border Illumination on [data-spotlight] instrument panels.
  if (!prefersReduced() && window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    Array.prototype.slice.call(document.querySelectorAll("[data-spotlight]")).forEach(function (card) {
      card.addEventListener("pointermove", function (e) {
        var r = card.getBoundingClientRect();
        card.style.setProperty("--mx", Math.round(e.clientX - r.left) + "px");
        card.style.setProperty("--my", Math.round(e.clientY - r.top) + "px");
      }, { passive: true });
    });
  }

  // Global keyboard shortcut ('?' opens Ask Project Details modal).
  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    var tag = ((document.activeElement && document.activeElement.tagName) || "").toLowerCase();
    if (tag === "input" || tag === "textarea" || tag === "select") return;
    if (document.querySelector("dialog[open]")) return;
    if (e.key === "?") {
      e.preventDefault();
      openAskModal();
    }
  });
})();
