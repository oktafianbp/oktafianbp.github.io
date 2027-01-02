/**
 * GET /api/edge-telemetry - Cached repository CI telemetry, Cloudflare edge colo metadata & Geo-Smart Framing.
 * Optional ?repo=<slug> allowlisted strictly against static data/repos_snapshot.json.
 */
const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
  "Cross-Origin-Resource-Policy": "cross-origin",
};

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

function problem(status, title, detail, instance) {
  return new Response(
    JSON.stringify({
      type: `https://oktafianbp.github.io/problems/${status}`,
      title,
      status,
      detail,
      instance,
    }),
    {
      status,
      headers: Object.assign({
        "Content-Type": "application/problem+json; charset=utf-8",
        "Cache-Control": "no-store",
      }, CORS_HEADERS),
    }
  );
}

function buildGeoFraming(countryCode) {
  const cc = String(countryCode || "XX").toUpperCase();
  if (cc === "ID") {
    return {
      country: cc,
      region_mode: "indonesia-national",
      badge_en: "ID Visitor · Nationwide On-Site Relocation & EN/ID Briefing",
      badge_id: "Pengunjung ID · Siap Relokasi Nasional & Briefing EN/ID",
      highlight_track: "power",
    };
  }
  if (["SG", "MY", "AU", "JP", "DE", "NL", "GB", "US"].includes(cc)) {
    return {
      country: cc,
      region_mode: "global-mnc",
      badge_en: `${cc} Visitor · IABEE Washington Accord + TOEFL 590 (Listening 63/68 C1)`,
      badge_id: `Pengunjung ${cc} · Akreditasi IABEE Washington Accord + TOEFL 590 C1`,
      highlight_track: "master",
    };
  }
  return {
    country: cc,
    region_mode: "international-default",
    badge_en: `Edge ${cc} · IABEE Washington Accord · Global & ID Relocation Ready`,
    badge_id: `Edge ${cc} · Akreditasi IABEE Washington Accord · Siap Relokasi`,
    highlight_track: "master",
  };
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const cf = context.request.cf || {};
  const repoParam = (url.searchParams.get("repo") || "").trim();

  const snapReq = new Request(new URL("/data/repos_snapshot.json", url.origin).toString());
  const snapRes = await context.env.ASSETS.fetch(snapReq);
  if (!snapRes.ok) {
    return problem(503, "Snapshot Unavailable", "Static telemetry snapshot could not be read.", url.pathname);
  }
  const snap = await snapRes.json();
  const repos = Array.isArray(snap.repos) ? snap.repos : [];

  if (repoParam) {
    const match = repos.find((r) => r && r.name === repoParam);
    if (!match) {
      return problem(400, "Invalid Repository Parameter", "Requested repository slug is not in the public allowlist.", url.pathname);
    }
    return new Response(
      JSON.stringify({
        origin: "cloudflare-pages",
        version: "2.1.0",
        colo: cf.colo || "EDGE",
        tls: cf.tlsVersion || "TLSv1.3",
        http: cf.httpProtocol || "HTTP/2",
        repo: match,
      }),
      {
        status: 200,
        headers: Object.assign({
          "Content-Type": "application/json; charset=utf-8",
          "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
        }, CORS_HEADERS),
      }
    );
  }

  let models3d = { count: 10, total_kb: 3475.4, budget_kb: 4200.0, codec: "EXT_meshopt_compression", textures: "EXT_texture_webp", clearcoat: true };
  try {
    const mmRes = await context.env.ASSETS.fetch(new Request(new URL("/data/models_manifest.json", url.origin).toString()));
    if (mmRes.ok) {
      const mm = await mmRes.json();
      const cnt = mm && mm.models ? Object.keys(mm.models).length : 10;
      const tot = mm && typeof mm.total_kb === "number" ? Number(mm.total_kb.toFixed(1)) : 3475.4;
      models3d = { count: cnt, total_kb: tot, budget_kb: 4200.0, codec: "EXT_meshopt_compression", textures: "EXT_texture_webp", clearcoat: true };
    }
  } catch (_e) {}

  const body = {
    origin: "cloudflare-pages",
    version: "2.1.0",
    colo: cf.colo || "EDGE",
    country: cf.country || "XX",
    tls: cf.tlsVersion || "TLSv1.3",
    http: cf.httpProtocol || "HTTP/2",
    generated_at: snap.generated_at || "2026-12-25",
    summary: snap.summary || { public_repos: repos.length, active_workflows: 10, workflows_passing: 10 },
    labs_count: 9,
    wasm_labs_count: 2,
    apps_count: 5,
    edge_endpoints_count: 13,
    models_3d: models3d,
    geo_framing: buildGeoFraming(cf.country || "XX"),
    repos,
  };

  return new Response(JSON.stringify(body), {
    status: 200,
    headers: Object.assign({
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "public, max-age=300, stale-while-revalidate=1800",
    }, CORS_HEADERS),
  });
}
