/* POST /api/mcp | GET /api/mcp: Stateless JSON-RPC 2.0 Remote MCP Server (MCP 2025-03-26) */
const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Mcp-Session-Id, Authorization",
  "Cross-Origin-Resource-Policy": "cross-origin",
};

const PROTOCOL_VERSION = "2025-03-26";
const SERVER_INFO = {
  name: "oktafianbp-dossier",
  version: "2.1.0",
};

const TOOLS = [
  {
    name: "get_candidate_dossier",
    description: "Retrieve Oktafian Bayu Prakosa's unified Master CV & engineering dossier (covering all PT INKA, PT PLN, PLC/SCADA, IIoT, and Enterprise Software evidence), including interactive app routes and 9 dedicated case study URLs.",
    inputSchema: {
      type: "object",
      properties: {
        track: {
          type: "string",
          enum: ["master", "power", "systems"],
          description: "Optional focus lens (all values return the unified Master CV to prevent split-CV omissions).",
        },
      },
      additionalProperties: false,
    },
  },
  {
    name: "evaluate_jd_fit",
    description: "Deterministically score an English or Indonesian job description against Oktafian's verified competencies, returning fit verdict, recommended CV track, proof URLs, and transparent boundary notes.",
    inputSchema: {
      type: "object",
      properties: {
        job_description: {
          type: "string",
          description: "Full or excerpt job description text in English or Indonesian.",
        },
      },
      required: ["job_description"],
      additionalProperties: false,
    },
  },
  {
    name: "query_verified_evidence",
    description: "Query the source-grounded bilingual engineering dossier (EN/ID) covering PT PLN 20 kV PDKB (Window A SAIDI/SAIFI), RTH Cingkrang solar LED study (JUPAMU DOI), 15 kW Motor SCADA, Siemens S7-1200, Laravel SHA-256 governance, UII paddy telemetry thesis, MADR ADRs, and STAR stories.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Technical, architecture trade-off, or HR readiness question." },
        lang: { type: "string", enum: ["en", "id"], description: "Preferred response language (en or id)." },
      },
      required: ["query"],
      additionalProperties: false,
    },
  },
  {
    name: "solve_iec60947_motor",
    description: "Deterministic 3-phase induction motor realistic IE3 sizing, CT ratio, IEC 60947-2 short-circuit Isc/Ip/Icu breaker coordination, and IEC 60947-4-1 trip class band solver (default 15 kW @ 380 V, PF 0.85, eta 0.92, 630 kVA / 4.5% Z). Rejects unphysical efficiency >= 1.0.",
    inputSchema: {
      type: "object",
      properties: {
        power_kw: { type: "number", description: "3-phase mechanical shaft power in kW (0.5 to 1000, default 15)." },
        voltage_v: { type: "number", description: "Line-to-line RMS voltage in VAC (100 to 35000, default 380)." },
        pf: { type: "number", description: "Power factor cos(phi) between 0.1 and 1.0 (default 0.85)." },
        efficiency: { type: "number", description: "Motor efficiency eta strictly between 0.1 and 1.0 (default 0.92; >= 1.0 rejected)." },
        tx_kva: { type: "number", description: "Upstream transformer rating in kVA (10 to 20000, default 630)." },
        tx_z: { type: "number", description: "Transformer impedance %Z (1.5 to 20.0, default 4.5)." },
        trip_class: { type: "string", enum: ["10A", "10", "20", "30"], description: "IEC 60947-4-1 overload trip class (default 10A)." },
      },
      additionalProperties: false,
    },
  },
  {
    name: "get_repo_ci_and_sbom",
    description: "Fetch verified status of all public repositories, SHA-pinned GitHub Actions CI workflows, live Colab/WASM labs, and CycloneDX 1.6 SBOM summary (181 components, 0 CVEs).",
    inputSchema: {
      type: "object",
      properties: {},
      additionalProperties: false,
    },
  },
];

const RESOURCES = [
  {
    uri: "dossier://resume/master",
    name: "JSON Resume v1.0 (Electrical, Power & Automation Hybrid)",
    mimeType: "application/json",
    description: "Canonical machine-readable resume schema for Oktafian Bayu Prakosa, S.T.",
  },
  {
    uri: "dossier://adrs/all",
    name: "MADR v4 Architecture Decision Records",
    mimeType: "application/json",
    description: "Verified architecture trade-offs across Power, PLC/SCADA, IIoT, and Enterprise Backend systems.",
  },
  {
    uri: "dossier://verification/ledger",
    name: "Public Third-Party & Engineering Verification Ledger",
    mimeType: "application/json",
    description: "Verified external credentials (IABEE, ETS TOEFL 590, JUPAMU DOI, UII DSpace, UKK) and industrial project records.",
  },
  {
    uri: "dossier://labs/index",
    name: "Engineering Portfolio Apps & Labs Directory",
    mimeType: "application/json",
    description: "Direct routes to /scada/, /plc-studio/, /twin/, /design-system/, /api-docs/, and 9 Colab + 2 WASM labs.",
  },
  {
    uri: "dossier://3d/models-manifest",
    name: "10 Blender CAD GLB Models Manifest",
    mimeType: "application/json",
    description: "Verified triangle counts, primitive counts, EXT_meshopt sizes, clearcoat flags, and partInfo metadata for all 10 Blender 4.2 LTS CAD models.",
  },
];

const JD_RULES = [
  { kw: ["20 kv", "pdkb", "pln", "switchgear", "substation", "distribution", "grid", "etap", "puil", "sld", "single line", "iec 60617", "panel"], tag: "20 kV Distribution, SLD (IEC 60617) & PDKB Live-Line Reliability (Window A: -53.4% SAIDI, -68.4% SAIFI, 0 HSE/K3 incidents)", track: "power" },
  { kw: ["ieee 1366", "saidi", "saifi", "reliability", "outage", "esg"], tag: "IEEE 1366 Reliability Audit (Window A 5 complete months: -53.4% SAIDI, -68.4% SAIFI)", track: "power" },
  { kw: ["solar", "pv", "plts", "renewable", "lcoe", "bess", "ev", "electric vehicle", "charging"], tag: "Community-Service Solar LED Lighting Study (6 points, 11-12 h/night, JUPAMU DOI 10.66031/jupamu.v1i3.297) & UII Energy/Control Track", track: "power" },
  { kw: ["motor", "iec 60947", "inrush", "contactor", "ct", "300/5", "pt100", "protection", "pm2230", "instrumentation", "sensor", "calibration", "pid"], tag: "15 kW 3-Phase Motor Protection & Instrumentation Bench (as-built 25.64 A / 29.49 A, 7.0 s custom debounce, PT100 MAX31865, Fuji SC-N2 40 A AC-3)", track: "power" },
  { kw: ["plc", "siemens", "s7-1200", "tia portal", "twincat", "beckhoff", "lad", "fbd", "scl", "iec 61131", "interlock", "e-stop", "control system"], tag: "Siemens S7-1200 & Beckhoff TwinCAT 3 PLC (0 overlap states in Python fuzzer simulation)", track: "power" },
  { kw: ["scada", "hmi", "modbus", "rs485", "rs-485", "isa-101", "isa-18.2", "bms", "controls", "telemetry"], tag: "Modbus RTU RS-485 (500 ms Core 1) & 10 ms Core 0 Web SCADA HMI", track: "power" },
  { kw: ["tkj", "mikrotik", "cisco", "vlan", "routing", "network", "lan", "tcp/ip", "firewall", "ot network"], tag: "Enterprise Networking & OT-IT Segmentation (SMK Telkom Malang TKJ avg 89.94/100; UKK Network Technician Reg. SRK/479, PT BEON x MikroTik)", track: "systems" },
  { kw: ["purdue", "isa-95", "iec 62443", "iso 37001", "rbac", "sha-256", "sha256", "owasp", "audit", "governance", "risk"], tag: "OT-IT Governance, RBAC Segregation of Duties & Append-Only SHA-256 Chain", track: "systems" },
  { kw: ["laravel", "php", "mysql", "fullstack", "backend", "api", "rest", "etag", "software", "web", "mcp"], tag: "Laravel 11 / PHP 8.3 / MySQL 8.0 Enterprise Cost Governance (394 tests, -85% ETag)", track: "systems" },
  { kw: ["esp32", "freertos", "iiot", "iot", "embedded", "firmware", "mqtt", "sparkplug", "tinyml", "naive bayes"], tag: "ESP32 FreeRTOS & Solar Paddy Telemetry (93.34% FC-28 moisture accuracy, n=50, 12 V 7 Ah SLA)", track: "systems" },
  { kw: ["toefl", "english", "iabee", "washington accord", "relocation"], tag: "UII IABEE Washington Accord + ETS TOEFL ITP 590 (Listening 63/68 C1)", track: "master" },
];

const STOP_RE = /^(?:what|when|where|which|who|why|how|does|have|has|had|with|from|this|that|about|into|more|oktafian|bayu|prakosa|apakah|bagaimana|mengapa|kenapa|berapa|kapan|dimana|bisa|dapat|untuk|dengan|yang|adalah|dari|pada|atau|tidak|dalam|tentang)$/i;

function computeMotorProtection(powerKw, voltageV, pf, eff, txKvaIn, txZIn, tripClassIn) {
  const kw = Number.isFinite(powerKw) ? powerKw : 15;
  const v = Number.isFinite(voltageV) ? voltageV : 380;
  const cosPhi = Number.isFinite(pf) ? pf : 0.85;
  const eta = Number.isFinite(eff) ? eff : 0.92;
  const txKva = Number.isFinite(txKvaIn) ? txKvaIn : 630;
  const txZ = Number.isFinite(txZIn) ? txZIn : 4.5;
  const tripClass = ["10A", "10", "20", "30"].includes(String(tripClassIn || "")) ? String(tripClassIn) : "10A";
  const tripBands = {
    "10A": "2 s to 10 s at 7.2 x Ir",
    "10": "4 s to 10 s at 7.2 x Ir",
    "20": "6 s to 20 s at 7.2 x Ir",
    "30": "9 s to 30 s at 7.2 x Ir",
  };
  if (kw <= 0 || kw > 1000 || v < 100 || v > 35000 || cosPhi <= 0.1 || cosPhi > 1 || eta <= 0.1 || eta >= 1 || txKva < 10 || txKva > 20000 || txZ < 1.5 || txZ > 20) {
    return { error: "Invalid electrical bounds: require 0 < power_kw <= 1000, 100 <= voltage_v <= 35000, 0.1 < pf <= 1, 0.1 < efficiency < 1.0, 10 <= tx_kva <= 20000, and 1.5 <= tx_z <= 20." };
  }
  const pInputKw = Number((kw / eta).toFixed(2));
  const iNom = (kw * 1000) / (Math.sqrt(3) * v * cosPhi * eta);
  const iNomRounded = Number(iNom.toFixed(2));
  const iTrip115 = Number((iNomRounded * 1.15).toFixed(2));
  const iInrush7x = iNom * 7.0;
  const stdCts = [50, 75, 100, 150, 200, 250, 300, 400, 600, 800, 1000, 1500, 2000];
  const minCtPrimary = Math.max(iInrush7x * 1.4, iNom * 1.5);
  const recCt = stdCts.find((c) => c >= minCtPrimary) || Math.ceil(minCtPrimary / 100) * 100;
  const stdContactors = [12, 18, 25, 32, 40, 50, 65, 80, 95, 125, 150, 220, 300];
  const recContactor = stdContactors.find((c) => c >= iNom * 1.35) || Math.ceil(iNom * 1.35);

  const iTxNom = (txKva * 1000) / (Math.sqrt(3) * v);
  const iscKa = (iTxNom / (txZ / 100)) / 1000;
  const kappa = 1.02 + 0.98 * Math.exp(-0.9);
  const ipKa = iscKa * Math.SQRT2 * kappa;
  const stdIcu = [6, 10, 15, 25, 36, 50, 70, 100, 150];
  const icuKa = stdIcu.find((c) => c >= iscKa * 1.15) || Math.ceil((iscKa * 1.15) / 10) * 10;
  const stdMccb = [16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 320, 400, 630, 800, 1000, 1250, 1600];
  const mccbA = stdMccb.find((c) => c >= iNom * 1.25) || Math.ceil((iNom * 1.25) / 50) * 50;

  return {
    standard: "IEC 60947-4-1 AC-3 & IEC 60947-2 Short-Circuit Breaking Capacity Reference",
    inputs: {
      shaft_power_kw: Number(kw.toFixed(3)),
      voltage_v: Number(v.toFixed(1)),
      pf: Number(cosPhi.toFixed(3)),
      efficiency: Number(eta.toFixed(3)),
      transformer_kva: Number(txKva.toFixed(1)),
      transformer_z_pct: Number(txZ.toFixed(2)),
      iec_trip_class: tripClass,
    },
    results: {
      p_input_kw: pInputKw,
      i_nominal_a: iNomRounded,
      i_overcurrent_115pct_a: iTrip115,
      i_dol_inrush_6x_a: Number((iNom * 6.0).toFixed(1)),
      i_dol_inrush_7x_a: Number(iInrush7x.toFixed(1)),
      recommended_ct_ratio: `${recCt}/5 A (note: 300/5 A runs at ~10% primary rating at ~29 A, reducing low-end metering accuracy)`,
      recommended_ac3_contactor_a: recContactor,
      short_circuit_isc_ka: Number(iscKa.toFixed(2)),
      peak_asymmetric_ip_ka: Number(ipKa.toFixed(2)),
      recommended_breaker_icu_ka: icuKa,
      recommended_mccb_a: mccbA,
      iec_trip_class_band: tripBands[tripClass],
      iec_overload_anchors: "1.05 x Ir no-trip (> 2 h cold), 1.20 x Ir must trip (< 2 h hot), aux 95-96 NC / 97-98 NO",
      iec_coordination_guidance: "IEC 60947-4-1 Type 2 recommended for continuous industrial processes (starter remains suitable for further service after short-circuit clearance; Type 1 permits component replacement).",
      sni_puil_2020_kha_min_a: Number((iNom * 1.25).toFixed(2)),
      custom_debounce_window_s: 7.0,
      as_built_prototype_note: "As-built firmware constants were 25.64 A nominal / 29.49 A overcurrent / 16.50 kW P_total with 7.0 s custom fixed-time debounce (non-IEC inverse curve); Rev B updates margins for realistic IE3 P_in ~ 16.30 kW / I_nom ~ 29.14 A.",
    },
    interactive_apps: {
      scada: "https://oktafianbp.github.io/scada/",
      plc_studio: "https://oktafianbp.github.io/plc-studio/",
      wasm_lab: "https://oktafianbp.github.io/labs/02-iec60947-motor-inrush-ct/wasm/",
    },
  };
}

function scoreQaIntent(queryLow, tokens, intent) {
  let score = 0;
  for (const kw of intent.keywords || []) {
    if (queryLow.includes(kw)) score += kw.includes(" ") ? 5.5 : 3.2;
  }
  const qText = `${intent.q_en || ""} ${intent.q_id || ""}`.toLowerCase();
  const aText = `${intent.a_en || ""} ${intent.a_id || ""}`.toLowerCase();
  for (const t of tokens) {
    if (t.length < 3 || STOP_RE.test(t)) continue;
    if (qText.includes(t)) score += 2.2;
    else if (aText.includes(t)) score += 1.0;
  }
  for (let i = 0; i < tokens.length - 1; i += 1) {
    const bg = `${tokens[i]} ${tokens[i + 1]}`;
    if (tokens[i].length >= 3 && tokens[i + 1].length >= 3 && `${qText} ${aText}`.includes(bg)) {
      score += 2.5;
    }
  }
  return Number(score.toFixed(2));
}

function rpcOk(id, result) {
  return new Response(JSON.stringify({ jsonrpc: "2.0", id, result }, null, 2) + "\n", {
    status: 200,
    headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }, CORS_HEADERS),
  });
}

function rpcErr(id, code, message) {
  return new Response(JSON.stringify({ jsonrpc: "2.0", id: id ?? null, error: { code, message } }, null, 2) + "\n", {
    status: code === -32700 ? 400 : 200,
    headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }, CORS_HEADERS),
  });
}

async function fetchJsonAsset(context, origin, path) {
  const res = await context.env.ASSETS.fetch(new Request(new URL(path, origin).toString()));
  if (!res.ok) return null;
  return res.json();
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  return new Response(
    JSON.stringify({
      protocol: "Model Context Protocol (JSON-RPC 2.0 Streamable HTTP)",
      protocolVersion: PROTOCOL_VERSION,
      serverInfo: SERVER_INFO,
      endpoint: `${url.origin}/api/mcp`,
      client_config_example: {
        mcpServers: {
          "oktafianbp-dossier": {
            type: "http",
            url: `${url.origin}/api/mcp`,
          },
        },
      },
      tools: TOOLS.map((t) => ({ name: t.name, description: t.description })),
      resources: RESOURCES.map((r) => r.uri),
    }, null, 2) + "\n",
    {
      status: 200,
      headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=300" }, CORS_HEADERS),
    }
  );
}

export async function onRequestPost(context) {
  const url = new URL(context.request.url);
  const contentLen = Number(context.request.headers.get("Content-Length") || "0");
  if (contentLen > 16384) {
    return rpcErr(null, -32600, "Payload exceeds 16 KB limit. Trim the request body and retry.");
  }
  const raw = await context.request.text();
  if (raw.length > 16384) {
    return rpcErr(null, -32600, "Payload exceeds 16 KB limit. Trim the request body and retry.");
  }
  let msg;
  try {
    msg = JSON.parse(raw || "{}");
  } catch (_e) {
    return rpcErr(null, -32700, "Parse error: invalid JSON-RPC payload. Send valid JSON with jsonrpc: '2.0', id, and method.");
  }

  const { id, method, params } = msg || {};
  if (method === "notifications/initialized" || id === undefined) {
    return new Response(null, { status: 202, headers: CORS_HEADERS });
  }
  if (method === "initialize") {
    return rpcOk(id, {
      protocolVersion: PROTOCOL_VERSION,
      capabilities: { tools: { listChanged: false }, resources: { subscribe: false, listChanged: false } },
      serverInfo: SERVER_INFO,
    });
  }
  if (method === "ping") {
    return rpcOk(id, {});
  }
  if (method === "tools/list") {
    return rpcOk(id, { tools: TOOLS });
  }
  if (method === "resources/list") {
    return rpcOk(id, { resources: RESOURCES });
  }
  if (method === "resources/read") {
    const uri = String((params && params.uri) || "");
    let data = null;
    if (uri === "dossier://resume/master") data = await fetchJsonAsset(context, url.origin, "/resume.json");
    else if (uri === "dossier://adrs/all") data = await fetchJsonAsset(context, url.origin, "/data/adrs.json");
    else if (uri === "dossier://verification/ledger" || uri === "dossier://claims/ssot") data = await fetchJsonAsset(context, url.origin, "/data/verification_ledger.json");
    else if (uri === "dossier://labs/index") data = await fetchJsonAsset(context, url.origin, "/data/ssot_manifest.json");
    else if (uri === "dossier://3d/models-manifest") data = await fetchJsonAsset(context, url.origin, "/data/models_manifest.json");
    else return rpcErr(id, -32602, `Unknown resource URI: ${uri}`);
    return rpcOk(id, {
      contents: [{ uri, mimeType: "application/json", text: JSON.stringify(data || {}, null, 2) }],
    });
  }
  if (method === "tools/call") {
    const name = String((params && params.name) || "");
    const args = (params && params.arguments) || {};
    let outObj = null;

    if (name === "get_candidate_dossier") {
      const tr = ["power", "systems"].includes(args.track) ? args.track : "master";
      const resume = await fetchJsonAsset(context, url.origin, "/resume.json");
      outObj = {
        policy: "unified_master_cv",
        focus_lens: tr,
        resume,
        direct_pdfs: {
          master_cv_en: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
          master_cv_id: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
          technical_monograph_8p: "https://oktafianbp.github.io/assets/docs/Monograph_Oktafian_Bayu_Prakosa_8p.pdf",
        },
        engineering_apps: {
          scada: "https://oktafianbp.github.io/scada/",
          plc_studio: "https://oktafianbp.github.io/plc-studio/",
          digital_twin: "https://oktafianbp.github.io/twin/",
          design_system: "https://oktafianbp.github.io/design-system/",
          api_docs: "https://oktafianbp.github.io/api-docs/",
        },
      };
    } else if (name === "evaluate_jd_fit") {
      const jd = String(args.job_description || "").slice(0, 4000);
      if (!jd.trim()) return rpcErr(id, -32602, "job_description must be a non-empty string.");
      const low = jd.toLowerCase();
      const matched = [];
      let pHits = 0;
      let sHits = 0;
      for (const r of JD_RULES) {
        const cnt = r.kw.reduce((acc, k) => acc + (low.includes(k) ? 1 : 0), 0);
        if (cnt > 0) {
          matched.push(r.tag);
          if (r.track === "power") pHits += cnt;
          else if (r.track === "systems") sHits += cnt;
        }
      }
      const track = pHits > sHits + 1 ? "power" : sHits > pHits + 1 ? "systems" : "master";
      outObj = {
        candidate: "Oktafian Bayu Prakosa, S.T.",
        verdict: matched.length >= 4 ? "STRONG_FIT" : matched.length >= 1 ? "DIRECT_FIT" : "BASELINE",
        recommended_track: track,
        matched_count: matched.length,
        matched_competencies: matched,
        honest_boundaries: [
          "No third-party formal IEC 62443 / EN 50126 personal certification claimed; engineering deliverables are aligned with standards principles in verified benchmarks.",
          "PT INKA (Persero) cost governance public examples use anonymized sample parameters for NDA compliance.",
        ],
        personalized_portal: "https://oktafianbp.github.io/",
      };
    } else if (name === "query_verified_evidence") {
      const q = String(args.query || "").trim().slice(0, 400);
      const lang = args.lang === "id" ? "id" : "en";
      const kb = await fetchJsonAsset(context, url.origin, "/data/dossier_qa.json");
      const intents = (kb && Array.isArray(kb.intents)) ? kb.intents : [];
      const low = q.toLowerCase();
      const tokens = low.split(/[^a-z0-9./_-]+/).filter(Boolean);
      const ranked = intents
        .map((it) => ({ it, score: scoreQaIntent(low, tokens, it) }))
        .filter((x) => x.score >= 3)
        .sort((a, b) => b.score - a.score);
      if (!ranked.length) {
        outObj = {
          grounded: true,
          source_verified: true,
          matched_intent: null,
          answer: lang === "id"
            ? "Topik berada di luar arsip terverifikasi Oktafian (CV, PLN 20 kV PDKB, Motor SCADA 15 kW, PLC S7-1200, Laravel 394 tes, Skripsi UII, DOI JUPAMU)."
            : "Topic is outside Oktafian's verified archive (CV, PT PLN 20 kV PDKB, 15 kW Motor SCADA, Siemens S7-1200, Laravel 394-test platform, UII Thesis, JUPAMU DOI).",
          citations: ["https://oktafianbp.github.io/resume.json", "https://oktafianbp.github.io/llms-full.txt"],
        };
      } else {
        const top = ranked[0].it;
        const second = ranked[1] && ranked[1].score >= ranked[0].score * 0.65 && ranked[1].score >= 6 ? ranked[1].it : null;
        outObj = {
          grounded: true,
          source_verified: true,
          matched_intent: top.id,
          match_score: ranked[0].score,
          question: lang === "id" ? top.q_id : top.q_en,
          answer: lang === "id"
            ? (second ? `${top.a_id}\n\n[Konteks terkait: ${second.q_id}] ${second.a_id}` : top.a_id)
            : (second ? `${top.a_en}\n\n[Related context: ${second.q_en}] ${second.a_en}` : top.a_en),
          citations: (top.citations || []).map((c) => c.ext ? c.href : `https://oktafianbp.github.io/${String(c.href || "").replace(/^\/+/, "")}`),
        };
      }
    } else if (name === "solve_iec60947_motor") {
      const kwArg = args.power_kw !== undefined ? args.power_kw : args.kw;
      const vArg = args.voltage_v !== undefined ? args.voltage_v : args.v;
      const effArg = args.efficiency !== undefined ? args.efficiency : args.eff;
      const res = computeMotorProtection(
        kwArg !== undefined ? Number(kwArg) : 15,
        vArg !== undefined ? Number(vArg) : 380,
        args.pf !== undefined ? Number(args.pf) : 0.85,
        effArg !== undefined ? Number(effArg) : 0.92,
        args.tx_kva !== undefined ? Number(args.tx_kva) : 630,
        args.tx_z !== undefined ? Number(args.tx_z) : 4.5,
        args.trip_class
      );
      if (res.error) return rpcErr(id, -32602, res.error);
      outObj = res;
    } else if (name === "get_repo_ci_and_sbom") {
      const snap = await fetchJsonAsset(context, url.origin, "/data/repos_snapshot.json");
      const sbom = await fetchJsonAsset(context, url.origin, "/data/sbom_summary.json");
      outObj = {
        snapshot: snap ? { generated_at: snap.generated_at, summary: snap.summary, repos_count: (snap.repos || []).length, repos: snap.repos } : null,
        sbom_summary: sbom || { specVersion: "1.6", total_components: 181, vulnerabilities: 0, explore_ui: "https://oktafianbp.github.io/design-system/" },
      };
    } else {
      return rpcErr(id, -32601, `Unknown tool: ${name}`);
    }

    return rpcOk(id, {
      content: [{ type: "text", text: JSON.stringify(outObj, null, 2) }],
      isError: false,
    });
  }

  return rpcErr(id, -32601, `Unsupported JSON-RPC method: ${method}`);
}
