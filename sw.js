/* Oktafian Bayu Prakosa Engineering Monograph Service Worker v9.0.1 - True Stale-While-Revalidate + Network-First HTML */
const CACHE_NAME = "obp-workspace-v9-0-1";
const CORE_ASSETS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./resume.json",
  "./llms.txt",
  "./styles/fonts.css",
  "./styles/tokens.css",
  "./styles/monograph.css",
  "./styles/v9_atelier.css",
  "./scripts/theme-boot.js",
  "./scripts/vendor/fuse.basic.min.js",
  "./scripts/vendor/metric-roll.js",
  "./scripts/main.js",
  "./scripts/v9_kinetic.js",
  "./data/tokens.json",
  "./data/adrs.json",
  "./data/i18n_id.json",
  "./data/repos_snapshot.json",
  "./projects/motor-scada/",
  "./projects/pln-20kv-pdkb-solar/",
  "./projects/enterprise-cost-governance/",
  "./projects/s7-1200-plc-edge-iiot/",
  "./labs/"
];

function isNetworkFirstPath(pathname) {
  return (
    pathname.endsWith("/") ||
    pathname.endsWith(".html") ||
    pathname.endsWith("repos_snapshot.json") ||
    pathname.endsWith("resume.json") ||
    pathname.indexOf("/api/") !== -1
  );
}

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(CORE_ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.indexOf("/wasm/") !== -1 || url.pathname.indexOf("/api/") !== -1) return;

  if (req.mode === "navigate" || isNetworkFirstPath(url.pathname)) {
    event.respondWith(
      fetch(req, { cache: "no-cache" })
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => caches.match(req).then((hit) => hit || caches.match("./index.html")))
    );
    return;
  }

  // True Stale-While-Revalidate for styles, scripts, fonts, JSON, SVGs, WebPs
  event.respondWith(
    caches.open(CACHE_NAME).then((cache) =>
      cache.match(req).then((cached) => {
        const networkFetch = fetch(req)
          .then((res) => {
            if (res && res.ok) cache.put(req, res.clone());
            return res;
          })
          .catch(() => cached);
        return cached || networkFetch;
      })
    )
  );
});
