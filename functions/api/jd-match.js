/**
 * GET /api/jd-match?preset=power|automation|datacenter|software|risk
 * POST /api/jd-match { "jd": "..." }
 * Serverless deterministic Recruiter JD-to-Evidence API (<2 ms CPU, $0 cost, zero hallucination).
 * Synchronized 1:1 with oktafianbp.github.io #role-matcher and automation/career_os_cli.py.
 */
const PRESETS = {
  power: "Electrical Power Distribution Engineer - 20 kV switchgear, PDKB live-line maintenance, IEEE 1366 SAIDI SAIFI reliability, PUIL 2020, IEC 60947 motor protection, ETAP, Solar PV off-grid lighting, TOEFL >= 550.",
  automation: "Industrial Automation & PLC/SCADA Engineer - Siemens S7-1200 TIA Portal (LAD FBD SCL), Beckhoff TwinCAT 3, Modbus RTU RS-485, ANSI/ISA-101 HMI, IEC 61131-3 interlocks, E-Stop NC safety.",
  datacenter: "Data Center Critical Infrastructure & Controls Engineer - 20 kV / 380 VAC electrical distribution, BMS/SCADA Modbus RS-485, PT100 thermal telemetry, 300/5 A CT coordination, shift-ready, C1 English listening.",
  software: "Industrial IoT & Full-Stack Systems Engineer - ESP32 Dual-Core FreeRTOS, MQTT Sparkplug B, Laravel 11 PHP 8.3, MySQL 8.0, Python SciPy, Docker, GitLab CI/CD, OWASP Top 10:2025, Cloudflare Edge.",
  risk: "Technology Risk & OT Security Consulting (Big 4) - Purdue ISA-95 segmentation, SHA-256 tamper-evident audit trails, role-based Segregation of Duties (RBAC), OWASP Top 10:2025, CycloneDX SBOM, IEEE 1366 ESG.",
};

const RULES = [
  { kw: ["20 kv", "pdkb", "pln", "switchgear", "substation", "distribution", "grid", "etap", "puil", "jaringan", "gardu"], tag: "20 kV Distribution & PDKB Live-Line", track: "power", proofId: "pln" },
  { kw: ["ieee 1366", "saidi", "saifi", "reliability", "outage", "esg"], tag: "IEEE 1366 Reliability (SAIDI/SAIFI) & ESG", track: "power", proofId: "pln" },
  { kw: ["solar", "pv", "plts", "renewable", "lcoe", "pvlib", "bess", "energy"], tag: "Community-Service Solar LED Lighting Study (JUPAMU DOI)", track: "power", proofId: "pln" },
  { kw: ["motor", "iec 60947", "inrush", "contactor", "ct ", "300/5", "pt100", "protection", "proteksi", "pm2230", "ac-3", "thermal"], tag: "15 kW IEC 60947 Motor Protection & CT Sizing", track: "power", proofId: "motor" },
  { kw: ["plc", "siemens", "s7-1200", "tia portal", "twincat", "beckhoff", "lad", "fbd", "scl", "iec 61131", "interlock", "e-stop", "automation", "otomasi"], tag: "Siemens S7-1200 & Beckhoff TwinCAT 3 PLC", track: "power", proofId: "plc" },
  { kw: ["scada", "hmi", "modbus", "rs485", "rs-485", "isa-101", "iec 63303", "isa-18.2", "bms", "controls", "data center", "telemetry"], tag: "Modbus RS-485 & < 10 ms Web SCADA / HMI", track: "power", proofId: "motor" },
  { kw: ["purdue", "isa-95", "iec 62443", "nist", "ot security", "ot-it", "segmentation", "industrial security"], tag: "Purdue ISA-95 & OT Segmentation (aligned with IEC 62443)", track: "risk", proofId: "motor" },
  { kw: ["iso 37001", "segregation", "rbac", "governance", "compliance", "big 4", "technology risk", "tech risk", "advisory", "risk"], tag: "Role-Based Access Control (RBAC) & Segregation of Duties", track: "risk", proofId: "cost" },
  { kw: ["sha-256", "sha256", "tamper", "audit", "immutable", "hash chain", "ledger"], tag: "SHA-256 Tamper-Evident Audit Chain", track: "risk", proofId: "cost" },
  { kw: ["owasp", "zero-trust", "security", "appsec", "csp", "turnstile"], tag: "OWASP Top 10:2025 & Zero-Trust AppSec", track: "risk", proofId: "cost" },
  { kw: ["sbom", "cyclonedx", "ci/cd", "devsecops", "github actions", "gitlab", "docker", "osv", "gitleaks"], tag: "CycloneDX 1.6 SBOM & DevSecOps CI/CD", track: "systems", proofId: "labs" },
  { kw: ["laravel", "php", "mysql", "fullstack", "full-stack", "backend", "api", "rest", "etag", "phpunit", "software", "web"], tag: "Laravel 11 / PHP 8.3 (394 Automated Tests)", track: "systems", proofId: "cost" },
  { kw: ["esp32", "freertos", "iiot", "iot", "embedded", "firmware", "emc", "opto", "mqtt", "sparkplug", "4g", "lte"], tag: "ESP32 Dual-Core FreeRTOS & 5 kV Isolation", track: "systems", proofId: "iiot" },
  { kw: ["tinyml", "naive bayes", "emlearn", "machine learning", "sensor fusion", "roc", "sensor"], tag: "Edge ML & Sensor Telemetry (93.34% FC-28, n = 50)", track: "systems", proofId: "iiot" },
  { kw: ["python", "scipy", "pandapower", "wasm", "colab", "simulation", "cloudflare"], tag: "Python SciPy / Colab (9 Labs) & Cloudflare Edge", track: "systems", proofId: "labs" },
  { kw: ["toefl", "english", "inggris", "iabee", "washington accord", "global", "relocation", "international", "c1"], tag: "IABEE Washington Accord & TOEFL 590 (C1 L)", track: "hybrid", proofId: "pln" },
];

const PROOFS = {
  motor: {
    id: "motor",
    title: "15 kW 3-Phase Motor Protection & Dual-Core FreeRTOS Web SCADA",
    org: "PT INKA (Persero)",
    case_study: "https://oktafianbp.github.io/projects/motor-scada/",
    wasm_lab: "https://oktafianbp.github.io/labs/02-iec60947-motor-inrush-ct/wasm/",
    colab: "https://colab.research.google.com/github/oktafianbp/industrial-3phase-motor-protection-scada/blob/main/notebooks/02_iec60947_motor_inrush_and_ct_coordination.ipynb",
  },
  pln: {
    id: "pln",
    title: "PT PLN 20 kV Live-Line (PDKB) IEEE 1366 Study & JUPAMU Solar LED Study",
    org: "PT PLN (Persero) & JUPAMU DOI",
    case_study: "https://oktafianbp.github.io/projects/pln-20kv-pdkb/",
    colab: "https://colab.research.google.com/github/oktafianbp/power-grid-pdkb-and-solar-pv-engineering/blob/main/notebooks/01_ieee1366_pdkb_and_pvlib_solar_lcoe.ipynb",
  },
  plc: {
    id: "plc",
    title: "Siemens SIMATIC S7-1200 (TIA Portal) & Beckhoff TwinCAT 3 Suite",
    org: "10 IEC 61131-3 LAD/FBD/SCL Modules",
    case_study: "https://oktafianbp.github.io/projects/s7-1200-plc-suite/",
    wasm_lab: "https://oktafianbp.github.io/labs/06-plc-s7-1200-scan-interlock/wasm/",
    colab: "https://colab.research.google.com/github/oktafianbp/siemens-s7-1200-plc-automation-suite/blob/main/notebooks/06_iec61131_plc_scan_cycle_and_safety_interlocks.ipynb",
  },
  cost: {
    id: "cost",
    title: "Multi-Division Manufacturing Cost Governance & Pricing Automation",
    org: "PT INKA (Persero) · 394 Automated Tests",
    case_study: "https://oktafianbp.github.io/projects/enterprise-cost-governance/",
    colab: "https://colab.research.google.com/github/oktafianbp/enterprise-manufacturing-cost-governance/blob/main/notebooks/04_big4_cost_risk_montecarlo_and_sha256_audit.ipynb",
  },
  iiot: {
    id: "iiot",
    title: "Solar 4G LTE Paddy Telemetry & Forest Fire / Hydroponic Nodes",
    org: "UII Thesis (93.34% FC-28 Moisture, n=50)",
    case_study: "https://oktafianbp.github.io/projects/solar-paddy-telemetry/",
    colab: "https://colab.research.google.com/github/oktafianbp/solar-iot-paddy-field-telemetry/blob/main/notebooks/03_edge_ml_naive_bayes_vs_emlearn_tinyml.ipynb",
  },
  labs: {
    id: "labs",
    title: "9 Verified Google Colab Labs + 2 Pyodide WASM Apps + Cloudflare Edge",
    org: "10/10 GitHub CI Green · CycloneDX 1.6 SBOM",
    case_study: "https://oktafianbp.github.io/labs/",
    colab: "https://oktafianbp.github.io/resume.json",
  },
};

const TRACKS = {
  power: {
    code: "MASTER_OT_IT",
    badge: "MASTER CV (OT-IT) · POWER, PROTECTION & PLC/SCADA",
    cv_pdf: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
    portfolio: "https://oktafianbp.github.io/",
  },
  systems: {
    code: "MASTER_OT_IT",
    badge: "MASTER CV (OT-IT) · IIOT, EMBEDDED & ENTERPRISE SOFTWARE",
    cv_pdf: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
    portfolio: "https://oktafianbp.github.io/",
  },
  risk: {
    code: "MASTER_OT_IT",
    badge: "MASTER CV (OT-IT) · OT CYBER, RISK & GOVERNANCE",
    cv_pdf: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
    portfolio: "https://oktafianbp.github.io/",
  },
  hybrid: {
    code: "MASTER_OT_IT",
    badge: "MASTER CV (OT-IT) · ELECTRICAL, AUTOMATION & INDUSTRIAL SOFTWARE",
    cv_pdf: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
    portfolio: "https://oktafianbp.github.io/",
  },
};

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
  "Cross-Origin-Resource-Policy": "cross-origin",
};

function evaluate(rawText, origin) {
  const low = ` ${(rawText || "").toLowerCase()} `;
  const matched = [];
  const pScores = { motor: 0, pln: 0, plc: 0, cost: 0, iiot: 0, labs: 0 };
  const tScores = { power: 0, systems: 0, risk: 0 };

  for (const r of RULES) {
    let hits = 0;
    for (const k of r.kw) {
      if (low.includes(k)) hits += 1;
    }
    if (hits > 0) {
      matched.push(r.tag);
      pScores[r.proofId] = (pScores[r.proofId] || 0) + hits + 1;
      if (r.track === "power") tScores.power += hits;
      else if (r.track === "systems") tScores.systems += hits;
      else if (r.track === "risk") tScores.risk += hits + 1;
    }
  }

  let win = "hybrid";
  if (tScores.risk >= 2 && tScores.risk >= tScores.power && tScores.risk >= tScores.systems) win = "risk";
  else if (tScores.power > tScores.systems + 1) win = "power";
  else if (tScores.systems > tScores.power + 1) win = "systems";

  const topProofs = Object.keys(pScores)
    .sort((a, b) => pScores[b] - pScores[a])
    .slice(0, 3)
    .map((id) => PROOFS[id]);

  const meta = TRACKS[win];
  return {
    version: "21.4.0",
    candidate: "Oktafian Bayu Prakosa, S.T.",
    deterministic: true,
    fit_verdict: matched.length >= 4 ? "STRONG_FIT" : (matched.length >= 1 ? "DIRECT_FIT" : "BASELINE"),
    recommended_track: meta.code,
    track_badge: meta.badge,
    matched_count: matched.length,
    matched_competencies: matched.length ? matched : ["15 kW IEC 60947 Motor Protection & CT Sizing", "20 kV Distribution & PDKB Live-Line", "Laravel 11 / PHP 8.3 (394 Automated Tests)"],
    top_3_proofs: topProofs,
    cv_pdf_url: meta.cv_pdf,
    portfolio_url: meta.portfolio,
    interview_ics_url: `${origin}/api/interview-ics?track=${win}`,
    available_presets: Object.keys(PRESETS),
  };
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const preset = (url.searchParams.get("preset") || "").toLowerCase();
  const q = (url.searchParams.get("q") || "").slice(0, 2000);
  const text = q || PRESETS[preset] || PRESETS.power;
  return new Response(JSON.stringify(evaluate(text, url.origin), null, 2) + "\n", {
    status: 200,
    headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=300" }, CORS_HEADERS),
  });
}

export async function onRequestPost(context) {
  const url = new URL(context.request.url);
  const raw = await context.request.text();
  if (raw.length > 4096) {
    return new Response(JSON.stringify({ type: "https://oktafianbp.github.io/problems/413", title: "Payload Too Large", status: 413, detail: "JD payload must not exceed 4 KB." }), {
      status: 413,
      headers: Object.assign({ "Content-Type": "application/problem+json; charset=utf-8" }, CORS_HEADERS),
    });
  }
  let body;
  try {
    body = JSON.parse(raw || "{}");
  } catch (_e) {
    return new Response(JSON.stringify({ type: "https://oktafianbp.github.io/problems/400", title: "Malformed JSON", status: 400, detail: "Body must be valid JSON with a 'jd' string." }), {
      status: 400,
      headers: Object.assign({ "Content-Type": "application/problem+json; charset=utf-8" }, CORS_HEADERS),
    });
  }
  const text = String(body.jd || PRESETS[String(body.preset || "").toLowerCase()] || "").slice(0, 3800);
  return new Response(JSON.stringify(evaluate(text, url.origin), null, 2) + "\n", {
    status: 200,
    headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }, CORS_HEADERS),
  });
}
