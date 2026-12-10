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
    kicker: "TRACK A // POWER, PROTECTION & PLC/SCADA",
    m1Label: "PT PLN 20 kV PDKB",
    m1Val: "18,143.2 kWh",
    m1Sub: "347 jobs · 0 K3",
    m2Label: "15 kW MOTOR SCADA",
    m2Val: "< 10 ms HMI",
    m2Sub: "300/5 A · >= 29.49 A",
    m3Label: "SIEMENS S7-1200",
    m3Val: "0 Overlaps",
    m3Sub: "NC E-Stop · 10k scans",
    footer: "IABEE Washington Accord · TOEFL 590 (Listening C1) · oktafianbp.github.io/?track=power",
  },
  systems: {
    kicker: "TRACK B // IIOT, EDGE TELEMETRY & ENTERPRISE SOFTWARE",
    m1Label: "ENTERPRISE LARAVEL",
    m1Val: "394 Tests",
    m1Sub: ">6,255 checks · SHA-256",
    m2Label: "UII 4G LTE + TINYML",
    m2Val: "93.34% Acc",
    m2Sub: "56 B SRAM · n = 50",
    m3Label: "DEVSECOPS & EDGE",
    m3Val: "13 Live APIs",
    m3Sub: "Remote MCP · 0 CVEs",
    footer: "OWASP Top 10:2025 · -85% ETag · 40-char SHA CI · oktafianbp.github.io/?track=systems",
  },
  master: {
    kicker: "MASTER HYBRID // OT-IT SYSTEMS ARCHITECT (REV 18.2)",
    m1Label: "PT PLN 20 kV PDKB",
    m1Val: "18,143.2 kWh",
    m1Sub: "347 jobs · 87.6% PV",
    m2Label: "15 kW SCADA & PLC",
    m2Val: "< 10 ms / 0 Ovlp",
    m2Sub: "FreeRTOS · S7-1200",
    m3Label: "AUDITED SOFTWARE",
    m3Val: "394 Tests · 0 CVE",
    m3Sub: "SHA-256 · 9 Colab+2 WASM",
    footer: "Oktafian Bayu Prakosa, S.T. · UII IABEE · ETS TOEFL 590 C1 · Global Relocation",
  },
};

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const raw = (url.searchParams.get("track") || "master").toLowerCase();
  const track = raw === "power" || raw === "systems" ? raw : "master";
  const c = TRACK_CARDS[track];
  const colo = (context.request.cf && context.request.cf.colo) ? String(context.request.cf.colo) : "EDGE";

  const svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="210" viewBox="0 0 640 210" role="img" aria-label="Oktafian Bayu Prakosa Verified Engineering Card">',
    '  <rect x="0.5" y="0.5" width="639" height="209" rx="12" fill="#11161C" stroke="#2D3B48"/>',
    '  <rect x="1" y="1" width="638" height="3" rx="2" fill="#34D399"/>',
    '  <text x="22" y="30" fill="#5EEAD4" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" font-weight="700">' + esc(c.kicker) + '</text>',
    '  <text x="618" y="30" text-anchor="end" fill="#A3B1C2" font-family="ui-monospace,monospace" font-size="10.5">CF ' + esc(colo) + ' · REV 18.2</text>',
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

  return new Response(svg, {
    status: 200,
    headers: Object.assign({
      "Content-Type": "image/svg+xml; charset=utf-8",
      "Cache-Control": "public, max-age=900",
    }, CORS_HEADERS),
  });
}
