(function () {
  var root = document.documentElement;
  try {
    var saved = localStorage.getItem("obp-theme-v9");
    root.dataset.theme = saved === "dark" ? "dark" : "light";
  } catch (_e) {
    root.dataset.theme = "light";
  }

  // CSP-safe non-blocking stylesheet promoter (zero inline onload handlers).
  function enableDeferredCss() {
    var links = document.querySelectorAll("link[data-defer-css]");
    for (var j = 0; j < links.length; j += 1) {
      if (links[j].media !== "all") links[j].media = "all";
    }
    if (window.location.hash && window.location.hash.length > 1) {
      var hashId = window.location.hash.slice(1);
      window.requestAnimationFrame(function () {
        var el = document.getElementById(hashId);
        if (el) el.scrollIntoView({ behavior: "auto", block: "start" });
      });
    }
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      if (typeof window.requestAnimationFrame === "function") {
        window.requestAnimationFrame(enableDeferredCss);
      } else {
        enableDeferredCss();
      }
    }, { once: true });
  } else {
    enableDeferredCss();
  }

  // Canonicalize address bar on HTTP(S): collapse duplicate slashes and strip trailing /index.html.
  var rawPath = window.location.pathname || "/";
  var cleanPath = rawPath.replace(/\/{2,}/g, "/").replace(/\/index\.html$/i, "/");
  if (
    window.location.protocol !== "file:" &&
    rawPath !== cleanPath &&
    typeof history !== "undefined" &&
    typeof history.replaceState === "function"
  ) {
    try {
      history.replaceState(null, "", cleanPath + (window.location.search || "") + (window.location.hash || ""));
    } catch (_rp) {}
  }

  // Pure build-time static /id/ pages need zero runtime JS text hydration.
  if (root.getAttribute("data-static-lang") === "id") {
    root.lang = "id";
    return;
  }

  // Compatibility redirect: ?lang=id on pages with static /id/ builds redirects cleanly before paint.
  var isId = false;
  try {
    var sp = new URLSearchParams(window.location.search);
    var qLang = sp.get("lang");
    var normPath = cleanPath;
    var legacySlugMap = {
      "/projects/pln-20kv-pdkb-solar/": "/projects/pln-20kv-pdkb/",
      "/projects/pln-20kv-pdkb-solar": "/projects/pln-20kv-pdkb/",
      "/projects/s7-1200-plc-edge-iiot/": "/projects/s7-1200-plc-suite/",
      "/projects/s7-1200-plc-edge-iiot": "/projects/s7-1200-plc-suite/"
    };
    if (legacySlugMap[normPath]) normPath = legacySlugMap[normPath];
    if (qLang === "id" && window.location.protocol !== "file:") {
      var target = null;
      if (normPath === "/") target = "/id/";
      else if (/^\/(?:projects(?:\/[^\/]+)?\/?|3d-showcase\/?)$/.test(normPath)) {
        target = "/id" + (normPath.endsWith("/") ? normPath : (normPath + "/"));
      }
      if (target) {
        sp.delete("lang");
        var qs = sp.toString();
        localStorage.setItem("obp-lang", "id");
        window.location.replace(target + (qs ? "?" + qs : "") + (window.location.hash || ""));
        return;
      }
    }
    var hasStaticIdSibling = (normPath === "/" || /^\/(?:projects(?:\/[^\/]+)?\/?|3d-showcase\/?)$/.test(normPath));
    // Never inject partial Indonesian navbar strings onto static English pages that have a full /id/ counterpart.
    isId = (!hasStaticIdSibling) && (qLang === "id" || (!qLang && localStorage.getItem("obp-lang") === "id"));
  } catch (_e2) {}
  if (!isId) return;

  root.lang = "id";
  var CRIT_I18N = {
    "top.avail": "TERSEDIA · SIAP GLOBAL",
    "top.proofs": "5 Bukti Terverifikasi",
    "top.scorecard": "Checklist Rekruter",
    "nav.apps": "Aplikasi",
    "nav.matcher": "Ringkasan",
    "nav.work": "Karya",
    "nav.skills": "Keahlian",
    "nav.labs": "Lab (9)",
    "nav.about": "Profil",
    "nav.ask": "Tanya",
    "nav.jump": "Cari",
    "nav.contact": "Kontak / Rekrut",
    "nav.menu": "Menu",
    "hero.kicker": "TEKNIK ELEKTRO, OTOMASI & PERANGKAT LUNAK INDUSTRI (OT-IT) · INDONESIA / GLOBAL",
    "hero.h1": "Insinyur Elektro, Otomasi & Perangkat Lunak Industri: Daya 20 kV, Proteksi Motor, PLC/SCADA & API Teraudit.",
    "hero.lead": "Oktafian Bayu Prakosa, S.T. (Teknik Elektro UII terakreditasi IABEE Washington Accord, ETS TOEFL ITP 590) merancang panel proteksi motor 3 fasa 15 kW, interlock PLC Siemens S7-1200, studi keandalan distribusi 20 kV (SAIDI Jendela A -53,4%, SAIFI -68,4%, 0 insiden HSE/K3), serta platform tata kelola biaya Laravel 11 terverifikasi 394 tes otomatis.",
    "hero.cta_primary": "Unduh Master CV (PDF)",
    "hero.cta_secondary": "Telusuri 9 Studi Kasus",
    "hero.cta_gmail": "Hubungi / Jadwal",
    "hero.proof_strip": "9 Proyek Terpasang & Bangku Uji · 9 Lab Colab Pro (+2 Python WASM) · 10/10 CI Publik Hijau · 10 Model 3D Blender GLB",
    "hero.plate_kicker": "TAMPILAN SISTEM 3D INTERAKTIF",
    "hero.btn_load_3d": "Muat Visual 3D",
    "hero.btn_scan": "Uji Alur Sinyal",
    "hero.btn_top": "Sudut Atas",
    "top.engine3d": "3D: Penuh",
    "hero.stage_caption_default": "Aktif: Pratinjau 3D motor 15 kW & bus sinyal OT-IT (as-built 25,64 A, 10 ms Web HMI Core 0 / 500 ms OT Core 1). Klik Muat Visual 3D atau Alur Sistem.",
    "matcher.kicker": "01 / PROFIL NILAI HARI-1 TERPADU · BUKTI LAPANGAN & INDUSTRI",
    "matcher.heading": "Nilai Kerja & Pengalaman Nyata Oktafian Sejak Hari Pertama"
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
    var langLbl = document.getElementById("lang-toggle-label");
    if (langLbl) langLbl.textContent = "ID | EN";
    var themeLbl = document.getElementById("theme-toggle-label");
    if (themeLbl) {
      if (themeLbl.dataset && !themeLbl.dataset.obpEn) themeLbl.dataset.obpEn = themeLbl.textContent;
      themeLbl.textContent = root.dataset.theme === "dark" ? "Terang" : "Gelap";
    }
  });
})();
