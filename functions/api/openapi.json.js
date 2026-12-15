/**
 * GET /api/openapi.json
 * Live OpenAPI 3.1.0 specification covering all 13 Cloudflare Edge API endpoints (19.0.0).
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
    version: "19.0.0",
    summary: "Zero-login Cloudflare Pages Functions API featuring a Remote MCP JSON-RPC 2.0 server, IEC 60947-4-1 motor solver, grounded portfolio Q&A, JD matcher, vCard/ICS exports, SVG cards, and spam-protected contact intake.",
    contact: {
      name: "Oktafian Bayu Prakosa, S.T.",
      email: "ooktafian77@gmail.com",
      url: "https://oktafianbp.github.io/",
    },
    license: { name: "MIT", identifier: "MIT" },
  },
  servers: [
    { url: "https://oktafianbp-portfolio.pages.dev", description: "Cloudflare Pages Global Edge" },
  ],
  paths: {
    "/api/health": { get: { summary: "Edge runtime health & 13-endpoint inventory", responses: { "200": { description: "Healthy 19.0.0 manifest" } } } },
    "/api/edge-telemetry": { get: { summary: "Cloudflare PoP, TLS, HTTP protocol, geo-framing & repo CI telemetry", responses: { "200": { description: "Live Cloudflare request metadata" } } } },
    "/api/mcp": {
      get: { summary: "Remote MCP server metadata & client config snippet", responses: { "200": { description: "MCP 2025-03-26 discovery JSON" } } },
      post: { summary: "Stateless MCP JSON-RPC 2.0 (initialize, tools/list, tools/call, resources/list, resources/read)", responses: { "200": { description: "JSON-RPC 2.0 response" } } },
    },
    "/api/calc-motor": {
      get: {
        summary: "Deterministic IEC 60947-4-1 3-phase motor nominal current, 1.15x trip & CT sizing calculator",
        parameters: [
          { name: "kw", in: "query", schema: { type: "number", default: 15 } },
          { name: "v", in: "query", schema: { type: "number", default: 380 } },
          { name: "pf", in: "query", schema: { type: "number", default: 0.889 } },
          { name: "eff", in: "query", schema: { type: "number", default: 1.0 } },
        ],
        responses: { "200": { description: "Protection sizing JSON" }, "400": { description: "RFC 9457 validation problem" } },
      },
    },
    "/api/jd-match": {
      get: { summary: "Match preset hiring track against verified evidence", parameters: [{ name: "preset", in: "query", schema: { type: "string", enum: ["power", "automation", "datacenter", "software", "risk"] } }], responses: { "200": { description: "Deterministic track match payload" } } },
      post: { summary: "Evaluate custom English/Indonesian Job Description text", responses: { "200": { description: "Matched competencies, proofs, and 2-page CV link" } } },
    },
    "/api/ask": {
      get: { summary: "Query grounded 45-chunk 0%-hallucination candidate dossier Q&A", parameters: [{ name: "q", in: "query", schema: { type: "string" } }], responses: { "200": { description: "Bilingual EN/ID answer with citation URLs and follow-up suggestions" } } },
      post: { summary: "POST natural-language question payload { q, mode }", responses: { "200": { description: "Grounded dossier response" } } },
    },
    "/api/dossier": { get: { summary: "Structured machine-readable candidate summary, apps & external proof anchors", responses: { "200": { description: "Dossier JSON" } } } },
    "/api/interview-ics": { get: { summary: "Download RFC 5545 iCalendar interview invite", parameters: [{ name: "track", in: "query", schema: { type: "string", enum: ["power", "systems", "risk", "hybrid"] } }], responses: { "200": { description: "text/calendar .ics download" } } } },
    "/api/vcard": { get: { summary: "Download privacy-safe RFC 6350 vCard contact (.vcf)", responses: { "200": { description: "text/vcard download without private phone PII" } } } },
    "/api/badge.svg": { get: { summary: "Dynamic SVG telemetry badge", parameters: [{ name: "metric", in: "query", schema: { type: "string", enum: ["ci", "availability", "labs", "edge", "apps", "repos"] } }], responses: { "200": { description: "image/svg+xml badge" } } } },
    "/api/card.svg": { get: { summary: "Dynamic Swiss-Industrial SVG Engineering Proof Card", parameters: [{ name: "track", in: "query", schema: { type: "string", enum: ["power", "systems", "master"] } }], responses: { "200": { description: "640x210 image/svg+xml proof card" } } } },
    "/api/openapi.json": { get: { summary: "This OpenAPI 3.1.0 specification document", responses: { "200": { description: "application/openapi+json document" } } } },
    "/api/contact": {
      options: { summary: "CORS preflight for inquiry form", responses: { "204": { description: "No Content" } } },
      post: { summary: "Turnstile-verified recruiter inquiry persisted to Cloudflare D1", responses: { "201": { description: "Inquiry stored safely" }, "400": { description: "RFC 9457 validation error" }, "403": { description: "Turnstile verification failed" } } },
    },
  },
  components: {
    schemas: {
      ProblemDetails: {
        type: "object",
        properties: {
          type: { type: "string" },
          title: { type: "string" },
          status: { type: "integer" },
          detail: { type: "string" },
        },
      },
    },
  },
};

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

export async function onRequestGet() {
  return new Response(JSON.stringify(SPEC, null, 2) + "\n", {
    status: 200,
    headers: Object.assign({
      "Content-Type": "application/openapi+json; charset=utf-8",
      "Cache-Control": "public, max-age=600",
    }, CORS_HEADERS),
  });
}
