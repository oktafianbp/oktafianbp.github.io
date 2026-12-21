(function () {
  var root = document.documentElement;
  try {
    var saved = localStorage.getItem("obp-theme-v9");
    root.dataset.theme = saved === "dark" ? "dark" : "light";
  } catch (_e) {
    root.dataset.theme = "light";
  }

  // Apply critical above-the-fold Indonesian strings synchronously on DOMContentLoaded to prevent ?lang=id CLS.
  var isId = false;
  try {
    var qLang = new URLSearchParams(window.location.search).get("lang");
    isId = qLang === "id" || (!qLang && localStorage.getItem("obp-lang") === "id");
  } catch (_e2) {}
  if (!isId) return;

  root.lang = "id";
  var CRIT_I18N = {
    "top.avail": "TERSEDIA · SIAP GLOBAL",
    "top.proofs": "5 Bukti Terverifikasi",
    "top.scorecard": "Checklist Rekruter",
    "nav.apps": "Aplikasi",
    "nav.matcher": "Kesesuaian",
    "nav.work": "Karya",
    "nav.skills": "Keahlian",
    "nav.labs": "Lab (9)",
    "nav.about": "Profil",
    "nav.ask": "Tanya",
    "nav.jump": "Cari",
    "nav.contact": "Kontak / Rekrut",
    "nav.menu": "Menu",
    "hero.kicker": "TEKNIK ELEKTRO, TENAGA LISTRIK & OTOMASI · INDONESIA / GLOBAL",
    "hero.h1": "Engineer Elektro, Tenaga & Otomasi: Sistem 20 kV, Proteksi Motor & IIoT Industri.",
    "hero.lead": "Oktafian Bayu Prakosa, S.T. (Teknik Elektro UII terakreditasi IABEE Washington Accord, TOEFL ITP 590) merancang panel proteksi motor 3 fasa 15 kW, sistem kendali PLC/SCADA, serta kajian keandalan distribusi 20 kV. Pengalaman proyek industri mencakup 347 operasi PDKB bertegangan (18.143,2 kWh terselamatkan, nol insiden HSE/K3) dan perangkat lunak web terverifikasi 394 tes otomatis.",
    "hero.cta_primary": "Unduh CV ATS (PDF)",
    "hero.cta_secondary": "Telusuri Sistem Unggulan",
    "hero.cta_gmail": "Hubungi / Jadwal",
    "hero.lens_label": "Lensa Peran:",
    "hero.mode_hr": "Ringkasan Eksekutif",
    "hero.mode_full": "Mode Teknis Lengkap",
    "hero.proof_strip": "SCADA Motor 15 kW (IEC 60947) · Keandalan PDKB 20 kV (IEEE 1366) · IABEE Washington Accord · ETS TOEFL ITP 590 (Listening C1)",
    "hero.plate_kicker": "TAMPILAN SISTEM 3D INTERAKTIF",
    "hero.btn_load_3d": "Muat Visual 3D",
    "hero.btn_scan": "Pindai",
    "hero.btn_top": "Sudut Atas",
    "top.engine3d": "Mode 3D: Penuh",
    "hero.stage_caption_default": "Aktif: Skematik EMC Dual-Core 15 kW & bus sinyal OT-IT (nominal 25,64 A, HMI < 10 ms). Klik tombol untuk melihat efek simulasinya.",
    "matcher.kicker": "01 / NILAI HARI-1 KANDIDAT · RENCANA 30-60-90 HARI · PENCOCOK PERAN",
    "matcher.heading": "Nilai Kerja & Pengalaman Nyata Oktafian Sejak Hari Pertama"
  };
  var CRIT_PILLS = {
    "20 kV Power & Grid": "Daya 20 kV & Jaringan",
    "PLC / SCADA": "PLC / SCADA",
    "Data Center Controls": "Kontrol Data Center",
    "IIoT & Fullstack": "IIoT & Fullstack",
    "OT Governance & Risk": "Tata Kelola & Risiko OT",
    "System Flow": "Alur Sistem",
    "Field Photos": "Foto Lapangan",
    "Inspect Case 01": "Periksa Kasus 01"
  };

  document.addEventListener("DOMContentLoaded", function () {
    var nodes = document.querySelectorAll("[data-i18n]");
    for (var i = 0; i < nodes.length; i += 1) {
      var el = nodes[i];
      var k = el.getAttribute("data-i18n");
      if (k && CRIT_I18N[k]) {
        if (el.dataset && !el.dataset.obpEnOrig) el.dataset.obpEnOrig = el.textContent;
        el.textContent = CRIT_I18N[k];
      }
    }
    var pills = document.querySelectorAll(".hero-lens-pill, .plate-tab-btn, .plate-caption-bar a");
    for (var j = 0; j < pills.length; j += 1) {
      var p = pills[j];
      var raw = (p.textContent || "").replace(/\s+/g, " ").trim();
      if (CRIT_PILLS[raw]) {
        if (p.dataset && !p.dataset.obpEn) p.dataset.obpEn = raw;
        p.textContent = CRIT_PILLS[raw];
        if (p.dataset) p.dataset.obpId = CRIT_PILLS[raw];
      }
    }
    var langLbl = document.getElementById("lang-toggle-label");
    if (langLbl) langLbl.textContent = "ID | EN";
    var themeLbl = document.getElementById("theme-toggle-label");
    if (themeLbl) {
      if (themeLbl.dataset && !themeLbl.dataset.obpEn) themeLbl.dataset.obpEn = themeLbl.textContent;
      themeLbl.textContent = root.dataset.theme === "dark" ? "Terang" : "Gelap";
    }
  });
})();
