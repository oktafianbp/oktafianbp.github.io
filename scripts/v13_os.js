/* 60-second bilingual executive audio briefing controller (mute by default). */
(function () {
  "use strict";

  var byId = function (id) { return document.getElementById(id); };

  var audioExpandBtn = byId("audio-expand-btn");
  var audioBriefBar = byId("audio-brief-bar");
  if (audioExpandBtn && audioBriefBar) {
    audioExpandBtn.addEventListener("click", function () {
      var willOpen = audioBriefBar.hidden;
      audioBriefBar.hidden = !willOpen;
      audioExpandBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
    });
  }

  var BRIEF_SCRIPTS = {
    "power-en": [
      "00-12s: Oktafian Bayu Prakosa, S.T. is an IABEE Washington Accord Electrical Engineer focused on power protection and PLC/SCADA.",
      "12-26s: At PT PLN (Persero), he assisted 20 kV live-line reliability studies with zero HSE/K3 incidents (-53.4% SAIDI, -68.4% SAIFI across five complete baseline months).",
      "26-42s: At PT INKA (Persero), he wired and bench-tested a 15 kW motor SCADA panel (300/5 A CTs, 7.0 s debounce, 500 ms Core 1 guard, 10 ms Core 0 HMI).",
      "42-60s: Paired with Siemens S7-1200 NC E-Stop interlocks and ETS TOEFL 590 (Listening C1), open /scada/ or /plc-studio/ to inspect live.",
    ],
    "power-id": [
      "00-12d: Oktafian Bayu Prakosa, S.T., lulusan Teknik Elektro UII terakreditasi IABEE Washington Accord, spesialis proteksi daya dan PLC/SCADA.",
      "12-26d: Di PT PLN (Persero), mendampingi inspeksi jaringan 20 kV bertegangan tanpa insiden HSE/K3 (SAIDI -53,4%, SAIFI -68,4% pada lima bulan pembanding lengkap).",
      "26-42d: Di PT INKA (Persero), merakit dan menguji bangku panel SCADA motor 15 kW (CT 300/5 A, tunda 7,0 dtk, Core 1 500 ms, HMI Core 0 10 ms).",
      "42-60d: Terverifikasi interlock PLC S7-1200 E-Stop NC dan TOEFL ITP 590 (Listening C1). Uji langsung melalui aplikasi /scada/ dan /plc-studio/.",
    ],
    "systems-en": [
      "00-12s: On the OT-IT and industrial software side, Oktafian combines ESP32 FreeRTOS firmware, embedded ML, and tested Laravel 11 backends.",
      "12-26s: At PT INKA (Persero), he co-developed a multi-division cost governance API with role-based access control, SHA-256 audit chains, and -85% ETag 304 savings.",
      "26-42s: Backend safeguards are covered by 394 automated tests (> 6,255 assertions), HTTP 409/422 concurrency locks, and a CycloneDX 1.6 SBOM with 0 CVEs.",
      "42-60s: Defended his UII Solar 4G LTE thesis at 93.34% moisture accuracy (n = 50). Inspect /api-docs/ or the individual case studies for raw evidence.",
    ],
    "systems-id": [
      "00-12d: Pada sisi OT-IT dan perangkat lunak industri, Oktafian memadukan firmware ESP32 FreeRTOS, ML tertanam, dan backend Laravel 11 teruji.",
      "12-26d: Di PT INKA (Persero), ikut mengembangkan platform biaya multi-divisi berbasis RBAC, rantai audit SHA-256, dan efisiensi ETag 304 sebesar 85%.",
      "26-42d: Kontrol backend divalidasi 394 tes otomatis (> 6.255 asersi), kunci HTTP 409/422, serta CycloneDX 1.6 SBOM (0 CVE).",
      "42-60d: Skripsi UII Solar 4G LTE mencapai akurasi kelembapan 93,34% (n = 50). Buka /api-docs/ atau tiap studi kasus untuk memeriksa bukti mentah.",
    ],
  };

  var audioTrack = "power";
  var audioLang = document.documentElement.lang === "id" ? "id" : "en";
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
  });
})();
