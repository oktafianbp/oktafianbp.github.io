# Oktafian Bayu Prakosa, S.T. - Electrical, Automation & Industrial Software Portfolio

[![Verified Engineering Card](https://oktafianbp-portfolio.pages.dev/api/card.svg?track=master)](https://oktafianbp.github.io/)

Interactive engineering portfolio hosted at **[https://oktafianbp.github.io/](https://oktafianbp.github.io/)** (EN) and **[https://oktafianbp.github.io/id/](https://oktafianbp.github.io/id/)** (static ID) covering **20 kV utility distribution (PDKB IEEE 1366 Window A)**, **15 kW 3-phase motor protection & Dual-Core SCADA**, **Siemens S7-1200 & TwinCAT 3 PLC/SCADA**, **off-grid 12 V 7 Ah SLA solar telemetry**, **embedded IIoT**, and **audited enterprise software**.

Mirrored on Cloudflare Pages at **[https://oktafianbp-portfolio.pages.dev/](https://oktafianbp-portfolio.pages.dev/)** (`X-Robots-Tag: noindex, nofollow`). Ships **57 HTML pages** (48 canonical MPA across EN & static `/id/` + 5 legacy meta-refresh redirects + 404 + 2 Pyodide WASM labs + 1 GSC), **5 standalone interactive engineering apps**, **9 simulation labs**, **9 dedicated case studies**, **4 engineering field notes**, and a `CycloneDX 1.6` SBOM with `0` CVEs.

## Interactive Engineering Web Apps

1. **[`/scada/` - ISA-101 Control Room & ISA-18.2 7-State Alarm Matrix](https://oktafianbp.github.io/scada/):** Interactive IEC 60617 SLD (`20 kV Bus -> PMT-201 -> LBS-202 -> Trafo -> KM1 -> 15 kW Motor`), 2-step Select-Before-Operate (SBO) faceplates, fault injection, MQTT Sparkplug B `NDEATH` quality flags, SOE CSV, and SHA-256 FAT export.
2. **[`/plc-studio/` - Siemens S7-1200 IEC 61131-3 Ladder + SCL & RS-485 Studio](https://oktafianbp.github.io/plc-studio/):** Synchronized energized Ladder + SCL watch debugger (`RUN` / `PAUSE` / `STEP 1 SCAN`), I/O forcing, Modbus RTU CRC-16 (`0xA001`) + Float32 `ABCD/CDAB` decoder, RS-485 timing waveform, and 10 commissioning drills.
3. **[`/twin/` - 3D PBR Isometric Vector Engineering Digital Twins](https://oktafianbp.github.io/twin/):** Lightweight vector twins (`< 45 KB`) for 20 kV live-line PDKB (Window A: `-53.4%` SAIDI, `-68.4%` SAIFI, `0` HSE/K3 incidents), RTH Cingkrang solar LED nighttime dispatch simulation (`~11-12 h/night`), and live browser Gaussian Naive Bayes soil classification (companion to UII Thesis: `93.34%` FC-28 moisture accuracy, `n = 50`).
4. **[`/design-system/` - W3C DTCG Tokens, APCA Lc, IEC Symbols & SBOM](https://oktafianbp.github.io/design-system/):** Interactive `oklch()` / hex palette explorer, live WCAG + APCA `Lc` checker, IEC 60617 vector SVG copier, and searchable `CycloneDX 1.6` SBOM (`0` CVEs).
5. **[`/api-docs/` - OpenAPI 3.1 Playground & Remote MCP Console](https://oktafianbp.github.io/api-docs/):** Live runner for all **13 Edge APIs** (`/api/mcp`, `/api/calc-motor`, `/api/health`, `/api/edge-telemetry`, `/api/jd-match`, `/api/ask`, `/api/dossier`, `/api/openapi.json`, `/api/card.svg`, `/api/badge.svg`, `/api/interview-ics`, `/api/vcard`, `/api/contact`).

## Primary Routes & Verification Surfaces

- **Core Pages:** [All 9 Projects](https://oktafianbp.github.io/projects/) · [Skills & Standards Matrix](https://oktafianbp.github.io/skills/) · [Experience & About](https://oktafianbp.github.io/about/) · [3D CAD Gallery (10 Blender GLBs)](https://oktafianbp.github.io/3d-showcase/) · [9 Colab & WASM Labs](https://oktafianbp.github.io/labs/) · [4 Field Notes](https://oktafianbp.github.io/notes/)
- **Reproducible CAD Pipeline:** [Blender 4.2 LTS Scripts](https://github.com/oktafianbp/oktafianbp.github.io/tree/main/tools/blender-cad) · [Colab CPU Build Notebook](https://colab.research.google.com/github/oktafianbp/oktafianbp.github.io/blob/main/tools/colab/blender_cad_pipeline.ipynb)
- **Machine-Readable Dossier:** [JSON Resume](https://oktafianbp.github.io/resume.json) · [Verification Ledger](https://oktafianbp.github.io/data/verification_ledger.json) · [OpenAPI 3.1](https://oktafianbp-portfolio.pages.dev/api/openapi.json) · [Agent Card](https://oktafianbp.github.io/.well-known/agent-card.json)
- **Profiles:** [GitHub](https://github.com/oktafianbp) · [GitLab Mirror](https://gitlab.com/oktafianbp) · [LinkedIn](https://www.linkedin.com/in/oktafianbp)
