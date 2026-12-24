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

  const kw = kwRaw === null || kwRaw === "" ? 15 : Number(kwRaw);
  const v = vRaw === null || vRaw === "" ? 380 : Number(vRaw);
  const pf = pfRaw === null || pfRaw === "" ? 0.85 : Number(pfRaw);
  const eff = effRaw === null || effRaw === "" ? 0.92 : Number(effRaw);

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

  const payload = {
    version: "21.4.0",
    mode: "realistic_ie3_nameplate_sizing",
    standard: "IEC 60947-4-1 AC-3 Sizing Reference (custom fixed-time debounce is non-IEC inverse curve)",
    inputs: {
      shaft_power_kw: Number(kw.toFixed(3)),
      line_voltage_v: Number(v.toFixed(1)),
      power_factor: Number(pf.toFixed(3)),
      efficiency: Number(eff.toFixed(3)),
    },
    computed: {
      p_input_kw: pInputKw,
      i_nominal_a: iNomRounded,
      i_overcurrent_115pct_a: iTrip,
      i_dol_inrush_6x_a: Number(iInrush6.toFixed(1)),
      i_dol_inrush_7x_a: Number(iInrush7.toFixed(1)),
      recommended_ct_ratio: `${ctPrimary}/5 A`,
      recommended_ac3_contactor_a: contactorA,
      contactor_reference: "Fuji SC-N2 40 A AC-3 (Ith 60 A) at 380-440 VAC",
      as_built_prototype_note: "As-built firmware prototype used I_nom=25.64 A, overcurrent=29.49 A, P_total=16.50 kW, 7.0 s custom fixed-time debounce; Rev B adjusts margin for realistic IE3 P_in ~ 16.30 kW / I_nom ~ 29.14 A.",
    },
    reference_case: {
      system: "PT INKA (Persero) 15 kW Compressor SCADA Bench",
      case_study: "https://oktafianbp.github.io/projects/motor-scada/",
      interactive_scada: "https://oktafianbp.github.io/scada/",
    },
  };

  return new Response(JSON.stringify(payload, null, 2) + "\n", {
    status: 200,
    headers: Object.assign({
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "public, max-age=600",
    }, CORS_HEADERS),
  });
}
