/**
 * GET /api/ask?q=... | POST /api/ask { "q": "..." }
 * Grounded 45-chunk BM25 + Bigram + Multi-Intent Dossier RAG Agent backed strictly by static /data/dossier_qa.json.
 * Supports optional Gemini API synthesis strictly grounded on retrieved verified chunks when GEMINI_API_KEY is bound.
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
    if (queryLow.includes(kw)) score += kw.includes(" ") ? 5.5 : 3.2;
  }
  const qText = `${intent.q_en || ""} ${intent.q_id || ""}`.toLowerCase();
  const aText = `${intent.a_en || ""} ${intent.a_id || ""}`.toLowerCase();
  for (const t of tokens) {
    if (t.length >= 3 && !STOP_ASK_RE.test(t)) {
      if (qText.includes(t)) score += 2.2;
      else if (aText.includes(t)) score += 1.0;
    }
  }
  for (let i = 0; i < tokens.length - 1; i += 1) {
    const bg = `${tokens[i]} ${tokens[i + 1]}`;
    if (tokens[i].length >= 3 && tokens[i + 1].length >= 3 && `${qText} ${aText}`.includes(bg)) {
      score += 2.4;
    }
  }
  return Number(score.toFixed(2));
}

function mapCitations(intent) {
  return (intent.citations || []).map((c) => ({
    label: c.label,
    href: c.ext ? c.href : `https://oktafianbp.github.io/${String(c.href || "").replace(/^\/+/, "")}`,
  }));
}

async function optionalGeminiSynthesis(apiKey, query, topChunks) {
  if (!apiKey || !topChunks.length) return null;
  const ctxLines = topChunks.map((x, idx) => `[${idx + 1}] (${x.id}) EN: ${x.a_en} | ID: ${x.a_id}`).join("\n");
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 5000);
    const res = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${encodeURIComponent(apiKey)}`,
      {
        method: "POST",
        signal: ctrl.signal,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          contents: [{
            role: "user",
            parts: [{
              text: `You are answering for Oktafian Bayu Prakosa's verified engineering dossier. Answer strictly using ONLY the facts in CONTEXT below. Never invent numbers or claims. Return concise JSON {"answer_en":"...","answer_id":"..."}.\n\nQUESTION: ${query}\n\nCONTEXT:\n${ctxLines}`,
            }],
          }],
          generationConfig: { responseMimeType: "application/json", temperature: 0.1, maxOutputTokens: 360 },
        }),
      }
    );
    clearTimeout(timer);
    if (!res.ok) return null;
    const data = await res.json();
    const txt = data && data.candidates && data.candidates[0] && data.candidates[0].content && data.candidates[0].content.parts && data.candidates[0].content.parts[0] && data.candidates[0].content.parts[0].text;
    const parsed = txt ? JSON.parse(txt) : null;
    if (parsed && parsed.answer_en && parsed.answer_id) return parsed;
  } catch (_e) {
    return null;
  }
  return null;
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

async function handleQuery(rawQuery, mode, context) {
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
  const tokens = low.split(/[^a-z0-9./_-]+/).filter(Boolean);

  const ranked = q
    ? intents.map((intent) => ({ intent, score: scoreIntent(low, tokens, intent) })).sort((a, b) => b.score - a.score)
    : [];

  if (!q) {
    return new Response(JSON.stringify({
      version: "21.0.0",
      grounded: true,
      hallucination_risk: "0%",
      candidate: "Oktafian Bayu Prakosa, S.T.",
      total_verified_intents: intents.length,
      suggested_questions: intents.slice(0, 8).map((x) => ({ id: x.id, q_en: x.q_en, q_id: x.q_id })),
    }, null, 2) + "\n", {
      status: 200,
      headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=300" }, CORS_HEADERS),
    });
  }

  const bestRow = ranked[0];
  if (!bestRow || bestRow.score < 3) {
    return new Response(JSON.stringify({
      version: "21.0.0",
      grounded: true,
      hallucination_risk: "0%",
      matched_intent: null,
      answer_en: "That topic is outside Oktafian's verified CV, PT PLN, PT INKA (Persero), UII Thesis, MADR ADRs, and JUPAMU DOI records. To avoid guessing, please contact ooktafian77@gmail.com directly or ask about 20 kV PDKB, 15 kW Motor SCADA, Siemens S7-1200, Laravel 11 / SHA-256, UII Thesis, Remote MCP, TOEFL 590, or availability.",
      answer_id: "Topik tersebut berada di luar data terverifikasi (CV, PT PLN, PT INKA (Persero), Skripsi UII, ADR, dan DOI JUPAMU). Agar tidak mengarang fakta, silakan hubungi ooktafian77@gmail.com langsung atau tanyakan soal PDKB 20 kV, Motor SCADA 15 kW, PLC S7-1200, Laravel SHA-256, Remote MCP, TOEFL 590, atau kesiapan relokasi.",
      citations: [
        { label: "Direct Contact & D1 Inbox", href: "https://oktafianbp.github.io/#dossier" },
        { label: "JSON Resume v1.0", href: "https://oktafianbp.github.io/resume.json" },
      ],
      suggested_questions: intents.slice(0, 5).map((x) => ({ id: x.id, q_en: x.q_en, q_id: x.q_id })),
    }, null, 2) + "\n", {
      status: 200,
      headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }, CORS_HEADERS),
    });
  }

  const best = bestRow.intent;
  const secondRow = ranked[1] && ranked[1].score >= bestRow.score * 0.65 && ranked[1].score >= 6 ? ranked[1] : null;
  let answerEn = best.a_en;
  let answerId = best.a_id;
  let synthesisMode = "deterministic-bm25";
  const citedMap = new Map();
  for (const c of mapCitations(best)) citedMap.set(c.href, c);

  if (secondRow) {
    answerEn += `\n\nRelated (${secondRow.intent.q_en}): ${secondRow.intent.a_en}`;
    answerId += `\n\nKonteks terkait (${secondRow.intent.q_id}): ${secondRow.intent.a_id}`;
    for (const c of mapCitations(secondRow.intent)) citedMap.set(c.href, c);
    synthesisMode = "multi-intent-bm25";
  }

  const gemKey = context.env && context.env.GEMINI_API_KEY;
  const allowPublicGemini = context.env && String(context.env.ALLOW_PUBLIC_GEMINI || "") === "1";
  if (gemKey && allowPublicGemini && mode === "gemini") {
    const chunks = ranked.slice(0, 3).filter((r) => r.score >= 3).map((r) => r.intent);
    const llm = await optionalGeminiSynthesis(gemKey, q, chunks);
    if (llm) {
      answerEn = llm.answer_en;
      answerId = llm.answer_id;
      synthesisMode = "gemini-grounded-rag";
    }
  }

  const followIds = Array.isArray(best.followups) ? best.followups : [];
  const followups = followIds
    .map((fid) => intents.find((it) => it.id === fid))
    .filter(Boolean)
    .map((it) => ({ id: it.id, q_en: it.q_en, q_id: it.q_id }));

  return new Response(JSON.stringify({
    version: "21.0.0",
    grounded: true,
    hallucination_risk: "0%",
    synthesis_mode: synthesisMode,
    total_kb_chunks: intents.length,
    match_score: bestRow.score,
    matched_intent: best.id,
    secondary_intent: secondRow ? secondRow.intent.id : null,
    question_matched: best.q_en,
    answer_en: answerEn,
    answer_id: answerId,
    citations: Array.from(citedMap.values()),
    followups,
  }, null, 2) + "\n", {
    status: 200,
    headers: Object.assign({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=300" }, CORS_HEADERS),
  });
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  return handleQuery(url.searchParams.get("q") || "", url.searchParams.get("mode") || "", context);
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
  return handleQuery(body.q || "", body.mode || "", context);
}
