/* Network-first HTML/code + offline fallback Service Worker for Oktafian Bayu Prakosa Engineering Workspace */
const CACHE_NAME = "obp-workspace-v7-1-0";
const CORE_ASSETS = [
  "./",
  "./index.html",
  "./404.html",
  "./manifest.webmanifest",
  "./styles/fonts.css",
  "./styles/tokens.css",
  "./styles/monograph.css",
  "./scripts/theme-boot.js",
  "./scripts/simulators.js",
  "./data/repos_snapshot.json",
  "./data/tokens.json",
  "./data/adrs.json",
  "./data/i18n_id.json",
  "./data/pdkb_metrics.json",
  "./data/motor_trip_envelope.json",
  "./data/plc_timing_trace.json",
  "./assets/diagrams/colab_05_fire_fusion_roc.svg",
  "./assets/diagrams/colab_06_plc_scan_cycle_timing.svg",
  "./assets/diagrams/colab_07_oklch_apca_matrix.svg",
  "./assets/favicon.svg",
  "./assets/icon-192.png",
  "./assets/icon-512.png",
  "./assets/diagrams/architecture_dualcore_emc.svg",
  "./assets/diagrams/inrush_debounce_curve.svg",
  "./assets/diagrams/saidi_comparison_2024.svg",
  "./assets/diagrams/milk_filling_timing_diagram.svg",
  "./assets/diagrams/3stage_escalation_matrix.svg",
  "./assets/diagrams/conceptual_cost_flow_dummy.svg",
  "./assets/diagrams/sha256_audit_lock_dummy.svg",
  "./assets/diagrams/system_architecture.svg",
  "./assets/diagrams/dual_controller_architecture.svg"
];

function isNetworkFirstPath(pathname, req) {
  if (req.mode === "navigate") return true;
  return /\.(?:html|css|js|json|xml|webmanifest)$/i.test(pathname) || pathname === "/" || pathname.endsWith("/");
}

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE_NAME).then(function (cache) {
      return cache.addAll(CORE_ASSETS);
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(
        keys.filter(function (k) { return k !== CACHE_NAME; }).map(function (k) { return caches.delete(k); })
      );
    }).then(function () {
      return self.clients.claim();
    })
  );
});

self.addEventListener("fetch", function (event) {
  if (event.request.method !== "GET") return;
  var url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;

  if (isNetworkFirstPath(url.pathname, event.request)) {
    event.respondWith(
      fetch(event.request).then(function (resp) {
        if (resp && resp.ok && resp.type === "basic") {
          var clone = resp.clone();
          caches.open(CACHE_NAME).then(function (cache) { cache.put(event.request, clone); });
        }
        return resp;
      }).catch(function () {
        return caches.match(event.request).then(function (cached) {
          if (cached) return cached;
          if (event.request.mode === "navigate") {
            return caches.match("./index.html");
          }
        });
      })
    );
    return;
  }

  event.respondWith(
    caches.match(event.request).then(function (cached) {
      if (cached) return cached;
      return fetch(event.request).then(function (resp) {
        if (resp && resp.ok && resp.type === "basic") {
          var copy = resp.clone();
          caches.open(CACHE_NAME).then(function (cache) { cache.put(event.request, copy); });
        }
        return resp;
      });
    })
  );
});
