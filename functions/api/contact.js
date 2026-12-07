/**
 * POST /api/contact - Progressive-enhancement Turnstile-gated inquiry endpoint.
 * Fail-closed when TURNSTILE_SECRET_KEY or CONTACT_DB (D1) is not bound in Cloudflare Pages Secrets,
 * directing the client seamlessly to the prefilled Gmail Compose / mailto: fallback.
 */
function problem(status, title, detail, extra) {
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
      headers: {
        "Content-Type": "application/problem+json; charset=utf-8",
        "Cache-Control": "no-store",
      },
    }
  );
}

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
    "Vary": "Origin",
  };
}

export async function onRequestOptions(context) {
  return new Response(null, { status: 204, headers: corsFor(context.request) });
}

export async function onRequestPost(context) {
  const len = Number(context.request.headers.get("content-length") || "0");
  if (len > 4096) {
    return problem(413, "Payload Too Large", "Inquiry payload must not exceed 4 KB.");
  }

  let body;
  try {
    const raw = await context.request.text();
    if (raw.length > 4096) {
      return problem(413, "Payload Too Large", "Inquiry payload must not exceed 4 KB.");
    }
    body = JSON.parse(raw);
  } catch (_e) {
    return problem(400, "Malformed JSON", "Request body must be valid JSON.");
  }

  if (body.website || body.honeypot) {
    return new Response(JSON.stringify({ ok: true, status: "accepted" }), {
      status: 202,
      headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" },
    });
  }

  const name = String(body.name || "").trim().slice(0, 120);
  const email = String(body.email || "").trim().slice(0, 160);
  const track = String(body.track || "hybrid").trim().slice(0, 32);
  const message = String(body.message || "").trim().slice(0, 1800);
  if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || message.length < 10) {
    return problem(422, "Validation Failed", "Provide a valid name, email address, and message (>= 10 characters).");
  }

  const secret = context.env && context.env.TURNSTILE_SECRET_KEY;
  if (!secret) {
    return problem(
      501,
      "Direct Inbox Binding Inactive",
      "Use the prefilled Gmail Compose, mailto:, or LinkedIn InMail actions to send directly with a Sent-folder copy.",
      { mode: "direct-compose" }
    );
  }

  const token = String(body.turnstile_token || "").trim();
  if (!token) {
    return problem(403, "Verification Required", "Complete the Cloudflare Turnstile check before submitting.");
  }

  const verifyForm = new URLSearchParams();
  verifyForm.set("secret", secret);
  verifyForm.set("response", token);
  const ip = context.request.headers.get("CF-Connecting-IP");
  if (ip) verifyForm.set("remoteip", ip);

  const verifyRes = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
    method: "POST",
    body: verifyForm,
  });
  const outcome = await verifyRes.json();
  if (!outcome.success) {
    return problem(403, "Verification Failed", "Turnstile verification failed. Please retry or use Gmail Compose.");
  }

  if (context.env && context.env.CONTACT_DB) {
    await context.env.CONTACT_DB.prepare(
      "INSERT INTO inquiries (id, created_at, name, email, track, message) VALUES (?, ?, ?, ?, ?, ?)"
    )
      .bind(crypto.randomUUID(), new Date().toISOString(), name, email, track, message)
      .run();
    return new Response(JSON.stringify({ ok: true, stored: "d1" }), {
      status: 201,
      headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" },
    });
  }

  return problem(501, "Storage Binding Inactive", "Use the prefilled Gmail Compose link directly.");
}
