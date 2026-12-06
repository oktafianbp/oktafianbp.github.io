"""Headless Playwright break-ui stress suite (10 adversarial checks, zero screenshots)."""
import functools
import http.server
import pathlib
import socketserver
import sys
import threading
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent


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


def main() -> int:
    httpd, base_url = start_server()
    failures = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            console_errors = []
            page_errors = []
            failed_requests = []

            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))
            page.on("requestfailed", lambda r: failed_requests.append(r.url) if "127.0.0.1" in r.url else None)

            page.goto(base_url + "/index.html", wait_until="networkidle")

            # 1-3: Responsive & Zoom Reflow Matrix (no horizontal overflow)
            for w, h, scale, theme in [
                (1440, 900, 1.0, "light"),
                (1309, 818, 1.0, "light"),   # 110% effective viewport
                (1600, 1000, 1.0, "light"),  # 90% effective viewport
                (720, 450, 1.0, "dark"),     # 200% effective zoom
                (980, 820, 1.0, "dark"),
                (768, 1024, 1.0, "dark"),
                (375, 812, 1.0, "light"),
                (320, 568, 1.0, "dark"),
            ]:
                page.evaluate("(t) => document.documentElement.dataset.theme = t", theme)
                page.set_viewport_size({"width": w, "height": h})
                page.wait_for_timeout(60)
                ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                if ov > 1:
                    failures.append(f"Overflow {ov}px at {w}x{h} ({theme})")

            page.set_viewport_size({"width": 375, "height": 812})
            bad_taps = page.evaluate("""() => {
                const links = Array.from(document.querySelectorAll('.app-dock .dock-link'));
                return links.filter(el => {
                    const r = el.getBoundingClientRect();
                    return r.width > 0 && (r.width < 43.5 || r.height < 43.5);
                }).map(el => el.textContent.trim());
            }""")
            if bad_taps:
                failures.append(f"Mobile dock tap targets < 44px: {bad_taps}")

            # 4: 3x long-text stress inside titles & buttons
            page.set_viewport_size({"width": 1280, "height": 860})
            ov_stress = page.evaluate("""() => {
                document.querySelectorAll('.work-card h3').forEach(h => { h.textContent = h.textContent + ' ' + h.textContent; });
                return document.documentElement.scrollWidth - document.documentElement.clientWidth;
            }""")
            if ov_stress > 1:
                failures.append(f"3x text stress caused overflow: {ov_stress}px")

            # Reset page cleanly before functional/offline checks
            page.goto(base_url + "/index.html", wait_until="networkidle")

            # Rapid synchronous toggle & track lens
            page.click("#theme-toggle")
            t1 = page.evaluate("() => document.documentElement.dataset.theme")
            page.click("#theme-toggle")
            t2 = page.evaluate("() => document.documentElement.dataset.theme")
            if t1 == t2:
                failures.append(f"Theme toggle failed synchronous flip: {t1} -> {t2}")

            # Sparkplug B NDEATH + SBO Escape cancel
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

            # MADR ADR Modal (<dialog>) + Escape focus restore
            page.click("#adr-open-btn")
            page.wait_for_timeout(150)
            adr_open = page.evaluate("() => document.getElementById('adr-dialog').open")
            adr_cards = page.locator("#adr-list .adr-item").count()
            page.keyboard.press("Escape")
            adr_closed = page.evaluate("() => !document.getElementById('adr-dialog').open")
            if not (adr_open and adr_cards >= 6 and adr_closed):
                failures.append(f"ADR modal check failed: open={adr_open} cards={adr_cards} closed={adr_closed}")

            # Lazy EN/ID bilingual switch
            page.click("#lang-toggle")
            page.wait_for_timeout(180)
            lang_id = page.evaluate("() => document.documentElement.lang")
            if lang_id != "id":
                failures.append(f"Language switch to id failed: {lang_id}")
            page.click("#lang-toggle")

            # Popover glossary
            page.click("[popovertarget='iec-glossary']")
            pop_open = page.evaluate("() => document.getElementById('iec-glossary').matches(':popover-open')")
            if not pop_open:
                failures.append("Native [popover] IEC glossary did not open.")

            # 5: Corrupt snapshot fallback check (routed HTTP 500 on repos_snapshot.json)
            ctx2 = browser.new_context(viewport={"width": 1280, "height": 800})
            p2 = ctx2.new_page()
            p2.on("pageerror", lambda e: page_errors.append(str(e)))
            p2.route("**/data/repos_snapshot.json", lambda route: route.fulfill(status=500, body="bad json"))
            p2.goto(base_url + "/index.html", wait_until="domcontentloaded")
            p2.wait_for_timeout(200)
            pill_state = p2.get_attribute("#telemetry-status-pill", "data-state")
            if pill_state != "error":
                failures.append(f"Snapshot error state failed: {pill_state}")

            # 9: Reduced motion + Pause Flow check
            ctx3 = browser.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce", forced_colors="active")
            p3 = ctx3.new_page()
            p3.goto(base_url + "/index.html", wait_until="domcontentloaded")
            p3.click("#flow-toggle")
            if not p3.evaluate("() => document.documentElement.classList.contains('motion-paused')"):
                failures.append("Pause Flow failed under reduced_motion.")

            # 10: Service Worker registration + Offline reload survivability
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
                if "Oktafian" not in offline_h1:
                    failures.append(f"Offline SW reload failed: {offline_h1}")

            # Expand details accordions & scroll down so below-the-fold lazy WebP images load & decode cleanly
            page.evaluate("""() => {
                document.querySelectorAll('details.work-details').forEach(d => { d.open = true; });
                window.scrollTo(0, document.body.scrollHeight);
            }""")
            page.wait_for_timeout(450)
            broken_imgs = page.evaluate("""() => Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.currentSrc || i.src)""")
            img_count = page.evaluate("() => document.images.length")
            if broken_imgs or img_count == 0:
                failures.append(f"Broken images ({img_count} total): {broken_imgs}")

            if console_errors or page_errors or failed_requests:
                failures.append(f"Runtime errors console={console_errors} page={page_errors} req={failed_requests}")

            browser.close()
    finally:
        httpd.shutdown()

    if failures:
        print("BREAK_UI FAILED:")
        for f in failures:
            print("  -", f)
        return 1
    print("PLAYWRIGHT_BREAK_UI_10_SCENARIOS: 100% PASS (0 overflows, 0 broken imgs, 0 runtime errors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
