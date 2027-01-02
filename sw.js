/* Service worker: dual-cache (workspace + 3D assets), network-first shell, MIME validation. */
const CACHE_NAME = "obp-workspace-20261231a";
const ASSETS_3D_CACHE = "obp-3d-assets-20261231a";
const ALLOWED_CACHES = [CACHE_NAME, ASSETS_3D_CACHE];
const CORE_ASSETS = [
  "./",
  "./id/",
  "./skills/",
  "./about/",
  "./404.html",
  "./manifest.webmanifest",
  "./resume.json",
  "./styles/tokens.css?v=20261231a",
  "./styles/core.min.css?v=20261231a",
  "./styles/deferred.min.css?v=20261231a",
  "./styles/home-btf.min.css?v=20261231a",
  "./scripts/theme-boot.js?v=20261231a",
  "./scripts/notfound.js?v=20261231a",
  "./scripts/main.js?v=20261231a",
  "./scripts/digital-twin-sim.js?v=20261231a",
  "./scripts/reactive-schematic.js?v=20261231a",
  "./data/i18n_id.json",
  "./data/i18n_phrases_id.json",
  "./data/repos_snapshot.json",
  "./data/models_manifest.json",
  "./data/search_index.json"
];

function is3dAssetPath(pathname) {
  return (
    pathname.indexOf("/assets/models/") !== -1 ||
    pathname.endsWith(".glb") ||
    pathname.endsWith(".avif")
  );
}

function isNetworkFirstPath(pathname) {
  return (
    pathname.endsWith("/") ||
    pathname.endsWith(".html") ||
    pathname.endsWith(".css") ||
    pathname.endsWith(".js") ||
    pathname.endsWith("repos_snapshot.json") ||
    pathname.endsWith("models_manifest.json") ||
    pathname.endsWith("resume.json") ||
    pathname.indexOf("/api/") !== -1
  );
}

function isValidMimeForPath(pathname, res) {
  if (!res || !res.ok || (res.type && res.type !== "basic")) return false;
  const ct = (res.headers.get("content-type") || "").toLowerCase();
  if (pathname.endsWith(".css") && ct.indexOf("text/css") === -1) return false;
  if ((pathname.endsWith(".js") || pathname.endsWith(".mjs")) && ct.indexOf("javascript") === -1) return false;
  if (pathname.endsWith(".json") && ct.indexOf("application/json") === -1 && ct.indexOf("+json") === -1) return false;
  if (pathname.endsWith(".glb") && ct.indexOf("gltf") === -1 && ct.indexOf("octet-stream") === -1) return false;
  if (pathname.endsWith(".webp") && ct.indexOf("image/webp") === -1) return false;
  if (pathname.endsWith(".avif") && ct.indexOf("image/avif") === -1) return false;
  if (pathname.endsWith(".svg") && ct.indexOf("image/svg+xml") === -1) return false;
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
      .then((keys) => Promise.all(keys.filter((k) => ALLOWED_CACHES.indexOf(k) === -1).map((k) => caches.delete(k))))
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
    let cacheWritePromise = Promise.resolve();
    const responsePromise = fetch(req, { cache: "no-cache" })
      .then((res) => {
        if (isValidMimeForPath(url.pathname, res)) {
          const copy = res.clone();
          cacheWritePromise = caches.open(CACHE_NAME).then((c) => c.put(req, copy)).catch(() => null);
        }
        return res;
      })
      .catch(() =>
        caches.match(req, { ignoreSearch: true }).then((hit) => {
          if (hit) return hit;
          if (req.mode === "navigate") {
            const isRoot = url.pathname === "/" || url.pathname === "/index.html";
            return caches.match(isRoot ? "./" : "./404.html").then((fallback) => {
              if (fallback) return fallback;
              return caches.match("./").then((rootHit) => rootHit || Response.error());
            });
          }
          return Response.error();
        })
      );
    event.respondWith(responsePromise);
    event.waitUntil(responsePromise.then(() => cacheWritePromise, () => null));
    return;
  }

  const targetCache = is3dAssetPath(url.pathname) ? ASSETS_3D_CACHE : CACHE_NAME;
  const swrFlow = caches.open(targetCache).then((cache) =>
    cache.match(req).then((cached) => {
      const networkFetch = fetch(req)
        .then((res) => {
          if (isValidMimeForPath(url.pathname, res)) {
            return cache.put(req, res.clone()).catch(() => null).then(() => res);
          }
          return res;
        })
        .catch(() => cached || Response.error());
      return { response: cached || networkFetch, bgWork: networkFetch };
    })
  );
  event.respondWith(swrFlow.then((f) => f.response));
  event.waitUntil(swrFlow.then((f) => f.bgWork).catch(() => null));
});
