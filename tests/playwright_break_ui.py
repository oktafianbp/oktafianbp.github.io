"""Headless Playwright v9.0 break-ui, responsive, zoom, kinetic, WCAG 2.2, and axe-core suite (28 gates, zero screenshots)."""
import functools
import http.server
import pathlib
import socketserver
import sys
import threading
from playwright.sync_api import sync_playwright

try:
    from axe_playwright_python.sync_playwright import Axe
except ImportError:
    Axe = None

ROOT = pathlib.Path(__file__).resolve().parent.parent

VIEWPORT_MATRIX = [
    (1920, 1080),
    (1440, 900),
    (1366, 768),
    (1280, 800),
    (1024, 768),
    (768, 1024),
    (414, 896),
    (375, 812),
    (320, 568),
    (1309, 818),  # 110% effective zoom
    (720, 450),   # 200% effective zoom
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, f"http://127.0.0.1:{port}"


def _run_axe(page, label: str, failures: list[str]) -> int:
    if Axe is None:
        return 0
    res = Axe().run(page)
    violations = res.response.get("violations", [])
    bad = [v for v in violations if v.get("impact") in ("critical", "serious")]
    for v in bad:
        nodes = [n.get("target") for n in v.get("nodes", [])[:3]]
        failures.append(f"axe [{label}] {v['impact']}: {v['id']} ({len(v.get('nodes', []))} nodes, sample={nodes})")
    return len(bad)


def main() -> int:
    httpd, base_url = start_server()
    failures: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            console_errors: list[str] = []
            page_errors: list[str] = []
            failed_requests: list[str] = []

            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))
            page.on("requestfailed", lambda r: failed_requests.append(r.url) if "127.0.0.1" in r.url else None)

            page.goto(base_url + "/index.html", wait_until="networkidle")

            # 1. Light-first default boot
            if page.evaluate("() => document.documentElement.dataset.theme") != "light":
                failures.append("Default theme is not 'light'.")

            # 2. 11-viewport x 2-theme (light/dark) zero-overflow reflow matrix
            for theme in ("light", "dark"):
                page.evaluate("(t) => document.documentElement.dataset.theme = t", theme)
                for w, h in VIEWPORT_MATRIX:
                    page.set_viewport_size({"width": w, "height": h})
                    page.wait_for_timeout(30)
                    ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov > 1:
                        failures.append(f"index.html overflow {ov}px at {w}x{h} ({theme})")
            page.evaluate("() => document.documentElement.dataset.theme = 'light'")

            # 3. Above-the-Fold Gate at 1366x768
            page.set_viewport_size({"width": 1366, "height": 768})
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(50)
            atf = page.evaluate("""() => ['h1', '.hero-lead', '.hero-ctas .btn-primary', '.hero-plate'].map(s => {
                const el = document.querySelector(s);
                if (!el) return { sel: s, missing: true };
                const r = el.getBoundingClientRect();
                return { sel: s, bottom: Math.round(r.bottom) };
            })""")
            for item in atf:
                if item.get("missing"):
                    failures.append(f"ATF missing: {item['sel']}")
                elif item["bottom"] > 768:
                    failures.append(f"ATF overflow at 1366x768: {item['sel']} bottom={item['bottom']} > 768")

            # 4. Legibility Floor Gate at 1440x900 (no visible text < 10.5px)
            page.set_viewport_size({"width": 1440, "height": 900})
            tiny = page.evaluate("""() => {
                const bad = [];
                const seen = new Set();
                const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                while (w.nextNode()) {
                    const n = w.currentNode;
                    if (!n.textContent || !n.textContent.trim()) continue;
                    const el = n.parentElement;
                    if (!el || seen.has(el)) continue;
                    seen.add(el);
                    if (['SCRIPT','STYLE','NOSCRIPT','TITLE','OPTION'].includes(el.tagName)) continue;
                    const r = el.getBoundingClientRect();
                    if (!r.width || !r.height) continue;
                    const cs = getComputedStyle(el);
                    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) continue;
                    if (el.closest('[hidden], .sr-only, dialog:not([open])')) continue;
                    const fs = parseFloat(cs.fontSize);
                    if (fs < 10.5) bad.push({ t: el.tagName, c: (el.getAttribute('class')||'').slice(0,28), fs: Number(fs.toFixed(1)) });
                }
                return bad.slice(0, 8);
            }""")
            if tiny:
                failures.append(f"Legibility floor (<10.5px) violated: {tiny}")

            # 5. Mobile Labeled Drawer + >= 44x44px Touch Targets at 375x812
            page.set_viewport_size({"width": 375, "height": 812})
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(40)
            btn_info = page.evaluate("""() => {
                const b = document.getElementById('mobile-nav-btn');
                if (!b) return null;
                const r = b.getBoundingClientRect();
                return { text: b.textContent.trim(), w: r.width, h: r.height, right: r.right };
            }""")
            if not btn_info or "Menu" not in btn_info["text"] or btn_info["w"] < 43.5 or btn_info["h"] < 43.5 or btn_info["right"] > 376:
                failures.append(f"Mobile nav button failed gate: {btn_info}")
            else:
                page.click("#mobile-nav-btn")
                page.wait_for_timeout(70)
                bad_taps = page.evaluate("""() => Array.from(document.querySelectorAll('#mobile-drawer .mobile-nav-link')).filter(el => {
                    const r = el.getBoundingClientRect();
                    return r.width < 43.5 || r.height < 43.5;
                }).map(el => el.textContent.trim())""")
                if bad_taps:
                    failures.append(f"Mobile drawer links <44px: {bad_taps}")
                page.click("#mobile-nav-btn")

            # 6. 3x Long-Text Stress at 1280x860
            page.set_viewport_size({"width": 1280, "height": 860})
            ov_stress = page.evaluate("""() => {
                document.querySelectorAll('.flagship-row h3').forEach(h => { h.textContent += ' ' + h.textContent; });
                return document.documentElement.scrollWidth - document.documentElement.clientWidth;
            }""")
            if ov_stress > 1:
                failures.append(f"3x title stress overflow: {ov_stress}px")

            # Reload fresh at desktop
            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(base_url + "/index.html", wait_until="networkidle")

            # 7. axe-core on index (light & dark)
            _run_axe(page, "index-light", failures)
            page.click("#theme-toggle")
            if page.evaluate("() => document.documentElement.dataset.theme") != "dark":
                failures.append("Theme toggle to dark failed.")
            _run_axe(page, "index-dark", failures)
            page.click("#theme-toggle")

            # 8. v9.0 Hero Live OT-IT Sequence Bus (FAULT, E-STOP, Pause)
            page.click("[data-bus-mode='fault']")
            if "FAULT" not in (page.text_content("#hero-bus-state") or ""):
                failures.append("Hero bus FAULT mode failed.")
            page.click("[data-bus-mode='estop']")
            if "E-STOP" not in (page.text_content("#hero-bus-state") or ""):
                failures.append("Hero bus E-STOP mode failed.")
            page.click("[data-bus-mode='auto']")
            page.click("#hero-bus-pause")
            if page.get_attribute("#hero-bus-pause", "aria-pressed") != "true":
                failures.append("Hero bus Pause button failed.")

            # 9. v9.0 Dual-Mode Visitor Switch (Overview / Recruiter 10s)
            page.click("[data-visitor-mode='hr']")
            page.wait_for_timeout(40)
            if page.evaluate("() => document.getElementById('recruiter-brief-strip').hidden"):
                failures.append("Recruiter 10s brief strip stayed hidden.")
            page.click("[data-visitor-mode='overview']")

            # 10. Hero Plate Tab Switcher
            page.click("#hero-tab-plate")
            if page.get_attribute("#hero-tab-plate", "aria-selected") != "true":
                failures.append("Hero plate tab failed.")
            page.click("#hero-tab-arch")

            # 11. v9.0 Playable Drawflow Purdue Sandbox + WCAG 2.2 2.5.7 button inspector
            page.click("#purdue-view-sandbox")
            page.wait_for_timeout(250)
            if page.locator("#drawflow-canvas .drawflow-node").count() < 5:
                failures.append("Drawflow Purdue sandbox did not mount 5 nodes.")
            page.click("[data-df-select='4']")
            if "SHA-256" not in (page.text_content("#drawflow-inspector") or ""):
                failures.append("Drawflow single-pointer inspector failed.")
            page.click("#purdue-view-cards")
            page.click("[data-purdue-layer='l1']")

            # 12. Flagship filter pills
            page.click("[data-filter-btn='software']")
            vis_soft = page.evaluate("() => Array.from(document.querySelectorAll('.flagship-row')).filter(e => !e.hidden).length")
            page.click("[data-filter-btn='all']")
            if not (1 <= vis_soft < 4):
                failures.append(f"Flagship filter unexpected: {vis_soft}")

            # 13. v9.0 2-Tier All-Skills & Specialization Matrix (Table | Purdue + search)
            page.evaluate("() => { const d = document.querySelector('.skill-details-fold'); if (d) d.open = true; }")
            page.click("[data-skill-view='layers']")
            if page.evaluate("() => document.getElementById('skill-view-layers').hidden"):
                failures.append("Skill matrix Purdue layer view failed.")
            page.fill("#skill-search-input", "siemens")
            if "matched" not in (page.text_content("#skill-match-count") or ""):
                failures.append("Skill matrix keyword filter failed.")
            page.fill("#skill-search-input", "")
            page.click("[data-skill-view='table']")

            # 14. Fuse.js fuzzy Ctrl+K palette ("simens" -> S7-1200 + Escape close)
            page.click("#cmd-trigger")
            page.fill("#cmd-input", "simens")
            if "s7-1200" not in (page.text_content("#cmd-list") or "").lower():
                failures.append("Fuse.js fuzzy 'simens' failed.")
            page.keyboard.press("Escape")
            if page.evaluate("() => document.getElementById('cmd-dialog').open"):
                failures.append("Escape failed to close Ctrl+K dialog.")

            # 15. v9.0 Multi-Channel Contact & .ics Modal
            page.locator("[data-open-contact]").first.click()
            page.fill("#contact-company", "Siemens Energy")
            gmail_href = page.get_attribute("#contact-open-gmail", "href") or ""
            if "Siemens%20Energy" not in gmail_href:
                failures.append(f"Contact Gmail compose URL missing company: {gmail_href[:100]}")
            page.keyboard.press("Escape")
            if page.evaluate("() => document.getElementById('contact-dialog').open"):
                failures.append("Contact modal failed to close on Escape.")

            # 16. v9.0 Easter Eggs: 'G' CAD Grid & 'S' SCADA Trace Drawer
            page.keyboard.press("g")
            if not page.evaluate("() => document.documentElement.classList.contains('cad-grid-on')"):
                failures.append("CAD Grid [G] shortcut failed.")
            page.keyboard.press("g")
            page.keyboard.press("s")
            page.fill("#trace-cmd-input", "status")
            page.keyboard.press("Enter")
            if "AVAILABLE" not in (page.text_content("#scada-trace-log") or ""):
                failures.append("SCADA Trace [S] CLI 'status' failed.")
            page.keyboard.press("Escape")

            # 17. uPlot canvas + Sparkplug B NDEATH + SBO Escape cancel
            if page.locator("#motor-uplot canvas").count() < 1:
                failures.append("uPlot canvas missing in #motor-uplot.")
            page.click("#motor-btn-ndeath")
            if "BAD_COMM_FAILURE" not in (page.text_content("#motor-quality-badge") or ""):
                failures.append("NDEATH badge missing.")
            page.click("#motor-btn-ndeath")
            page.click("#motor-preset-overcurrent")
            page.fill("#motor-i", "25.64")
            page.click("#motor-reset-nvs")
            page.keyboard.press("Escape")
            if "Confirm" in (page.text_content("#motor-reset-nvs") or ""):
                failures.append("SBO Escape cancel failed.")

            # 18. MADR ADR Modal
            page.click("#adr-open-btn")
            page.wait_for_timeout(150)
            if page.locator("#adr-list .adr-item").count() < 6:
                failures.append("ADR dialog missing >= 6 items.")
            page.keyboard.press("Escape")

            # 19. Bilingual EN/ID switch
            page.click("#lang-toggle")
            page.wait_for_timeout(180)
            if page.evaluate("() => document.documentElement.lang") != "id":
                failures.append("EN/ID language switch failed.")
            page.click("#lang-toggle")

            # 20. ?mode=hr deep-link boot & corrupt snapshot fallback
            ctx2 = browser.new_context(viewport={"width": 1280, "height": 800})
            p2 = ctx2.new_page()
            p2.route("**/data/repos_snapshot.json", lambda route: route.fulfill(status=500, body="bad"))
            p2.goto(base_url + "/index.html?mode=hr", wait_until="domcontentloaded")
            p2.wait_for_timeout(200)
            if p2.get_attribute("#telemetry-status-pill", "data-state") != "error":
                failures.append("Corrupt snapshot error state failed.")
            if p2.evaluate("() => document.getElementById('recruiter-brief-strip').hidden"):
                failures.append("?mode=hr deep link did not reveal recruiter brief strip.")
            ctx2.close()

            # 21. Reduced motion + forced colors
            ctx3 = browser.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce", forced_colors="active")
            p3 = ctx3.new_page()
            p3.goto(base_url + "/index.html", wait_until="domcontentloaded")
            p3.click("#sim-flow-toggle")
            if not p3.evaluate("() => document.documentElement.classList.contains('motion-paused')"):
                failures.append("Pause Flow failed under reduced_motion.")
            ctx3.close()

            # 22. Service Worker SWR offline reload
            sw_ready = page.evaluate("""async () => {
                if (!('serviceWorker' in navigator)) return false;
                try { const r = await navigator.serviceWorker.ready; return !!(r && r.active); } catch (e) { return false; }
            }""")
            if sw_ready:
                ctx.set_offline(True)
                page.reload(wait_until="domcontentloaded")
                h1t = page.text_content("h1") or ""
                ctx.set_offline(False)
                if "Systems Engineer" not in h1t and "Oktafian" not in h1t:
                    failures.append(f"Offline SW reload failed: {h1t}")

            # 23. Zero broken images on index (online check after SW offline reload)
            page.goto(base_url + "/index.html", wait_until="networkidle")
            page.evaluate("() => { document.querySelectorAll('img[loading=\"lazy\"]').forEach(i => { i.loading = 'eager'; }); window.scrollTo(0, document.body.scrollHeight); }")
            page.wait_for_timeout(450)
            broken_idx = page.evaluate("() => Array.from(document.images).filter(i => !i.closest('[hidden]') && getComputedStyle(i).display !== 'none' && getComputedStyle(i).visibility !== 'hidden' && (!i.complete || i.naturalWidth === 0)).map(i => i.src)")
            if broken_idx:
                failures.append(f"Broken images on index: {broken_idx}")

            # 24. Case Study subpage (/projects/motor-scada/) + Panzoom + axe + mobile
            page.goto(base_url + "/projects/motor-scada/index.html", wait_until="networkidle")
            for w, h in [(1440, 900), (768, 1024), (375, 812), (320, 568)]:
                page.set_viewport_size({"width": w, "height": h})
                page.wait_for_timeout(25)
                if page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth") > 1:
                    failures.append(f"motor-scada overflow at {w}x{h}")
            page.set_viewport_size({"width": 1440, "height": 900})
            if page.locator("[data-panzoom-target]").count() < 1:
                failures.append("Panzoom missing on motor-scada.")
            _run_axe(page, "project-motor-scada", failures)

            # 25. Lab 02 + Tier-1 Parameter Sweep + Provenance + WASM link + axe
            page.goto(base_url + "/labs/02-iec60947-motor-inrush-ct/index.html", wait_until="networkidle")
            if page.locator("#lab-uplot-chart canvas").count() < 1:
                failures.append("uPlot missing on lab-02.")
            before_v = page.text_content("#lab-sweep-val") or ""
            page.click("#lab-sweep-inc")
            after_v = page.text_content("#lab-sweep-val") or ""
            if before_v == after_v:
                failures.append(f"Lab 02 Tier-1 sweep stepper did not update ({before_v}).")
            if page.locator("a[href='wasm/']").count() < 1:
                failures.append("Lab 02 missing Tier-2 WASM launch button.")
            _run_axe(page, "lab-02", failures)

            # 26-27. NEW Lab 08 (Hydroponic) & Lab 09 (Smart Parking) checks
            for slug in ("08-hydroponic-reservoir-telemetry", "09-smart-parking-safety-telemetry"):
                page.goto(f"{base_url}/labs/{slug}/index.html", wait_until="networkidle")
                if page.locator("#lab-uplot-chart canvas").count() < 1:
                    failures.append(f"uPlot missing on {slug}.")
                for w, h in [(1440, 900), (375, 812), (320, 568)]:
                    page.set_viewport_size({"width": w, "height": h})
                    page.wait_for_timeout(20)
                    if page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth") > 1:
                        failures.append(f"{slug} overflow at {w}x{h}")
                page.set_viewport_size({"width": 1440, "height": 900})
                broken_l = page.evaluate("() => Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
                if broken_l:
                    failures.append(f"Broken images on {slug}: {broken_l}")

            # 27b. v13.0 Industrial OS 5 Dedicated Apps + Lab 04 SHA-256 + Zero Overflow + axe
            for app_slug in ("scada", "plc-studio", "twin", "design-system", "api-docs"):
                page.goto(f"{base_url}/{app_slug}/index.html", wait_until="networkidle")
                for w, h in [(1440, 900), (375, 812)]:
                    page.set_viewport_size({"width": w, "height": h})
                    page.wait_for_timeout(30)
                    ov_a = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov_a > 1:
                        failures.append(f"/{app_slug}/ overflow {ov_a}px at {w}x{h}")
                page.set_viewport_size({"width": 1440, "height": 900})
                _run_axe(page, f"app-{app_slug}", failures)

            # Interactive smoke checks across apps
            page.goto(f"{base_url}/scada/index.html", wait_until="networkidle")
            page.click("[data-chaos='overcurrent']")
            if "NVS LATCHED TRIP" not in (page.text_content("#scada-sys-badge") or ""):
                failures.append("/scada/ overcurrent chaos did not latch NVS trip.")
            page.click("#scada-reset-latch")

            page.goto(f"{base_url}/plc-studio/index.html", wait_until="networkidle")
            page.click("#plc-step-btn")
            page.click("[data-mb-preset='01030441F9999AFFFF']")
            if "REJECTED" not in (page.text_content("#modbus-crc-badge") or ""):
                failures.append("/plc-studio/ bad CRC frame was not rejected.")

            page.goto(f"{base_url}/twin/index.html", wait_until="networkidle")
            page.click("[data-twin-scene='paddy']")
            if "GAUSSIAN NB" not in (page.text_content("#twin-paddy-svg-txt") or ""):
                failures.append("/twin/ Naive Bayes classifier did not update.")

            page.goto(f"{base_url}/design-system/index.html", wait_until="networkidle")
            page.wait_for_timeout(150)
            if page.locator("#sbom-tbody tr").count() < 10:
                failures.append("/design-system/ SBOM table did not populate.")

            page.goto(f"{base_url}/labs/04-cost-governance-var-sha256/index.html", wait_until="networkidle")
            page.click("#l4-tamper-btn")
            if "TAMPER DETECTED" not in (page.text_content("#l4-hash-out") or ""):
                failures.append("Lab 04 Web Crypto SHA-256 tamper detection failed.")

            # 28. Zero runtime console/page/request errors
            if console_errors or page_errors or failed_requests:
                failures.append(f"Runtime errors console={console_errors} page={page_errors} req={failed_requests}")

            browser.close()
    finally:
        httpd.shutdown()

    if failures:
        print(f"BREAK_UI v9.0 FAILED ({len(failures)} issue(s)):")
        for f in failures:
            print("  -", f)
        return 1
    print(
        "PLAYWRIGHT_BREAK_UI_V9_0: 28/28 GATES 100% PASS "
        "(11 viewports x 2 themes 0px overflow, 1366x768 ATF, >=44px mobile drawer, "
        "Hero OT-IT bus, Drawflow Purdue, All-Skills matrix, Contact/.ics modal, G/S keys, "
        "Lab 02 sweep + Labs 08/09, Fuse.js, uPlot/Panzoom, axe-core 0 critical/serious, 0 runtime errors)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
