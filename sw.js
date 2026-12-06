/* Network-first MPA + offline fallback Service Worker (obp-workspace-v8-0-0) */
const CACHE_NAME = "obp-workspace-v8-1-0";
const CORE_ASSETS = [
  "./",
  "./index.html",
  "./404.html",
  "./manifest.webmanifest",
  "./styles/fonts.css",
  "./styles/tokens.css",
  "./styles/monograph.css",
  "./scripts/theme-boot.js",
  "./scripts/vendor/fuse.basic.min.js",
  "./scripts/main.js",
  "./scripts/simulators.js",
  "./scripts/vendor/uPlot.iife.min.js",
  "./scripts/vendor/uPlot.min.css",
  "./scripts/vendor/panzoom.min.js",
  "./scripts/vendor/metric-roll.js",
  "./projects/motor-scada/",
  "./projects/pln-20kv-pdkb-solar/",
  "./projects/enterprise-cost-governance/",
  "./projects/s7-1200-plc-edge-iiot/",
  "./labs/",
  "./labs/01-pln-20kv-pdkb-solar-lcoe/",
  "./labs/02-iec60947-motor-inrush-ct/",
  "./labs/03-edge-tinyml-emlearn-quantization/",
  "./labs/04-cost-governance-var-sha256/",
  "./labs/05-fire-multisensor-roc-calibration/",
  "./labs/06-plc-s7-1200-scan-interlock/",
  "./labs/07-design-system-oklch-apca/",
  "./data/repos_snapshot.json",
  "./data/tokens.json",
  "./data/adrs.json",
  "./data/i18n_id.json",
  "./data/portfolio_content.json"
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
