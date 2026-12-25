/**
 * GET /api/openapi.json
 * Live OpenAPI 3.1.0 specification covering all 13 Cloudflare Edge API endpoints (2.1.0).
 */
const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
  "Cross-Origin-Resource-Policy": "cross-origin",
};

const SPEC = {
  openapi: "3.1.0",
  info: {
    title: "Oktafian Bayu Prakosa, S.T. - Engineering Portfolio & Verification API",
    version: "2.1.0",
    summary: "Zero-login Cloudflare Pages Functions API featuring a Remote MCP JSON-RPC 2.0 server, IEC 60947-4-1 motor solver, grounded portfolio Q&A, JD matcher, vCard/ICS exports, SVG cards, and spam-protected contact intake.",
    contact: {
      name: "Oktafian Bayu Prakosa, S.T.",
      email: "ooktafian77@gmail.com",
      url: "https://oktafianbp.github.io/",
    },
    license: { name: "MIT", identifier: "MIT" },
  },
  servers: [
    { url: "https://api.minutes.my.id", description: "Custom Edge API Domain (Cloudflare Pages)" },
    { url: "https://oktafianbp-portfolio.pages.dev", description: "Cloudflare Pages Global Edge Fallback" },
  ],
  paths: {
    "/api/health": { get: { summary: "Edge runtime health & 13-endpoint inventory", responses: { "200": { description: "Healthy 2.1.0 manifest" } } } },
    "/api/edge-telemetry": { get: { summary: "Cloudflare PoP, TLS, HTTP protocol, geo-framing & repo CI telemetry", responses: { "200": { description: "Live Cloudflare request metadata" } } } },
    "/api/mcp": {
      get: { summary: "Remote MCP server metadata & client config snippet", responses: { "200": { description: "MCP 2025-03-26 discovery JSON" } } },
      post: { summary: "Stateless MCP JSON-RPC 2.0 (initialize, tools/list, tools/call, resources/list, resources/read)", responses: { "200": { description: "JSON-RPC 2.0 response" } } },
    },
    "/api/calc-motor": {
      get: {
        summary: "IEC 60947-4-1 motor sizing + IEC 60947-2 short-circuit Isc/Icu kA & MCCB calculator (IE3 defaults)",
        parameters: [
          { name: "kw", in: "query", schema: { type: "number", default: 15, exclusiveMinimum: 0, maximum: 1000 } },
          { name: "v", in: "query", schema: { type: "number", default: 380, minimum: 100, maximum: 35000 } },
          { name: "pf", in: "query", schema: { type: "number", default: 0.85, exclusiveMinimum: 0.1, maximum: 1.0 } },
          { name: "eff", in: "query", schema: { type: "number", default: 0.92, exclusiveMinimum: 0.1, exclusiveMaximum: 1.0 } },
          { name: "tx_kva", in: "query", schema: { type: "number", default: 630, minimum: 10, maximum: 20000 } },
          { name: "tx_z", in: "query", schema: { type: "number", default: 4.5, minimum: 1.5, maximum: 20.0 } },
        ],
        responses: { "200": { description: "Protection & short-circuit sizing JSON" }, "400": { description: "RFC 9457 validation problem" } },
      },
    },
    "/api/jd-match": {
      get: { summary: "Match preset hiring track against verified evidence", parameters: [{ name: "preset", in: "query", schema: { type: "string", enum: ["power", "automation", "datacenter", "software", "risk"] } }], responses: { "200": { description: "Deterministic track match payload" } } },
      post: { summary: "Evaluate custom English/Indonesian Job Description text", responses: { "200": { description: "Matched competencies, proofs, and 2-page CV link" } } },
    },
    "/api/ask": {
      get: { summary: "Query source-grounded bilingual engineering dossier Q&A", parameters: [{ name: "q", in: "query", schema: { type: "string" } }], responses: { "200": { description: "Bilingual EN/ID answer with citation URLs and follow-up suggestions" } } },
      post: { summary: "POST natural-language question payload { q, mode }", responses: { "200": { description: "Grounded dossier response" } } },
    },
    "/api/dossier": { get: { summary: "Structured machine-readable candidate summary, apps & external proof anchors", responses: { "200": { description: "Dossier JSON" } } } },
    "/api/interview-ics": { get: { summary: "Download iCalendar interview invite (.ics)", parameters: [{ name: "track", in: "query", schema: { type: "string", enum: ["power", "systems", "risk", "hybrid"] } }], responses: { "200": { description: "text/calendar .ics download" } } } },
    "/api/vcard": { get: { summary: "Download privacy-safe vCard contact (.vcf)", responses: { "200": { description: "text/vcard download without private phone PII" } } } },
    "/api/badge.svg": { get: { summary: "Dynamic SVG telemetry badge", parameters: [{ name: "metric", in: "query", schema: { type: "string", enum: ["ci", "availability", "labs", "edge", "apps", "repos", "3d"] } }], responses: { "200": { description: "image/svg+xml badge" } } } },
    "/api/card.svg": { get: { summary: "Dynamic Swiss-Industrial SVG Engineering Proof Card", parameters: [{ name: "track", in: "query", schema: { type: "string", enum: ["power", "systems", "master"] } }], responses: { "200": { description: "640x210 image/svg+xml proof card" } } } },
    "/api/openapi.json": { get: { summary: "This OpenAPI 3.1.0 specification document", responses: { "200": { description: "application/openapi+json document" } } } },
    "/api/contact": {
      options: { summary: "CORS preflight for inquiry form", responses: { "204": { description: "No Content" } } },
      post: {
        summary: "Turnstile-verified recruiter inquiry persisted to Cloudflare D1 with SHA-256 non-PII rate limit",
        responses: {
          "201": { description: "Inquiry stored safely in D1" },
          "202": { description: "Honeypot submission silently accepted" },
          "400": { description: "Malformed JSON (ProblemDetails)" },
          "403": { description: "Turnstile verification required or failed (ProblemDetails)" },
          "413": { description: "Payload exceeds 4 KB limit (ProblemDetails)" },
          "422": { description: "Field validation error with per-field errors array (ProblemDetails)" },
          "429": { description: "Sliding-window rate limit exceeded (Retry-After + X-RateLimit-*)" },
          "501": { description: "Direct inbox binding inactive (fallback email returned)" },
        },
      },
    },
  },
  components: {
    schemas: {
      ProblemDetails: {
        type: "object",
        properties: {
          type: { type: "string" },
          code: { type: "string" },
          title: { type: "string" },
          status: { type: "integer" },
          detail: { type: "string" },
          errors: {
            type: "array",
            items: {
              type: "object",
              properties: {
                field: { type: "string" },
                code: { type: "string" },
                message: { type: "string" },
              },
            },
          },
        },
      },
    },
  },
};

function computeWeakEtag(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i += 1) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return `W/"${(h >>> 0).toString(16)}-${str.length}"`;
}

const SPEC_BODY = JSON.stringify(SPEC, null, 2) + "\n";
const SPEC_ETAG = computeWeakEtag(SPEC_BODY);

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

export async function onRequestGet(context) {
  const inm = (context && context.request && context.request.headers.get("If-None-Match")) || "";
  const headers = Object.assign({
    "Content-Type": "application/openapi+json; charset=utf-8",
    "Cache-Control": "public, max-age=600, stale-while-revalidate=3600",
    "ETag": SPEC_ETAG,
    "Vary": "Accept-Encoding",
  }, CORS_HEADERS);
  if (inm && inm.includes(SPEC_ETAG)) {
    return new Response(null, { status: 304, headers });
  }
  return new Response(SPEC_BODY, { status: 200, headers });
}
