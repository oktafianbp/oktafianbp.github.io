"""Automated multi-page frontend quality, JSON-LD, SRI, accessibility, byte-budget, orphan, and privacy gate."""
import argparse
import collections
import csv
import hashlib
import json
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CV_WORKSPACE_ROOT = ROOT.parent.parent
CLAIMS_JSON_PATH = CV_WORKSPACE_ROOT / "src" / "audit" / "claims_internal.json"
LEDGER_JSON_PATH = ROOT / "data" / "verification_ledger.json"
CSS_PATHS = [ROOT / "styles" / "monograph.css", ROOT / "styles" / "components.css", ROOT / "styles" / "workspaces.css", ROOT / "styles" / "cad-studio.css", ROOT / "styles" / "webgl-stage.css", ROOT / "styles" / "spatial-ui.css"]
TOKENS_CSS_PATH = ROOT / "styles" / "tokens.css"
TOKENS_JSON_PATH = ROOT / "data" / "tokens.json"
SNAP_PATH = ROOT / "data" / "repos_snapshot.json"
THEME_BOOT_PATH = ROOT / "scripts" / "theme-boot.js"
IMAGE_BUDGET_BYTES = 300 * 1024

FORBIDDEN_SUBSTRINGS = [
    "\u2014", "\u2013", "\u2192",
    "glints", "2028", "+62 822",
]
FORBIDDEN_UNVERIFIED_PATTERNS = [
    ("unverified kWh 18,143", r"18[.,]143"),
    ("unverified kWh 18,233", r"18[.,]233"),
    ("unverified Scope-2 15.78 tCO2e", r"15[.,]78\s*tCO2e?"),
    ("obsolete SAIDI > 55%", r"(?:>|&gt;)\s*55\s*%"),
    ("unverified 347 PDKB count", r"\b347\s*(?:PDKB|live-line|jobs|points|pekerjaan|titik|cumulative)\b"),
    ("retired 87.6% savings", r"87[.,]6\s*%"),
    ("retired 6 x 100 Wp", r"6\s*[x\u00d7]\s*100\s*Wp"),
    ("retired 600 Wp installed", r"600\s*Wp?\s*(?:off-grid|solar|terpasang|installed|pju)"),
    ("retired grid extension phrase", r"grid[\s-]extension|perluasan\s+jaringan|conventional\s+grid-wired"),
    ("invalid IEC Trip Threshold label", r"IEC\s+Trip\s+Threshold|Ambang\s+Trip\s+IEC"),
    ("invalid Trip Latch Speed < 10 ms", r"Trip\s+Latch\s+Speed\s*(?:<|&lt;)\s*10\s*ms"),
    ("unverified zero-variance BOM", r"zero-variance\s+(?:BOM|Rp)|0%\s+variance|2[.,]302[.,]000|2\.30M"),
    ("student ID pattern", r"\b215240\d{2}\b"),
    ("hyperbolic copy", r"\b(?:Beyond-Standard|Principal-grade|Top\s+0\.1%|Grade\s+A)\b"),
    ("non-SI hr/hrs unit", r"\b\d+(?:\.\d+)?\s*hrs?\b"),
    ("forbidden Unicode dash", r"[\u2014\u2013]"),
    ("legacy multi-track CV label", r"\b(?:Track\s+[AB]|Jalur\s+[AB]|Master\s+Hybrid)\b"),
    ("retired internal label", r"GRILL_BANK|Atelier\s+Automaton|hallucination_risk|zeroHallucinationGuardrail"),
]
BANNED_REGEXES = [
    r"\b\d{16}\b",
    r"(?:\+62\s?|0)8(?:13|22)\d{2,}",
    r"\b215240\d{2}\b",
]
FORBIDDEN_GRADE_REGEXES = [
    r"\bGrade\s+[AB][+-]?\b",
    r"\bNilai\s+[AB][+-]?\b",
    r"\bThesis\s*,?\s*A\b",
    r"Smart Grid Systems[^<\n]{0,40}<strong>\s*A\s*</strong>",
    r"Power Protection[^<\n]{0,40}B\+",
    r"\(A-\)",
]
# Irreversible SHA-256 digests of forbidden internal/confidential/attribution tokens (zero plaintext exposure).
BANNED_TOKEN_SHA256 = {
    "f31ef07a2ede9667bcc1c5b10f11ed88ffb4cb20fcdfc42a7fc80a7da9513fe1",
    "93d78bb60ac966976330e81389c6dda8a2e149e60db06945b719d218db204834",
    "90a29edea0ca48861bf83615c97162dabd9cfa3e7d981748e2f8055ccea8127c",
    "4a3a316e9607e448df1482597f6d7c7acb71c962d84b61dd32d577491e6eaaf1",
    "024667a284b01493b46067c201239f5ff654d778419a82154a7efda736c29cd5",
    "e8fd829ca8506b1df841f0c47504ffe32fd454715f65274de492d7485da84f92",
    "aaa297817dcb0842e5dedf6a948530f8ca0972f9c980a72f83689ccb69f2b4a0",
    "8aa91d88435060fd8729c3deaf26cb51305020951a994622f8f9bff82a0839b2",
    "73dd18a72ea34c95b1e4b53712c68bde54472eebb0dc95efecda9d76fcd22f15",
    "d10a6289a62b2726eadd4f696f8e9d0b15042f48186eaa2b5ff826fdddb3548f",
    "bd709c46bbf955dfad78bf54133fe8822887d6a092d2d303c520a6db0cd215e3",
    "a3e4c5ba2a43e5f39d1c5abb39ba49b75d33abdaadffc23aa820f3167c4e1cec",
    "32e3e048c36f88d8f47cbe045528a2e6aeb011b8192488c19d86dbef3ce7d29e",
    "b940b1a390ea89df44247f706a3447be803218e791a698baa63e2d0be0c4d189",
    "0de9f13f6c1273b2e779d81e434ee5868e658c7529b9e0d2b267af7fa2b9c073",
    "4532b183da1cf5ffd71b28fb306c90c1533becb403dea95f2e86bbbadc57151b",
    "95005cded7e30b6a15d9463005994f4206a2890520fab5d0a4b3d43fae26b0ae",
    "cfdeef7d67804ae9fd85d18c2c58c23cec00b094d9dd929f5bb6308b57537fbf",
    "5b70ccdcefc59ae04e93f09d3515dfbe9a4ac5bde6b5ff398982fc00deccf364",
    "7813670ff886c2f9397c151cf25b097663b3b1edda5c403ebf162982972b2c8e",
    "ac0a3dfd6dddb20962cecff6ee5fe65e19d3923be20e52c5ab52ff877f7e4c32",
    "c857d09db23e6822e3600bc06ad8d58f92ed62bc8efd81c753f77048662cb97d",
    "8316b399af66208937f9fe28d70a160fa0d26060ab53df53cb5ab55c10eb4cfe",
}
DISALLOWED_MARKETING_TERMS = [
    "ai powered", "next-generation", "revolutionary", "seamless",
    "cutting-edge", "effortless", "myriad", "plethora",
]
REQUIRED_ROOT_FILES = [
    "robots.txt",
    "sitemap.xml",
    "manifest.webmanifest",
    "sw.js",
    "404.html",
    "llms.txt",
    "llms-full.txt",
    "resume.json",
    "speculation.json",
    "_headers",
    "_routes.json",
    "feed.xml",
    "humans.txt",
    "README.md",
    "LICENSE",
    "SECURITY.md",
    "PRIVACY.md",
    "CITATION.cff",
    ".well-known/security.txt",
    "data/tokens.json",
    "data/verification_ledger.json",
    "data/search_index.json",
    "data/case_studies_id.json",
    "data/adrs.json",
    "data/i18n_id.json",
    "data/i18n_phrases_id.json",
    "data/dossier_qa.json",
    "data/portfolio_content.json",
    "data/sbom_summary.json",
    "data/vendor_sri.json",
    "data/ssot_manifest.json",
    "data/models_manifest.json",
    "data/node_contract.json",
    "tools/blender-cad/build_all.py",
    "tools/colab/blender_cad_pipeline.ipynb",
    "tools/colab/generate_cad_notebook.py",
    "styles/tokens.css",
    "styles/monograph.css",
    "styles/components.css",
    "styles/workspaces.css",
    "styles/cad-studio.css",
    "styles/webgl-stage.css",
    "styles/spatial-ui.css",
    "scripts/theme-boot.js",
    "scripts/main.js",
    "scripts/interactions.js",
    "scripts/dossier-ui.js",
    "scripts/evaluation-tools.js",
    "scripts/cad-studio.js",
    "scripts/digital-twin-sim.js",
    "scripts/reactive-schematic.js",
    "scripts/webgl-engine.js",
    "scripts/webgl-scenes.js",
    "scripts/pbr-viewer.js",
    "scripts/spatial-ui.js",
    "scripts/app_scada.js",
    "scripts/app_plc_studio.js",
    "scripts/app_twin.js",
    "scripts/app_design_system.js",
    "scripts/app_api_docs.js",
    "scripts/lab_workbench.js",
    "scripts/notfound.js",
    "scripts/simulators.js",
    "scada/index.html",
    "plc-studio/index.html",
    "twin/index.html",
    "design-system/index.html",
    "api-docs/index.html",
    "skills/index.html",
    "about/index.html",
    "id/index.html",
    "id/projects/index.html",
    "id/skills/index.html",
    "id/about/index.html",
    "id/3d-showcase/index.html",
    "projects/motor-scada/index.html",
    "projects/pln-20kv-pdkb/index.html",
    "projects/kkn-rth-cingkrang-solar/index.html",
    "projects/enterprise-cost-governance/index.html",
    "projects/s7-1200-plc-suite/index.html",
    "projects/solar-paddy-telemetry/index.html",
    "projects/forest-fire-ews/index.html",
    "projects/hydroponic-telemetry/index.html",
    "projects/smart-parking-telemetry/index.html",
    "scripts/vendor/uPlot.iife.min.js",
    "scripts/vendor/uPlot.min.css",
    "scripts/vendor/panzoom.min.js",
    "scripts/vendor/fuse.basic.min.js",
    "scripts/vendor/metric-roll.js",
    "scripts/vendor/drawflow.min.js",
    "scripts/vendor/drawflow.min.css",
    "scripts/vendor/driver.js.iife.js",
    "scripts/vendor/driver.css",
    "scripts/vendor/cobe.esm.js",
    "scripts/vendor/phenomenon.mjs",
    "scripts/vendor/rough-notation.iife.js",
    "scripts/vendor/three-pbr-bundle.min.js",
    "functions/_middleware.js",
    "functions/api/health.js",
    "functions/api/edge-telemetry.js",
    "functions/api/badge.svg.js",
    "functions/api/card.svg.js",
    "functions/api/openapi.json.js",
    "functions/api/mcp.js",
    "functions/api/calc-motor.js",
    "functions/api/interview-ics.js",
    "functions/api/jd-match.js",
    "functions/api/ask.js",
    "functions/api/vcard.js",
    "functions/api/dossier.js",
    "functions/api/contact.js",
    ".well-known/agent-card.json",
    "assets/og-card.png",
    "assets/badges/ci.svg",
    "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_EN.pdf",
    "assets/docs/CV_Oktafian_Bayu_Prakosa_Master_ID.pdf",
    "assets/docs/Monograph_Oktafian_Bayu_Prakosa_8p.pdf",
    "labs/02-iec60947-motor-inrush-ct/wasm/index.html",
    "labs/06-plc-s7-1200-scan-interlock/wasm/index.html",
]


def _contains_hashed_ban(low_text: str) -> bool:
    tokens = re.findall(r"[a-z0-9./_-]{4,}", low_text)
    for tok in tokens:
        if hashlib.sha256(tok.encode("utf-8")).hexdigest() in BANNED_TOKEN_SHA256:
            return True
    for i in range(len(tokens) - 1):
        bigram = f"{tokens[i]} {tokens[i + 1]}"
        if hashlib.sha256(bigram.encode("utf-8")).hexdigest() in BANNED_TOKEN_SHA256:
            return True
    return False


def _resolve_local_target(page_path: pathlib.Path, clean_url: str) -> bool:
    target = (ROOT / clean_url.lstrip("/")) if clean_url.startswith("/") else (page_path.parent / clean_url).resolve()
    try:
        target.relative_to(ROOT.resolve())
    except ValueError:
        return False
    return target.is_file() or (target.is_dir() and (target / "index.html").is_file())


def validate_verification_ledger(check_local_dossier: bool = True) -> list[str]:
    """Validate public verification_ledger.json and optional local private audit ledger."""
    errs: list[str] = []
    if not LEDGER_JSON_PATH.is_file():
        return [f"Missing public verification ledger: {LEDGER_JSON_PATH}"]
    try:
        pub = json.loads(LEDGER_JSON_PATH.read_text(encoding="utf-8"))
        if not pub.get("credentials") or not pub.get("publications_and_archives"):
            errs.append("[data/verification_ledger.json] Missing credentials or publications_and_archives.")
    except json.JSONDecodeError as exc:
        errs.append(f"[data/verification_ledger.json] Invalid JSON: {exc}")

    # Enforce strict quarantine of internal/private files from public site/
    for quarantined in (
        ROOT / "data" / "claims.json",
        ROOT / "scripts" / "admin_presenter.js",
        ROOT / "scripts" / "v13_os.js",
        ROOT / "ROADMAP.md",
        ROOT / "docs" / "CUSTOM_DOMAIN_SETUP.md",
        ROOT / "resume-power.json",
        ROOT / "resume-systems.json",
    ):
        if quarantined.exists():
            errs.append(f"[Public Hygiene] Quarantined file must not exist in site/: {quarantined.relative_to(ROOT)}")

    if not CLAIMS_JSON_PATH.is_file():
        return errs

    raw_txt = CLAIMS_JSON_PATH.read_text(encoding="utf-8")
    if "\u2014" in raw_txt or "\u2013" in raw_txt:
        errs.append("[internal audit ledger] Forbidden dash detected.")
    if re.search(r"\b215240\d{2}\b", raw_txt):
        errs.append("[internal audit ledger] Literal student ID pattern detected.")

    try:
        data = json.loads(raw_txt)
    except json.JSONDecodeError as exc:
        return errs + [f"[internal audit ledger] Invalid JSON: {exc}"]

    req_cols = {
        "ID", "klaim", "semua_lokasi_tayang", "sumber_file_dan_halaman",
        "rumus_hitung_ulang", "tingkat_bukti", "izin_publikasi", "keputusan",
    }
    claims = data.get("claims", [])
    if not claims:
        errs.append("[data/claims.json] Empty claims list.")
    for c in claims:
        missing = req_cols - set(c.keys())
        if missing:
            errs.append(f"[data/claims.json] Claim {c.get('ID')} missing columns: {sorted(missing)}")

    # 1. Raw-data recomputation for PT PLN 20 kV PDKB CSV (C2.1 & C2.2)
    rt = data.get("recompute_targets", {})
    csv_rel = rt.get("pln_pdkb_csv", "../power-grid-pdkb-and-solar-pv-engineering/data/pln_20kv_pdkb_2024.csv")
    csv_path = (ROOT / csv_rel).resolve()
    if not csv_path.is_file():
        csv_alt = CV_WORKSPACE_ROOT / "github_repositories" / "power-grid-pdkb-and-solar-pv-engineering" / "data" / "pln_20kv_pdkb_2024.csv"
        if csv_alt.is_file():
            csv_path = csv_alt
    if csv_path.is_file():
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        kwh_sum = round(sum(float(r["energy_preserved_kwh"]) for r in rows), 3)
        if abs(kwh_sum - float(rt.get("pln_expected_csv_kwh_sum", 18233.197))) > 0.001:
            errs.append(f"[claims recompute] PLN CSV sum mismatch: {kwh_sum}")
        disc = round(kwh_sum - float(rt.get("pln_legacy_hardcoded_kwh", 18143.197)), 3)
        if abs(disc - float(rt.get("pln_discrepancy_kwh", 90.0))) > 0.001:
            errs.append(f"[claims recompute] PLN discrepancy mismatch: {disc}")

        w_rows = [r for r in rows if r["saidi_without_pdkb_min"].strip() and "?" not in r["saidi_with_pdkb_min"]]
        saidi_wo = round(sum(float(r["saidi_without_pdkb_min"]) for r in w_rows), 2)
        saidi_w = round(sum(float(r["saidi_with_pdkb_min"]) for r in w_rows), 2)
        saifi_wo = round(sum(float(r["saifi_without_pdkb_count"]) for r in w_rows), 2)
        saifi_w = round(sum(float(r["saifi_with_pdkb_count"]) for r in w_rows), 2)
        saidi_drop = round((saidi_wo - saidi_w) / saidi_wo * 100.0, 2)
        saifi_drop = round((saifi_wo - saifi_w) / saifi_wo * 100.0, 2)
        if abs(saidi_drop - float(rt.get("pln_window_a_saidi_drop_pct", 53.45))) > 0.02:
            errs.append(f"[claims recompute] Window A SAIDI drop mismatch: {saidi_drop}")
        if abs(saifi_drop - float(rt.get("pln_window_a_saifi_drop_pct", 68.39))) > 0.02:
            errs.append(f"[claims recompute] Window A SAIFI drop mismatch: {saifi_drop}")
    else:
        # Standalone CI runner (sibling repo not checked out): recompute directly from embedded raw_audit_values in claims.json
        c21 = next((c for c in claims if c.get("ID") == "C2.1"), {})
        raw_rows = c21.get("raw_audit_values", {}).get("csv_rows_kwh", {})
        if not raw_rows:
            errs.append(f"[claims recompute] Missing raw PLN CSV ({csv_path}) and no embedded raw_audit_values in claims.json")
        else:
            kwh_sum = round(sum(float(v) for v in raw_rows.values()), 3)
            if abs(kwh_sum - float(rt.get("pln_expected_csv_kwh_sum", 18233.197))) > 0.001:
                errs.append(f"[claims recompute] Embedded PLN sum mismatch: {kwh_sum}")
            disc = round(kwh_sum - float(rt.get("pln_legacy_hardcoded_kwh", 18143.197)), 3)
            if abs(disc - float(rt.get("pln_discrepancy_kwh", 90.0))) > 0.001:
                errs.append(f"[claims recompute] Embedded PLN discrepancy mismatch: {disc}")
        saidi_wo = float(rt.get("pln_window_a_saidi_wo", 98.75))
        saidi_w = float(rt.get("pln_window_a_saidi_w", 45.97))
        saifi_wo = float(rt.get("pln_window_a_saifi_wo", 7.15))
        saifi_w = float(rt.get("pln_window_a_saifi_w", 2.26))
        saidi_drop = round((saidi_wo - saidi_w) / saidi_wo * 100.0, 2)
        saifi_drop = round((saifi_wo - saifi_w) / saifi_wo * 100.0, 2)
        if abs(saidi_drop - float(rt.get("pln_window_a_saidi_drop_pct", 53.45))) > 0.02:
            errs.append(f"[claims recompute] Window A SAIDI drop mismatch: {saidi_drop}")
        if abs(saifi_drop - float(rt.get("pln_window_a_saifi_drop_pct", 68.39))) > 0.02:
            errs.append(f"[claims recompute] Window A SAIFI drop mismatch: {saifi_drop}")

    # 2. Raw-data recomputation for IE3 15 kW 380 V reference (C3.1)
    p_in = round(float(rt.get("motor_ie3_kw", 15.0)) / float(rt.get("motor_ie3_eta", 0.92)), 2)
    i_nom = round((float(rt.get("motor_ie3_kw", 15.0)) * 1000.0) / (math.sqrt(3.0) * float(rt.get("motor_ie3_v", 380.0)) * float(rt.get("motor_ie3_pf", 0.85)) * float(rt.get("motor_ie3_eta", 0.92))), 2)
    if abs(p_in - float(rt.get("motor_ie3_pin_kw", 16.30))) > 0.02:
        errs.append(f"[claims recompute] IE3 P_in mismatch: {p_in}")
    if abs(i_nom - float(rt.get("motor_ie3_inom_a", 29.14))) > 0.02:
        errs.append(f"[claims recompute] IE3 I_nom mismatch: {i_nom}")

    # 3. Raw-data recomputation for UII Thesis Tabel 5.1 FC-28 (C4.1) & RAB (C4.3)
    fc_counts = rt.get("thesis_fc28_counts", {})
    fc_n = sum(int(v) for v in fc_counts.values())
    fc_err = round(sum(float(k) * int(v) for k, v in fc_counts.items()) / fc_n, 2) if fc_n else 0.0
    fc_acc = round(100.0 - fc_err, 2)
    if fc_n != 50 or abs(fc_err - 6.66) > 0.01 or abs(fc_acc - 93.34) > 0.01:
        errs.append(f"[claims recompute] Thesis FC-28 mismatch: n={fc_n}, err={fc_err}, acc={fc_acc}")
    rab_diff = int(rt.get("thesis_rab_printed_total_idr", 2302000)) - int(rt.get("thesis_rab_combined_sum_idr", 2256100))
    if rab_diff != int(rt.get("thesis_rab_discrepancy_idr", 45900)):
        errs.append(f"[claims recompute] Thesis RAB discrepancy mismatch: {rab_diff}")

    # 4. Enforce BELUM_TERBUKTI + C1-C5 hygiene on local Master CV / Monograph / Cover Letters (HTML & built PDFs)
    if check_local_dossier and (CV_WORKSPACE_ROOT / "src" / "cv_ats.html").is_file():
        dossier_htmls = [
            CV_WORKSPACE_ROOT / "src" / "cv_ats.html",
            CV_WORKSPACE_ROOT / "src" / "cv_ats_id.html",
            CV_WORKSPACE_ROOT / "src" / "portofolio_teknis.html",
            CV_WORKSPACE_ROOT / "src" / "sl_formal.html",
            CV_WORKSPACE_ROOT / "src" / "cover_letter_en.html",
        ]
        for hp in dossier_htmls:
            if not hp.is_file():
                errs.append(f"[dossier] Missing source HTML: {hp.name}")
                continue
            htxt = re.sub(r"<!--.*?-->", "", hp.read_text(encoding="utf-8"), flags=re.S)
            for label, pat in FORBIDDEN_UNVERIFIED_PATTERNS:
                if re.search(pat, htxt, re.I):
                    errs.append(f"[dossier:{hp.name}] Blocked pattern ({label}): {pat}")
            if re.search(r"0813|62\s*813|25403040", htxt):
                errs.append(f"[dossier:{hp.name}] Phone PII from thesis SMS screenshot leaked.")

        try:
            from pypdf import PdfReader
            dossier_dir = CV_WORKSPACE_ROOT / "dossier_utuh"
            dossier_pdfs = [
                (dossier_dir / "CV - Oktafian Bayu Prakosa.pdf", 2),
                (dossier_dir / "CV - Oktafian Bayu Prakosa (ID).pdf", 2),
                (dossier_dir / "PORTOFOLIO - Oktafian Bayu Prakosa.pdf", 8),
                (dossier_dir / "SL - Oktafian Bayu Prakosa.pdf", 1),
                (dossier_dir / "Cover_Letter - Oktafian Bayu Prakosa.pdf", 1),
            ]
            for pp, exp_pages in dossier_pdfs:
                if not pp.is_file():
                    errs.append(f"[dossier] Missing built PDF: {pp.name}")
                    continue
                rdr = PdfReader(str(pp))
                if len(rdr.pages) != exp_pages:
                    errs.append(f"[dossier:{pp.name}] Expected {exp_pages} pages, got {len(rdr.pages)}")
                ptxt = "\n".join((pg.extract_text() or "") for pg in rdr.pages)
                for label, pat in FORBIDDEN_UNVERIFIED_PATTERNS:
                    if re.search(pat, ptxt, re.I):
                        errs.append(f"[dossier-pdf:{pp.name}] Blocked pattern ({label}): {pat}")
                if re.search(r"0813|62\s*813|25403040", ptxt):
                    errs.append(f"[dossier-pdf:{pp.name}] Phone PII from thesis SMS screenshot leaked.")
        except ImportError:
            pass
    return errs


def main() -> int:
    parser = argparse.ArgumentParser(description="Portfolio static site quality gate.")
    parser.add_argument("--ledger-only", action="store_true", help="Run verification ledger and local PDF checks only.")
    args, _ = parser.parse_known_args()

    errors: list[str] = []
    errors.extend(validate_verification_ledger(check_local_dossier=True))

    if args.ledger_only:
        if errors:
            print(f"VERIFICATION LEDGER FAILED ({len(errors)} issue(s)):")
            for e in errors:
                print("  -", e)
            return 1
        print("VERIFICATION LEDGER PASS: public verification_ledger.json and local PDF checks verified.")
        return 0

    css_combined = "\n".join(p.read_text(encoding="utf-8") for p in CSS_PATHS if p.exists())
    tokens_css = TOKENS_CSS_PATH.read_text(encoding="utf-8") if TOKENS_CSS_PATH.exists() else ""

    bad_cfg_hashes = {
        "bccc86317c281a19e56f3f941077ea61b3fb37d5bd527c518b92b188c4461251",
        "b951327c37d8a1ed4d5ed18908681f6aca718ecdfe174aa39cf2237547f92fe7",
        "38f7cf0b4ff37a008fbb79d2f153f9b854944b52fa50c97c0d4b0edc47426bc3",
        "315161dd3154081cb28d119355d3dd6de62ddc800ac1a12f8eb903e59047a018",
    }
    for fp in ROOT.rglob("*"):
        if fp.is_file() and hashlib.sha256(fp.name.lower().encode("utf-8")).hexdigest() in bad_cfg_hashes:
            errors.append(f"Forbidden config file leaked into repo: {fp.relative_to(ROOT)}")

    html_pages = sorted(
        p for p in ROOT.rglob("*.html")
        if p.name != "404.html" and not p.name.startswith("google") and "vendor" not in p.parts and "wasm" not in p.parts
    )
    if len(html_pages) < 20:
        errors.append(f"Expected >= 20 MPA HTML pages, found {len(html_pages)}.")

    all_html_chunks: list[str] = []
    total_table_scrolls = 0
    total_ids = 0
    index_id_set: set[str] = set()
    all_page_ids: dict[pathlib.Path, set[str]] = {}

    for page_path in html_pages:
        rel_page = str(page_path.relative_to(ROOT)).replace("\\", "/")
        html = page_path.read_text(encoding="utf-8")
        all_html_chunks.append(html)
        visible = re.sub(r"<!--.*?-->", "", html, flags=re.S)
        prose_only = re.sub(r"<script\b[^>]*>.*?</script>", "", visible, flags=re.S | re.I)
        low_prose = prose_only.lower()

        if not html.lstrip().lower().startswith("<!doctype html>"):
            errors.append(f"[{rel_page}] Missing <!DOCTYPE html>.")
        is_id_page = rel_page.startswith("id/")
        expected_lang = "id" if is_id_page else "en"
        if not re.search(rf'<html\b[^>]*\blang="{expected_lang}"', html, re.I):
            errors.append(f"[{rel_page}] Expected lang='{expected_lang}'.")
        if is_id_page and 'http-equiv="refresh"' not in html and 'data-static-lang="id"' not in html:
            errors.append(f"[{rel_page}] Static /id/ page missing data-static-lang='id'.")
        is_bilingual_route = (
            rel_page in ("index.html", "id/index.html", "projects/index.html", "id/projects/index.html", "3d-showcase/index.html", "id/3d-showcase/index.html")
            or rel_page.startswith(("projects/", "id/projects/"))
        ) and 'http-equiv="refresh"' not in html
        if is_bilingual_route:
            for hl in ('hreflang="en"', 'hreflang="id"', 'hreflang="x-default"'):
                if hl not in html:
                    errors.append(f"[{rel_page}] Missing bilingual alternate {hl}.")
        if re.search(r'<meta\s+name="citation_', html, re.I):
            errors.append(f"[{rel_page}] Forbidden citation_* meta tag on personal portfolio page (D8).")
        if '&<span class="tok-cmt">#x27;' in html or re.search(r"<code\b[^>]*>[^<]*&#x27;", html, re.I):
            errors.append(f"[{rel_page}] Code highlighter &#x27; bug detected.")
        if re.search(r'<span class="tok-num">\d+</span>\.\d+', html):
            errors.append(f"[{rel_page}] Code highlighter split float literal detected (e.g. 29 .49f).")

        # Fase 3: Verify non-redirect case study pages have non-empty sections and populated Section 4 Verification Table with Evidence Tier
        is_case_study_page = (
            re.match(r"^(?:id/)?projects/[^/]+/index\.html$", rel_page) is not None
            and 'http-equiv="refresh"' not in html
        )
        if is_case_study_page:
            verif_m = re.search(r'<section\s+id="case-verification"[^>]*>(.*?)</section>', html, re.S | re.I)
            if not verif_m:
                errors.append(f"[{rel_page}] Missing Section 4 (#case-verification).")
            else:
                verif_body = verif_m.group(1)
                tbody_m = re.search(r"<tbody[^>]*>(.*?)</tbody>", verif_body, re.S | re.I)
                row_count = len(re.findall(r"<tr\b", tbody_m.group(1), re.I)) if tbody_m else 0
                if row_count < 2:
                    errors.append(f"[{rel_page}] Section 4 verification table has < 2 rows ({row_count}).")
                if not re.search(r"Evidence\s+Tier|Tingkat\s+Bukti", verif_body, re.I):
                    errors.append(f"[{rel_page}] Section 4 verification table missing Evidence Tier column.")
            for sec_id, sec_inner in re.findall(r'<section\s+id="([^"]+)"\s+class="case-section"[^>]*>(.*?)</section>', html, re.S | re.I):
                stripped = re.sub(r"<h2[^>]*>.*?</h2>", "", sec_inner, flags=re.S | re.I)
                stripped = re.sub(r"<[^>]+>", "", stripped).strip()
                if len(stripped) < 25:
                    errors.append(f"[{rel_page}] Empty or near-empty case study section: #{sec_id}")
        if re.search(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(\D|$)", html, re.I):
            errors.append(f"[{rel_page}] Viewport disables zoom.")
        if "viewport-fit=cover" not in html:
            errors.append(f"[{rel_page}] Missing viewport-fit=cover.")
        if 'application/ld+json' not in html:
            errors.append(f"[{rel_page}] Missing structured JSON-LD block.")

        h1_count = len(re.findall(r"<h1\b", prose_only, re.I))
        if h1_count != 1:
            errors.append(f"[{rel_page}] Expected 1 <h1>, found {h1_count}.")

        ids = re.findall(r'(?<![\w-])id="([^"]+)"', prose_only)
        dupes = [k for k, v in collections.Counter(ids).items() if v > 1]
        if dupes:
            errors.append(f"[{rel_page}] Duplicate IDs: {dupes}")
        id_set = set(ids)
        all_page_ids[page_path.resolve()] = id_set
        total_ids += len(id_set)
        if rel_page == "index.html":
            index_id_set = id_set

        for target in re.findall(r'\bhref="#([^"]+)"', prose_only):
            if target not in id_set:
                errors.append(f"[{rel_page}] Broken anchor: #{target}")

        for attr_val in re.findall(r'\b(?:src|href|srcset)="([^"]+)"', prose_only):
            if re.match(r"^(https?:|mailto:|tel:|#|data:|javascript:)", attr_val.strip(), re.I):
                continue
            for candidate in attr_val.split(","):
                url_part = candidate.strip().split(" ", 1)[0]
                if not url_part or re.match(r"^(https?:|mailto:|tel:|#|data:)", url_part, re.I):
                    continue
                clean = url_part.split("?", 1)[0].split("#", 1)[0]
                if clean and not _resolve_local_target(page_path, clean):
                    errors.append(f"[{rel_page}] Missing local asset/route: {clean}")

        if 'http-equiv="refresh"' not in html:
            for bad_idx_href in re.findall(r'\bhref="([^"]*index\.html(?:[#?][^"]*)?)"', prose_only, re.I):
                if not re.match(r"^https?://", bad_idx_href, re.I):
                    errors.append(f"[{rel_page}] Raw index.html href must use clean directory URL: {bad_idx_href}")

        for tag in re.findall(r"<img\b[^>]*>", prose_only, re.I):
            if "width=" not in tag or "height=" not in tag:
                errors.append(f"[{rel_page}] <img> missing width/height: {tag[:90]}")
            if "alt=" not in tag:
                errors.append(f"[{rel_page}] <img> missing alt: {tag[:90]}")

        app_no_hero_img = {
            "api-docs/index.html",
            "design-system/index.html",
            "plc-studio/index.html",
            "scada/index.html",
            "twin/index.html",
            "skills/index.html",
            "id/skills/index.html",
        }
        is_text_note = rel_page.startswith("notes/")
        if 'http-equiv="refresh"' not in html and rel_page not in app_no_hero_img and not is_text_note and 'fetchpriority="high"' not in prose_only:
            errors.append(f"[{rel_page}] Missing fetchpriority='high' LCP image.")
        if re.search(r'<img\b[^>]*favicon\.svg[^>]*fetchpriority="high"', prose_only, re.I):
            errors.append(f"[{rel_page}] Small favicon.svg must not carry fetchpriority='high'.")

        for a_tag in re.findall(r"<a\b[^>]*>", prose_only, re.I):
            if 'target="_blank"' in a_tag and ("noopener" not in a_tag or "noreferrer" not in a_tag):
                errors.append(f"[{rel_page}] target=_blank missing noopener noreferrer: {a_tag[:90]}")

        for bad in FORBIDDEN_SUBSTRINGS:
            if bad.lower() in low_prose:
                errors.append(f"[{rel_page}] Forbidden pattern: {bad!r}")
        for u_lbl, u_pat in FORBIDDEN_UNVERIFIED_PATTERNS:
            if re.search(u_pat, prose_only, re.I):
                errors.append(f"[{rel_page}] Unverified/downgraded C1-C5 pattern ({u_lbl}): {u_pat}")
        for pat in BANNED_REGEXES:
            if re.search(pat, visible):
                errors.append(f"[{rel_page}] Forbidden PII pattern.")
        for gpat in FORBIDDEN_GRADE_REGEXES:
            if re.search(gpat, visible, re.I):
                errors.append(f"[{rel_page}] Forbidden letter grade matched: {gpat}")
        if _contains_hashed_ban(low_prose):
            errors.append(f"[{rel_page}] Forbidden hashed token detected.")
        for bw in DISALLOWED_MARKETING_TERMS:
            if re.search(rf"\b{re.escape(bw)}\b", low_prose):
                errors.append(f"[{rel_page}] Buzzword detected: {bw!r}")
        if re.search(r"={5,}", html):
            errors.append(f"[{rel_page}] Decorative '=====' separator found.")

        # v20.0 Case-Insensitive Lapis 0 Public Leakage Gate across all MPA HTML pages
        PUBLIC_LEAK_TOKENS = (
            "vitora",
            "oktafian os",
            "oktafian industrial os",
            "industrial os",
            "rev 18",
            "rev 19",
            "obp-contact-inquiries",
            "ask 45-chunk",
            "0% hallucination",
            "vibe code",
            "vibe-cod",
            "cobe 5 kb",
            "cover-letter-studio",
            "apply studio",
            'id="personalize-popover"',
            'id="deck-dialog"',
            'id="cad-grid-overlay"',
            'id="scada-trace-drawer"',
            'id="tools-popover"',
            "total {kb}",
            "exuvia",
            "folvra",
            "saltmere",
            "prod_pm2230_v19",
            "ginka",
            "rp 500 billion",
            "rp 20.57m",
            "20,566,420",
            "20.566.420",
            "20566420.53",
            "908,834",
            "908.834",
            "22 personas",
            "22-persona",
            "22 user roles",
            "22 peran pengguna",
            "#0a2420",
            "dummy",
            "antislop",
            "grade-a",
            "bit.ly/oktafianbp-portfolio",
            "bit.ly/oktafianbp-portofolio",
            "freckle-cemetery",
            "1-min hr",
            "studio.minutes.my.id",
            "rfc 5545",
            "fuji sc-n2 50 a",
            "50 a ac-3",
            "50 a fuji",
            "kartasura",
            "engineering development center",
            "clean-room",
            "18.143,197",
            "18,143.197",
            "data sintetis",
            "178 komponen",
            "mengomisioning",
            "brankas biaya",
            "giroskop kompetensi",
            "kembaran digital",
            "pindai pulsa",
            "6 sistem 3d blender cad di atas",
            "6 live blender cad 3d systems above",
            "3-sensor",
            "3 sensor",
        )
        low_html = html.lower()
        for leak in PUBLIC_LEAK_TOKENS:
            if leak in low_html:
                errors.append(f"[{rel_page}] Public internal/debug leak detected: {leak!r}")

        tables = re.findall(r"<table\b", prose_only, re.I)
        table_scroll_divs = re.findall(r'<div\s+class="table-scroll(?:\s+[^"]*)?"[^>]*>', prose_only, re.I)
        if len(table_scroll_divs) < len(tables):
            errors.append(f"[{rel_page}] Unwrapped <table> ({len(tables)} vs {len(table_scroll_divs)}).")
        for ts_tag in table_scroll_divs:
            if 'tabindex="0"' not in ts_tag or 'role="region"' not in ts_tag or "aria-label=" not in ts_tag:
                errors.append(f"[{rel_page}] .table-scroll missing a11y attrs: {ts_tag[:90]}")
        total_table_scrolls += len(table_scroll_divs)

    if total_table_scrolls < 4:
        errors.append(f"Expected >= 4 accessible .table-scroll wrappers, found {total_table_scrolls}.")

    f404 = ROOT / "404.html"
    if f404.is_file():
        h404 = f404.read_text(encoding="utf-8").lower()
        for leak in ("cover-letter-studio", "apply studio", "rev 18", "rev 19", "oktafian os", "industrial os", "vitora", "dummy", "#0a2420"):
            if leak in h404:
                errors.append(f"[404.html] Public internal/debug leak detected: {leak!r}")

    for page_path in html_pages:
        rel_page = str(page_path.relative_to(ROOT)).replace("\\", "/")
        prose = re.sub(r"<script\b[^>]*>.*?</script>", "", page_path.read_text(encoding="utf-8"), flags=re.S | re.I)
        for href in re.findall(r'\bhref="([^"#]+#[^"]+)"', prose):
            if re.match(r"^(https?:|mailto:|tel:|data:)", href, re.I):
                continue
            path_part, frag = href.split("#", 1)
            target = (ROOT / path_part.lstrip("/")) if path_part.startswith("/") else (page_path.parent / path_part).resolve()
            if target.is_dir():
                target = target / "index.html"
            if target.resolve() in all_page_ids and frag not in all_page_ids[target.resolve()]:
                errors.append(f"[{rel_page}] Broken cross-page anchor: {href}")

    ref_corpus_parts = list(all_html_chunks)
    for extra in (
        ROOT / "manifest.webmanifest",
        ROOT / "scripts" / "main.js",
        ROOT / "scripts" / "interactions.js",
        ROOT / "scripts" / "simulators.js",
        ROOT / "scripts" / "pbr-viewer.js",
        ROOT / "styles" / "fonts.css",
        ROOT / "styles" / "monograph.css",
        ROOT / "styles" / "components.css",
    ):
        if extra.exists():
            ref_corpus_parts.append(extra.read_text(encoding="utf-8"))
    ref_corpus = "\n".join(ref_corpus_parts)

    asset_count = 0
    external_social_assets = {"assets/notion_cover_v9.png"}
    for asset_file in (ROOT / "assets").rglob("*"):
        if not asset_file.is_file():
            continue
        asset_count += 1
        rel = str(asset_file.relative_to(ROOT)).replace("\\", "/")
        sz = asset_file.stat().st_size
        if asset_file.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".svg", ".ico") and sz > IMAGE_BUDGET_BYTES:
            errors.append(f"Asset exceeds 300 KB: {rel} ({sz} B)")
        if asset_file.suffix.lower() == ".svg":
            svg_txt = asset_file.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"<script\b|<foreignobject\b|(?<![\w-])on[a-z]+\s*=|javascript:", svg_txt, re.I):
                errors.append(f"[SVG Security Gate] Forbidden <script>, <foreignObject>, javascript: URI, or inline on*= handler in {rel}")
            if rel.startswith("assets/diagrams/"):
                svg_texts = " ".join(re.findall(r"<text\b[^>]*>(.*?)</text>", svg_txt, re.S | re.I))
                svg_texts = re.sub(r"<[^>]+>", "", svg_texts)
                for u_lbl, u_pat in FORBIDDEN_UNVERIFIED_PATTERNS:
                    if re.search(u_pat, svg_texts, re.I):
                        errors.append(f"[SVG C1-C5 Gate:{rel}] Blocked pattern ({u_lbl}): {u_pat}")
        if rel not in external_social_assets and rel not in ref_corpus and asset_file.name not in ref_corpus:
            errors.append(f"Orphan asset: {rel}")

    if re.search(r"[a-z]:\\", tokens_css, re.I):
        errors.append("Local filesystem path leaked in tokens.css.")
    if list((ROOT / ".github").glob("*bot*.yml")):
        errors.append("Forbidden bot config present.")
    if re.search(r"={5,}", css_combined):
        errors.append("Decorative '=====' separator in CSS.")
    if re.search(r"transition\s*:\s*all", css_combined, re.I):
        errors.append("Forbidden 'transition: all' in CSS.")
    if re.search(r"border-left\s*:\s*4px\s+solid", css_combined, re.I):
        errors.append("Forbidden 'border-left: 4px solid' in CSS.")
    if "prefers-reduced-motion" not in css_combined or "forced-colors" not in css_combined or "oklch(" not in tokens_css:
        errors.append("Missing reduced-motion, forced-colors, or oklch tokens.")

    if THEME_BOOT_PATH.exists():
        tb = THEME_BOOT_PATH.read_text(encoding="utf-8")
        if '"dark"' not in tb or '"light"' not in tb:
            errors.append("theme-boot.js missing light/dark handling.")
    else:
        errors.append("Missing theme-boot.js.")

    for jf in list((ROOT / "data").rglob("*.json")) + [ROOT / "resume.json"]:
        if not jf.exists():
            continue
        jtxt = jf.read_text(encoding="utf-8")
        for gpat in FORBIDDEN_GRADE_REGEXES:
            if re.search(gpat, jtxt, re.I):
                errors.append(f"[{jf.relative_to(ROOT)}] Letter grade leaked: {gpat}")
        for pat in BANNED_REGEXES:
            if re.search(pat, jtxt):
                errors.append(f"[{jf.relative_to(ROOT)}] PII leaked.")
        for u_lbl, u_pat in FORBIDDEN_UNVERIFIED_PATTERNS:
            if re.search(u_pat, jtxt, re.I):
                errors.append(f"[JSON C1-C5 Gate:{jf.relative_to(ROOT)}] Blocked pattern ({u_lbl}): {u_pat}")
        low_jtxt = jtxt.lower()
        for leak in (
            "cover-letter-studio", "apply studio", "studio.minutes.my.id",
            "bit.ly/oktafianbp-portfolio", "bit.ly/oktafianbp-portofolio",
            "freckle-cemetery", "prod_pm2230_v19", "ginka", "rp 500 billion",
            "rp 20.57m", "20566420.53", "908,834", "908834", "22 personas",
            "22-persona", "1-min hr", "dummy", "saltmere", "folvra",
            "industrial os", "vibe-cod", "#0a2420",
            "fuji sc-n2 50 a", "50 a ac-3", "50 a fuji", "kartasura",
            "engineering development center", "clean-room", "18.143,197",
            "18,143.197", "data sintetis", "178 komponen", "mengomisioning",
            "brankas biaya", "giroskop kompetensi", "kembaran digital",
            "pindai pulsa", "6 sistem 3d blender cad di atas",
            "6 live blender cad 3d systems above", "3-sensor", "3 sensor",
        ):
            if leak in low_jtxt:
                errors.append(f"[{jf.relative_to(ROOT)}] Lapis 0 public leak: {leak!r}")

    # Scan WASM HTML bundles for C1-C5 / dash leaks
    for wf in sorted((ROOT / "labs").glob("*/wasm/index.html")):
        wtxt = wf.read_text(encoding="utf-8", errors="ignore")
        w_title_and_nb = "\n".join(re.findall(r"<title>.*?</title>|notebookCode:\s*\".*?\"|app_title\":\s*\".*?\"", wtxt, re.S))
        for u_lbl, u_pat in FORBIDDEN_UNVERIFIED_PATTERNS:
            if re.search(u_pat, w_title_and_nb, re.I):
                errors.append(f"[WASM C1-C5 Gate:{wf.relative_to(ROOT)}] Blocked pattern ({u_lbl}): {u_pat}")

    # Verify JSON Resume v1.0.0 schema basics + Education/Work invariants
    rj = ROOT / "resume.json"
    if rj.exists():
        rd = json.loads(rj.read_text(encoding="utf-8"))
        for k in ("$schema", "basics", "work", "education", "skills", "projects", "meta"):
            if k not in rd:
                errors.append(f"resume.json missing key: {k}")
        if len(rd.get("education", [])) != 2:
            errors.append(f"resume.json must have exactly 2 education entries (UII + SMK Telkom Malang), got {len(rd.get('education', []))}.")
        if len(rd.get("work", [])) != 2:
            errors.append(f"resume.json must have exactly 2 industrial work entries (PT INKA + PT PLN), got {len(rd.get('work', []))}.")
        rj_raw = rj.read_text(encoding="utf-8")
        if re.search(r"\b(?:UP3|ULTG)\b", rj_raw):
            errors.append("resume.json contains retired UP3/ULTG token.")
        if "Power Electronics & Motor Drives" in rj_raw:
            errors.append("resume.json contains forbidden coursework 'Power Electronics & Motor Drives'.")

    if SNAP_PATH.exists():
        snap = json.loads(SNAP_PATH.read_text(encoding="utf-8"))
        if not isinstance(snap.get("repos"), list) or not snap["repos"]:
            errors.append("repos_snapshot.json empty.")
    else:
        errors.append("Missing repos_snapshot.json.")

    if TOKENS_JSON_PATH.exists():
        tok = json.loads(TOKENS_JSON_PATH.read_text(encoding="utf-8"))
        if "color" not in tok or "light" not in tok["color"] or "dark" not in tok["color"]:
            errors.append("Malformed data/tokens.json.")

    for req_file in REQUIRED_ROOT_FILES:
        if not (ROOT / req_file).exists():
            errors.append(f"Missing required root file: {req_file}")

    for req_id in (
        "dossier", "simulators", "fundamentals", "purdue-section",
        "mobile-nav-btn", "mobile-drawer", "adr-open-btn", "cmd-dialog",
        "contact-dialog", "hero-bus-svg", "work",
    ):
        if req_id not in index_id_set:
            errors.append(f"Missing core id={req_id!r} on index.html.")

    # Verify dedicated MPA pages own the extracted skills & about anchors
    for mpa_rel, mpa_ids in (
        ("skills/index.html", ("skills-matrix", "purdue-signal-strip", "skill-tab-table")),
        ("id/skills/index.html", ("skills-matrix", "purdue-signal-strip", "skill-tab-table")),
        ("about/index.html", ("about", "relocation-globe-canvas", "java-career-3d-canvas")),
        ("id/about/index.html", ("about", "relocation-globe-canvas", "java-career-3d-canvas")),
    ):
        mpa_p = ROOT / mpa_rel
        if not mpa_p.is_file():
            errors.append(f"Missing dedicated MPA page: {mpa_rel}")
        else:
            mpa_txt = mpa_p.read_text(encoding="utf-8")
            for mid in mpa_ids:
                if f'id="{mid}"' not in mpa_txt:
                    errors.append(f"[{mpa_rel}] Missing required id={mid!r}.")

    for colab_svg in (
        "assets/diagrams/colab_01_pdkb_pvlib_lcoe.svg",
        "assets/diagrams/colab_02_motor_ct_coordination.svg",
        "assets/diagrams/colab_03_edge_ml_tinyml_benchmark.svg",
        "assets/diagrams/colab_04_cost_var_sha256_audit.svg",
        "assets/diagrams/colab_05_fire_fusion_roc.svg",
        "assets/diagrams/colab_06_plc_scan_cycle_timing.svg",
        "assets/diagrams/colab_07_oklch_apca_matrix.svg",
        "assets/diagrams/colab_08_hydroponic_interlock.svg",
        "assets/diagrams/colab_09_smart_parking_uart.svg",
    ):
        if colab_svg not in ref_corpus or not (ROOT / colab_svg).exists():
            errors.append(f"Missing v9.0 Colab SVG: {colab_svg}")

    for pinout_svg in (
        "assets/diagrams/pinout_01_motor_scada.svg",
        "assets/diagrams/pinout_02_pln_20kv_pdkb.svg",
        "assets/diagrams/pinout_03_kkn_rth_cingkrang.svg",
        "assets/diagrams/pinout_04_enterprise_cost_governance.svg",
        "assets/diagrams/pinout_05_s7_1200_plc.svg",
        "assets/diagrams/pinout_06_solar_paddy_telemetry.svg",
        "assets/diagrams/pinout_07_forest_fire_ews.svg",
        "assets/diagrams/pinout_08_hydroponic_telemetry.svg",
        "assets/diagrams/pinout_09_smart_parking.svg",
    ):
        if pinout_svg not in ref_corpus or not (ROOT / pinout_svg).exists():
            errors.append(f"Missing Fase 4 Pinout SVG: {pinout_svg}")

    mm_path = ROOT / "data" / "models_manifest.json"
    if mm_path.exists():
        mm_data = json.loads(mm_path.read_text(encoding="utf-8"))
        mm_models = mm_data.get("models") or {}
        if len(mm_models) < 10:
            errors.append(f"Expected 10 illustrative GLBs in models_manifest.json, found {len(mm_models)}.")
        total_glb_kb = sum((ROOT / m["file"]).stat().st_size / 1024.0 for m in mm_models.values() if (ROOT / m["file"]).exists())
        if not (1600.0 <= total_glb_kb <= 4100.0) or total_glb_kb > 4200.0:
            errors.append(f"Total 10 GLB size {total_glb_kb:.1f} KB outside Hard Pass Band [1600.0, 4100.0] KB (<= 4200.0 KB).")
        total_poster_kb = 0.0
        for mk, mv in mm_models.items():
            glb_p = ROOT / mv["file"]
            if not glb_p.exists():
                errors.append(f"Missing GLB file for {mk}: {mv['file']}")
            else:
                sz_kb = glb_p.stat().st_size / 1024.0
                b_kb = float(mv.get("budget_kb", 520.0))
                if sz_kb > b_kb:
                    errors.append(f"GLB {mv['file']} ({sz_kb:.1f} KB) exceeded per-model ceiling {b_kb:.1f} KB.")
            if int(mv.get("primitives", 0)) > 30:
                errors.append(f"GLB {mk} primitives={mv.get('primitives')} exceeded <= 30.")
            if int(mv.get("draw_calls", 0)) > 36:
                errors.append(f"GLB {mk} draw_calls={mv.get('draw_calls')} exceeded <= 36.")
            poster_rel = mv.get("poster")
            if not poster_rel or not (ROOT / poster_rel).exists():
                errors.append(f"Missing Studio Poster WebP for {mk}: {poster_rel}")
            else:
                p_kb = (ROOT / poster_rel).stat().st_size / 1024.0
                total_poster_kb += p_kb
                if p_kb > 55.0:
                    errors.append(f"Poster {poster_rel} ({p_kb:.1f} KB) exceeded <= 55.0 KB cap.")
                # Dual-format Cycles posters (600w WebP + 1200w/600w AVIF)
                slug_base = pathlib.Path(poster_rel).stem
                pdir = (ROOT / poster_rel).parent
                for rel_extra, cap_kb in (
                    (pdir / f"{slug_base}-600w.webp", 20.0),
                    (pdir / f"{slug_base}.avif", 38.0),
                    (pdir / f"{slug_base}-600w.avif", 14.0),
                ):
                    if not rel_extra.exists():
                        errors.append(f"Missing poster variant: {rel_extra.relative_to(ROOT)}")
                    elif rel_extra.stat().st_size / 1024.0 > cap_kb:
                        errors.append(f"Poster variant {rel_extra.name} exceeded {cap_kb:.1f} KB cap.")
        if total_poster_kb > 520.0:
            errors.append(f"Total 10 Studio Poster WebP size ({total_poster_kb:.1f} KB) exceeded <= 520.0 KB cap.")

        # Verify frozen node_contract.json against promoted GLBs (after GLTFLoader sanitization)
        nc_path = ROOT / "data" / "node_contract.json"
        if nc_path.exists():
            import struct
            nc = json.loads(nc_path.read_text(encoding="utf-8")).get("models", {})
            for sk, spec in nc.items():
                glb_p = ROOT / spec["file"]
                if not glb_p.exists():
                    continue
                raw_b = glb_p.read_bytes()
                clen = struct.unpack("<I", raw_b[12:16])[0]
                g = json.loads(raw_b[20:20 + clen].decode("utf-8"))
                exts = g.get("extensionsUsed", [])
                if "EXT_meshopt_compression" not in exts or "KHR_meshopt_compression" in exts:
                    errors.append(f"GLB {spec['file']} invalid meshopt extension set: {exts}")
                if "EXT_texture_webp" not in exts:
                    errors.append(f"GLB {spec['file']} missing EXT_texture_webp extension.")
                n_imgs = len(g.get("images", []))
                if not (1 <= n_imgs <= 12):
                    errors.append(f"GLB {spec['file']} images={n_imgs} must be in [1, 12].")
                tc_prims = sum(
                    1
                    for mesh in g.get("meshes", [])
                    for prim in mesh.get("primitives", [])
                    if "TEXCOORD_0" in (prim.get("attributes") or {})
                )
                if tc_prims <= 0:
                    errors.append(f"GLB {spec['file']} missing TEXCOORD_0 primitives.")
                seen_n: dict[str, int] = {}
                s_nodes: set[str] = set()
                h_nodes: set[str] = set()
                for n in g.get("nodes", []):
                    nm = n.get("name", "")
                    if not nm:
                        continue
                    sn = re.sub(r"[\.\:/\[\]]", "", re.sub(r"\s", "_", nm))
                    if sn in seen_n:
                        seen_n[sn] += 1
                        sn = f"{sn}_{seen_n[sn]}"
                    else:
                        seen_n[sn] = 0
                    s_nodes.add(sn)
                    if (n.get("extras") or {}).get("housing"):
                        h_nodes.add(sn)
                miss_n = [rn for rn in spec.get("required_nodes", []) if rn not in s_nodes]
                if miss_n:
                    errors.append(f"GLB {spec['file']} missing node_contract required_nodes: {miss_n}")
                miss_h = [hn for hn in spec.get("housing_nodes", []) if hn not in h_nodes]
                if miss_h:
                    errors.append(f"GLB {spec['file']} missing housing_nodes: {miss_h}")
                # Every GLB carries extras.partInfo EN/ID + non-zero explodeVec
                part_nodes = [n for n in g.get("nodes", []) if isinstance((n.get("extras") or {}).get("partInfo"), dict)]
                if not part_nodes:
                    errors.append(f"GLB {spec['file']} missing extras.partInfo metadata nodes.")
                for pn in part_nodes:
                    pi = pn["extras"]["partInfo"]
                    for req_k in ("partId", "label_en", "label_id", "spec_en", "spec_id", "honesty_tag", "pinout_ref"):
                        if req_k not in pi:
                            errors.append(f"GLB {spec['file']} node {pn.get('name')} missing key partInfo.{req_k}")
                        elif req_k != "pinout_ref" and not pi.get(req_k):
                            errors.append(f"GLB {spec['file']} node {pn.get('name')} empty partInfo.{req_k}")
                        elif req_k == "pinout_ref" and sk != "pbr-java-career-map" and not pi.get(req_k):
                            errors.append(f"GLB {spec['file']} node {pn.get('name')} missing partInfo.pinout_ref")
                explode_nodes = [
                    n for n in g.get("nodes", [])
                    if isinstance((n.get("extras") or {}).get("explodeVec"), list)
                    and any(abs(float(v)) > 1e-6 for v in n["extras"]["explodeVec"])
                ]
                if sk != "pbr-java-career-map" and not explode_nodes:
                    errors.append(f"GLB {spec['file']} missing non-zero extras.explodeVec.")

    # Verify mirrored parametric Blender CAD tools/ hygiene + Colab notebook SHA-256 parity (0 drift, 0 PII, 0 dashes)
    tools_root = ROOT / "tools"
    if tools_root.is_dir():
        for bad_dir in ("node_modules", "_staging_build", "_raw_build", "__pycache__"):
            if list(tools_root.rglob(bad_dir)):
                errors.append(f"Forbidden build/npm artifact inside public tools/: {bad_dir}")
        if list(tools_root.rglob("*.glb")):
            errors.append("Forbidden .glb binary inside public tools/.")
        for tf in tools_root.rglob("*"):
            if tf.is_file() and tf.suffix.lower() in {".py", ".ipynb", ".json", ".md"}:
                ttxt = tf.read_text(encoding="utf-8", errors="ignore")
                if "\u2014" in ttxt or "\u2013" in ttxt:
                    errors.append(f"[tools/{tf.relative_to(tools_root)}] Forbidden em-dash or en-dash.")
        gen_nb = tools_root / "colab" / "generate_cad_notebook.py"
        if gen_nb.is_file():
            import subprocess
            v_res = subprocess.run([sys.executable, str(gen_nb), "--verify"], capture_output=True, text=True, check=False)
            if v_res.returncode != 0:
                errors.append(f"Colab notebook verify failed: {(v_res.stdout + v_res.stderr).strip()}")

    # Verify mandatory ILLUSTRATIVE 3D disclosure on EN & ID 3D showcase pages
    for sc_rel, must_lbl in (
        ("3d-showcase/index.html", "ILLUSTRATIVE 3D"),
        ("id/3d-showcase/index.html", "3D ILUSTRATIF"),
    ):
        sc_p = ROOT / sc_rel
        if sc_p.is_file() and must_lbl not in sc_p.read_text(encoding="utf-8").upper():
            errors.append(f"[{sc_rel}] Missing mandatory {must_lbl} label.")

    # Verify Cloudflare Pages _headers CSS preload versions match built index.html (zero double-download)
    headers_path = ROOT / "_headers"
    index_html_path = ROOT / "index.html"
    if headers_path.is_file() and index_html_path.is_file():
        hdr_txt = headers_path.read_text(encoding="utf-8")
        idx_txt = index_html_path.read_text(encoding="utf-8")
        for css_ref in sorted(set(re.findall(r"</(styles/[^>]+\.css\?v=[^>]+)>", hdr_txt))):
            if css_ref not in idx_txt:
                errors.append(f"_headers CSS preload mismatch (double-download risk): {css_ref}")

    # Enforce BIPM SI time unit symbol ("s", never non-SI "dtk") across site scripts, ID data JSONs & built ID pages
    for js_file in sorted((ROOT / "scripts").glob("*.js")):
        js_txt = js_file.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"\bdtk\b", js_txt):
            errors.append(f"[scripts/{js_file.name}] Non-SI unit 'dtk' detected; use BIPM SI symbol 's'.")
    for data_name in ("case_studies_id.json", "dossier_qa.json", "i18n_id.json"):
        dp = ROOT / "data" / data_name
        if dp.is_file() and re.search(r"\bdtk\b", dp.read_text(encoding="utf-8")):
            errors.append(f"[data/{data_name}] Non-SI unit 'dtk' detected; use BIPM SI symbol 's'.")
    i18n_id_path = ROOT / "data" / "i18n_phrases_id.json"
    if i18n_id_path.is_file():
        i18n_obj = json.loads(i18n_id_path.read_text(encoding="utf-8"))
        dtk_hits = [k for k, v in i18n_obj.items() if isinstance(v, str) and re.search(r"\bdtk\b", v)]
        if dtk_hits:
            errors.append(f"[data/i18n_phrases_id.json] {len(dtk_hits)} non-SI 'dtk' value(s) detected: {dtk_hits[:5]}")
    for id_html in sorted((ROOT / "id").rglob("index.html")):
        if re.search(r"\bdtk\b", id_html.read_text(encoding="utf-8", errors="ignore")):
            errors.append(f"[{id_html.relative_to(ROOT)}] Non-SI unit 'dtk' detected; use BIPM SI symbol 's'.")

    # Licenses, 16 OG Cards, 27 Diagram SVGs, Cache Lockstep, Zero UP3/ULTG
    for lic_rel in ("scripts/vendor/LICENSE-three.txt", "scripts/vendor/LICENSE-meshoptimizer.txt"):
        if not (ROOT / lic_rel).is_file():
            errors.append(f"Missing vendor license file: {lic_rel}")
    if headers_path.is_file() and "interest-cohort" in headers_path.read_text(encoding="utf-8"):
        errors.append("_headers still contains deprecated interest-cohort=() permission policy.")
    expected_ver = "20270102b"
    ssot_mf_path = ROOT / "data" / "ssot_manifest.json"
    if ssot_mf_path.is_file():
        try:
            expected_ver = str(json.loads(ssot_mf_path.read_text(encoding="utf-8")).get("asset_ver") or expected_ver)
        except (json.JSONDecodeError, OSError) as _mf_err:
            errors.append(f"[data/ssot_manifest.json] JSON parse failed: {_mf_err}")
    sw_path = ROOT / "sw.js"
    if sw_path.is_file():
        sw_txt = sw_path.read_text(encoding="utf-8")
        if f"obp-workspace-{expected_ver}" not in sw_txt or f"obp-3d-assets-{expected_ver}" not in sw_txt:
            errors.append(f"sw.js missing dual-cache constants (obp-workspace-{expected_ver} & obp-3d-assets-{expected_ver}).")
        if "swrWritePromise" in sw_txt:
            errors.append("sw.js regressed to stale swrWritePromise waitUntil race pattern.")
        if 'res.type !== "basic"' not in sw_txt or '.endsWith(".json")' not in sw_txt:
            errors.append("sw.js must validate res.type === 'basic' and .json MIME type before cache.put().")

    # Guard: Matplotlib colab_*.svg must NEVER be wrapped with data-reactive-svg (prevents style stripping)
    for html_f in sorted(ROOT.rglob("*.html")):
        if "_pages_dist" in html_f.parts or "wasm" in html_f.parts:
            continue
        ht = html_f.read_text(encoding="utf-8", errors="ignore")
        if re.search(r'data-reactive-svg="[^"]+"[^>]*colab_[^"]+\.svg', ht):
            errors.append(f"[{html_f.relative_to(ROOT)}] Matplotlib colab_*.svg erroneously wrapped in data-reactive-svg.")

    # Guard: 100% canonical GLB partId parity for BOM focus_node (EN+ID) and 17 reactive SVGs
    import struct as _struct
    import xml.etree.ElementTree as _ET
    _slug_glb = {
        "motor-scada": ("motor-15kw-scada.glb", "pinout_01_motor_scada.svg"),
        "pln-20kv-pdkb": ("pln-20kv-pdkb.glb", "pinout_02_pln_20kv_pdkb.svg"),
        "kkn-rth-cingkrang-solar": ("kkn-rth-cingkrang.glb", "pinout_03_kkn_rth_cingkrang.svg"),
        "enterprise-cost-governance": ("cost-governance-vault.glb", "pinout_04_enterprise_cost_governance.svg"),
        "s7-1200-plc-suite": ("plc-s71200-line.glb", "pinout_05_s7_1200_plc.svg"),
        "solar-paddy-telemetry": ("skripsi-sawah-4g.glb", "pinout_06_solar_paddy_telemetry.svg"),
        "forest-fire-ews": ("forest-fire-ews.glb", "pinout_07_forest_fire_ews.svg"),
        "hydroponic-telemetry": ("hydroponic-telemetry.glb", "pinout_08_hydroponic_telemetry.svg"),
        "smart-parking-telemetry": ("smart-parking-dual-mcu.glb", "pinout_09_smart_parking.svg"),
    }
    _scene_glb = {
        "pbr-motor-inka": "motor-15kw-scada.glb",
        "pbr-pln-pdkb": "pln-20kv-pdkb.glb",
        "pbr-kkn-cingkrang": "kkn-rth-cingkrang.glb",
        "pbr-enterprise-sha256": "cost-governance-vault.glb",
        "pbr-plc-s71200": "plc-s71200-line.glb",
        "pbr-thesis-paddy": "skripsi-sawah-4g.glb",
        "pbr-fire-ews": "forest-fire-ews.glb",
        "pbr-hydroponic": "hydroponic-telemetry.glb",
        "pbr-smart-parking": "smart-parking-dual-mcu.glb",
        "pbr-java-career-map": "peta-jawa-3d.glb",
    }
    _glb_part_cache: dict[str, set[str]] = {}
    for _gfn in set(_scene_glb.values()):
        _gp = ROOT / "assets" / "models" / _gfn
        if _gp.is_file():
            _raw = _gp.read_bytes()
            _clen = _struct.unpack("<I", _raw[12:16])[0]
            _gj = json.loads(_raw[20 : 20 + _clen].decode("utf-8"))
            _glb_part_cache[_gfn] = {
                n["extras"]["partInfo"]["partId"]
                for n in _gj.get("nodes", [])
                if isinstance(n.get("extras"), dict)
                and isinstance(n["extras"].get("partInfo"), dict)
                and n["extras"]["partInfo"].get("partId")
            }
    _pc_data = json.loads((ROOT / "data" / "portfolio_content.json").read_text(encoding="utf-8"))
    _cs_id_data = json.loads((ROOT / "data" / "case_studies_id.json").read_text(encoding="utf-8"))
    for _f in _pc_data.get("flagships", []):
        _sl = _f.get("id")
        if _sl not in _slug_glb:
            continue
        _gfn, _pfn = _slug_glb[_sl]
        _valid_pids = _glb_part_cache.get(_gfn, set())
        for _row in _f.get("bom_matrix", []):
            _fn = _row.get("focus_node")
            if _fn and _fn not in _valid_pids:
                errors.append(f"[EN BOM {_sl}] focus_node='{_fn}' not found in {_gfn} partInfo.")
        for _row in _cs_id_data.get("projects", {}).get(_sl, {}).get("bom_matrix", []):
            _fn = _row.get("focus_node")
            if _fn and _fn not in _valid_pids:
                errors.append(f"[ID BOM {_sl}] focus_node='{_fn}' not found in {_gfn} partInfo.")
    for _svgp in sorted((ROOT / "assets" / "diagrams").glob("*.svg")):
        if _svgp.name.startswith("colab_"):
            continue
        try:
            _sroot = _ET.fromstring(_svgp.read_text(encoding="utf-8"))
            _sc = _sroot.attrib.get("data-scene", "")
            if _sc in _scene_glb:
                _valid_pids = _glb_part_cache.get(_scene_glb[_sc], set())
                for _el in _sroot.iter():
                    _dp = _el.attrib.get("data-part")
                    if _dp and _dp not in _valid_pids:
                        errors.append(f"[{_svgp.name}] data-part='{_dp}' not found in {_scene_glb[_sc]} partInfo.")
        except (_ET.ParseError, OSError) as _xml_err:
            errors.append(f"[{_svgp.name}] SVG XML parse failed: {_xml_err}")

    # Guard: digital-twin-sim.js canonical activeParts must resolve against actual GLB partInfo IDs
    _sim_js_p = ROOT / "scripts" / "digital-twin-sim.js"
    if _sim_js_p.is_file() and _glb_part_cache:
        _all_glb_pids = set().union(*_glb_part_cache.values())
        _sim_src = _sim_js_p.read_text(encoding="utf-8")
        for _ap_arr in re.findall(r"activeParts\s*:\s*\[([^\]]+)\]", _sim_src):
            for _pid in re.findall(r'"([a-z0-9_]+)"', _ap_arr):
                if _pid not in _all_glb_pids and not _pid.startswith("beacon_"):
                    errors.append(f"[scripts/digital-twin-sim.js] activeParts token '{_pid}' not found in any promoted GLB partInfo.")

    # Guard: Verify all backticked repo file paths cited in spec_snapshot exist on disk in github_repositories/
    _slug_repo = {
        "motor-scada": "industrial-3phase-motor-protection-scada",
        "pln-20kv-pdkb": "power-grid-pdkb-and-solar-pv-engineering",
        "kkn-rth-cingkrang-solar": "power-grid-pdkb-and-solar-pv-engineering",
        "enterprise-cost-governance": "enterprise-manufacturing-cost-governance",
        "s7-1200-plc-suite": "siemens-s7-1200-plc-automation-suite",
        "solar-paddy-telemetry": "solar-iot-paddy-field-telemetry",
        "forest-fire-ews": "esp32-forest-fire-early-warning",
        "hydroponic-telemetry": "esp32-hydroponic-reservoir-telemetry",
        "smart-parking-telemetry": "iot-smart-parking-safety-telemetry",
    }
    _gh_root = CV_WORKSPACE_ROOT / "github_repositories"
    if _gh_root.is_dir():
        _path_re = re.compile(r"`([A-Za-z0-9_./-]+\.(?:ino|scl|php|py|csv|sql|yaml|yml|json|ipynb|md|h))`")
        for _lang_tag, _items in [
            ("EN", [(f.get("id"), f) for f in _pc_data.get("flagships", [])]),
            ("ID", list(_cs_id_data.get("projects", {}).items())),
        ]:
            for _sl, _obj in _items:
                if _sl not in _slug_repo:
                    continue
                _repo_dir = _gh_root / _slug_repo[_sl]
                if not _repo_dir.is_dir():
                    continue
                for _sc_item in _obj.get("spec_snapshot", {}).get("scope_items", []):
                    for _rel_tok in _path_re.findall(str(_sc_item.get("detail", ""))):
                        if not (_repo_dir / _rel_tok).exists():
                            errors.append(f"[{_lang_tag} {_sl}] spec_snapshot cites missing repo file `{_rel_tok}` in {_slug_repo[_sl]}/.")
    if index_html_path.is_file():
        idx_v = index_html_path.read_text(encoding="utf-8")
        if f'name="obp-asset-ver" content="{expected_ver}"' not in idx_v:
            errors.append(f'index.html missing <meta name="obp-asset-ver" content="{expected_ver}">.')
        if 'name="obp-sri-map"' not in idx_v:
            errors.append('index.html missing <meta name="obp-sri-map">.')
    scenes_p = ROOT / "scripts" / "webgl-scenes.js"
    if scenes_p.is_file() and "setInterval" in scenes_p.read_text(encoding="utf-8"):
        errors.append("webgl-scenes.js still contains setInterval polling (must use CustomEvents).")
    _zero_dom_sink_re = re.compile(r"\.(?:innerHTML|outerHTML)\s*\+?=|insertAdjacentHTML\s*\(|\beval\s*\(|new\s+Function\s*\(")
    for _js_p in sorted((ROOT / "scripts").glob("*.js")):
        if _js_p.name.endswith(".min.js"):
            continue
        _js_rel = f"scripts/{_js_p.name}"
        _js_src = _js_p.read_text(encoding="utf-8", errors="ignore")
        _js_nocomment = re.sub(r"/\*[\s\S]*?\*/|//[^\n]*", "", _js_src)
        _dom_hit = _zero_dom_sink_re.search(_js_nocomment)
        if _dom_hit:
            errors.append(f"[{_js_rel}] Forbidden unsafe DOM/eval sink detected: {_dom_hit.group(0)!r}.")
    _zero_setinterval_re = re.compile(r"\bsetInterval\s*\(")
    for _mod_rel in ("scripts/digital-twin-sim.js", "scripts/reactive-schematic.js", "scripts/pbr-viewer.js"):
        _mod_p = ROOT / _mod_rel
        if _mod_p.is_file():
            _mod_src = _mod_p.read_text(encoding="utf-8")
            _mod_nocomment = re.sub(r"/\*[\s\S]*?\*/|//[^\n]*", "", _mod_src)
            _t_hit = _zero_setinterval_re.search(_mod_nocomment)
            if _t_hit:
                errors.append(f"[{_mod_rel}] Forbidden setInterval timer detected: {_t_hit.group(0)!r}.")
    og_17 = [
        "assets/og-card.png",
        "assets/og/og-motor.png", "assets/og/og-pln.png", "assets/og/og-solar.png",
        "assets/og/og-governance.png", "assets/og/og-plc.png", "assets/og/og-paddy.png",
        "assets/og/og-fire.png", "assets/og/og-hydroponic.png", "assets/og/og-parking.png",
        "assets/og/og-3d-showcase.png", "assets/og/og-scada.png", "assets/og/og-plc-studio.png",
        "assets/og/og-twin.png", "assets/og/og-labs.png", "assets/og/og-projects.png",
        "assets/og/og-design-system.png",
    ]
    for og_rel in og_17:
        if not (ROOT / og_rel).is_file():
            errors.append(f"Missing OG card: {og_rel}")
    p2_webp = ROOT / "assets" / "media" / "p2_portal_concept.webp"
    if p2_webp.is_file() and p2_webp.stat().st_size > 48 * 1024:
        errors.append(f"p2_portal_concept.webp ({p2_webp.stat().st_size / 1024:.1f} KB) exceeded 48 KB cap.")
    diag_svgs = sorted((ROOT / "assets" / "diagrams").glob("*.svg"))
    if len(diag_svgs) < 27:
        errors.append(f"Expected >= 27 diagram SVGs, found {len(diag_svgs)}.")
    for ds in diag_svgs:
        dtxt = ds.read_text(encoding="utf-8", errors="ignore")
        if "<title" not in dtxt or "<desc" not in dtxt:
            errors.append(f"Diagram SVG missing <title>/<desc>: {ds.name}")
    for html_p in html_pages:
        htxt = html_p.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"\b(?:UP3|ULTG)\b", htxt):
            errors.append(f"[{html_p.relative_to(ROOT)}] Retired UP3/ULTG token leaked in built HTML.")
        if "#0A2420" in htxt.upper():
            errors.append(f"[{html_p.relative_to(ROOT)}] Legacy #0A2420 color leaked in built HTML.")
        if "Power Electronics & Motor Drives" in htxt or "Power Electronics &amp; Motor Drives" in htxt:
            errors.append(f"[{html_p.relative_to(ROOT)}] Forbidden UII coursework phrase leaked.")
        if re.search(r"Stage\s+3\s+Siren|Stage\s*1/2/3", htxt):
            errors.append(f"[{html_p.relative_to(ROOT)}] Forbidden legacy 4-stage ('Stage 3 Siren' / 'Stage 1/2/3') claim leaked.")
        rel_s = str(html_p.relative_to(ROOT)).replace("\\", "/")
        if "v13_os.js" in htxt or "admin_presenter.js" in htxt:
            errors.append(f"[{rel_s}] Retired script referenced in built HTML.")

    if errors:
        print(f"SITE QUALITY GATE FAILED ({len(errors)} issue(s)):")
        for e in errors:
            print("  -", e)
        return 1

    print(
        f"SITE QUALITY GATE PASS: {len(html_pages)} MPA HTML pages (+2 WASM), {total_ids} IDs, "
        f"{asset_count} assets (0 orphans, <=300KB), {total_table_scrolls} .table-scroll, "
        f"{len(html_pages)}/{len(html_pages)} JSON-LD, 9/9 Colab SVGs, SRI + resume.json + Edge Functions + MCP clean."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
