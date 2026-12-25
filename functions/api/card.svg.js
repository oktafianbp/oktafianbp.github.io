/**
 * GET /api/card.svg?track=power|systems|master
 * Renders a crisp Swiss-Industrial 640x210 SVG Engineering Proof Card at the Edge.
 */
const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
  "Cross-Origin-Resource-Policy": "cross-origin",
};

const TRACK_CARDS = {
  power: {
    kicker: "ELECTRICAL, POWER & AUTOMATION FOCUS",
    m1Label: "20 kV PDKB (WINDOW A)",
    m1Val: "-53.4% SAIDI",
    m1Sub: "-68.4% SAIFI · 0 HSE/K3",
    m2Label: "15 kW MOTOR SCADA",
    m2Val: "10 ms / 500 ms",
    m2Sub: "Core 0 HMI / Core 1 OT",
    m3Label: "SIEMENS S7-1200",
    m3Val: "0 Overlaps (Sim)",
    m3Sub: "NC E-Stop · 10k fuzzer",
    footer: "IABEE Washington Accord · TOEFL 590 (Listening C1) · oktafianbp.github.io/",
  },
  systems: {
    kicker: "IIOT, EMBEDDED & ENTERPRISE SOFTWARE",
    m1Label: "ENTERPRISE LARAVEL",
    m1Val: "394 Tests",
    m1Sub: "> 6,255 checks · SHA-256",
    m2Label: "UII 4G LTE THESIS",
    m2Val: "93.34% FC-28",
    m2Sub: "n = 50 · 12 V 7 Ah SLA",
    m3Label: "DEVSECOPS & EDGE",
    m3Val: "13 Live APIs",
    m3Sub: "Remote MCP · 0 CVEs",
    footer: "OWASP Top 10 · -85% ETag · 40-char SHA CI · oktafianbp.github.io/",
  },
  master: {
    kicker: "ELECTRICAL, AUTOMATION & INDUSTRIAL SOFTWARE (OT-IT)",
    m1Label: "20 kV PDKB (WINDOW A)",
    m1Val: "-53.4% SAIDI",
    m1Sub: "-68.4% SAIFI · JUPAMU DOI",
    m2Label: "15 kW SCADA & PLC",
    m2Val: "10 ms / 0 Ovlp",
    m2Sub: "FreeRTOS · S7-1200",
    m3Label: "AUDITED SOFTWARE",
    m3Val: "394 Tests · 0 CVE",
    m3Sub: "SHA-256 · 9 Colab+2 WASM",
    footer: "Oktafian Bayu Prakosa, S.T. · UII IABEE · ETS TOEFL 590 C1 · Global Relocation",
  },
};

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

function weakEtag(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i += 1) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return `W/"card-${(h >>> 0).toString(16)}"`;
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const raw = (url.searchParams.get("track") || "master").toLowerCase();
  const track = raw === "power" || raw === "systems" ? raw : "master";
  const c = TRACK_CARDS[track];

  const svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="210" viewBox="0 0 640 210" role="img" aria-label="Oktafian Bayu Prakosa Verified Engineering Card">',
    '  <title>Oktafian Bayu Prakosa, S.T. - ' + esc(c.kicker) + '</title>',
    '  <desc>' + esc(`${c.m1Label}: ${c.m1Val} (${c.m1Sub}); ${c.m2Label}: ${c.m2Val} (${c.m2Sub}); ${c.m3Label}: ${c.m3Val} (${c.m3Sub})`) + '</desc>',
    '  <rect x="0.5" y="0.5" width="639" height="209" rx="12" fill="#0E1114" stroke="#2D3B48"/>',
    '  <rect x="1" y="1" width="638" height="3" rx="2" fill="#34D399"/>',
    '  <text x="22" y="30" fill="#5EEAD4" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" font-weight="700">' + esc(c.kicker) + '</text>',
    '  <text x="618" y="30" text-anchor="end" fill="#A3B1C2" font-family="ui-monospace,monospace" font-size="10.5">VERIFIED LIVE</text>',
    '  <text x="22" y="56" fill="#F3F5F7" font-family="system-ui,-apple-system,Segoe UI,sans-serif" font-size="19" font-weight="700">Oktafian Bayu Prakosa, S.T.</text>',
    '  <rect x="22" y="72" width="190" height="88" rx="8" fill="#18212A" stroke="#2A3744"/>',
    '  <text x="34" y="92" fill="#A3B1C2" font-family="ui-monospace,monospace" font-size="10" font-weight="700">' + esc(c.m1Label) + '</text>',
    '  <text x="34" y="121" fill="#34D399" font-family="ui-monospace,monospace" font-size="20" font-weight="700">' + esc(c.m1Val) + '</text>',
    '  <text x="34" y="144" fill="#CBD5E1" font-family="system-ui,sans-serif" font-size="11.5">' + esc(c.m1Sub) + '</text>',
    '  <rect x="225" y="72" width="190" height="88" rx="8" fill="#18212A" stroke="#2A3744"/>',
    '  <text x="237" y="92" fill="#A3B1C2" font-family="ui-monospace,monospace" font-size="10" font-weight="700">' + esc(c.m2Label) + '</text>',
    '  <text x="237" y="121" fill="#60A5FA" font-family="ui-monospace,monospace" font-size="20" font-weight="700">' + esc(c.m2Val) + '</text>',
    '  <text x="237" y="144" fill="#CBD5E1" font-family="system-ui,sans-serif" font-size="11.5">' + esc(c.m2Sub) + '</text>',
    '  <rect x="428" y="72" width="190" height="88" rx="8" fill="#18212A" stroke="#2A3744"/>',
    '  <text x="440" y="92" fill="#A3B1C2" font-family="ui-monospace,monospace" font-size="10" font-weight="700">' + esc(c.m3Label) + '</text>',
    '  <text x="440" y="121" fill="#FBBF24" font-family="ui-monospace,monospace" font-size="19" font-weight="700">' + esc(c.m3Val) + '</text>',
    '  <text x="440" y="144" fill="#CBD5E1" font-family="system-ui,sans-serif" font-size="11.5">' + esc(c.m3Sub) + '</text>',
    '  <text x="22" y="188" fill="#A3B1C2" font-family="ui-monospace,monospace" font-size="10.5">' + esc(c.footer) + '</text>',
    '</svg>\n',
  ].join("\n");

  const etag = weakEtag(svg);
  const headers = Object.assign({
    "Content-Type": "image/svg+xml; charset=utf-8",
    "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
    "ETag": etag,
  }, CORS_HEADERS);
  if (context.request.headers.get("If-None-Match") === etag) {
    return new Response(null, { status: 304, headers });
  }
  return new Response(svg, { status: 200, headers });
}
