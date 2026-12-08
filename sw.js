/* Service worker v17.0.0: network-first HTML/CSS/JS with MIME validation and stale-while-revalidate media. */
const CACHE_NAME = "obp-workspace-v17-0-0";
const CORE_ASSETS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./resume.json",
  "./llms.txt",
  "./.well-known/agent-card.json",
  "./styles/fonts.css?v=13.0.0",
  "./styles/tokens.css?v=13.0.0",
  "./styles/monograph.css?v=13.0.0",
  "./styles/v9_atelier.css?v=13.0.0",
  "./styles/v13_apps.css?v=14.0.0",
  "./styles/v14_3d_studio.css?v=14.0.0",
  "./styles/v15_webgl_3d.css?v=17.0.0",
  "./styles/v16_3d_experience.css?v=17.0.0",
  "./scripts/theme-boot.js?v=13.0.0",
  "./scripts/vendor/fuse.basic.min.js",
  "./scripts/vendor/metric-roll.js",
  "./scripts/main.js?v=14.0.0",
  "./scripts/v9_kinetic.js?v=14.0.0",
  "./scripts/v11_flagship.js?v=14.0.0",
  "./scripts/v12_copilot.js?v=14.0.0",
  "./scripts/v13_os.js?v=14.0.0",
  "./scripts/v14_3d_studio.js?v=14.0.0",
  "./scripts/v15_webgl_core.js?v=17.0.0",
  "./scripts/v15_scenes.js?v=17.0.0",
  "./scripts/vendor/three-pbr-bundle.min.js",
  "./scripts/v17_three_pbr_core.js?v=17.0.0",
  "./scripts/v16_showcase_3d.js?v=17.0.0",
  "./scripts/v16_3d_experience.js?v=17.0.0",
  "./scripts/lab_workbench.js?v=13.0.0",
  "./data/tokens.json",
  "./data/adrs.json",
  "./data/i18n_id.json",
  "./data/i18n_phrases_id.json",
  "./data/dossier_qa.json",
  "./data/sbom_summary.json",
  "./data/repos_snapshot.json",
  "./assets/media/solar_map.webp",
  "./assets/media/motor_rs485.webp",
  "./assets/media/paddy_field.webp",
  "./assets/media/p2_portal_concept.webp",
  "./scada/",
  "./plc-studio/",
  "./twin/",
  "./design-system/",
  "./api-docs/",
  "./projects/motor-scada/",
  "./projects/pln-20kv-pdkb/",
  "./projects/kkn-rth-cingkrang-solar/",
  "./projects/enterprise-cost-governance/",
  "./projects/s7-1200-plc-edge-iiot/",
  "./labs/"
];

function isNetworkFirstPath(pathname) {
  return (
    pathname.endsWith("/") ||
    pathname.endsWith(".html") ||
    pathname.endsWith(".css") ||
    pathname.endsWith(".js") ||
    pathname.endsWith("repos_snapshot.json") ||
    pathname.endsWith("resume.json") ||
    pathname.indexOf("/api/") !== -1
  );
}

function isValidMimeForPath(pathname, res) {
  if (!res || !res.ok) return false;
  const ct = (res.headers.get("content-type") || "").toLowerCase();
  if (pathname.endsWith(".css") && ct.indexOf("text/css") === -1) return false;
  if ((pathname.endsWith(".js") || pathname.endsWith(".mjs")) && ct.indexOf("javascript") === -1) return false;
  return true;
}

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) =>
      Promise.all(
        CORE_ASSETS.map((asset) =>
          fetch(new Request(asset, { cache: "reload" }))
            .then((res) => {
              const u = new URL(asset, self.location.href);
              if (isValidMimeForPath(u.pathname, res)) return cache.put(asset, res.clone());
              return null;
            })
            .catch(() => null)
        )
      )
    ).then(() => self.skipWaiting())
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
          if (isValidMimeForPath(url.pathname, res)) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => caches.match(req).then((hit) => hit || (req.mode === "navigate" ? caches.match("./index.html") : undefined)))
    );
    return;
  }

  event.respondWith(
    caches.open(CACHE_NAME).then((cache) =>
      cache.match(req).then((cached) => {
        const networkFetch = fetch(req)
          .then((res) => {
            if (isValidMimeForPath(url.pathname, res)) cache.put(req, res.clone());
            return res;
          })
          .catch(() => cached);
        return cached || networkFetch;
      })
    )
  );
});
