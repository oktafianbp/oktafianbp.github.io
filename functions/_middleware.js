/**
 * Shared Cloudflare Pages Functions middleware for /api/* routes.
 * Adds RFC 7807 error handling, security headers, X-Request-Id, and Server-Timing.
 */
export async function onRequest(context) {
  const start = Date.now();
  const reqId = crypto.randomUUID();
  const url = new URL(context.request.url);

  if (!url.pathname.startsWith("/api/")) {
    return new Response("Not Found\n", {
      status: 404,
      headers: {
        "Content-Type": "text/plain; charset=utf-8",
        "Cache-Control": "no-store",
        "X-Request-Id": reqId,
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Strict-Transport-Security": "max-age=63072000; includeSubDomains; preload",
        "X-Robots-Tag": "noindex, nofollow",
      },
    });
  }

  try {
    const response = await context.next();
    const out = new Response(response.body, response);
    const dur = Math.max(0, Date.now() - start);
    out.headers.set("X-Request-Id", reqId);
    out.headers.set("X-Content-Type-Options", "nosniff");
    out.headers.set("X-Frame-Options", "DENY");
    out.headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
    out.headers.set("Strict-Transport-Security", "max-age=63072000; includeSubDomains; preload");
    out.headers.set("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()");
    out.headers.set("Server-Timing", `edge;dur=${dur};desc="Cloudflare Pages Function"`);
    if (url.pathname.startsWith("/api/")) {
      out.headers.set("Access-Control-Expose-Headers", "Server-Timing, X-Request-Id, ETag, X-RateLimit-Limit, X-RateLimit-Remaining, Retry-After");
    }
    if (url.pathname.startsWith("/api/") || url.hostname.endsWith(".pages.dev")) {
      out.headers.set("X-Robots-Tag", "noindex, nofollow");
    }
    if (!out.headers.has("Cross-Origin-Resource-Policy")) {
      out.headers.set("Cross-Origin-Resource-Policy", "same-origin");
    }
    return out;
  } catch (_err) {
    const dur = Math.max(0, Date.now() - start);
    return new Response(
      JSON.stringify({
        type: "https://oktafianbp.github.io/problems/internal-error",
        title: "Internal Edge Error",
        status: 500,
        detail: "The edge function could not complete this request.",
        instance: url.pathname,
        request_id: reqId,
      }),
      {
        status: 500,
        headers: {
          "Content-Type": "application/problem+json; charset=utf-8",
          "Cache-Control": "no-store",
          "X-Request-Id": reqId,
          "X-Content-Type-Options": "nosniff",
          "X-Frame-Options": "DENY",
          "Referrer-Policy": "strict-origin-when-cross-origin",
          "Strict-Transport-Security": "max-age=63072000; includeSubDomains; preload",
          "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
          "X-Robots-Tag": "noindex, nofollow",
          "Server-Timing": `edge;dur=${dur}`,
        },
      }
    );
  }
}
