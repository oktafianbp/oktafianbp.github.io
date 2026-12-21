/* POST /api/contact: Turnstile-verified Cloudflare D1 inquiry inbox with RFC 9457 Problem Details */
const ALLOWED_ORIGINS = new Set([
  "https://oktafianbp.github.io",
  "https://oktafianbp-portfolio.pages.dev",
  "https://oktafian.minutes.my.id",
  "https://api.minutes.my.id",
]);

const RATE_LIMIT_WINDOW_MS = 15 * 60 * 1000;
const RATE_LIMIT_MAX_REQUESTS = 5;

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

function problem(request, status, code, title, detail, extra, extraHeaders) {
  return new Response(
    JSON.stringify(Object.assign({
      type: `https://oktafianbp.github.io/problems/${status}`,
      code,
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
      }, corsFor(request), extraHeaders || {}),
    }
  );
}

function escHtml(value) {
  return String(value || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

async function sha256Hex(input) {
  const bytes = new TextEncoder().encode(input);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

export async function onRequestOptions(context) {
  return new Response(null, { status: 204, headers: corsFor(context.request) });
}

export async function onRequestPost(context) {
  const req = context.request;
  const len = Number(req.headers.get("content-length") || "0");
  if (len > 4096) {
    return problem(req, 413, "PAYLOAD_TOO_LARGE", "Payload Too Large", "Inquiry payload must not exceed 4 KB.");
  }

  let body;
  try {
    const raw = await req.text();
    if (raw.length > 4096) {
      return problem(req, 413, "PAYLOAD_TOO_LARGE", "Payload Too Large", "Inquiry payload must not exceed 4 KB.");
    }
    body = JSON.parse(raw);
  } catch (_e) {
    return problem(req, 400, "INVALID_JSON", "Malformed JSON", "Request body must be valid JSON.");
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

  const fieldErrors = [];
  if (!name) fieldErrors.push({ field: "name", code: "REQUIRED", message: "Provide your name." });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) fieldErrors.push({ field: "email", code: "INVALID_EMAIL", message: "Provide a valid email address." });
  if (message.length < 10) fieldErrors.push({ field: "message", code: "TOO_SHORT", message: "Message must be at least 10 characters." });
  if (fieldErrors.length > 0) {
    return problem(req, 422, "VALIDATION_ERROR", "Validation Failed", "Provide a valid name, email address, and message (>= 10 characters).", { errors: fieldErrors });
  }

  const secret = context.env && context.env.TURNSTILE_SECRET_KEY;
  if (!secret) {
    return problem(
      req,
      501,
      "INBOX_UNCONFIGURED",
      "Direct Inbox Binding Inactive",
      "Use the prefilled Gmail Compose, mailto:, or LinkedIn InMail actions to send directly with a Sent-folder copy.",
      { mode: "direct-compose" }
    );
  }

  const token = String(body.turnstile_token || "").trim();
  if (!token || token.length > 2048) {
    return problem(req, 403, "TURNSTILE_REQUIRED", "Verification Required", "Complete the Cloudflare Turnstile check before submitting.");
  }

  const allowedHosts = new Set(
    String((context.env && context.env.TURNSTILE_HOSTNAMES) || "oktafianbp-portfolio.pages.dev,oktafianbp.github.io,oktafian.minutes.my.id,api.minutes.my.id")
      .split(",")
      .map((h) => h.trim().toLowerCase())
      .filter(Boolean)
  );
  if (allowedHosts.size === 0) {
    return problem(req, 403, "TURNSTILE_FAILED", "Verification Misconfigured", "Allowed hostnames are not configured.");
  }

  const rawIp = req.headers.get("CF-Connecting-IP") || "";
  const salt = String((context.env && context.env.IP_HASH_SALT) || "obp-contact-rl-v1");
  const ipHash = rawIp ? await sha256Hex(`${salt}:${rawIp}`) : "anonymous";
  let recentCount = 0;

  if (context.env && context.env.CONTACT_DB && rawIp) {
    try {
      const windowStart = new Date(Date.now() - RATE_LIMIT_WINDOW_MS).toISOString();
      const rlRow = await context.env.CONTACT_DB.prepare(
        "SELECT COUNT(*) AS cnt FROM inquiries WHERE ip_hash = ? AND created_at >= ?"
      )
        .bind(ipHash, windowStart)
        .first();
      recentCount = Number((rlRow && rlRow.cnt) || 0);
      if (recentCount >= RATE_LIMIT_MAX_REQUESTS) {
        return problem(
          req,
          429,
          "RATE_LIMITED",
          "Too Many Requests",
          "Submission rate limit reached. Please wait 15 minutes or use Gmail Compose.",
          null,
          {
            "Retry-After": "900",
            "X-RateLimit-Limit": String(RATE_LIMIT_MAX_REQUESTS),
            "X-RateLimit-Remaining": "0",
          }
        );
      }
    } catch (_rlErr) {
      // Allow Siteverify to proceed if ip_hash index is not yet migrated in a preview DB.
    }
  }

  let outcome;
  try {
    const verifyForm = new URLSearchParams();
    verifyForm.set("secret", secret);
    verifyForm.set("response", token);
    if (rawIp) verifyForm.set("remoteip", rawIp);

    const verifyRes = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      signal: AbortSignal.timeout(10000),
      body: verifyForm,
    });
    if (!verifyRes.ok) {
      return problem(req, 403, "TURNSTILE_FAILED", "Verification Unavailable", "Turnstile verification failed. Please retry or use Gmail Compose.");
    }
    outcome = await verifyRes.json();
  } catch (_e) {
    return problem(req, 403, "TURNSTILE_FAILED", "Verification Error", "Could not verify Turnstile token. Please retry or use Gmail Compose.");
  }

  const returnedHost = String(outcome.hostname || "").trim().toLowerCase();
  const hostOk = Boolean(returnedHost) && allowedHosts.has(returnedHost);
  const actionOk = !outcome.action || outcome.action === "contact";
  if (!outcome.success || !hostOk || !actionOk) {
    return problem(req, 403, "TURNSTILE_FAILED", "Verification Failed", "Turnstile check did not validate for this page. Please retry or use Gmail Compose.");
  }

  if (context.env && context.env.CONTACT_DB) {
    const inquiryId = crypto.randomUUID();
    const nowIso = new Date().toISOString();
    try {
      await context.env.CONTACT_DB.prepare(
        "INSERT INTO inquiries (id, created_at, name, email, track, message, ip_hash) VALUES (?, ?, ?, ?, ?, ?, ?)"
      )
        .bind(inquiryId, nowIso, name, email, track, message, ipHash)
        .run();
    } catch (_insErr) {
      await context.env.CONTACT_DB.prepare(
        "INSERT INTO inquiries (id, created_at, name, email, track, message) VALUES (?, ?, ?, ?, ?, ?)"
      )
        .bind(inquiryId, nowIso, name, email, track, message)
        .run();
    }
    // Combination B+A (non-blocking, zero duplicate email, fail-open after durable D1 commit):
    // B (primary email): companion Worker `obp-email-notifier` via Pages Service Binding `EMAIL_WORKER`.
    // A (CRM + reply draft): Apps Script bridge receives `email_sent_via_worker` status for Google Sheets logging + draft-only reply.
    const emailFrom = context.env && String(context.env.CONTACT_FROM_EMAIL || "").trim();
    const emailTo = context.env && String(context.env.CONTACT_TO_EMAIL || "").trim();
    const webhookUrl = context.env && String(context.env.CONTACT_WEBHOOK_URL || "").trim();
    const webhookSecret = context.env && String(context.env.CONTACT_WEBHOOK_SECRET || "").trim();
    const hasEmailWorker = Boolean(context.env && context.env.EMAIL_WORKER && typeof context.env.EMAIL_WORKER.fetch === "function");
    const hasDirectEmail = Boolean(emailFrom && emailTo && context.env && context.env.EMAIL && typeof context.env.EMAIL.send === "function");
    const hasWebhook = Boolean(webhookUrl && webhookSecret);
    if ((hasEmailWorker || hasDirectEmail || hasWebhook) && typeof context.waitUntil === "function") {
      const dispatchPayload = {
        inquiry_id: inquiryId,
        received_at: nowIso,
        name,
        email,
        track,
        message,
      };
      context.waitUntil((async () => {
        let emailSentViaWorker = false;
        if (hasEmailWorker) {
          try {
            const wRes = await context.env.EMAIL_WORKER.fetch("https://obp-email-notifier.internal/send", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              signal: AbortSignal.timeout(5000),
              body: JSON.stringify(dispatchPayload),
            });
            emailSentViaWorker = Boolean(wRes && wRes.ok);
          } catch (_wErr) {
            // Fail-open: continue to direct fallback / Apps Script CRM draft.
          }
        }
        if (!emailSentViaWorker && hasDirectEmail) {
          try {
            const safeName = escHtml(name);
            const safeEmail = escHtml(email);
            const safeTrack = escHtml(track);
            const safeMsg = escHtml(message).replace(/\r?\n/g, "<br>");
            await context.env.EMAIL.send({
              from: emailFrom,
              to: emailTo,
              replyTo: email,
              subject: `[Portfolio Inquiry · ${track}] ${name}`,
              html: `<h2>Portfolio Inquiry</h2><p><strong>ID:</strong> ${escHtml(inquiryId)}<br><strong>Received:</strong> ${escHtml(nowIso)}<br><strong>From:</strong> ${safeName} &lt;${safeEmail}&gt;<br><strong>Track:</strong> ${safeTrack}</p><hr><p>${safeMsg}</p>`,
              text: `Inquiry ID: ${inquiryId}\nReceived: ${nowIso}\nFrom: ${name} <${email}>\nTrack: ${track}\n\n${message}`,
            });
            emailSentViaWorker = true;
          } catch (_eErr) {
            // Fail-open: D1 row is already durably committed.
          }
        }
        if (hasWebhook) {
          try {
            await fetch(webhookUrl, {
              method: "POST",
              headers: { "Content-Type": "text/plain;charset=utf-8" },
              signal: AbortSignal.timeout(5000),
              body: JSON.stringify(Object.assign({
                action: "contact_webhook",
                secret: webhookSecret,
                email_sent_via_worker: emailSentViaWorker,
              }, dispatchPayload)),
            });
          } catch (_aErr) {
            // Fail-open: D1 row is already durably committed.
          }
        }
      })());
    }
    const remaining = Math.max(0, RATE_LIMIT_MAX_REQUESTS - recentCount - 1);
    return new Response(JSON.stringify({ ok: true, stored: "d1", inquiry_id: inquiryId }), {
      status: 201,
      headers: Object.assign({
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "no-store",
        "X-RateLimit-Limit": String(RATE_LIMIT_MAX_REQUESTS),
        "X-RateLimit-Remaining": String(remaining),
      }, corsFor(req)),
    });
  }

  return problem(req, 501, "INBOX_UNCONFIGURED", "Storage Binding Inactive", "Use the prefilled Gmail Compose link directly.");
}
