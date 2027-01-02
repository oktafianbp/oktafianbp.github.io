/**
 * GET /api/dossier - Canonical machine-readable hiring dossier index for recruiters & MCP/A2A clients.
 */
export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const cf = context.request.cf || {};
  const payload = {
    version: "2.1.0",
    architecture: {
      mpa_pages: 52,
      static_bilingual_routes: "EN root + build-time static /id/",
      engineering_projects: 9,
      public_repos: 10,
      interactive_apps: 5,
      edge_apis: 13,
      blender_cad_glbs: 10,
      studio_posters_webp: 20,
      studio_posters_avif: 20,
      pinout_schematics: 19,
      colab_labs: 9,
      pyodide_wasm_labs: 2,
    },
    candidate: {
      name: "Oktafian Bayu Prakosa, S.T.",
      title: "Electrical, Automation & Industrial Software Engineer (OT-IT)",
      location: "Madiun, East Java, Indonesia (Open to Nationwide & Global Relocation)",
      email: "ooktafian77@gmail.com",
      accreditation: "B.Eng. Electrical Engineering, Universitas Islam Indonesia (BAN-PT Unggul, IABEE Washington Accord, GPA 3.20/4.00)",
      english: "ETS TOEFL ITP 590 Silver (CEFR B2, Listening 63/68 C1)",
    },
    canonical_urls: {
      portfolio_primary: "https://oktafianbp.github.io/",
      portfolio_id_static: "https://oktafianbp.github.io/id/",
      portfolio_edge_custom: "https://api.minutes.my.id/",
      portfolio_edge: "https://oktafianbp-portfolio.pages.dev/",
      verification_ledger: "https://oktafianbp.github.io/data/verification_ledger.json",
      skills_matrix: "https://oktafianbp.github.io/skills/",
      about_timeline: "https://oktafianbp.github.io/about/",
      json_resume: "https://oktafianbp.github.io/resume.json",
      llms_txt: "https://oktafianbp.github.io/llms.txt",
      github: "https://github.com/oktafianbp",
      gitlab: "https://gitlab.com/oktafianbp",
      linkedin: "https://www.linkedin.com/in/oktafianbp/",
    },
    case_studies: {
      "01_motor_scada": "https://oktafianbp.github.io/projects/motor-scada/",
      "02_pln_20kv_pdkb": "https://oktafianbp.github.io/projects/pln-20kv-pdkb/",
      "03_kkn_rth_cingkrang_solar": "https://oktafianbp.github.io/projects/kkn-rth-cingkrang-solar/",
      "04_enterprise_cost_governance": "https://oktafianbp.github.io/projects/enterprise-cost-governance/",
      "05_s7_1200_plc_suite": "https://oktafianbp.github.io/projects/s7-1200-plc-suite/",
      "06_solar_paddy_telemetry": "https://oktafianbp.github.io/projects/solar-paddy-telemetry/",
      "07_forest_fire_ews": "https://oktafianbp.github.io/projects/forest-fire-ews/",
      "08_hydroponic_telemetry": "https://oktafianbp.github.io/projects/hydroponic-telemetry/",
      "09_smart_parking_telemetry": "https://oktafianbp.github.io/projects/smart-parking-telemetry/",
    },
    engineering_apps: {
      scada_control_room: "https://oktafianbp.github.io/scada/",
      plc_ladder_studio: "https://oktafianbp.github.io/plc-studio/",
      digital_twin_3d: "https://oktafianbp.github.io/twin/",
      digital_twin_25d: "https://oktafianbp.github.io/twin/",
      design_system_sbom_foundry: "https://oktafianbp.github.io/design-system/",
      api_playground: "https://oktafianbp.github.io/api-docs/",
    },
    verified_pdfs: {
      master_cv_en_unified: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
      master_cv_id_unified: "https://oktafianbp.github.io/assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
      technical_monograph_8p: "https://oktafianbp.github.io/assets/docs/Monograph_Oktafian_Bayu_Prakosa_8p.pdf",
      toefl_590_public_cert: "https://oktafianbp.github.io/assets/docs/TOEFL_ITP_590_Silver_Certificate_Public.pdf",
    },
    drive_mirrors: {
      master_cv_en_drive: "https://drive.google.com/file/d/1B1XJzpXz8K2oT6LGUUatet3S9i-Sa73w/view?usp=sharing",
      master_cv_id_drive: "https://drive.google.com/file/d/1zeiNcqvr-ylQ6Z3YrnSmplN-blAdQ-bl/view?usp=sharing",
      technical_monograph_8p_drive: "https://drive.google.com/file/d/1Y8KhFYXJBIVNLm4Q72Ua7aIL4zOjgyq0/view?usp=sharing",
    },
    computational_labs: {
      total_colab_notebooks: 9,
      live_pyodide_wasm_labs: 2,
      hub_url: "https://oktafianbp.github.io/labs/",
      wasm_motor_inrush: "https://oktafianbp.github.io/labs/02-iec60947-motor-inrush-ct/wasm/",
      wasm_plc_s7_1200: "https://oktafianbp.github.io/labs/06-plc-s7-1200-scan-interlock/wasm/",
    },
    edge_apis: {
      colo: cf.colo || "EDGE",
      health: `${url.origin}/api/health`,
      telemetry: `${url.origin}/api/edge-telemetry`,
      remote_mcp_server: `${url.origin}/api/mcp`,
      iec60947_motor_calc: `${url.origin}/api/calc-motor?kw=15&v=380`,
      jd_match: `${url.origin}/api/jd-match?preset=automation`,
      ask_agent: `${url.origin}/api/ask?q=motor`,
      vcard: `${url.origin}/api/vcard`,
      interview_ics: `${url.origin}/api/interview-ics`,
      badge_svg: `${url.origin}/api/badge.svg?metric=ci`,
      proof_card_svg: `${url.origin}/api/card.svg`,
      openapi_spec: `${url.origin}/api/openapi.json`,
      a2a_agent_card: "https://oktafianbp.github.io/.well-known/agent-card.json",
      contact: `${url.origin}/api/contact`,
    },
  };
  const body = JSON.stringify(payload, null, 2) + "\n";
  let h = 2166136261;
  for (let i = 0; i < body.length; i += 1) {
    h ^= body.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  const etag = `W/"${(h >>> 0).toString(16)}-${body.length}"`;
  const headers = {
    "Content-Type": "application/json; charset=utf-8",
    "Access-Control-Allow-Origin": "*",
    "Cross-Origin-Resource-Policy": "cross-origin",
    "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
    "ETag": etag,
    "Vary": "Accept-Encoding",
  };
  const inm = context.request.headers.get("If-None-Match") || "";
  if (inm && inm.includes(etag)) {
    return new Response(null, { status: 304, headers });
  }
  return new Response(body, { status: 200, headers });
}
