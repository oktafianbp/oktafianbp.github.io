/**
 * GET /api/calc-motor?kw=15&v=380&pf=0.85&eff=0.92
 * Deterministic Realistic IE3 3-Phase Induction Motor Sizing & CT Coordination API.
 * Enforces RFC 9457 application/problem+json validation and rejects unphysical eff >= 1.0.
 */
const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
  "Cross-Origin-Resource-Policy": "cross-origin",
};

function problem(status, title, detail, instance) {
  return new Response(
    JSON.stringify({
      type: `https://oktafianbp.github.io/problems/${status}`,
      title,
      status,
      detail,
      instance,
    }, null, 2) + "\n",
    {
      status,
      headers: Object.assign({
        "Content-Type": "application/problem+json; charset=utf-8",
        "Cache-Control": "no-store",
      }, CORS_HEADERS),
    }
  );
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const kwRaw = url.searchParams.get("kw");
  const vRaw = url.searchParams.get("v");
  const pfRaw = url.searchParams.get("pf");
  const effRaw = url.searchParams.get("eff");
  const txKvaRaw = url.searchParams.get("tx_kva");
  const txZRaw = url.searchParams.get("tx_z");

  const kw = kwRaw === null || kwRaw === "" ? 15 : Number(kwRaw);
  const v = vRaw === null || vRaw === "" ? 380 : Number(vRaw);
  const pf = pfRaw === null || pfRaw === "" ? 0.85 : Number(pfRaw);
  const eff = effRaw === null || effRaw === "" ? 0.92 : Number(effRaw);
  const txKva = txKvaRaw === null || txKvaRaw === "" ? 630 : Number(txKvaRaw);
  const txZ = txZRaw === null || txZRaw === "" ? 4.5 : Number(txZRaw);

  if (!Number.isFinite(kw) || kw <= 0 || kw > 1000) {
    return problem(400, "Invalid Shaft Power Input", "Query parameter 'kw' must satisfy 0 < kw <= 1000.", url.pathname);
  }
  if (!Number.isFinite(v) || v < 100 || v > 35000) {
    return problem(400, "Invalid Line Voltage", "Query parameter 'v' must satisfy 100 <= v <= 35000 VAC.", url.pathname);
  }
  if (!Number.isFinite(pf) || pf <= 0.1 || pf > 1.0) {
    return problem(400, "Invalid Power Factor", "Query parameter 'pf' must satisfy 0.1 < pf <= 1.0.", url.pathname);
  }
  if (!Number.isFinite(eff) || eff <= 0.1 || eff >= 1.0) {
    return problem(400, "Invalid Motor Efficiency", "Query parameter 'eff' must satisfy 0.1 < eff < 1.0 (100% efficiency is physically impossible for an induction motor).", url.pathname);
  }
  if (!Number.isFinite(txKva) || txKva < 10 || txKva > 20000) {
    return problem(400, "Invalid Transformer Rating", "Query parameter 'tx_kva' must satisfy 10 <= tx_kva <= 20000 kVA.", url.pathname);
  }
  if (!Number.isFinite(txZ) || txZ < 1.5 || txZ > 20.0) {
    return problem(400, "Invalid Transformer Impedance", "Query parameter 'tx_z' must satisfy 1.5 <= tx_z <= 20.0%.", url.pathname);
  }

  const pInputKw = Number((kw / eff).toFixed(2));
  const iNom = (kw * 1000) / (Math.sqrt(3) * v * pf * eff);
  const iNomRounded = Number(iNom.toFixed(2));
  const iTrip = Number((iNomRounded * 1.15).toFixed(2));
  const iInrush6 = iNom * 6.0;
  const iInrush7 = iNom * 7.0;
  const stdCts = [50, 75, 100, 150, 200, 250, 300, 400, 600, 800, 1000, 1500, 2000];
  const ctPrimary = stdCts.find((c) => c >= Math.max(iInrush7 * 1.4, iNom * 1.5)) || Math.ceil((iInrush7 * 1.4) / 100) * 100;
  const stdContactors = [12, 18, 25, 32, 40, 50, 65, 80, 95, 125, 150, 220, 300];
  const contactorA = stdContactors.find((c) => c >= iNom * 1.35) || Math.ceil(iNom * 1.35);

  const iTxNom = (txKva * 1000) / (Math.sqrt(3) * v);
  const iscKa = (iTxNom / (txZ / 100)) / 1000;
  const kappa = 1.02 + 0.98 * Math.exp(-0.9);
  const ipKa = iscKa * Math.SQRT2 * kappa;
  const stdIcu = [6, 10, 15, 25, 36, 50, 70, 100, 150];
  const icuKa = stdIcu.find((c) => c >= iscKa * 1.15) || Math.ceil((iscKa * 1.15) / 10) * 10;
  const stdMccb = [16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 320, 400, 630, 800, 1000, 1250, 1600];
  const mccbA = stdMccb.find((c) => c >= iNom * 1.25) || Math.ceil((iNom * 1.25) / 50) * 50;

  const payload = {
    version: "2.1.0",
    mode: "realistic_ie3_nameplate_and_isc_sizing",
    standard: "IEC 60947-4-1 AC-3 & IEC 60947-2 Short-Circuit Breaking Capacity Reference (custom fixed-time debounce is non-IEC inverse curve)",
    inputs: {
      shaft_power_kw: Number(kw.toFixed(3)),
      line_voltage_v: Number(v.toFixed(1)),
      power_factor: Number(pf.toFixed(3)),
      efficiency: Number(eff.toFixed(3)),
      transformer_kva: Number(txKva.toFixed(1)),
      transformer_z_pct: Number(txZ.toFixed(2)),
    },
    computed: {
      p_input_kw: pInputKw,
      i_nominal_a: iNomRounded,
      i_overcurrent_115pct_a: iTrip,
      i_dol_inrush_6x_a: Number(iInrush6.toFixed(1)),
      i_dol_inrush_7x_a: Number(iInrush7.toFixed(1)),
      recommended_ct_ratio: `${ctPrimary}/5 A`,
      recommended_ac3_contactor_a: contactorA,
      short_circuit_isc_ka: Number(iscKa.toFixed(2)),
      peak_asymmetric_ip_ka: Number(ipKa.toFixed(2)),
      recommended_breaker_icu_ka: icuKa,
      recommended_mccb_a: mccbA,
      contactor_reference: "Fuji SC-N2 40 A AC-3 (Ith 60 A) at 380-440 VAC",
      as_built_prototype_note: "As-built firmware prototype used I_nom=25.64 A, overcurrent=29.49 A, P_total=16.50 kW, 7.0 s custom fixed-time debounce; Rev B adjusts margin for realistic IE3 P_in ~ 16.30 kW / I_nom ~ 29.14 A.",
    },
    reference_case: {
      system: "PT INKA (Persero) 15 kW Compressor SCADA Bench",
      case_study: "https://oktafianbp.github.io/projects/motor-scada/",
      interactive_scada: "https://oktafianbp.github.io/scada/",
    },
  };

  const body = JSON.stringify(payload, null, 2) + "\n";
  let h = 2166136261;
  for (let i = 0; i < body.length; i += 1) {
    h ^= body.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  const etag = `W/"${(h >>> 0).toString(16)}-${body.length}"`;
  const headers = Object.assign({
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "public, max-age=600, stale-while-revalidate=3600",
    "ETag": etag,
    "Vary": "Accept-Encoding",
  }, CORS_HEADERS);
  const inm = context.request.headers.get("If-None-Match") || "";
  if (inm && inm.includes(etag)) {
    return new Response(null, { status: 304, headers });
  }
  return new Response(body, { status: 200, headers });
}
