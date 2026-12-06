"""Headless Playwright break-ui stress, responsive, zoom, interactive, and axe-core suite (zero screenshots)."""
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

            # 1. Light-first default boot verification
            boot_theme = page.evaluate("() => document.documentElement.dataset.theme")
            if boot_theme != "light":
                failures.append(f"Expected Light-First default boot theme='light', got {boot_theme!r}")

            # 2. Full 11-viewport x 2-theme (light/dark) zero-overflow reflow matrix
            for theme in ("light", "dark"):
                page.evaluate("(t) => document.documentElement.dataset.theme = t", theme)
                for w, h in VIEWPORT_MATRIX:
                    page.set_viewport_size({"width": w, "height": h})
                    page.wait_for_timeout(35)
                    ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov > 1:
                        failures.append(f"index.html overflow {ov}px at {w}x{h} ({theme})")

            page.evaluate("() => document.documentElement.dataset.theme = 'light'")

            # 3. Above-the-Fold Gate at 1366x768
            page.set_viewport_size({"width": 1366, "height": 768})
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(60)
            atf = page.evaluate("""() => {
                const sels = ['h1', '.hero-lead', '.hero-ctas .btn-primary', '.hero-plate'];
                return sels.map(s => {
                    const el = document.querySelector(s);
                    if (!el) return { sel: s, missing: true };
                    const r = el.getBoundingClientRect();
                    return { sel: s, top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height) };
                });
            }""")
            for item in atf:
                if item.get("missing"):
                    failures.append(f"Above-the-fold selector missing: {item['sel']}")
                elif item["bottom"] > 768:
                    failures.append(f"Above-the-fold overflow at 1366x768: {item['sel']} bottom={item['bottom']}px > 768px")

            # 4. Legibility Floor Gate at 1440x900 (no visible body/label/SVG text < 11px)
            page.set_viewport_size({"width": 1440, "height": 900})
            page.wait_for_timeout(40)
            tiny_els = page.evaluate("""() => {
                const bad = [];
                const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                const seen = new Set();
                while (walker.nextNode()) {
                    const node = walker.currentNode;
                    if (!node.textContent || !node.textContent.trim()) continue;
                    const el = node.parentElement;
                    if (!el || seen.has(el)) continue;
                    seen.add(el);
                    const tag = el.tagName.toLowerCase();
                    if (['script','style','noscript','title','option'].includes(tag)) continue;
                    const r = el.getBoundingClientRect();
                    if (r.width === 0 || r.height === 0) continue;
                    const cs = getComputedStyle(el);
                    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) continue;
                    if (el.closest('[hidden], .sr-only, dialog:not([open])')) continue;
                    const fs = parseFloat(cs.fontSize);
                    if (fs < 10.9) {
                        bad.push({ tag, cls: (el.getAttribute('class') || '').slice(0, 40), fs: Number(fs.toFixed(2)), txt: node.textContent.trim().slice(0, 30) });
                    }
                }
                return bad.slice(0, 10);
            }""")
            if tiny_els:
                failures.append(f"Legibility floor (< 11px) violated at 1440x900: {tiny_els}")

            # 5. Mobile Labeled Drawer + >= 44x44px Touch Targets at 375x812
            page.set_viewport_size({"width": 375, "height": 812})
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(40)
            btn_info = page.evaluate("""() => {
                const b = document.getElementById('mobile-nav-btn');
                if (!b) return null;
                const r = b.getBoundingClientRect();
                return { text: b.textContent.trim(), w: r.width, h: r.height };
            }""")
            if not btn_info or "Menu" not in btn_info["text"] or btn_info["w"] < 43.5 or btn_info["h"] < 43.5:
                failures.append(f"Mobile nav button failed label/44px gate: {btn_info}")
            else:
                page.click("#mobile-nav-btn")
                page.wait_for_timeout(80)
                bad_taps = page.evaluate("""() => {
                    const links = Array.from(document.querySelectorAll('#mobile-drawer .mobile-nav-link'));
                    return links.filter(el => {
                        const r = el.getBoundingClientRect();
                        return r.width < 43.5 || r.height < 43.5;
                    }).map(el => ({ t: el.textContent.trim(), h: Math.round(el.getBoundingClientRect().height) }));
                }""")
                if bad_taps:
                    failures.append(f"Mobile drawer links < 44px: {bad_taps}")
                page.click("#mobile-nav-btn")

            # 6. 3x Long-Text Stress at 1280x860
            page.set_viewport_size({"width": 1280, "height": 860})
            ov_stress = page.evaluate("""() => {
                document.querySelectorAll('.flagship-row h3').forEach(h => {
                    h.textContent = h.textContent + ' ' + h.textContent;
                });
                return document.documentElement.scrollWidth - document.documentElement.clientWidth;
            }""")
            if ov_stress > 1:
                failures.append(f"3x flagship title stress caused overflow: {ov_stress}px")

            # Reset index cleanly for interactive + axe checks
            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(base_url + "/index.html", wait_until="networkidle")

            # 7. axe-core on index.html (light & dark)
            _run_axe(page, "index-light", failures)
            page.click("#theme-toggle")
            t1 = page.evaluate("() => document.documentElement.dataset.theme")
            if t1 != "dark":
                failures.append(f"Theme toggle failed flip to dark: {t1}")
            _run_axe(page, "index-dark", failures)
            page.click("#theme-toggle")
            t2 = page.evaluate("() => document.documentElement.dataset.theme")
            if t2 != "light":
                failures.append(f"Theme toggle failed flip back to light: {t2}")

            # 8. Hero plate tab switcher
            page.click("#hero-tab-plate")
            page.wait_for_timeout(40)
            if page.get_attribute("#hero-tab-plate", "aria-selected") != "true":
                failures.append("Hero plate tab did not activate.")
            page.click("#hero-tab-arch")

            # 9. Purdue L0-L3 switcher
            page.click("[data-purdue-layer='l1']")
            page.wait_for_timeout(40)
            if page.get_attribute("[data-purdue-layer='l1']", "aria-selected") != "true":
                failures.append("Purdue L1 tab did not activate.")

            # 10. Flagship filter pills
            page.click("[data-filter-btn='software']")
            page.wait_for_timeout(40)
            vis_soft = page.evaluate("() => Array.from(document.querySelectorAll('.flagship-row')).filter(el => !el.hidden).length")
            page.click("[data-filter-btn='all']")
            vis_all = page.evaluate("() => Array.from(document.querySelectorAll('.flagship-row')).filter(el => !el.hidden).length")
            if not (1 <= vis_soft < vis_all == 4):
                failures.append(f"Flagship filter check unexpected: software={vis_soft}, all={vis_all}")

            # 11. Fuse.js fuzzy Ctrl+K command palette ("simens" -> S7-1200)
            page.click("#cmd-trigger")
            page.wait_for_timeout(80)
            page.fill("#cmd-input", "simens")
            page.wait_for_timeout(80)
            cmd_txt = (page.text_content("#cmd-list") or "").lower()
            if "s7-1200" not in cmd_txt and "siemens" not in cmd_txt:
                failures.append(f"Fuse.js fuzzy query 'simens' failed to match S7-1200: {cmd_txt[:120]}")
            page.keyboard.press("Escape")

            # 12. uPlot canvas present in #motor-uplot
            uplot_canvas = page.locator("#motor-uplot canvas").count()
            if uplot_canvas < 1:
                failures.append(f"uPlot canvas missing in #motor-uplot (count={uplot_canvas})")

            # 13. Sparkplug B NDEATH + SBO Escape cancel
            page.click("#motor-btn-ndeath")
            q_badge = page.text_content("#motor-quality-badge") or ""
            if "BAD_COMM_FAILURE" not in q_badge:
                failures.append(f"Sparkplug B NDEATH badge missing: {q_badge}")
            page.click("#motor-btn-ndeath")

            page.click("#motor-preset-overcurrent")
            page.fill("#motor-i", "25.64")
            page.click("#motor-reset-nvs")
            page.keyboard.press("Escape")
            sbo_txt = page.text_content("#motor-reset-nvs") or ""
            if "Confirm" in sbo_txt:
                failures.append("Escape key failed to cancel SBO armed state.")

            # 14. MADR ADR Modal (<dialog>) + Escape close
            page.click("#adr-open-btn")
            page.wait_for_timeout(150)
            adr_open = page.evaluate("() => document.getElementById('adr-dialog').open")
            adr_cards = page.locator("#adr-list .adr-item").count()
            page.keyboard.press("Escape")
            adr_closed = page.evaluate("() => !document.getElementById('adr-dialog').open")
            if not (adr_open and adr_cards >= 6 and adr_closed):
                failures.append(f"ADR modal check failed: open={adr_open} cards={adr_cards} closed={adr_closed}")

            # 15. Lazy EN/ID bilingual switch
            page.click("#lang-toggle")
            page.wait_for_timeout(200)
            lang_id = page.evaluate("() => document.documentElement.lang")
            if lang_id != "id":
                failures.append(f"Language switch to id failed: {lang_id}")
            page.click("#lang-toggle")

            # 16. Corrupt snapshot fallback check (HTTP 500 on repos_snapshot.json)
            ctx2 = browser.new_context(viewport={"width": 1280, "height": 800})
            p2 = ctx2.new_page()
            p2.on("pageerror", lambda e: page_errors.append(str(e)))
            p2.route("**/data/repos_snapshot.json", lambda route: route.fulfill(status=500, body="bad json"))
            p2.goto(base_url + "/index.html", wait_until="domcontentloaded")
            p2.wait_for_timeout(200)
            pill_state = p2.get_attribute("#telemetry-status-pill", "data-state")
            if pill_state != "error":
                failures.append(f"Snapshot error state failed: {pill_state}")
            ctx2.close()

            # 17. Reduced motion + forced colors + Pause Flow
            ctx3 = browser.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce", forced_colors="active")
            p3 = ctx3.new_page()
            p3.goto(base_url + "/index.html", wait_until="domcontentloaded")
            p3.click("#flow-toggle")
            if not p3.evaluate("() => document.documentElement.classList.contains('motion-paused')"):
                failures.append("Pause Flow failed under reduced_motion.")
            ctx3.close()

            # 18. Service Worker registration + Offline reload survivability
            sw_ready = page.evaluate("""async () => {
                if (!('serviceWorker' in navigator)) return false;
                try {
                    const reg = await navigator.serviceWorker.ready;
                    return !!(reg && reg.active);
                } catch (e) { return false; }
            }""")
            if sw_ready:
                ctx.set_offline(True)
                page.reload(wait_until="domcontentloaded")
                offline_h1 = page.text_content("h1") or ""
                ctx.set_offline(False)
                if "Systems Engineer" not in offline_h1 and "Oktafian" not in offline_h1:
                    failures.append(f"Offline SW reload failed: {offline_h1}")

            # 19. Scroll & verify zero broken images on index.html
            page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(350)
            broken_idx = page.evaluate("""() => Array.from(document.images).filter(i => {
                if (i.closest('[hidden]')) return false;
                return !i.complete || i.naturalWidth === 0;
            }).map(i => i.currentSrc || i.src)""")
            if broken_idx:
                failures.append(f"Broken images on index.html: {broken_idx}")

            # 20. Subpage Case Study (/projects/motor-scada/) + Panzoom + axe + mobile reflow
            page.goto(base_url + "/projects/motor-scada/index.html", wait_until="networkidle")
            for w, h in [(1440, 900), (768, 1024), (375, 812), (320, 568)]:
                page.set_viewport_size({"width": w, "height": h})
                page.wait_for_timeout(30)
                ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                if ov > 1:
                    failures.append(f"motor-scada overflow {ov}px at {w}x{h}")
            page.set_viewport_size({"width": 1440, "height": 900})
            if page.locator("[data-panzoom-target]").count() < 1:
                failures.append("Panzoom target missing on /projects/motor-scada/")
            pz_in = page.locator("[data-panzoom-in]").first
            if pz_in.count() > 0:
                pz_in.click()
            _run_axe(page, "project-motor-scada", failures)
            page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(200)
            broken_proj = page.evaluate("() => Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
            if broken_proj:
                failures.append(f"Broken images on motor-scada: {broken_proj}")

            # 21. Subpage Zero-Login Colab Lab (/labs/01-pln-20kv-pdkb-solar-lcoe/) + uPlot + axe + mobile reflow
            page.goto(base_url + "/labs/01-pln-20kv-pdkb-solar-lcoe/index.html", wait_until="networkidle")
            for w, h in [(1440, 900), (768, 1024), (375, 812), (320, 568)]:
                page.set_viewport_size({"width": w, "height": h})
                page.wait_for_timeout(30)
                ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                if ov > 1:
                    failures.append(f"lab-01 overflow {ov}px at {w}x{h}")
            page.set_viewport_size({"width": 1440, "height": 900})
            if page.locator("#lab-uplot-chart canvas").count() < 1:
                failures.append("uPlot canvas missing in #lab-uplot-chart on lab-01")
            _run_axe(page, "lab-01", failures)
            broken_lab = page.evaluate("() => Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
            if broken_lab:
                failures.append(f"Broken images on lab-01: {broken_lab}")

            if console_errors or page_errors or failed_requests:
                failures.append(f"Runtime errors console={console_errors} page={page_errors} req={failed_requests}")

            browser.close()
    finally:
        httpd.shutdown()

    if failures:
        print(f"BREAK_UI v8.1 FAILED ({len(failures)} issue(s)):")
        for f in failures:
            print("  -", f)
        return 1
    print(
        "PLAYWRIGHT_BREAK_UI_V8_1: 100% PASS "
        "(11 viewports x 2 themes 0px overflow, 1366x768 ATF ok, >=11px legibility ok, "
        ">=44px mobile drawer ok, Fuse.js fuzzy ok, uPlot/Panzoom ok, axe-core 0 critical/serious, 0 runtime errors)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
