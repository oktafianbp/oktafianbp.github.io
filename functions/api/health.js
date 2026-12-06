/**
 * GET /api/health - Zero-upstream edge health probe (<1 ms CPU).
 */
export async function onRequestGet(context) {
  const cf = context.request.cf || {};
  const payload = {
    status: "ok",
    service: "oktafianbp-portfolio-edge",
    version: "9.0.0",
    origin: "cloudflare-pages",
    colo: cf.colo || "EDGE",
    country: cf.country || "XX",
    tls: cf.tlsVersion || "TLSv1.3",
    http: cf.httpProtocol || "HTTP/2",
    timestamp_utc: new Date().toISOString(),
  };
  return new Response(JSON.stringify(payload, null, 2) + "\n", {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
}
