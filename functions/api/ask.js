/**
 * GET /api/ask?q=... | POST /api/ask { "q": "..." }
 * Grounded Zero-Hallucination Dossier Q&A Agent backed strictly by static /data/dossier_qa.json.
 * Returns bilingual (EN/ID) factual answer + direct verifiable evidence citation links.
 */
const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
  "Cross-Origin-Resource-Policy": "cross-origin",
};

const STOP_ASK_RE = /^(?:what|when|where|which|who|whom|whose|why|how|does|have|has|had|with|from|this|that|they|their|about|could|would|should|into|only|more|oktafian|bayu|prakosa|apakah|bagaimana|mengapa|kenapa|berapa|kapan|dimana|siapa|bisa|dapat|untuk|dengan|yang|adalah|dari|pada|atau|tidak|saja|juga|dalam|tentang|punya|sudah)$/i;

function scoreIntent(queryLow, tokens, intent) {
  let score = 0;
  for (const kw of intent.keywords || []) {
    if (queryLow.includes(kw)) score += kw.includes(" ") ? 5 : 3;
  }
  const haystack = `${intent.q_en} ${intent.q_id} ${intent.a_en} ${intent.a_id}`.toLowerCase();
  for (const t of tokens) {
    if (t.length >= 4 && !STOP_ASK_RE.test(t) && haystack.includes(t)) score += 1;
  }
  return score;
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

async function handleQuery(rawQuery, context) {
  const url = new URL(context.request.url);
  const q = String(rawQuery || "").trim().slice(0, 400);
  const kbRes = await context.env.ASSETS.fetch(new Request(new URL("/data/dossier_qa.json", url.origin).toString()));
  if (!kbRes.ok) {
    return new Response(JSON.stringify({
      type: "https://oktafianbp.github.io/problems/503",
      title: "Knowledge Graph Unavailable",
      status: 503,
      detail: "Could not read static dossier Q&A dataset.",
    }), {
      status: 503,
      headers: Object.assign({ "Content-Type": "application/problem+json; charset=utf-8", "Cache-Control": "no-store" }, CORS_HEADERS),
    });
  }
  const kb = await kbRes.json();
  const intents = Array.isArray(kb.intents) ? kb.intents : [];
  const low = q.toLowerCase();
  const tokens = low.split(/[^a-z0-9./-]+/).filter(Boolean);

  let best = null;
  let bestScore = 0;
  for (const intent of intents) {
    const s = q ? scoreIntent(low, tokens, intent) : 0;
    if (s > bestScore) {
      bestScore = s;
      best = intent;
    }
  }

  if (!q) {
    return new Response(JSON.stringify({
      version: "11.0.0",
      grounded: true,
      hallucination_risk: "0%",
      candidate: "Oktafian Bayu Prakosa, S.T.",
      total_verified_intents: intents.length,
      suggested_questions: intents.slice(0, 6).map((x) => ({ id: x.id, q_en: x.q_en, q_id: x.q_id })),
    }, null, 2) + "\n", {
      status: 200,
      headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=300" }, CORS_HEADERS),
    });
  }

  if (!best || bestScore < 3) {
    return new Response(JSON.stringify({
      version: "11.0.0",
      grounded: true,
      hallucination_risk: "0%",
      matched_intent: null,
      answer_en: "That topic is outside Oktafian's verified CV, PT PLN, PT INKA EDC, UII Thesis, and JUPAMU DOI records. To avoid guessing, please contact ooktafian77@gmail.com directly or ask about 20 kV PDKB, 15 kW Motor SCADA, Siemens S7-1200, Laravel 11 / SHA-256, UII Thesis, TOEFL 590, or availability.",
      answer_id: "Topik tersebut berada di luar data terverifikasi (CV, PT PLN, PT INKA EDC, Skripsi UII, dan DOI JUPAMU). Agar tidak mengarang fakta, silakan hubungi ooktafian77@gmail.com langsung atau tanyakan soal PDKB 20 kV, Motor SCADA 15 kW, PLC S7-1200, Laravel SHA-256, TOEFL 590, atau kesiapan relokasi.",
      citations: [
        { label: "Direct Contact & D1 Inbox", href: "https://oktafianbp.github.io/#dossier" },
        { label: "JSON Resume v1.0", href: "https://oktafianbp.github.io/resume.json" },
      ],
      suggested_questions: intents.slice(0, 4).map((x) => ({ id: x.id, q_en: x.q_en, q_id: x.q_id })),
    }, null, 2) + "\n", {
      status: 200,
      headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }, CORS_HEADERS),
    });
  }

  return new Response(JSON.stringify({
    version: "11.0.0",
    grounded: true,
    hallucination_risk: "0%",
    match_score: bestScore,
    matched_intent: best.id,
    question_matched: best.q_en,
    answer_en: best.a_en,
    answer_id: best.a_id,
    citations: (best.citations || []).map((c) => ({
      label: c.label,
      href: c.ext ? c.href : `https://oktafianbp.github.io/${String(c.href || "").replace(/^\/+/, "")}`,
    })),
  }, null, 2) + "\n", {
    status: 200,
    headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=300" }, CORS_HEADERS),
  });
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  return handleQuery(url.searchParams.get("q") || "", context);
}

export async function onRequestPost(context) {
  const raw = await context.request.text();
  if (raw.length > 2048) {
    return new Response(JSON.stringify({
      type: "https://oktafianbp.github.io/problems/413",
      title: "Payload Too Large",
      status: 413,
      detail: "Question payload must not exceed 2 KB.",
    }), {
      status: 413,
      headers: Object.assign({ "Content-Type": "application/problem+json; charset=utf-8" }, CORS_HEADERS),
    });
  }
  let body = {};
  try {
    body = JSON.parse(raw || "{}");
  } catch (_e) {
    return new Response(JSON.stringify({
      type: "https://oktafianbp.github.io/problems/400",
      title: "Malformed JSON",
      status: 400,
      detail: "Request body must be valid JSON with a 'q' string.",
    }), {
      status: 400,
      headers: Object.assign({ "Content-Type": "application/problem+json; charset=utf-8" }, CORS_HEADERS),
    });
  }
  return handleQuery(body.q || "", context);
}
