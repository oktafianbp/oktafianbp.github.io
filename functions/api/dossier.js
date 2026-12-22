/**
 * GET /api/dossier - Canonical machine-readable hiring dossier index for recruiters & MCP/A2A clients.
 */
export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const cf = context.request.cf || {};
  const payload = {
    version: "21.0.0",
    architecture: {
      mpa_pages: 48,
      static_bilingual_routes: "EN root + build-time static /id/",
      engineering_projects: 9,
      public_repos: 10,
      interactive_apps: 5,
      edge_apis: 13,
      blender_cad_glbs: 7,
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
      portfolio_edge: "https://oktafianbp-portfolio.pages.dev/",
      json_resume: "https://oktafianbp.github.io/resume.json",
      llms_txt: "https://oktafianbp.github.io/llms.txt",
      notion_public: "https://oktafianbp.github.io/",
      github: "https://github.com/oktafianbp",
      linkedin: "https://www.linkedin.com/in/oktafianbp/",
    },
    engineering_apps: {
      scada_control_room: "https://oktafianbp.github.io/scada/",
      plc_ladder_studio: "https://oktafianbp.github.io/plc-studio/",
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
      interview_ics: `${url.origin}/api/interview-ics?track=power`,
      badge_svg: `${url.origin}/api/badge.svg?metric=ci`,
      proof_card_svg: `${url.origin}/api/card.svg?track=master`,
      openapi_spec: `${url.origin}/api/openapi.json`,
      a2a_agent_card: "https://oktafianbp.github.io/.well-known/agent-card.json",
      contact: `${url.origin}/api/contact`,
    },
  };
  return new Response(JSON.stringify(payload, null, 2) + "\n", {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Access-Control-Allow-Origin": "*",
      "Cross-Origin-Resource-Policy": "cross-origin",
      "Cache-Control": "public, max-age=900, stale-while-revalidate=3600",
    },
  });
}
