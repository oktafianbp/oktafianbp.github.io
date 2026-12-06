# Oktafian Bayu Prakosa, S.T. - Engineering Telemetry Workspace & Portfolio (v5.1)

Live production portfolio hosted at **[https://oktafianbp.github.io/](https://oktafianbp.github.io/)** with T-shaped recruiter role lenses ([`?track=power`](https://oktafianbp.github.io/?track=power) and [`?track=systems`](https://oktafianbp.github.io/?track=systems)), 5 deterministic browser-based SCADA/PLC/Grid/Audit/ML digital twins, MADR v4 Architecture Decision Records, Sparkplug B stale-telemetry simulation, lazy EN/ID bilingual switching, offline PWA support, and automated CI telemetry sync.

## Architecture & Engineering Features

- **Design Tokens (`W3C DTCG 2025.10`):** Dual-theme Daylight Workspace (`#F2F7F5` / `#047857`) & Control Room Dark (`#081216` / `#34D399`) defined in [`data/tokens.json`](data/tokens.json) using `oklch()` perceptual coordinates with hex fallbacks and 44+ pairs verified against WCAG 2.2 AA & APCA `Lc`.
- **Zero-Framework Shell:** Pure HTML5, CSS3 (`@container`, `@starting-style`, `interpolate-size`, `color-mix()`, `subgrid`, `forced-colors`, `prefers-contrast`), and vanilla JavaScript with native `<dialog>` command palette (`Ctrl+K` / `/`), IEC 60617 sharp-cap SVG iconography, and offline Service Worker (`sw.js`).
- **Interactive Digital Twins (`#simulators`):**
  1. **Lab 01:** 15 kW 3-Phase Compressor Motor Protection + Schneider PM2230 Modbus RTU Decoder + RS-485 Pure-SVG Timing Waveform + ISA-18.2 Alarm Lifecycle + 2-Step Select-Before-Operate NVS Reset + Sparkplug B `NDEATH` Stale-Quality Simulator.
  2. **Lab 02:** PT PLN UP3 Surakarta 20 kV PDKB Reliability Chart (`347` jobs, `18,143.197 kWh`) & 600W LiFePO4 Solar PV CAPEX Explorer (`DOI: 10.66031/jupamu.v1i3.297`).
  3. **Lab 03:** Siemens SIMATIC S7-1200 Conveyor/Filling Mutual Exclusion & E-Stop Interlock + Pure-SVG Timing Inspector.
  4. **Lab 04:** `[DUMMY EXAMPLE]` Clean-Room 6-Division RBAC, Incoterms 2020 Ladder, & Live Browser `crypto.subtle` SHA-256 Hash Chain Verifier.
  5. **Lab 05:** On-Device Gaussian Naive Bayes Soil Fertility Classifier (`TCS3200` optical frequencies, `93.34%` thesis accuracy).
- **Autonomous Verification:** Static HTML/asset/budget/privacy gate (`scripts/ci_gate.py`), scheduled Monday `01:00 UTC` GitHub Actions snapshot (`scripts/update_snapshot.py` -> `data/repos_snapshot.json` + `feed.xml`), `lychee` link verification, Playwright headless stress suite, and Lighthouse CI.

## Companion Ecosystem Links

- **Apply Studio Offline PWA (Live Web #2):** [https://oktafianbp.github.io/cover-letter-studio/](https://oktafianbp.github.io/cover-letter-studio/)
- **GitHub Canonical Profile:** [https://github.com/oktafianbp](https://github.com/oktafianbp)
- **GitLab Profile & DevSecOps Mirrors:** [https://gitlab.com/oktafianbp](https://gitlab.com/oktafianbp)
- **Notion Long-Form Portfolio:** [https://bit.ly/oktafianbp-portfolio](https://bit.ly/oktafianbp-portfolio)
- **Machine-Readable LLM Profile:** [`llms.txt`](https://oktafianbp.github.io/llms.txt)
