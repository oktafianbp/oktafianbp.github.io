/**
 * GET /api/edge-telemetry - Cached repository CI telemetry + Cloudflare edge colo metadata.
 * Optional ?repo=<slug> allowlisted strictly against static data/repos_snapshot.json.
 */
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
      headers: {
        "Content-Type": "application/problem+json; charset=utf-8",
        "Cache-Control": "no-store",
      },
    }
  );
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
        colo: cf.colo || "EDGE",
        tls: cf.tlsVersion || "TLSv1.3",
        http: cf.httpProtocol || "HTTP/2",
        repo: match,
      }),
      {
        status: 200,
        headers: {
          "Content-Type": "application/json; charset=utf-8",
          "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
        },
      }
    );
  }

  const body = {
    origin: "cloudflare-pages",
    version: "12.0.0",
    colo: cf.colo || "EDGE",
    country: cf.country || "XX",
    tls: cf.tlsVersion || "TLSv1.3",
    http: cf.httpProtocol || "HTTP/2",
    generated_at: snap.generated_at || "2026-12-07",
    summary: snap.summary || { public_repos: repos.length, active_workflows: 11, workflows_passing: 11 },
    labs_count: 9,
    wasm_labs_count: 2,
    edge_endpoints_count: 11,
    repos,
  };

  return new Response(JSON.stringify(body), {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Access-Control-Allow-Origin": "*",
      "Cross-Origin-Resource-Policy": "cross-origin",
      "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
    },
  });
}
