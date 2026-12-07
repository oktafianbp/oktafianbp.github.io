/**
 * POST /api/contact - Turnstile-verified Cloudflare D1 inquiry inbox.
 * Enforces canonical Siteverify (success + expected action + production hostname allowlist + 10s timeout),
 * strict 4 KB payload cap, honeypot drop, and CORS allowlist for oktafianbp.github.io & pages.dev.
 */
const ALLOWED_ORIGINS = new Set([
  "https://oktafianbp.github.io",
  "https://oktafianbp-portfolio.pages.dev",
]);

function corsFor(request) {
  const origin = request.headers.get("Origin") || "";
  const allow = ALLOWED_ORIGINS.has(origin) ? origin : "https://oktafianbp.github.io";
  return {
    "Access-Control-Allow-Origin": allow,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Cross-Origin-Resource-Policy": "cross-origin",
    "Vary": "Origin",
  };
}

function problem(request, status, title, detail, extra) {
  return new Response(
    JSON.stringify(Object.assign({
      type: `https://oktafianbp.github.io/problems/${status}`,
      title,
      status,
      detail,
      fallback_email: "ooktafian77@gmail.com",
    }, extra || {})),
    {
      status,
      headers: Object.assign({
        "Content-Type": "application/problem+json; charset=utf-8",
        "Cache-Control": "no-store",
      }, corsFor(request)),
    }
  );
}

export async function onRequestOptions(context) {
  return new Response(null, { status: 204, headers: corsFor(context.request) });
}

export async function onRequestPost(context) {
  const req = context.request;
  const len = Number(req.headers.get("content-length") || "0");
  if (len > 4096) {
    return problem(req, 413, "Payload Too Large", "Inquiry payload must not exceed 4 KB.");
  }

  let body;
  try {
    const raw = await req.text();
    if (raw.length > 4096) {
      return problem(req, 413, "Payload Too Large", "Inquiry payload must not exceed 4 KB.");
    }
    body = JSON.parse(raw);
  } catch (_e) {
    return problem(req, 400, "Malformed JSON", "Request body must be valid JSON.");
  }

  if (body.website || body.honeypot) {
    return new Response(JSON.stringify({ ok: true, status: "accepted" }), {
      status: 202,
      headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }, corsFor(req)),
    });
  }

  const name = String(body.name || "").trim().slice(0, 120);
  const email = String(body.email || "").trim().slice(0, 160);
  const track = String(body.track || "hybrid").trim().slice(0, 32);
  const message = String(body.message || "").trim().slice(0, 1800);
  if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || message.length < 10) {
    return problem(req, 422, "Validation Failed", "Provide a valid name, email address, and message (>= 10 characters).");
  }

  const secret = context.env && context.env.TURNSTILE_SECRET_KEY;
  if (!secret) {
    return problem(
      req,
      501,
      "Direct Inbox Binding Inactive",
      "Use the prefilled Gmail Compose, mailto:, or LinkedIn InMail actions to send directly with a Sent-folder copy.",
      { mode: "direct-compose" }
    );
  }

  const token = String(body.turnstile_token || "").trim();
  if (!token || token.length > 2048) {
    return problem(req, 403, "Verification Required", "Complete the Cloudflare Turnstile check before submitting.");
  }

  const allowedHosts = new Set(
    String((context.env && context.env.TURNSTILE_HOSTNAMES) || "oktafianbp-portfolio.pages.dev,oktafianbp.github.io")
      .split(",")
      .map((h) => h.trim().toLowerCase())
      .filter(Boolean)
  );

  let outcome;
  try {
    const verifyForm = new URLSearchParams();
    verifyForm.set("secret", secret);
    verifyForm.set("response", token);
    const ip = req.headers.get("CF-Connecting-IP");
    if (ip) verifyForm.set("remoteip", ip);

    const verifyRes = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      signal: AbortSignal.timeout(10000),
      body: verifyForm,
    });
    if (!verifyRes.ok) {
      return problem(req, 403, "Verification Unavailable", "Turnstile verification failed. Please retry or use Gmail Compose.");
    }
    outcome = await verifyRes.json();
  } catch (_e) {
    return problem(req, 403, "Verification Error", "Could not verify Turnstile token. Please retry or use Gmail Compose.");
  }

  const hostOk = !outcome.hostname || allowedHosts.has(String(outcome.hostname).toLowerCase());
  const actionOk = !outcome.action || outcome.action === "contact";
  if (!outcome.success || !hostOk || !actionOk) {
    return problem(req, 403, "Verification Failed", "Turnstile check did not validate for this page. Please retry or use Gmail Compose.");
  }

  if (context.env && context.env.CONTACT_DB) {
    const inquiryId = crypto.randomUUID();
    await context.env.CONTACT_DB.prepare(
      "INSERT INTO inquiries (id, created_at, name, email, track, message) VALUES (?, ?, ?, ?, ?, ?)"
    )
      .bind(inquiryId, new Date().toISOString(), name, email, track, message)
      .run();
    return new Response(JSON.stringify({ ok: true, stored: "d1", inquiry_id: inquiryId }), {
      status: 201,
      headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }, corsFor(req)),
    });
  }

  return problem(req, 501, "Storage Binding Inactive", "Use the prefilled Gmail Compose link directly.");
}
