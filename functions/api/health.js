/**
 * GET /api/health - Zero-upstream edge health probe (<1 ms CPU).
 */
export async function onRequestGet(context) {
  const cf = context.request.cf || {};
  const payload = {
    status: "ok",
    service: "oktafianbp-industrial-os-edge",
    version: "18.1.0",
    origin: "cloudflare-pages",
    colo: cf.colo || "EDGE",
    country: cf.country || "XX",
    tls: cf.tlsVersion || "TLSv1.3",
    http: cf.httpProtocol || "HTTP/2",
    apps: ["/scada/", "/plc-studio/", "/twin/", "/design-system/", "/api-docs/"],
    endpoints: [
      "/api/health",
      "/api/edge-telemetry",
      "/api/badge.svg",
      "/api/card.svg",
      "/api/openapi.json",
      "/api/mcp",
      "/api/calc-motor",
      "/api/interview-ics",
      "/api/jd-match",
      "/api/ask",
      "/api/vcard",
      "/api/dossier",
      "/api/contact",
    ],
    timestamp_utc: new Date().toISOString(),
  };
  return new Response(JSON.stringify(payload, null, 2) + "\n", {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Access-Control-Allow-Origin": "*",
      "Cross-Origin-Resource-Policy": "cross-origin",
      "Cache-Control": "no-store",
    },
  });
}
