/* Service worker: network-first HTML/CSS/JS with MIME validation and lean core-shell precache. */
const CACHE_NAME = "obp-workspace-v21-0-0";
const CORE_ASSETS = [
  "./",
  "./index.html",
  "./id/",
  "./id/index.html",
  "./manifest.webmanifest",
  "./resume.json",
  "./styles/fonts.css?v=21.0.0",
  "./styles/tokens.css?v=21.0.0",
  "./styles/monograph.css?v=21.0.0",
  "./styles/v9_atelier.css?v=21.0.0",
  "./styles/v13_apps.css?v=21.0.0",
  "./scripts/theme-boot.js?v=21.0.0",
  "./scripts/main.js?v=21.0.0",
  "./data/i18n_id.json",
  "./data/i18n_phrases_id.json",
  "./data/repos_snapshot.json"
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
        .catch(() =>
          caches.match(req, { ignoreSearch: true }).then((hit) => {
            if (hit) return hit;
            if (req.mode === "navigate") {
              const isRoot = url.pathname === "/" || url.pathname === "/index.html";
              return caches.match(isRoot ? "./index.html" : "./404.html");
            }
            return undefined;
          })
        )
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
