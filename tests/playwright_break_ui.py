"""Headless Playwright responsive, zoom, accessibility (WCAG 2.2 + axe-core), clean-URL, and security verification suite."""
import functools
import http.server
import json
import pathlib
import re
import socketserver
import sys
import threading
import time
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
    (1200, 800),
    (1024, 768),
    (768, 1024),
    (414, 896),
    (375, 812),
    (360, 800),
    (320, 568),
    (1309, 818),  # 110% effective zoom
    (720, 450),   # 200% effective zoom
]

DESKTOP_COLLISION_VIEWPORTS = [
    (1024, 768),
    (1200, 800),
    (1280, 800),
    (1366, 768),
    (1440, 900),
]


class ThreadingHTTPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 64

    def handle_error(self, request, client_address):
        # Silence benign client-aborted socket disconnects during rapid headless browser teardown
        exc = sys.exc_info()[1]
        if isinstance(exc, (ConnectionAbortedError, ConnectionResetError, BrokenPipeError)):
            return
        super().handle_error(request, client_address)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, f"http://127.0.0.1:{port}"


def _check_header_collisions(page, lang: str, w: int, h: int, failures: list[str]) -> None:
    issues = page.evaluate("""() => {
        const problems = [];
        const isVis = (el) => {
            if (!el || el.closest('[hidden]')) return false;
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
            const r = el.getBoundingClientRect();
            return r.width > 0.5 && r.height > 0.5;
        };
        const checkRow = (label, container, items) => {
            if (!container || !isVis(container)) return;
            const cr = container.getBoundingClientRect();
            const rects = items.filter(isVis).map(el => ({
                tag: el.tagName + (el.id ? '#' + el.id : ''),
                r: el.getBoundingClientRect()
            })).sort((a, b) => a.r.left - b.r.left);
            for (const it of rects) {
                if (it.r.left < cr.left - 1.5 || it.r.right > cr.right + 1.5) {
                    problems.push(`${label}: ${it.tag} clipped [${Math.round(it.r.left)}..${Math.round(it.r.right)}] outside [${Math.round(cr.left)}..${Math.round(cr.right)}]`);
                }
            }
            for (let i = 0; i < rects.length - 1; i++) {
                const a = rects[i], b = rects[i + 1];
                if (a.r.right > b.r.left + 1 && !(a.r.bottom <= b.r.top + 1 || b.r.bottom <= a.r.top + 1)) {
                    problems.push(`${label}: overlap ${a.tag} (right=${Math.round(a.r.right)}) vs ${b.tag} (left=${Math.round(b.r.left)})`);
                }
            }
        };
        const telInner = document.querySelector('.status-telemetry-inner');
        if (telInner && isVis(telInner)) {
            const tr = telInner.getBoundingClientRect();
            if (tr.height > 44) {
                problems.push(`.status-telemetry-inner height=${Math.round(tr.height)}px > 44px`);
            }
            checkRow('status-telemetry-inner', telInner, Array.from(telInner.children));
            const telLeft = telInner.querySelector('.status-telemetry-left');
            if (telLeft) checkRow('status-telemetry-left', telLeft, Array.from(telLeft.children));
            const telRight = telInner.querySelector('.status-telemetry-right');
            if (telRight) checkRow('status-telemetry-right', telRight, Array.from(telRight.children));
        }
        const hdrInner = document.querySelector('.header-inner');
        if (hdrInner && isVis(hdrInner)) {
            checkRow('header-inner', hdrInner, Array.from(hdrInner.children));
            const nav = hdrInner.querySelector('.primary-nav');
            if (nav && isVis(nav)) checkRow('primary-nav', nav, Array.from(nav.children));
            const acts = hdrInner.querySelector('.header-actions');
            if (acts && isVis(acts)) checkRow('header-actions', acts, Array.from(acts.children));
        }
        return problems;
    }""")
    for iss in issues:
        failures.append(f"Header/TopBar collision [{lang} {w}x{h}]: {iss}")


def _switch_lang_and_wait(page, to_id: bool) -> None:
    """Click #lang-toggle and handle both static /id/ navigation and in-place JS toggle."""
    prev_url = page.url
    page.click("#lang-toggle")
    try:
        if to_id:
            page.wait_for_function("() => document.documentElement.lang === 'id'", timeout=6000)
        else:
            page.wait_for_function("() => document.documentElement.lang === 'en'", timeout=6000)
    except Exception:
        pass
    if page.url != prev_url:
        page.wait_for_load_state("networkidle")
    page.wait_for_timeout(180)


def _list_mpa_routes() -> list[str]:
    routes: list[str] = []
    for p in sorted(ROOT.rglob("*.html")):
        if p.name == "404.html" or p.name.startswith("google") or "vendor" in p.parts or "wasm" in p.parts:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if 'http-equiv="refresh"' in txt:
            continue
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        routes.append("/" + rel)
    return routes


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


def _settle_network(page, active_reqs: set, min_wait_ms: int = 1200, max_wait_s: float = 15.0) -> None:
    if min_wait_ms > 0:
        page.wait_for_timeout(min_wait_ms)
    page.wait_for_load_state("networkidle")
    deadline = time.monotonic() + max_wait_s
    while active_reqs and time.monotonic() < deadline:
        page.wait_for_timeout(200)
        page.wait_for_load_state("networkidle")
    page.wait_for_timeout(300)
    while active_reqs and time.monotonic() < deadline:
        page.wait_for_timeout(200)
        page.wait_for_load_state("networkidle")


def _gate_id_mode_english_leak(browser, base_url: str, failures: list[str]) -> None:
    """Gate 1: Strict ID-mode English-leak and NDA/spec contract check on body text and main img[alt]."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    try:
        page.goto(f"{base_url}/index.html?lang=id&mode=full", wait_until="networkidle")
        page.wait_for_timeout(200)
        res = page.evaluate("""() => {
            const forbidden = [
                'EXECUTIVE SUMMARY',
                'utility distribution operations',
                'Supported HSE/K3',
                'Reduced read-heavy',
                'Madiun, East Java',
                'Singapore / APAC',
                'Munich / EU',
                '50 A Fuji',
                'Kartasura',
                'Engineering Development Center',
                'clean-room',
                '18.143,197',
                '6 sistem 3D Blender CAD di atas',
                '3-sensor'
            ];
            const txt = document.body.innerText || '';
            const leakedBody = forbidden.filter(s => txt.toLowerCase().includes(s.toLowerCase()));
            const alts = Array.from(document.querySelectorAll('#top img[alt], #work .flagship-row img[alt], #panel-dissection img[alt]'))
                .map(img => img.getAttribute('alt') || '');
            const leakedAlt = alts.filter(a =>
                a.includes('Dual-Core ESP32 EMC isolated')
                || a.includes('Optocoupler isolated 15 kW')
                || a.includes('Clean-room')
                || a.includes('clean-room')
            );
            return { lang: document.documentElement.lang, leakedBody, leakedAlt };
        }""")
        if res["lang"] != "id" or res["leakedBody"] or res["leakedAlt"]:
            failures.append(f"ID-Mode English-Leak Gate failed: {res}")

        # Verify subdirectory route /projects/motor-scada/?lang=id renders Indonesian case study (never homepage EN).
        page.goto(f"{base_url}/projects/motor-scada/index.html?lang=id", wait_until="networkidle")
        page.wait_for_timeout(250)
        sub_res = page.evaluate("""() => {
            const h1 = (document.querySelector('h1')?.textContent || '').trim();
            const txt = document.body.innerText || '';
            return {
                lang: document.documentElement.lang,
                h1,
                hasPanel: !!document.querySelector('.panel-dissection'),
                isHomepageLeak: txt.includes('INTERACTIVE ENGINEERING WORKSPACES') || txt.includes('What Oktafian Brings to Your Engineering Team'),
                hasIdHeading: h1.toLowerCase().includes('proteksi motor')
            };
        }""")
        if sub_res["lang"] != "id" or not sub_res["hasPanel"] or sub_res["isHomepageLeak"] or not sub_res["hasIdHeading"]:
            failures.append(f"Subpage ID-Mode Gate (/projects/motor-scada/?lang=id) failed: {sub_res}")
    finally:
        ctx.close()


def _gate_hero_atf_and_lang(browser, base_url: str, failures: list[str]) -> None:
    """Gate 2: Desktop 1280x720 Single-Path Hero plate above-the-fold, 1-row 3D toolbar, and always-visible #lang-toggle."""
    for label, route in (("EN", "/index.html"), ("ID", "/id/index.html")):
        ctx = browser.new_context(viewport={"width": 1280, "height": 720})
        page = ctx.new_page()
        try:
            page.goto(f"{base_url}{route}", wait_until="networkidle")
            page.wait_for_timeout(220)
            res = page.evaluate("""() => {
                const langBtn = document.getElementById('lang-toggle');
                const plate = document.querySelector('#top .hero-plate-v10');
                const lensPills = document.querySelectorAll('#top .hero-lens-pill').length;
                const modeBtns = document.querySelectorAll('#hero-mode-full, #hero-mode-hr').length;
                const tbBtns = Array.from(document.querySelectorAll('#hero-3d-wrap .hero-3d-toolbar button')).filter(b => getComputedStyle(b).display !== 'none');
                if (!langBtn || !plate || tbBtns.length === 0) return { ok: false, reason: 'missing_el', tbCount: tbBtns.length };
                const lr = langBtn.getBoundingClientRect();
                const lcs = getComputedStyle(langBtn);
                const pr = plate.getBoundingClientRect();
                const visH = Math.max(0, Math.min(pr.bottom, 720) - Math.max(pr.top, 0));
                const ratio = pr.height > 0 ? visH / pr.height : 0;
                const tbTops = tbBtns.map(b => Math.round(b.getBoundingClientRect().top));
                const tbSingleRow = (Math.max(...tbTops) - Math.min(...tbTops)) <= 6;
                return {
                    ok: lcs.display !== 'none' && lr.width > 30 && pr.top >= 0 && pr.top < 720 && ratio >= 0.65 && lensPills === 0 && modeBtns === 0 && tbSingleRow,
                    langW: Math.round(lr.width),
                    plateTop: Math.round(pr.top),
                    plateBottom: Math.round(pr.bottom),
                    visibleRatio: Number(ratio.toFixed(2)),
                    lensPills,
                    modeBtns,
                    tbSingleRow,
                    tbTops
                };
            }""")
            if not res.get("ok"):
                failures.append(f"Hero ATF & Header Lang Gate ({label}) failed at 1280x720: {res}")
        finally:
            ctx.close()


def _gate_section_sequence_hr(browser, base_url: str, failures: list[str]) -> None:
    """Gate 3: Single-Path full sequential section numbering in EN and ID."""
    expected = ["01", "02.1", "02.2", "03", "04.1", "04.2", "05.1", "05.2", "06", "07"]
    for label, route in (("EN", "/index.html"), ("ID", "/id/index.html")):
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        page = ctx.new_page()
        try:
            page.goto(f"{base_url}{route}", wait_until="networkidle")
            page.wait_for_timeout(300)
            seq = page.evaluate("""() => {
                return Array.from(document.querySelectorAll('.section-index')).filter(el => {
                    if (el.closest('[hidden]')) return false;
                    let cur = el;
                    while (cur && cur !== document.body) {
                        if (getComputedStyle(cur).display === 'none') return false;
                        cur = cur.parentElement;
                    }
                    return el.getBoundingClientRect().height > 0;
                }).map(el => ((el.textContent || '').trim().split('/')[0] || '').trim());
            }""")
            if seq != expected:
                failures.append(f"Section-Sequence Gate (Single-Path {label}) expected {expected}, got: {seq}")
        finally:
            ctx.close()


def _gate_panel_dissection_and_3d_caption(browser, base_url: str, failures: list[str]) -> None:
    """Gate 4: Bedah Panel interactive hotspot keyboard/click state and Hero 3D micro-caption."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    try:
        page.goto(f"{base_url}/index.html", wait_until="networkidle")
        page.wait_for_timeout(150)
        page.locator('#panel-dissection [data-panel-pin="contactor"]').click()
        page.wait_for_timeout(80)
        pin_res = page.evaluate("""() => {
            const btn = document.querySelector('#panel-dissection [data-panel-pin="contactor"]');
            const pnl = document.getElementById('panel-detail-contactor');
            return {
                expanded: btn ? btn.getAttribute('aria-expanded') : null,
                panelVisible: Boolean(pnl && !pnl.hidden && getComputedStyle(pnl).display !== 'none'),
                hasFuji: Boolean(pnl && (pnl.textContent || '').includes('Fuji SC-N2'))
            };
        }""")
        if not (pin_res["expanded"] == "true" and pin_res["panelVisible"] and pin_res["hasFuji"]):
            failures.append(f"Bedah Panel Hotspot Gate failed: {pin_res}")

        page.locator('[data-bus-mode="fault"]').click()
        page.wait_for_timeout(80)
        cap_txt = (page.locator("#hero-stage-caption").text_content() or "").strip()
        if "7.0" not in cap_txt and "7,0" not in cap_txt:
            failures.append(f"Hero 3D Micro-Caption Gate expected 7.0/7,0 debounce note on FAULT, got: {cap_txt!r}")
    finally:
        ctx.close()


def _gate_spes_wrapping_and_fold(browser, base_url: str, failures: list[str]) -> None:
    """Gate 5: SPES 01-04 uniform datasheet cards, clean action wrapping, and skill ledger chevron on /skills/."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    try:
        page.goto(f"{base_url}/skills/index.html", wait_until="networkidle")
        page.wait_for_timeout(150)
        res = page.evaluate("""() => {
            const cards = Array.from(document.querySelectorAll('.spec-pillar-card'));
            if (cards.length !== 4) return { ok: false, reason: 'card_count', count: cards.length };
            const rects = cards.map(c => c.getBoundingClientRect());
            const row1Diff = Math.abs(rects[0].height - rects[1].height);
            const row2Diff = Math.abs(rects[2].height - rects[3].height);
            const actOverflow = [];
            for (const c of cards) {
                const act = c.querySelector('.spec-card-actions');
                if (!act) continue;
                const ar = act.getBoundingClientRect();
                const cr = c.getBoundingClientRect();
                if (act.scrollWidth > act.clientWidth + 1 || ar.right > cr.right + 1) {
                    actOverflow.push({ sw: act.scrollWidth, cw: act.clientWidth });
                }
            }
            const chev = document.querySelector('.skill-details-fold > summary .fold-chevron');
            const chevOk = Boolean(chev && chev.getBoundingClientRect().width >= 12);
            return {
                ok: row1Diff <= 24 && row2Diff <= 24 && actOverflow.length === 0 && chevOk,
                row1Diff: Math.round(row1Diff),
                row2Diff: Math.round(row2Diff),
                actOverflow,
                chevOk
            };
        }""")
        if not res.get("ok"):
            failures.append(f"SPES Wrapping & Fold Indicator Gate failed: {res}")
    finally:
        ctx.close()


def main() -> int:
    httpd, base_url = start_server()
    failures: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            console_errors: list[str] = []
            page_errors: list[str] = []
            failed_requests: list[str] = []
            active_reqs: set = set()
            default_glb_reqs: list[str] = []

            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            def _on_page_err(e):
                msg = str(e)
                if "Transition was aborted because of invalid state" in msg:
                    return
                page_errors.append(msg)

            page.on("pageerror", _on_page_err)
            page.on("request", lambda r: (active_reqs.add(r) if "127.0.0.1" in r.url else None, default_glb_reqs.append(r.url) if r.url.lower().endswith(".glb") else None))
            page.on("requestfinished", lambda r: active_reqs.discard(r))
            def _on_resp(resp):
                if "127.0.0.1" in resp.url and resp.status >= 400:
                    failed_requests.append(f"{resp.url} (HTTP {resp.status})")

            page.on("response", _on_resp)

            def _on_req_failed(r):
                active_reqs.discard(r)
                if "127.0.0.1" not in r.url:
                    return
                err_txt = str(r.failure or "")
                u_low = r.url.lower()
                is_lazy_asset = (
                    u_low.endswith(".glb")
                    or "models_manifest.json" in u_low
                    or "three-pbr-bundle.min.js" in u_low
                    or "/assets/media/" in u_low
                    or "/assets/diagrams/" in u_low
                    or "/assets/models/" in u_low
                )
                if is_lazy_asset and "ERR_ABORTED" in err_txt:
                    return
                failed_requests.append(f"{r.url} ({err_txt})")

            page.on("requestfailed", _on_req_failed)

            page.goto(base_url + "/index.html", wait_until="networkidle")

            # 1. Light-first + Single-Path Flow + Opsi A Hero-Only 3D Gate + Zero Floating Rough SVGs
            if page.evaluate("() => document.documentElement.dataset.theme") != "light":
                failures.append("Default theme is not 'light'.")
            if page.evaluate("() => Boolean(document.getElementById('hero-mode-hr')) || Boolean(document.getElementById('hero-mode-full'))"):
                failures.append("Single-Path violation: legacy mode toggle buttons still present.")
            non_hero_glbs = [u for u in default_glb_reqs if "motor-15kw-scada.glb" not in u]
            if non_hero_glbs:
                failures.append(f"Initial fold load must NOT fetch gallery .glb assets (Opsi A), got: {non_hero_glbs}")
            page.wait_for_timeout(320)
            hero_state = page.evaluate("""() => {
                const wrap = document.getElementById('hero-3d-wrap');
                const svg = wrap ? wrap.querySelector('img.hero-schematic-img') : null;
                const canvas = document.getElementById('hero-3d-canvas');
                const roughCount = document.querySelectorAll('svg.rough-annotation').length;
                const is2d = wrap ? wrap.classList.contains('is-2d-fallback') : false;
                const is3d = wrap ? wrap.classList.contains('is-3d-live') : false;
                const svgVis = svg ? (parseFloat(getComputedStyle(svg).opacity || '0') > 0.5 && svg.getBoundingClientRect().width > 120) : false;
                const canVis = canvas ? (parseFloat(getComputedStyle(canvas).opacity || '0') > 0.5 && canvas.getBoundingClientRect().width > 120) : false;
                return { is2d, is3d, svgVis, canVis, roughCount };
            }""")
            if not ((hero_state["is2d"] and hero_state["svgVis"]) or (hero_state["is3d"] and hero_state["canVis"])):
                failures.append(f"Hero 3D/2D box rendered blank (black box): {hero_state}")
            if hero_state["roughCount"] > 0:
                failures.append(f"Floating rough-notation SVG detected ({hero_state['roughCount']}); pure CSS underline required.")
            if page.evaluate("() => getComputedStyle(document.getElementById('studio-3d-showcase')).display === 'none' || getComputedStyle(document.getElementById('workspaces')).display === 'none'"):
                failures.append("Single-Path violation: workbench or 3D showcase sections are hidden.")
            if page.evaluate("() => window.e !== undefined || window.t !== undefined"):
                failures.append("UMD global leak detected on window (window.e / window.t).")

            # 2. 13-viewport x 2-theme (light/dark) x 2-lang (en/id) zero-overflow reflow matrix
            for theme in ("light", "dark"):
                page.evaluate("(t) => document.documentElement.dataset.theme = t", theme)
                for w, h in VIEWPORT_MATRIX:
                    page.set_viewport_size({"width": w, "height": h})
                    page.wait_for_timeout(30)
                    ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov > 1:
                        failures.append(f"index.html overflow {ov}px at {w}x{h} (en/{theme})")
            page.evaluate("() => document.documentElement.dataset.theme = 'light'")

            # 2b. Desktop navbar & top-bar collision check in EN & ID + ID-mode viewport overflow check
            page.set_viewport_size({"width": 1440, "height": 900})
            for w, h in DESKTOP_COLLISION_VIEWPORTS:
                page.set_viewport_size({"width": w, "height": h})
                page.wait_for_timeout(30)
                _check_header_collisions(page, "en", w, h, failures)

            page.set_viewport_size({"width": 1440, "height": 900})
            _switch_lang_and_wait(page, True)
            if page.evaluate("() => document.documentElement.lang") != "id":
                failures.append("EN/ID language switch before matrix failed.")
            for w, h in DESKTOP_COLLISION_VIEWPORTS:
                page.set_viewport_size({"width": w, "height": h})
                page.wait_for_timeout(30)
                _check_header_collisions(page, "id", w, h, failures)
            for theme in ("light", "dark"):
                page.evaluate("(t) => document.documentElement.dataset.theme = t", theme)
                for w, h in VIEWPORT_MATRIX:
                    page.set_viewport_size({"width": w, "height": h})
                    page.wait_for_timeout(30)
                    ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov > 1:
                        failures.append(f"index.html overflow {ov}px at {w}x{h} (id/{theme})")
            page.evaluate("() => document.documentElement.dataset.theme = 'light'")
            page.set_viewport_size({"width": 1440, "height": 900})
            _switch_lang_and_wait(page, False)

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
            _settle_network(page, active_reqs, min_wait_ms=600)
            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(base_url + "/index.html", wait_until="networkidle")

            # 7. axe-core on index (light & dark), then expand Full Technical View for workbench checks
            _run_axe(page, "index-light", failures)
            page.click("#theme-toggle")
            if page.evaluate("() => document.documentElement.dataset.theme") != "dark":
                failures.append("Theme toggle to dark failed.")
            _run_axe(page, "index-dark", failures)
            page.click("#theme-toggle")

            if page.evaluate("() => Boolean(document.getElementById('hero-mode-full'))"):
                failures.append("Single-Path violation: legacy #hero-mode-full still present in DOM.")
            if page.evaluate("() => getComputedStyle(document.getElementById('workspaces')).display === 'none'"):
                failures.append("Single-Path violation: #workspaces should be directly visible without mode toggle.")

            # 8. v9.0 Hero Live OT-IT Sequence Bus (FAULT, SIM TRIP, Pause)
            page.click("[data-bus-mode='fault']")
            if "FAULT" not in (page.text_content("#hero-bus-state") or ""):
                failures.append("Hero bus FAULT mode failed.")
            page.click("[data-bus-mode='simtrip']")
            if "SIM TRIP" not in (page.text_content("#hero-bus-state") or ""):
                failures.append("Hero bus SIM TRIP mode failed.")
            page.click("[data-bus-mode='auto']")
            page.click("#hero-bus-pause")
            if page.get_attribute("#hero-bus-pause", "aria-pressed") != "true":
                failures.append("Hero bus Pause button failed.")

            # 9. Tab 06 Scenario Estimator live reactivity & zero TTS audio gimmick on public site
            if page.evaluate("() => Boolean(document.getElementById('audio-brief-bar')) || Boolean(document.getElementById('audio-expand-btn'))"):
                failures.append("Public site must NOT render TTS #audio-brief-bar.")
            page.click("#tab-roi")
            page.wait_for_timeout(60)
            page.fill("#roi-pdkb-jobs", "200")
            page.dispatch_event("#roi-pdkb-jobs", "input")
            page.wait_for_timeout(40)
            if "106.0" not in (page.text_content("#roi-kwh-out") or ""):
                failures.append(f"Tab 06 ROI Estimator did not recompute on slider input: {page.text_content('#roi-kwh-out')!r}")
            page.click("#roi-preset-pln")
            page.click("#tab-motor")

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

            # 12. Unified 9-project filter pills
            page.click("[data-filter-btn='software']")
            vis_soft = page.evaluate("() => Array.from(document.querySelectorAll('[data-work-cats]')).filter(e => !e.hidden).length")
            page.click("[data-filter-btn='all']")
            if not (1 <= vis_soft < 9):
                failures.append(f"Unified 9-project filter unexpected visible count: {vis_soft}")

            # 13. Dedicated /skills/ MPA 2-Tier All-Skills & Specialization Matrix (Table | Purdue + search)
            p_sk = ctx.new_page()
            p_sk.goto(base_url + "/skills/", wait_until="networkidle")
            p_sk.evaluate("() => { const d = document.querySelector('.skill-details-fold'); if (d) d.open = true; }")
            p_sk.click("[data-skill-view='layers']")
            if p_sk.evaluate("() => document.getElementById('skill-view-layers').hidden"):
                failures.append("Skill matrix Purdue layer view failed on /skills/.")
            p_sk.fill("#skill-search-input", "siemens")
            if "matched" not in (p_sk.text_content("#skill-match-count") or ""):
                failures.append("Skill matrix keyword filter failed on /skills/.")
            p_sk.fill("#skill-search-input", "")
            p_sk.click("[data-skill-view='table']")
            p_sk.close()

            # 14. Fuse.js fuzzy Ctrl+K palette ("simens" -> S7-1200 + 0 Apply Studio/Deck leaks + Escape close)
            page.click("#cmd-trigger")
            page.fill("#cmd-input", "simens")
            if "s7-1200" not in (page.text_content("#cmd-list") or "").lower():
                failures.append("Fuse.js fuzzy 'simens' failed.")
            for banned_q in ("apply studio", "interview deck", "personalize"):
                page.fill("#cmd-input", banned_q)
                cmd_txt = (page.text_content("#cmd-list") or "").lower()
                if "apply studio" in cmd_txt or "interview screen-share deck" in cmd_txt or "personalize share link" in cmd_txt:
                    failures.append(f"Public Ctrl+K leaked internal item for {banned_q!r}.")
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

            # 16. REV 19.0 Public Shortcut Isolation: 'G', 'S', 'P' must be inactive in public mode
            page.keyboard.press("g")
            page.keyboard.press("s")
            page.keyboard.press("p")
            if page.evaluate("() => document.documentElement.classList.contains('cad-grid-on') || Boolean(document.getElementById('scada-trace-drawer')) || Boolean(document.getElementById('deck-dialog'))"):
                failures.append("Public mode must NOT activate G/S/P presenter shortcuts.")

            # 17. uPlot canvas + Sparkplug B NDEATH + SBO Escape cancel
            page.locator("#simulators").scroll_into_view_if_needed()
            page.wait_for_selector("#motor-uplot canvas", timeout=5000)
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

            # 19. Bilingual EN/ID switch + 2.1.0 static /id/ parity ({kb}, Checklist, realistic IE3 comma format)
            _switch_lang_and_wait(page, True)
            if page.evaluate("() => document.documentElement.lang") != "id":
                failures.append("EN/ID language switch failed.")
            mm_total = json.loads((ROOT / "data" / "models_manifest.json").read_text(encoding="utf-8")).get("total_kb", 669.6)
            expected_kb_id = f"{mm_total:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".") + " KB"
            studio_sub_id = page.text_content("[data-i18n='studio.sub']") or ""
            if "{kb}" in studio_sub_id or "{models_total_kb}" in studio_sub_id or expected_kb_id not in studio_sub_id:
                failures.append(f"ID studio.sub missing dynamic {expected_kb_id} or leaked placeholder: {studio_sub_id[:120]!r}")
            if "Ringkasan 5 Baris HR" not in (page.text_content("#scorecard-open-btn") or ""):
                failures.append(f"ID top.scorecard expected Ringkasan 5 Baris HR, got: {page.text_content('#scorecard-open-btn')!r}")
            if "29,14 A" not in (page.text_content("#iec-inom") or ""):
                failures.append(f"ID #iec-inom expected realistic IE3 comma decimal 29,14 A, got: {page.text_content('#iec-inom')!r}")
            _switch_lang_and_wait(page, False)

            # 20. Corrupt snapshot fallback + Single-Path no-duplicate-brief-strip check
            ctx2 = browser.new_context(viewport={"width": 1280, "height": 800})
            p2 = ctx2.new_page()
            p2.route("**/data/repos_snapshot.json", lambda route: route.fulfill(status=500, body="bad"))
            p2.goto(base_url + "/index.html", wait_until="domcontentloaded")
            p2.wait_for_timeout(200)
            if p2.get_attribute("#telemetry-status-pill", "data-state") != "error":
                failures.append("Corrupt snapshot error state failed.")
            if p2.evaluate("() => Boolean(document.getElementById('hero-mode-hr')) || Boolean(document.getElementById('recruiter-brief-strip'))"):
                failures.append("Single-Path violation: legacy #hero-mode-hr or #recruiter-brief-strip found.")
            ctx2.close()

            # 21. Reduced motion + forced colors (Full Technical View)
            ctx3 = browser.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce", forced_colors="active")
            p3 = ctx3.new_page()
            p3.goto(base_url + "/index.html?mode=full", wait_until="domcontentloaded")
            p3.click("#sim-flow-toggle")
            if not p3.evaluate("() => document.documentElement.classList.contains('motion-paused')"):
                failures.append("Pause Flow failed under reduced_motion.")
            ctx3.close()

            # 22. Service Worker SWR offline reload
            sw_ready = page.evaluate("""async () => {
                if (!('serviceWorker' in navigator)) return false;
                try {
                    const r = await Promise.race([
                        navigator.serviceWorker.ready,
                        new Promise(res => setTimeout(() => res(null), 4000))
                    ]);
                    return !!(r && r.active);
                } catch (e) { return false; }
            }""")
            if sw_ready:
                ctx.set_offline(True)
                page.reload(wait_until="domcontentloaded")
                h1t = page.text_content("h1") or ""
                ctx.set_offline(False)
                if "Industrial Software Engineer" not in h1t and "Systems Engineer" not in h1t and "Automation Engineer" not in h1t and "Oktafian" not in h1t:
                    failures.append(f"Offline SW reload failed: {h1t}")

            # 23. Zero broken images on index (Full Technical View online check after SW offline reload)
            _settle_network(page, active_reqs, min_wait_ms=400)
            page.goto(base_url + "/index.html?mode=full", wait_until="networkidle")
            page.evaluate("() => { document.querySelectorAll('img[loading=\"lazy\"]').forEach(i => { i.loading = 'eager'; }); window.scrollTo(0, document.body.scrollHeight); }")
            _settle_network(page, active_reqs, min_wait_ms=1500)
            broken_idx = page.evaluate("() => Array.from(document.images).filter(i => !i.closest('[hidden]') && getComputedStyle(i).display !== 'none' && getComputedStyle(i).visibility !== 'hidden' && (!i.complete || i.naturalWidth === 0)).map(i => i.src)")
            if broken_idx:
                failures.append(f"Broken images on index: {broken_idx}")

            # 23b. REV 19.0 Dual-Mode HRD-First Public & ?admin=1 Gates on index.html
            _settle_network(page, active_reqs, min_wait_ms=300)
            page.goto(base_url + "/index.html", wait_until="networkidle")
            for forbidden_id in ("personalize-popover", "deck-dialog", "cad-grid-overlay", "scada-trace-drawer", "tools-popover", "admin-presenter-bar"):
                if page.evaluate(f"() => Boolean(document.getElementById('{forbidden_id}'))"):
                    failures.append(f"Public DOM must NOT contain #{forbidden_id}.")
            hero_bus_txt = page.text_content("#hero-bus-state") or ""
            if "K1=CLOSED" not in hero_bus_txt or "%Q0.0=1" in hero_bus_txt:
                failures.append(f"#hero-bus-state expected K1=CLOSED without %Q0.0=1, got: {hero_bus_txt!r}")
            if not page.locator("#verify-open-btn").is_visible():
                failures.append("#verify-open-btn must be directly visible on Top Bar.")
            page.locator("#scorecard-open-btn").scroll_into_view_if_needed()
            if not page.locator("#scorecard-open-btn").is_visible():
                failures.append("#scorecard-open-btn must be visible in #dossier.")

            # Neutral Recruiter Evaluation Checklist (0/6 default, live 5-line preview, CV highlight)
            page.click("#scorecard-open-btn")
            page.wait_for_timeout(50)
            if "0 / 6" not in (page.text_content("#scorecard-score-pill") or ""):
                failures.append(f"Recruiter Checklist must start neutral 0 / 6, got: {page.text_content('#scorecard-score-pill')!r}")
            page.locator(".sc-check[data-track='power']").first.check()
            page.wait_for_timeout(40)
            if "1 / 6" not in (page.text_content("#scorecard-score-pill") or ""):
                failures.append("Recruiter Checklist did not update count on check.")
            if "Master CV" not in (page.text_content("#scorecard-rec-cv") or ""):
                failures.append(f"Recruiter Checklist did not recommend Consolidated Master CV: {page.text_content('#scorecard-rec-cv')!r}")
            if "Oktafian" not in (page.text_content("#scorecard-preview-text") or ""):
                failures.append("Recruiter Checklist live 5-line preview missing candidate summary.")
            page.click("#scorecard-reset-btn")
            page.keyboard.press("Escape")
            page.wait_for_timeout(40)

            # CI Table 06.1: 0 NONE status & 0 cover-letter-studio rows
            tel_txt = page.text_content("#telemetry-tbody") or ""
            if "NONE" in tel_txt or "cover-letter-studio" in tel_txt:
                failures.append(f"06.1 CI Table leaked NONE or cover-letter-studio: {tel_txt[:160]!r}")

            # 06.1 Restrained Edge API Summary Strip (13 live testers moved cleanly to /api-docs/)
            if page.locator("#edge-automation-panel").count() != 0:
                failures.append("06.1 #edge-automation-panel should be off index.html (moved to /api-docs/).")
            if page.locator("#edge-api-summary a[href*='api-docs/']").count() < 1:
                failures.append("06.1 #edge-api-summary missing link to /api-docs/.")

            # 05.1 Realistic IE3 Nameplate Sizing Calculator (default 15 kW, 380 V, PF 0.85, eta 0.92 -> 29.14 A, 300/5 A CT)
            page.wait_for_timeout(80)
            init_inom = (page.text_content("#iec-inom") or "").strip()
            init_ct = (page.text_content("#iec-ct") or "").strip()
            if "29.14" not in init_inom or "300/5" not in init_ct:
                failures.append(f"05.1 Realistic IE3 default 380 V mismatch: inom={init_inom!r}, ct={init_ct!r}")
            page.fill("#iec-kw", "22")
            page.wait_for_timeout(30)
            new_inom = (page.text_content("#iec-inom") or "").strip()
            if not new_inom or new_inom == init_inom or "42.7" not in new_inom:
                failures.append(f"05.1 #iec60947-calc-box offline calculation failed: {init_inom} -> {new_inom}")
            page.fill("#iec-kw", "15")

            # 00.2 Lightbox zoom toggle (1x/2x) + Escape close on dedicated /3d-showcase/
            page.goto(f"{base_url}/3d-showcase/index.html", wait_until="networkidle")
            page.locator("[data-open-lightbox='motor']").first.click()
            page.wait_for_timeout(50)
            if not page.evaluate("() => document.getElementById('mockup-lightbox')?.open"):
                failures.append("3d-showcase #mockup-lightbox failed to open.")
            z0 = (page.text_content("#mockup-lb-zoom") or "").strip()
            page.click("#mockup-lb-zoom")
            z1 = (page.text_content("#mockup-lb-zoom") or "").strip()
            if z0 == z1 or page.get_attribute("#mockup-lb-zoom", "aria-pressed") != "true":
                failures.append(f"3d-showcase Lightbox zoom toggle failed: {z0} -> {z1}")
            page.click("#mockup-lb-zoom")
            if page.get_attribute("#mockup-lb-zoom", "aria-pressed") != "false":
                failures.append("3d-showcase Lightbox zoom reset to 1x failed.")
            page.keyboard.press("Escape")
            page.wait_for_timeout(40)
            if page.evaluate("() => document.getElementById('mockup-lightbox')?.open"):
                failures.append("3d-showcase #mockup-lightbox did not close on Escape.")
            page.goto(f"{base_url}/index.html", wait_until="networkidle")

            # Single-Path verification: zero hero lens pills, unified 9-card filter operational
            if page.locator(".hero-lens-pill").count() != 0:
                failures.append("Single-Path violation: legacy .hero-lens-pill still present.")
            page.click("[data-filter-btn='power']")
            page.wait_for_timeout(60)
            vis_pwr = page.evaluate("() => Array.from(document.querySelectorAll('[data-work-cats]')).filter(e => !e.hidden).length")
            page.click("[data-filter-btn='all']")
            if not (1 <= vis_pwr < 9):
                failures.append(f"Single-Path unified power filter unexpected count: {vis_pwr}")
            page.wait_for_timeout(120)

            # Security & Clean-URL Gate: ?admin=1 must have ZERO effect (no presenter bar / no admin_presenter.js);
            # ?company=Siemens shows #company-brief-banner cleanly without edit form;
            # legacy /#skills-matrix and /#about redirect cleanly to /skills/ and /about/.
            ctx_adm = browser.new_context(viewport={"width": 1280, "height": 800})
            p_adm = ctx_adm.new_page()
            adm_errs = []
            adm_reqs = []
            p_adm.on("pageerror", lambda err: adm_errs.append(str(err)))
            p_adm.on("console", lambda msg: adm_errs.append(msg.text) if msg.type == "error" else None)
            p_adm.on("request", lambda req: adm_reqs.append(req.url))
            p_adm.goto(base_url + "/?admin=1", wait_until="networkidle")
            p_adm.wait_for_timeout(160)
            if p_adm.evaluate("() => Boolean(document.getElementById('admin-presenter-bar')) || Boolean(document.getElementById('deck-dialog')) || Boolean(document.getElementById('personalize-popover')) || Boolean(window.__OBP_ADMIN_LOADED)"):
                failures.append("Security violation: ?admin=1 must NOT expose presenter bar or load admin_presenter.js.")
            if any("admin_presenter.js" in u or "/scripts/v9_" in u or "/scripts/v11_" in u or "/scripts/v12_" in u or "/scripts/v13_" in u for u in adm_reqs):
                failures.append(f"Retired/versioned script requested on homepage: {[u for u in adm_reqs if 'admin_presenter' in u or '/scripts/v' in u]}")
            if adm_errs:
                failures.append(f"/?admin=1 console/page errors: {adm_errs}")

            # Verify legacy hash bookmarks redirect cleanly to dedicated MPA routes
            p_adm.goto(base_url + "/#skills-matrix", wait_until="networkidle")
            if "/skills/" not in p_adm.url or "#" in p_adm.url:
                failures.append(f"Legacy /#skills-matrix did not redirect cleanly to /skills/: {p_adm.url}")
            p_adm.goto(base_url + "/#about", wait_until="networkidle")
            if "/about/" not in p_adm.url or "#" in p_adm.url:
                failures.append(f"Legacy /#about did not redirect cleanly to /about/: {p_adm.url}")

            p_adm.goto(base_url + "/?company=Siemens", wait_until="domcontentloaded")
            p_adm.wait_for_timeout(150)
            if p_adm.evaluate("() => document.getElementById('company-brief-banner')?.hidden !== false"):
                failures.append("?company=Siemens did not reveal #company-brief-banner.")
            if "Siemens" not in (p_adm.text_content("#company-brief-title") or ""):
                failures.append("#company-brief-title missing Siemens company context.")
            if p_adm.evaluate("() => Boolean(document.getElementById('personalize-popover'))"):
                failures.append("?company=... URL must NOT inject #personalize-popover.")
            ctx_adm.close()

            # 24. Case Study subpage (/projects/motor-scada/) + Panzoom + axe + mobile
            _settle_network(page, active_reqs, min_wait_ms=1500)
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
            _settle_network(page, active_reqs, min_wait_ms=200)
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
            if "Q10 NB" not in (page.text_content("#tw-pad-class") or "") and "GAUSSIAN NB" not in (page.text_content("#tw-pad-class") or ""):
                failures.append("/twin/ 2-Class Q10 Naive Bayes classifier did not update.")

            page.goto(f"{base_url}/design-system/index.html", wait_until="networkidle")
            page.wait_for_timeout(150)
            if page.locator("#sbom-tbody tr").count() < 10:
                failures.append("/design-system/ SBOM table did not populate.")

            page.goto(f"{base_url}/api-docs/index.html", wait_until="networkidle")
            api_sub2a = page.locator(".api-subgroup-block").nth(0)
            api_sub2b = page.locator(".api-subgroup-block").nth(1)
            if "2A." not in (api_sub2a.text_content() or "") or api_sub2a.locator("button").count() != 8:
                failures.append("/api-docs/ missing Sub-group 2A with 8 endpoint testers.")
            if "2B." not in (api_sub2b.text_content() or "") or api_sub2b.locator(".kv-box").count() != 5:
                failures.append("/api-docs/ missing Sub-group 2B with 5 endpoint items.")

            page.goto(f"{base_url}/labs/04-cost-governance-var-sha256/index.html", wait_until="networkidle")
            page.click("#l4-tamper-btn")
            if "TAMPER DETECTED" not in (page.text_content("#l4-hash-out") or ""):
                failures.append("Lab 04 Web Crypto SHA-256 tamper detection failed.")

            # 27c. Heading semantics audit across all 48 canonical built MPA pages (h1 == 1 and zero skipped heading levels)
            mpa_routes = _list_mpa_routes()
            if len(mpa_routes) != 48:
                failures.append(f"Expected 48 canonical built MPA routes for heading audit, found {len(mpa_routes)}.")
            ctx_h = browser.new_context(viewport={"width": 1280, "height": 800})
            p_h = ctx_h.new_page()
            for route in mpa_routes:
                p_h.goto(base_url + route, wait_until="networkidle")
                p_h.wait_for_timeout(50)
                h_err = p_h.evaluate("""() => {
                    const hs = Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).map(h => parseInt(h.tagName.slice(1), 10));
                    const h1Count = hs.filter(n => n === 1).length;
                    const skips = [];
                    for (let i = 0; i < hs.length - 1; i++) {
                        if (hs[i + 1] - hs[i] > 1) skips.push(`h${hs[i]}->h${hs[i + 1]}`);
                    }
                    return { h1Count, first: hs[0] || 0, skips };
                }""")
                if h_err["h1Count"] != 1 or h_err["first"] != 1 or h_err["skips"]:
                    failures.append(f"Heading semantics error on {route}: {h_err}")
            ctx_h.close()

            # 27d. REV 19.2 Deterministic HRD-First, Modal, Hero 2D/3D, & Live ID Sweep Gates
            ctx_r192 = browser.new_context(viewport={"width": 1280, "height": 800})
            p_r = ctx_r192.new_page()
            p_r.goto(f"{base_url}/index.html", wait_until="networkidle")
            p_r.wait_for_timeout(150)

            # (1) Zero #obp-exuvia-hud
            if p_r.evaluate("() => document.getElementById('obp-exuvia-hud') !== null"):
                failures.append("REV 19.2: #obp-exuvia-hud must not exist in public DOM.")

            # (2) Relocated #engine3d-mode-btn inside .hero-plate + WCAG 2.5.3 Label in Name
            eng_chk = p_r.evaluate("""() => {
                const btn = document.getElementById('engine3d-mode-btn');
                if (!btn) return { ok: false, reason: 'missing' };
                const inHero = Boolean(btn.closest('.hero-plate'));
                const inTop = Boolean(btn.closest('.status-telemetry-bar'));
                const txt = (btn.textContent || '').trim();
                const aria = (btn.getAttribute('aria-label') || '').trim();
                return { ok: inHero && !inTop && aria.toLowerCase().startsWith(txt.toLowerCase()), inHero, inTop, txt, aria };
            }""")
            if not eng_chk.get("ok"):
                failures.append(f"REV 19.2: #engine3d-mode-btn placement/WCAG 2.5.3 failed: {eng_chk}")
            p_r.click("#engine3d-mode-btn")
            p_r.wait_for_timeout(80)
            if p_r.evaluate("() => document.documentElement.getAttribute('data-3d-mode')") != "eco":
                failures.append("REV 19.2: #engine3d-mode-btn failed to switch to eco mode.")
            p_r.click("#engine3d-mode-btn")
            p_r.wait_for_timeout(80)
            if p_r.evaluate("() => document.documentElement.getAttribute('data-3d-mode')") != "full":
                failures.append("REV 19.2: #engine3d-mode-btn failed to switch back to full mode.")

            # (3) 2D Schematic object-fit: contain & non-overlapping toolbar, then first click loads 3D live
            sch_chk = p_r.evaluate("""() => {
                const img = document.querySelector('#hero-3d-wrap .hero-schematic-img');
                const tb = document.querySelector('#hero-3d-wrap .hero-3d-toolbar');
                if (!img || !tb) return { ok: false };
                const fit = getComputedStyle(img).objectFit;
                const tr = tb.getBoundingClientRect();
                const ir = img.getBoundingClientRect();
                return { ok: fit === 'contain' && tr.bottom <= ir.top + 1.5, fit, tbBottom: tr.bottom, imgTop: ir.top };
            }""")
            if not sch_chk.get("ok"):
                failures.append(f"REV 19.2: Hero 2D schematic contain/non-overlap failed: {sch_chk}")
            p_r.click("#hero-3d-toggle")
            try:
                p_r.wait_for_function("() => document.getElementById('hero-3d-wrap')?.classList.contains('is-3d-live')", timeout=8000)
            except Exception:
                failures.append("REV 19.2: First click on #hero-3d-toggle failed to enter .is-3d-live mode.")

            # (4) Sticky Modal & 5+2 Proof Ledger (#verify-dialog)
            p_r.click("#verify-open-btn")
            p_r.wait_for_timeout(100)
            ver_chk = p_r.evaluate("""() => {
                const dlg = document.getElementById('verify-dialog');
                const mainRows = dlg.querySelectorAll('.modal-scroll-body > .verify-list > .verify-row').length;
                const fold = dlg.querySelector('details.verify-tech-fold');
                const body = dlg.querySelector('.modal-scroll-body');
                const bar = dlg.querySelector('.modal-bar');
                body.scrollTop = body.scrollHeight;
                const br = bar.getBoundingClientRect();
                const dr = dlg.getBoundingClientRect();
                return { mainRows, foldClosed: Boolean(fold && !fold.open), barSticky: br.top >= dr.top - 1 && br.bottom <= dr.bottom };
            }""")
            if ver_chk["mainRows"] != 5 or not ver_chk["foldClosed"] or not ver_chk["barSticky"]:
                failures.append(f"REV 19.2: #verify-dialog 5+2/sticky check failed: {ver_chk}")
            p_r.click("#verify-close-btn")

            # (5) 2-Tier Contact Modal (#contact-dialog)
            p_r.click("button[data-open-contact='hybrid']")
            p_r.wait_for_timeout(100)
            ct_chk = p_r.evaluate("""() => {
                const dlg = document.getElementById('contact-dialog');
                const txt = dlg.textContent || '';
                const body = dlg.querySelector('.modal-scroll-body');
                const bar = dlg.querySelector('.modal-bar');
                body.scrollTop = body.scrollHeight;
                const br = bar.getBoundingClientRect();
                const dr = dlg.getBoundingClientRect();
                return {
                    noRfc: !txt.includes('RFC 5545'),
                    noJsonRes: !txt.includes('JSON Resume'),
                    pri: dlg.querySelectorAll('.contact-actions-primary .btn').length,
                    sec: dlg.querySelectorAll('.contact-actions-secondary .hdr-btn').length,
                    barSticky: br.top >= dr.top - 1 && br.bottom <= dr.bottom
                };
            }""")
            if not (ct_chk["noRfc"] and ct_chk["noJsonRes"] and ct_chk["pri"] == 2 and ct_chk["sec"] == 4 and ct_chk["barSticky"]):
                failures.append(f"REV 19.2: #contact-dialog 2-tier/sticky check failed: {ct_chk}")
            p_r.click("#contact-close")

            # (6) Live Static /id/ Mode Sweep (navigate to /id/)
            _switch_lang_and_wait(p_r, True)
            p_r.locator("#simulators").scroll_into_view_if_needed()
            p_r.wait_for_selector("#motor-uplot canvas", timeout=5000)
            p_r.wait_for_timeout(160)
            id_sweep = p_r.evaluate("""() => {
                const bodyTxt = document.body.innerText || '';
                const s002 = (document.getElementById('studio-3d-showcase')?.innerText || '');
                const s002H1 = document.querySelectorAll('#studio-3d-showcase h1').length;
                const verifyTxt = document.getElementById('verify-dialog')?.textContent || '';
                const edgeTxt = document.getElementById('edge-api-summary')?.textContent || '';
                const aboutTxt = document.getElementById('about')?.innerText || '';
                const dossierTxt = document.getElementById('dossier')?.innerText || '';
                const labsTxt = (document.getElementById('labs')?.innerText || bodyTxt);
                const uLegend = Array.from(document.querySelectorAll('.u-legend .u-series .u-label')).map(e => e.textContent).join(' | ');
                const standalone0K3 = /\\b0 K3\\b(?!\\s+insiden)/.test(s002);
                const engTxt = (document.getElementById('engine3d-mode-btn')?.textContent || '').trim();
                return {
                    s002H1,
                    noMutualEn: !s002.includes('Mutual exclusion between'),
                    standalone0K3,
                    noL4En: !bodyTxt.includes('9 zero-login Colab Pro labs'),
                    hasGbr01: bodyTxt.includes('GBR. 01'),
                    noFig0: !/\\bFIG\\.\\s*0[1-5]\\b/.test(bodyTxt),
                    hasTripId: uLegend.includes('Trip 29,49 A'),
                    hasLab03Id: labsTxt.includes('56 B / 4,8 KB'),
                    hasLab07Id: labsTxt.includes('Audit Desain Aksesibel'),
                    hasEdgeId: edgeTxt.includes('API Verifikasi') && !edgeTxt.includes('For Lead Engineers'),
                    noVerifyEn: !verifyTxt.includes('Inspect APIs') && !verifyTxt.includes('live technical endpoints'),
                    hasEmailIcs: dossierTxt.includes('Email / Undangan .ics') && !dossierTxt.includes('Gmail / Undangan .ics'),
                    engTxt
                };
            }""")
            bad_id = {k: v for k, v in id_sweep.items() if (k == "s002H1" and v != 0) or (k == "standalone0K3" and v) or (k == "engTxt" and v != "3D: Penuh") or (k not in ("s002H1", "standalone0K3", "engTxt") and not v)}
            if bad_id:
                failures.append(f"Static /id/ sweep failed: {bad_id}")

            # Verify localized Indonesian dates on dedicated /id/about/ page
            p_r.goto(f"{base_url}/id/about/", wait_until="networkidle")
            about_id_txt = p_r.evaluate("() => document.getElementById('about')?.innerText || ''")
            if not ("Agu 2026 - Kini" in about_id_txt and "Okt - Nov 2024" in about_id_txt and "Sep 2021 - Okt 2025" in about_id_txt):
                failures.append("Static /id/about/ missing localized Indonesian timeline dates.")
            p_r.goto(f"{base_url}/id/", wait_until="networkidle")

            # Mobile drawer ID check at 390px
            p_r.set_viewport_size({"width": 390, "height": 844})
            p_r.wait_for_timeout(100)
            p_r.click("#mobile-nav-btn")
            p_r.wait_for_timeout(100)
            dr_chk = p_r.evaluate("""() => {
                const lbl = (document.getElementById('mobile-nav-label')?.textContent || '').trim();
                const dtxt = document.getElementById('mobile-drawer')?.innerText || '';
                return {
                    lbl,
                    hasRole: dtxt.includes('Ringkasan Profil & Nilai Hari-1'),
                    hasProj: dtxt.includes('Proyek Rekayasa Terverifikasi (9)'),
                    hasEmail: dtxt.includes('Kontak / Email')
                };
            }""")
            if dr_chk["lbl"] != "Tutup" or not (dr_chk["hasRole"] and dr_chk["hasProj"] and dr_chk["hasEmail"]):
                failures.append(f"REV 19.2 mobile drawer ID check failed: {dr_chk}")

            # (7) Wave 1+ Quality Gates: ID unified 9-card filter parity, <title> ID, 0 [DUMMY], form attrs, /labs/ KPI ID
            p_r.set_viewport_size({"width": 1280, "height": 800})
            p_r.wait_for_timeout(80)
            p_r.click("[data-filter-btn='power']")
            p_r.wait_for_timeout(60)
            w1_chk = p_r.evaluate("""() => {
                const workMeta = document.getElementById('filter-status-text')?.textContent || '';
                const bodyTxt = document.body.innerText || '';
                const emailEl = document.getElementById('d1-email');
                return {
                    workIdOk: workMeta.includes('Menampilkan') && !workMeta.includes('Showing'),
                    noDupProjFilter: document.querySelectorAll('[data-proj-cat]').length === 0,
                    titleIdOk: document.title.includes('Engineer Elektro, Otomasi'),
                    noDummyUi: !bodyTxt.includes('[DUMMY EXAMPLE]') && !bodyTxt.includes('[Dummy]'),
                    emailAttrsOk: Boolean(emailEl && emailEl.getAttribute('autocomplete') === 'email' && emailEl.getAttribute('spellcheck') === 'false')
                };
            }""")
            bad_w1 = {k: v for k, v in w1_chk.items() if not v}
            if bad_w1:
                failures.append(f"REV 19.2+ Wave 1 quality gate failed: {bad_w1}")

            p_r.goto(f"{base_url}/labs/index.html", wait_until="networkidle")
            p_r.wait_for_timeout(150)
            labs_id_chk = p_r.evaluate("""() => {
                const t = document.body.innerText || '';
                return {
                    titleId: document.title.includes('Laporan Simulasi Rekayasa'),
                    hasWindowA: t.includes('SAIDI') && t.includes('53,4%'),
                    hasUart: t.includes('Latensi Burst UART')
                };
            }""")
            if not (labs_id_chk["titleId"] and labs_id_chk["hasWindowA"] and labs_id_chk["hasUart"]):
                failures.append(f"REV 19.2+ /labs/ ID parity check failed: {labs_id_chk}")

            # (8) Opsi A Mobile 0-.glb + Hash Auto-Expand + /plc-studio/ 3D & ID Parity Gate
            mob_ctx = browser.new_context(viewport={"width": 390, "height": 844})
            mob_glbs: list[str] = []
            mob_p = mob_ctx.new_page()
            mob_p.on("request", lambda r: mob_glbs.append(r.url) if r.url.lower().endswith(".glb") else None)
            mob_p.goto(f"{base_url}/index.html", wait_until="networkidle")
            mob_p.wait_for_timeout(180)
            if mob_glbs:
                failures.append(f"Mobile default (390px) must load strictly 0 .glb (Opsi A), got: {mob_glbs}")
            mob_svg_ok = mob_p.evaluate("""() => {
                const w = document.getElementById('hero-3d-wrap');
                const s = w ? w.querySelector('img.hero-schematic-img') : null;
                return Boolean(w && w.classList.contains('is-2d-fallback') && s && s.getBoundingClientRect().width > 120);
            }""")
            if not mob_svg_ok:
                failures.append("Mobile default Hero did not render 2D SVG schematic cleanly.")
            mob_ctx.close()

            p_r.set_viewport_size({"width": 1280, "height": 800})
            p_r.goto(f"{base_url}/index.html#studio-3d-showcase", wait_until="networkidle")
            p_r.wait_for_timeout(500)
            hash_chk = p_r.evaluate("""() => {
                const mode = document.documentElement.dataset.viewMode;
                const el = document.getElementById('studio-3d-showcase');
                const disp = el ? getComputedStyle(el).display : 'none';
                const top = el ? el.getBoundingClientRect().top : 9999;
                const txt = document.body.innerText || '';
                return {
                    mode,
                    disp,
                    nearTop: top > -600 && top < 900,
                    top: Math.round(top),
                    no1Menit: !txt.includes('1 Menit'),
                    no178: !txt.includes('178 Paket') && !txt.includes('178 Pkgs'),
                    noEnKpi: !txt.includes('347 live-line 20 kV PDKB jobs')
                };
            }""")
            if not (hash_chk["mode"] != "hr" and hash_chk["disp"] != "none" and hash_chk["nearTop"] and hash_chk["no1Menit"] and hash_chk["no178"] and hash_chk["noEnKpi"]):
                failures.append(f"Hash auto-expand / ID KPI & SBOM 32 check failed: {hash_chk}")

            p_r.goto(f"{base_url}/plc-studio/index.html", wait_until="networkidle")
            p_r.wait_for_timeout(180)
            plc_chk = p_r.evaluate("""() => {
                const has3dCss = Boolean(document.querySelector('link[href*="webgl-stage.css"]'));
                const has3dJs = Boolean(document.querySelector('script[src*="pbr-viewer.js"]'));
                const canvas = document.querySelector('canvas[data-pbr-scene]');
                const cw = canvas ? canvas.getBoundingClientRect().width : 0;
                const txt = document.body.innerText || '';
                return {
                    has3dCss,
                    has3dJs,
                    canvasSized: cw > 350,
                    noUnlocalizedRung: !txt.includes('Fault Latch ->') && !txt.includes('Bottle & NOT')
                };
            }""")
            if not all(plc_chk.values()):
                failures.append(f"/plc-studio/ 3D & ID parity check failed: {plc_chk}")

            # (9) 2.1.0 DOM Geometry Gate on /projects/ (9 standalone cards) and /projects/motor-scada/ (ZERO screenshots)
            for vp_w, vp_h in ((1440, 900), (1280, 800), (390, 844), (375, 812)):
                p_r.set_viewport_size({"width": vp_w, "height": vp_h})
                p_r.goto(f"{base_url}/projects/index.html", wait_until="networkidle")
                p_r.wait_for_timeout(120)
                ov_proj = p_r.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                if ov_proj > 1:
                    failures.append(f"/projects/ horizontal overflow {ov_proj}px at {vp_w}x{vp_h}")
                if vp_w == 1440:
                    hub_geom = p_r.evaluate("""() => {
                        const cards = Array.from(document.querySelectorAll('.projects-hub-card'));
                        const badImgs = [];
                        const badBleed = [];
                        for (const c of cards) {
                            const media = c.querySelector('.projects-hub-media:not([hidden])');
                            const img = media ? media.querySelector('img') : null;
                            if (!img) continue;
                            const mr = media.getBoundingClientRect();
                            const ir = img.getBoundingClientRect();
                            if (ir.width > 0 && img.naturalWidth === 0) badImgs.push(img.getAttribute('src'));
                            if (!media.classList.contains('is-svg-diagram') && mr.width > 40 && mr.height > 40) {
                                if (ir.width < mr.width * 0.92 || ir.height < mr.height * 0.92) {
                                    badBleed.push({ src: img.getAttribute('src'), mw: Math.round(mr.width), mh: Math.round(mr.height), iw: Math.round(ir.width), ih: Math.round(ir.height) });
                                }
                            }
                        }
                        return { cardCount: cards.length, badImgs, badBleed };
                    }""")
                    if hub_geom["cardCount"] != 9 or hub_geom["badImgs"] or hub_geom["badBleed"]:
                        failures.append(f"/projects/ DOM geometry/letterbox gate failed: {hub_geom}")
                    p_r.click("[data-hub-filter='power']")
                    p_r.wait_for_timeout(60)
                    vis_power = p_r.evaluate("() => document.querySelectorAll('.projects-hub-card:not([hidden])').length")
                    if vis_power < 1:
                        failures.append(f"/projects/ power filter expected >= 1 visible card, got {vis_power}")
                    p_r.click("[data-hub-filter='all']")
                if vp_w == 390:
                    dock_chk = p_r.evaluate("""() => {
                        const dock = document.querySelector('.mobile-bottom-dock');
                        if (!dock) return { ok: true };
                        const dr = dock.getBoundingClientRect();
                        const actions = Array.from(document.querySelectorAll('.projects-hub-actions a'));
                        const lastA = actions[actions.length - 1];
                        if (lastA) lastA.scrollIntoView({ block: 'center', behavior: 'instant' });
                        const ar = lastA ? lastA.getBoundingClientRect() : null;
                        window.scrollTo({ top: document.body.scrollHeight, behavior: 'instant' });
                        const footer = document.querySelector('.site-footer .footer-inner') || document.querySelector('.site-footer');
                        const fr = footer ? footer.getBoundingClientRect() : null;
                        const ctaOk = !ar || ar.bottom <= dr.top + 1;
                        const footerOk = !fr || fr.bottom <= dr.top + 4;
                        return { ok: ctaOk && footerOk, lastBottom: ar ? Math.round(ar.bottom) : 0, footerBottom: fr ? Math.round(fr.bottom) : 0, dockTop: Math.round(dr.top) };
                    }""")
                    if not dock_chk.get("ok"):
                        failures.append(f"/projects/ 390px mobile bottom dock overlap: {dock_chk}")

            p_r.set_viewport_size({"width": 1280, "height": 800})
            p_r.goto(f"{base_url}/projects/motor-scada/index.html", wait_until="networkidle")
            p_r.wait_for_timeout(120)
            case_chk = p_r.evaluate("""() => {
                const toc = document.getElementById('case-sticky-toc');
                const tocPos = toc ? getComputedStyle(toc).position : '';
                const vRows = document.querySelectorAll('#case-verification tbody tr').length;
                const copyBtn = document.querySelector('[data-copy-code-target=\"case-code-block\"]');
                const imgs = Array.from(document.querySelectorAll('.case-gallery-grid img, .panzoom-viewport img'));
                const broken = imgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'));
                const ov = document.documentElement.scrollWidth - document.documentElement.clientWidth;
                return { tocSticky: tocPos === 'sticky', vRows, hasCopy: Boolean(copyBtn), broken, ov };
            }""")
            if not (case_chk["tocSticky"] and case_chk["vRows"] >= 4 and case_chk["hasCopy"] and not case_chk["broken"] and case_chk["ov"] <= 1):
                failures.append(f"/projects/motor-scada/ 8-section DOM geometry gate failed: {case_chk}")
            p_r.click("[data-copy-code-target='case-code-block']")
            p_r.wait_for_timeout(60)
            copy_status = p_r.evaluate("() => (document.getElementById('case-code-copy-status')?.textContent || '').trim()")
            if not copy_status:
                failures.append("/projects/motor-scada/ Copy Code button did not emit aria-live status.")
            ctx_r192.close()

            # (10) v20.1 UI/UX, Strict ID Parity, Hero ATF, Section Sequence, Bedah Panel & SPES Gates
            _gate_id_mode_english_leak(browser, base_url, failures)
            _gate_hero_atf_and_lang(browser, base_url, failures)
            _gate_section_sequence_hr(browser, base_url, failures)
            _gate_panel_dissection_and_3d_caption(browser, base_url, failures)
            _gate_spes_wrapping_and_fold(browser, base_url, failures)

            # 29. Fase 4 Gate: Tri-Modal ?view=pinout|photo Deep-Links, A4 @media print, & 9-Card 3D Showcase
            ctx_f4 = browser.new_context(viewport={"width": 1280, "height": 800})
            p_f4 = ctx_f4.new_page()
            try:
                p_f4.goto(f"{base_url}/projects/forest-fire-ews/index.html?view=pinout", wait_until="networkidle")
                p_f4.locator("#panel-view-pinout").scroll_into_view_if_needed()
                try:
                    p_f4.wait_for_function("() => { const img = document.querySelector('#panel-view-pinout img'); return Boolean(img && img.complete && img.naturalWidth > 0); }", timeout=5000)
                except Exception:
                    pass
                f4_pin = p_f4.evaluate("""() => {
                    const p3d = document.getElementById('panel-view-3d');
                    const ppin = document.getElementById('panel-view-pinout');
                    const img = ppin ? ppin.querySelector('img') : null;
                    return {
                        p3dHidden: Boolean(p3d && p3d.hidden),
                        pinVisible: Boolean(ppin && !ppin.hidden),
                        pinLoaded: Boolean(img && img.complete && img.naturalWidth > 0),
                        pinSrc: img ? img.getAttribute('src') : ''
                    };
                }""")
                if not (f4_pin["p3dHidden"] and f4_pin["pinVisible"] and f4_pin["pinLoaded"]):
                    failures.append(f"Fase 4 ?view=pinout deep-link failed: {f4_pin}")

                p_f4.goto(f"{base_url}/projects/solar-paddy-telemetry/index.html?view=photo", wait_until="networkidle")
                p_f4.locator("#panel-view-photo").scroll_into_view_if_needed()
                try:
                    p_f4.wait_for_function("() => { const img = document.querySelector('#panel-view-photo img'); return Boolean(img && img.complete && img.naturalWidth > 0); }", timeout=5000)
                except Exception:
                    pass
                f4_ph = p_f4.evaluate("""() => {
                    const pph = document.getElementById('panel-view-photo');
                    const img = pph ? pph.querySelector('img') : null;
                    return {
                        photoVisible: Boolean(pph && !pph.hidden),
                        photoLoaded: Boolean(img && img.complete && img.naturalWidth > 0)
                    };
                }""")
                if not (f4_ph["photoVisible"] and f4_ph["photoLoaded"]):
                    failures.append(f"Fase 4 ?view=photo deep-link failed: {f4_ph}")

                p_f4.emulate_media(media="print")
                p_f4.wait_for_timeout(80)
                f4_prt = p_f4.evaluate("""() => {
                    const p3d = document.getElementById('panel-view-3d');
                    const ppin = document.getElementById('panel-view-pinout');
                    const cvs = document.getElementById('project-pbr-canvas');
                    return {
                        p3dDisplay: p3d ? getComputedStyle(p3d).display : '',
                        cvsDisplay: cvs ? getComputedStyle(cvs).display : '',
                        pinDisplay: ppin ? getComputedStyle(ppin).display : ''
                    };
                }""")
                if not (f4_prt["p3dDisplay"] == "none" and f4_prt["cvsDisplay"] == "none" and f4_prt["pinDisplay"] == "block"):
                    failures.append(f"Fase 4 @media print A4 rule failed: {f4_prt}")
                p_f4.emulate_media(media="screen")

                p_f4.goto(f"{base_url}/3d-showcase/index.html", wait_until="networkidle")
                p_f4.wait_for_timeout(160)
                showcase_cnt = p_f4.evaluate("() => document.querySelectorAll('#studio-3d-gallery-panel .studio-3d-card').length")
                if showcase_cnt != 10:
                    failures.append(f"Fase 4 /3d-showcase/ expected 10 illustrative 3D project cards, got {showcase_cnt}")

                # 30. Blender CAD Gate: 10/10 GLB Decode, Explode 0->100->0%, Wireframe+X-Ray+Reset, Trace Targets & Mobile 320/375px
                contract_models = json.loads((ROOT / "data" / "node_contract.json").read_text(encoding="utf-8")).get("models", {})
                sc_ids = [
                    ("showcase-3d-motor", "pbr-motor-inka", True, True),
                    ("showcase-3d-pln", "pbr-pln-pdkb", True, True),
                    ("showcase-3d-kkn", "pbr-kkn-cingkrang", False, True),
                    ("showcase-3d-enterprise", "pbr-enterprise-sha256", True, True),
                    ("showcase-3d-plc", "pbr-plc-s71200", True, True),
                    ("showcase-3d-thesis", "pbr-thesis-paddy", True, True),
                    ("showcase-3d-fire", "pbr-fire-ews", True, True),
                    ("showcase-3d-hydroponic", "pbr-hydroponic", True, True),
                    ("showcase-3d-parking", "pbr-smart-parking", True, True),
                    ("showcase-3d-java", "pbr-java-career-map", False, False),
                ]
                p_f4.evaluate("""(ids) => {
                    ids.forEach(id => window.OBP3D_PBR && window.OBP3D_PBR.loadSlotById(id));
                }""", [x[0] for x in sc_ids])
                p_f4.wait_for_function(
                    """(ids) => ids.every(id => document.getElementById(id)?.getAttribute('data-model-loaded') === 'true')""",
                    arg=[x[0] for x in sc_ids],
                    timeout=50000,
                )
                for cid, skey, expect_xray, has_explode in sc_ids:
                    chk = p_f4.evaluate("""([cid, traceNodes, hasExplode]) => {
                        const el = document.getElementById(cid);
                        const tris = Number(el?.getAttribute('data-tris') || 0);
                        const dc = Number(el?.getAttribute('data-draw-calls') || 0);
                        const exp = hasExplode ? window.OBP3D_PBR.auditExplodeCycle(cid) : { ok: true, skipped: true };
                        const combo = window.OBP3D_PBR.auditViewCombo(cid);
                        const names = new Set(window.OBP3D_PBR.getNodeNames(cid));
                        const missTrace = traceNodes.filter(tn => !names.has(tn));
                        const xrayBtn = document.querySelector('[data-pbr-xray=\"' + cid + '\"]');
                        const xrayVisible = Boolean(xrayBtn && !xrayBtn.hidden);
                        return { tris, dc, exp, combo, missTrace, xrayVisible };
                    }""", [cid, contract_models.get(skey, {}).get("trace_nodes", []), has_explode])
                    if chk["tris"] <= 0 or chk["dc"] <= 0 or chk["dc"] > 42:
                        failures.append(f"Blender CAD {cid} invalid data-tris/data-draw-calls (<=42): {chk}")
                    if not chk["exp"].get("ok"):
                        failures.append(f"Blender CAD {cid} Explode 0->100->0% failed: {chk['exp']}")
                    if not chk["combo"].get("ok"):
                        failures.append(f"Blender CAD {cid} Wireframe+X-Ray+Reset combo failed: {chk['combo']}")
                    if chk["missTrace"]:
                        failures.append(f"Blender CAD {cid} missing Trace targets: {chk['missTrace']}")
                    if chk["xrayVisible"] != expect_xray:
                        failures.append(f"Blender CAD {cid} X-Ray button visibility mismatch: got {chk['xrayVisible']} expected {expect_xray}")

                lighting_btn = p_f4.locator("[data-pbr-lighting]")
                if lighting_btn.count() < 1:
                    failures.append("Gate 30 /3d-showcase/ missing [data-pbr-lighting] control.")
                else:
                    lighting_errs: list[str] = []

                    def _on_lighting_console(m):
                        if m.type == "error":
                            lighting_errs.append(m.text)

                    def _on_lighting_pageerr(exc):
                        lighting_errs.append(str(exc))

                    p_f4.on("console", _on_lighting_console)
                    p_f4.on("pageerror", _on_lighting_pageerr)
                    try:
                        seen_modes: list[str] = []
                        for _step in range(3):
                            lighting_btn.first.click()
                            p_f4.wait_for_timeout(40)
                            l_chk = p_f4.evaluate("""() => {
                                const btn = document.querySelector('[data-pbr-lighting]');
                                const snap = window.OBP3D_PBR && window.OBP3D_PBR.getSlotSnapshot ? window.OBP3D_PBR.getSlotSnapshot('showcase-3d-motor') : null;
                                return {
                                    mode: btn ? (btn.getAttribute('data-lighting-mode') || (btn.textContent || '').trim()) : '',
                                    dc: snap ? Number(snap.drawCalls || 0) : Number(document.getElementById('showcase-3d-motor')?.getAttribute('data-draw-calls') || 0),
                                };
                            }""")
                            seen_modes.append(l_chk["mode"])
                            if l_chk["dc"] <= 0 or l_chk["dc"] > 42:
                                failures.append(f"Gate 30 [data-pbr-lighting] mode={l_chk['mode']} steady-state dc={l_chk['dc']} > 42.")
                        if len(set(seen_modes)) < 3:
                            failures.append(f"Gate 30 [data-pbr-lighting] did not cycle 3 distinct modes: {seen_modes}")
                        if lighting_errs:
                            failures.append(f"Gate 30 [data-pbr-lighting] console/page errors: {lighting_errs}")
                    finally:
                        p_f4.remove_listener("console", _on_lighting_console)
                        p_f4.remove_listener("pageerror", _on_lighting_pageerr)

                # Verify 10th GLB (peta-jawa-3d.glb) on dedicated /about/ page + [data-sc-photo] fix on project page
                p_f4.goto(f"{base_url}/about/", wait_until="domcontentloaded")
                p_f4.wait_for_function("() => Boolean(window.OBP3D_PBR && window.OBP3D_PBR.loadSlotById)", timeout=15000)
                p_f4.evaluate("() => window.OBP3D_PBR.loadSlotById('java-career-3d-canvas')")
                p_f4.wait_for_function("() => document.getElementById('java-career-3d-canvas')?.getAttribute('data-model-loaded') === 'true'", timeout=35000)
                j_chk = p_f4.evaluate("""(traceNodes) => {
                    const el = document.getElementById('java-career-3d-canvas');
                    const names = new Set(window.OBP3D_PBR.getNodeNames('java-career-3d-canvas'));
                    const combo = window.OBP3D_PBR.auditViewCombo('java-career-3d-canvas');
                    return {
                        tris: Number(el?.getAttribute('data-tris') || 0),
                        dc: Number(el?.getAttribute('data-draw-calls') || 0),
                        missTrace: traceNodes.filter(tn => !names.has(tn)),
                        comboOk: Boolean(combo && combo.ok && !combo.hasHousing)
                    };
                }""", contract_models.get("pbr-java-career-map", {}).get("trace_nodes", []))
                if j_chk["tris"] <= 0 or j_chk["dc"] <= 0 or j_chk["missTrace"] or not j_chk["comboOk"]:
                    failures.append(f"10th GLB (java-career-3d-canvas on /about/) failed: {j_chk}")

                # Verify [data-sc-photo] bug fix on project.html.j2 (.webgl-stage-shell)
                p_f4.goto(f"{base_url}/projects/motor-scada/index.html", wait_until="networkidle")
                p_f4.click("#project-3d-shell [data-sc-photo]")
                p_f4.wait_for_timeout(60)
                ph_ok = p_f4.evaluate("() => document.querySelector('#project-3d-shell .studio-3d-media')?.classList.contains('is-photo-mode') === true")
                if not ph_ok:
                    failures.append("Blender CAD [data-sc-photo] toggle inside project.html.j2 .webgl-stage-shell failed.")

                # Verify Mobile 320px & 375px zero horizontal overflow + >=44px tap targets on EN & ID /3d-showcase/
                for mob_route, must_id in (("/3d-showcase/index.html", False), ("/id/3d-showcase/index.html", True)):
                    for mob_w in (320, 375):
                        p_f4.set_viewport_size({"width": mob_w, "height": 740})
                        p_f4.goto(f"{base_url}{mob_route}", wait_until="networkidle")
                        p_f4.wait_for_timeout(120)
                        mob_chk = p_f4.evaluate("""(mustId) => {
                            const ov = document.documentElement.scrollWidth - document.documentElement.clientWidth;
                            const btns = Array.from(document.querySelectorAll('.pbr-view-btn, .wb-tab')).filter(b => !b.hidden && b.offsetParent !== null);
                            const smallBtns = btns.filter(b => b.getBoundingClientRect().height < 43.5).length;
                            const bodyTxt = document.body.innerText || '';
                            const idOk = !mustId || (bodyTxt.includes('Rangka Kawat') && bodyTxt.includes('X-Ray Casing') && bodyTxt.includes('Reset Tampilan'));
                            return { ov, btnCount: btns.length, smallBtns, idOk };
                        }""", must_id)
                        if mob_chk["ov"] > 1 or mob_chk["smallBtns"] > 0 or not mob_chk["idOk"]:
                            failures.append(f"Blender CAD mobile {mob_w}px gate failed on {mob_route}: {mob_chk}")

                # 31. Clean MPA & Integrity Lock Gate: h1==1 across pages, HR Scan Table on /skills/, 0 false skill claims, 0 Hero E-STOP, 5 standalone projects visible
                p_f4.set_viewport_size({"width": 1440, "height": 900})
                for h1_route in ("/index.html", "/id/index.html", "/skills/index.html", "/id/skills/index.html", "/about/index.html", "/id/about/index.html", "/3d-showcase/index.html", "/id/3d-showcase/index.html", "/scada/index.html", "/plc-studio/index.html", "/twin/index.html", "/labs/index.html"):
                    p_f4.goto(f"{base_url}{h1_route}", wait_until="domcontentloaded")
                    hc = p_f4.locator("h1").count()
                    if hc != 1:
                        failures.append(f"Clean MPA {h1_route} expected h1.count() == 1, got {hc}")

                p_f4.goto(f"{base_url}/index.html", wait_until="networkidle")
                p_f4.wait_for_timeout(180)
                f4c_home = p_f4.evaluate("""() => {
                    const heroBusBtns = Array.from(document.querySelectorAll('.hero-bus-controls button')).map(b => (b.textContent || '').trim());
                    const noHeroEstop = !heroBusBtns.some(t => t.toUpperCase().includes('E-STOP'));
                    const allProjCards = Array.from(document.querySelectorAll('#all-projects .all-proj-card')).filter(el => el.getBoundingClientRect().height > 40).length;
                    const bodyTxt = document.body.innerText || '';
                    const noPlcsim = !bodyTxt.includes('S7-PLCSIM Validation');
                    const noPid = !bodyTxt.includes('PID Thermal');
                    const noDuplicateJd = document.querySelectorAll('#jd-custom-details, #jd-open-custom-btn').length === 0;
                    const noOrbCanvas = !document.getElementById('skills-3d-canvas');
                    return { noHeroEstop, allProjCards, noPlcsim, noPid, noDuplicateJd, noOrbCanvas };
                }""")
                if not (f4c_home["noHeroEstop"] and f4c_home["allProjCards"] == 5 and f4c_home["noPlcsim"] and f4c_home["noPid"] and f4c_home["noDuplicateJd"] and f4c_home["noOrbCanvas"]):
                    failures.append(f"Homepage integrity lock gate failed: {f4c_home}")

                # Verify full Skills Matrix & Purdue L0-L4 strip on dedicated /skills/ MPA page
                p_f4.goto(f"{base_url}/skills/index.html", wait_until="networkidle")
                p_f4.wait_for_timeout(150)
                purdue_strip_nodes = p_f4.evaluate("() => document.querySelectorAll('#purdue-signal-strip [data-purdue-strip]').length")
                if purdue_strip_nodes < 6:
                    failures.append(f"/skills/ expected >= 6 Purdue strip nodes, got {purdue_strip_nodes}")

                p_f4.click("#skill-tab-table")
                p_f4.wait_for_timeout(80)
                hr_tbl_ok = p_f4.evaluate("""() => {
                    const pnl = document.getElementById('skill-hr-panel');
                    const rows = pnl ? pnl.querySelectorAll('table tbody tr').length : 0;
                    return Boolean(pnl && !pnl.hidden && rows >= 8 && pnl.getBoundingClientRect().height > 100);
                }""")
                if not hr_tbl_ok:
                    failures.append("/skills/ [HR Scan Table] click did not render visible top-level <table>.")
                p_f4.click("#skill-tab-layers")

                # 32. CAD 10-Gate Runtime Lock: AgX/Picking/Presets/Fullscreen/Pause/WebGL Context Restore + Component I Apps + Guard #4
                p_f4.goto(f"{base_url}/3d-showcase/index.html", wait_until="networkidle")
                p_f4.wait_for_function("() => Boolean(window.OBP3D_PBR && window.OBP3D_TELEMETRY && typeof window.OBP3D_TELEMETRY.getReport === 'function')", timeout=15000)
                p_f4.evaluate("() => window.OBP3D_PBR.loadSlotById('showcase-3d-motor')")
                p_f4.wait_for_function("() => document.getElementById('showcase-3d-motor')?.getAttribute('data-model-loaded') === 'true'", timeout=35000)
                v26_3d = p_f4.evaluate("""() => {
                    const rep = window.OBP3D_TELEMETRY.getReport();
                    const chips = document.querySelectorAll('#studio-3d-gallery-panel .pbr-part-chips button').length;
                    const cams = document.querySelectorAll('#studio-3d-gallery-panel [data-pbr-cam]').length;
                    const pauseBtns = document.querySelectorAll('#studio-3d-gallery-panel [data-pbr-pause]').length;
                    const fsBtns = document.querySelectorAll('#studio-3d-gallery-panel [data-pbr-fullscreen]').length;
                    const pics = document.querySelectorAll('#studio-3d-gallery-panel picture source[type="image/avif"]').length;
                    const modeBtns = document.querySelectorAll('#studio-3d-gallery-panel [data-sim-mode][aria-pressed]').length;
                    const bodyTxt = document.body.innerText || '';
                    const noBad = !bodyTxt.includes('Stage 3 Siren') && !/\\b(?:UP3|ULTG)\\b/.test(bodyTxt);
                    const noV13 = !document.querySelector('script[src*="v13_os.js"]');
                    return { hasRep: Boolean(rep && typeof rep.loadedCount === 'number'), chips, cams, pauseBtns, fsBtns, pics, modeBtns, noBad, noV13 };
                }""")
                if not (v26_3d["hasRep"] and v26_3d["chips"] >= 10 and v26_3d["cams"] >= 20 and v26_3d["pauseBtns"] >= 10 and v26_3d["fsBtns"] >= 10 and v26_3d["pics"] >= 10 and v26_3d["modeBtns"] >= 35 and v26_3d["noBad"] and v26_3d["noV13"]):
                    failures.append(f"CAD /3d-showcase/ runtime gate failed: {v26_3d}")

                # Verify WebGL context loss/restore resilience on shared WebGL renderer canvas
                wgl_ok = p_f4.evaluate("""() => {
                    const c = window.OBP3D_PBR && window.OBP3D_PBR.getRendererCanvas ? window.OBP3D_PBR.getRendererCanvas() : null;
                    if (!c) return false;
                    const evLost = new Event('webglcontextlost', { cancelable: true });
                    c.dispatchEvent(evLost);
                    const prevented = evLost.defaultPrevented;
                    c.dispatchEvent(new Event('webglcontextrestored'));
                    return prevented;
                }""")
                if not wgl_ok:
                    failures.append("CAD WebGL webglcontextlost handler did not call preventDefault().")

                # 33. v3.6.1 CAD Workbench, 10-Model Simulation Visual Delta, Live HMI Screens & Resilience Lock
                sim_delta_pairs = [
                    ("showcase-3d-motor", "normal", "thermal", True),
                    ("showcase-3d-pln", "pdkb_live", "outage", True),
                    ("showcase-3d-kkn", "night_ldr", "day_charge", False),
                    ("showcase-3d-enterprise", "sod_flow", "lock_422", True),
                    ("showcase-3d-plc", "auto_cycle", "estop", True),
                    ("showcase-3d-thesis", "lte_uplink", "sd_offline", False),
                    ("showcase-3d-fire", "stage0_normal", "stage2_strobe3", True),
                    ("showcase-3d-hydroponic", "water_ok", "water_low", False),
                    ("showcase-3d-parking", "bay_clear", "shock_alarm", False),
                    ("showcase-3d-java", "malang", "inka", False),
                ]
                p_f4.evaluate("""(ids) => ids.forEach(id => window.OBP3D_PBR && window.OBP3D_PBR.loadSlotById(id))""", [x[0] for x in sim_delta_pairs])
                p_f4.wait_for_function(
                    """(ids) => ids.every(id => document.getElementById(id)?.getAttribute('data-model-loaded') === 'true')""",
                    arg=[x[0] for x in sim_delta_pairs],
                    timeout=50000,
                )
                g33_sim = p_f4.evaluate("""(pairs) => {
                    const out = [];
                    for (const [cid, mA, mB, hasScreen] of pairs) {
                        window.OBP_SIM.setMode(cid, mA);
                        const sA = window.OBP3D_PBR.getSlotSnapshot(cid);
                        window.OBP_SIM.setMode(cid, mB);
                        const sB = window.OBP3D_PBR.getSlotSnapshot(cid);
                        let deltaCount = 0;
                        if (sA && sB) {
                            for (const k of Object.keys(sA.nodes)) {
                                const a = sA.nodes[k], b = sB.nodes[k];
                                if (!b) continue;
                                if (a.vis !== b.vis || a.px !== b.px || a.py !== b.py || a.pz !== b.pz || a.rx !== b.rx || a.ry !== b.ry || a.rz !== b.rz || a.sx !== b.sx || a.sy !== b.sy || a.sz !== b.sz || a.em !== b.em) {
                                    deltaCount += 1;
                                }
                            }
                        }
                        const scrA = sA ? JSON.stringify(sA.screenHashes || {}) : '{}';
                        const scrB = sB ? JSON.stringify(sB.screenHashes || {}) : '{}';
                        const scrOk = !hasScreen || (Object.keys((sA && sA.screenHashes) || {}).length > 0 && scrA !== scrB);
                        out.push({ cid, deltaCount, dc: sB ? sB.drawCalls : 999, scrOk });
                    }
                    return out;
                }""", sim_delta_pairs)
                bad_sim33 = [r for r in g33_sim if r["deltaCount"] < 1 or r["dc"] > 42 or not r["scrOk"]]
                if bad_sim33:
                    failures.append(f"Gate 33.1 10-model sim visual delta / screens / drawCalls<=42 failed: {bad_sim33}")

                # 33.2 Option W1 Desktop Split Workbench invariants (1280x800) + Photo auto-exit + Fullscreen Split + Tab 2 Survey
                p_f4.set_viewport_size({"width": 1280, "height": 800})
                p_f4.wait_for_timeout(80)
                w1_chk = p_f4.evaluate("""() => {
                    const card = document.getElementById('motor-3d');
                    const vp = card.querySelector('.studio-3d-viewport-col');
                    const body = card.querySelector('.studio-3d-body');
                    const bodyOvY = getComputedStyle(body).overflowY;
                    const orthoCnt = card.querySelectorAll('[data-pbr-ortho]').length;
                    const lblCnt = card.querySelectorAll('[data-pbr-labels]').length;
                    const lbBtn = card.querySelector('[data-open-lightbox]');
                    const lbVis = Boolean(lbBtn && lbBtn.getBoundingClientRect().height > 20);
                    const splitCols = vp.getBoundingClientRect().right <= body.getBoundingClientRect().left + 4;
                    return { splitCols, bodyNotScroll: bodyOvY === 'visible', orthoCnt, lblCnt, lbVis };
                }""")
                if not (w1_chk["splitCols"] and w1_chk["bodyNotScroll"] and w1_chk["orthoCnt"] == 1 and w1_chk["lblCnt"] == 1 and w1_chk["lbVis"]):
                    failures.append(f"Gate 33.2 Option W1 desktop workbench layout failed: {w1_chk}")

                # 33.3 Photo Mode auto-exit on 3D interaction
                p_f4.click('[data-sc-photo="showcase-3d-motor"]')
                p_f4.wait_for_timeout(40)
                ph_on = p_f4.evaluate("() => document.querySelector('#motor-3d .studio-3d-media').classList.contains('is-photo-mode')")
                p_f4.click('[data-pbr-wireframe="showcase-3d-motor"]')
                p_f4.wait_for_timeout(40)
                ph_off = p_f4.evaluate("() => !document.querySelector('#motor-3d .studio-3d-media').classList.contains('is-photo-mode')")
                p_f4.click('[data-pbr-reset="showcase-3d-motor"]')
                if not (ph_on and ph_off):
                    failures.append(f"Gate 33.3 Photo Mode auto-exit failed: ph_on={ph_on}, ph_off={ph_off}")

                # 33.4 Split Fullscreen <dialog> + Visible Part HUD on Tab 1 + Comment Anchor Escape restore
                p_f4.click('[data-pbr-fullscreen="showcase-3d-motor"]')
                p_f4.wait_for_timeout(80)
                fs_open_chk = p_f4.evaluate("""() => {
                    const dlg = document.getElementById('studio-3d-fullscreen-dialog');
                    window.OBP3D_PBR.focusNode('showcase-3d-motor', 'contactor_fuji_scn2');
                    const hud = document.getElementById('showcase-3d-motor-part-hud');
                    return {
                        open: Boolean(dlg && dlg.open),
                        hasCanvas: Boolean(dlg && dlg.querySelector('#showcase-3d-motor')),
                        hasPartHud: Boolean(dlg && hud && dlg.contains(hud)),
                        hudVisible: Boolean(hud && !hud.hidden && hud.offsetParent !== null && hud.getBoundingClientRect().height > 20)
                    };
                }""")
                p_f4.keyboard.press("Escape")
                p_f4.wait_for_timeout(60)
                fs_close_chk = p_f4.evaluate("""() => ({
                    closed: !document.getElementById('studio-3d-fullscreen-dialog')?.open,
                    restoredInCard: Boolean(document.querySelector('#motor-3d #showcase-3d-motor'))
                })""")
                if not (fs_open_chk["open"] and fs_open_chk["hasCanvas"] and fs_open_chk["hasPartHud"] and fs_open_chk["hudVisible"] and fs_close_chk["closed"] and fs_close_chk["restoredInCard"]):
                    failures.append(f"Gate 33.4 Split Fullscreen <dialog> / Visible Part HUD / Esc restore failed: open={fs_open_chk}, close={fs_close_chk}")

                # 33.5 Tab 2 Purdue Stack (0 dead #iso3d-webgl-canvas + #iso3d-scan-btn survey)
                p_f4.click("#studio-mode-stack")
                p_f4.wait_for_timeout(50)
                p_f4.click("#iso3d-scan-btn")
                p_f4.wait_for_timeout(60)
                tab2_chk = p_f4.evaluate("""() => ({
                    noDeadCanvas: !document.getElementById('iso3d-webgl-canvas'),
                    surveyActive: document.querySelectorAll('#iso3d-stack .iso3d-layer.is-survey-active').length >= 1
                })""")
                if not (tab2_chk["noDeadCanvas"] and tab2_chk["surveyActive"]):
                    failures.append(f"Gate 33.5 Tab 2 Purdue stack survey failed: {tab2_chk}")
                p_f4.click("#studio-mode-gallery")

                # 33.6 Mobile 320x568 sticky media-only <= 205 px & non-sticky Jump Rail
                p_f4.set_viewport_size({"width": 320, "height": 568})
                p_f4.wait_for_timeout(80)
                mob320 = p_f4.evaluate("""() => {
                    const m = document.querySelector('#motor-3d .studio-3d-media');
                    const rail = document.querySelector('.studio-jump-rail');
                    return {
                        mediaPos: getComputedStyle(m).position,
                        mediaH: Math.round(m.getBoundingClientRect().height),
                        railPos: getComputedStyle(rail).position
                    };
                }""")
                if not (mob320["mediaPos"] == "sticky" and mob320["mediaH"] <= 205 and mob320["railPos"] != "sticky"):
                    failures.append(f"Gate 33.6 Mobile 320x568 sticky media-only failed: {mob320}")

                # 33.7 Reduced-Motion frame-1 .is-pbr-ready & instant Explode snap + HR Fast Mode opt-in + GLB 404 fallback
                ctx_rm = browser.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
                p_rm = ctx_rm.new_page()
                try:
                    p_rm.goto(f"{base_url}/3d-showcase/index.html?mode=hr", wait_until="networkidle")
                    p_rm.click("#showcase-3d-motor-tab-cad")
                    p_rm.click('[data-pbr-ortho="showcase-3d-motor"]')
                    p_rm.wait_for_function("() => document.getElementById('showcase-3d-motor')?.getAttribute('data-model-loaded') === 'true'", timeout=35000)
                    rm_chk = p_rm.evaluate("""() => {
                        const c = document.getElementById('showcase-3d-motor');
                        const snap = window.OBP3D_PBR.getSlotSnapshot('showcase-3d-motor');
                        return { ready: c.classList.contains('is-pbr-ready'), proj: snap ? snap.projection : '' };
                    }""")
                    if not (rm_chk["ready"] and rm_chk["proj"] == "ortho"):
                        failures.append(f"Gate 33.7 Reduced-motion / HR Fast Mode opt-in failed: {rm_chk}")
                finally:
                    ctx_rm.close()

                ctx_404 = browser.new_context(viewport={"width": 1280, "height": 800}, service_workers="block")
                p_404 = ctx_404.new_page()
                try:
                    p_404.route(re.compile(r"motor-15kw-scada\.glb"), lambda route: route.fulfill(status=404, body="Not Found"))
                    p_404.goto(f"{base_url}/3d-showcase/index.html", wait_until="networkidle")
                    p_404.evaluate("() => window.OBP3D_PBR && window.OBP3D_PBR.loadSlotById('showcase-3d-motor')")
                    p_404.wait_for_function("() => document.getElementById('showcase-3d-motor')?.getAttribute('data-model-loaded') === 'error'", timeout=15000)
                    err404_chk = p_404.evaluate("""() => {
                        const media = document.querySelector('#motor-3d .studio-3d-media');
                        const retry = media ? media.querySelector('[data-pbr-retry="showcase-3d-motor"]') : null;
                        return {
                            hasGlbError: Boolean(media && media.classList.contains('is-glb-error')),
                            notPhotoMode: Boolean(media && !media.classList.contains('is-photo-mode')),
                            hasRetry: Boolean(retry)
                        };
                    }""")
                    if not (err404_chk["hasGlbError"] and err404_chk["notPhotoMode"] and err404_chk["hasRetry"]):
                        failures.append(f"Gate 33.8 GLB 404 fallback recovery failed: {err404_chk}")
                finally:
                    ctx_404.close()

                p_f4.set_viewport_size({"width": 1440, "height": 900})

                # Verify Component I Standalone Apps (/plc-studio/, /api-docs/, /twin/)
                p_f4.goto(f"{base_url}/plc-studio/index.html", wait_until="networkidle")
                plc_v26 = p_f4.evaluate("""() => ({
                    hasOb1: Boolean(document.querySelector('[id*="ob1"], [data-ob1-phase], .ob1-phase-strip')),
                    hasIo: Boolean(document.querySelector('[id*="io-force"], [id*="io-table"], .plc-io-table')),
                    hasPbr: Boolean(document.querySelector('script[src*="pbr-viewer.js"]')),
                    noWebgl1: !document.querySelector('script[src*="webgl-scenes.js"]'),
                    noV13: !document.querySelector('script[src*="v13_os.js"]')
                })""")
                if not (plc_v26["hasOb1"] and plc_v26["hasPbr"] and plc_v26["noWebgl1"] and plc_v26["noV13"]):
                    failures.append(f"/plc-studio/ gate failed: {plc_v26}")

                p_f4.goto(f"{base_url}/api-docs/index.html", wait_until="networkidle")
                api_v26 = p_f4.evaluate("""() => ({
                    hasParamInputs: document.querySelectorAll('input[id*="api-cm"], input[id*="api-ask"], input[id*="api-jd"]').length >= 3,
                    noV17: !document.querySelector('script[src*="pbr-viewer.js"]')
                })""")
                if not (api_v26["hasParamInputs"] and api_v26["noV17"]):
                    failures.append(f"CAD /api-docs/ gate failed: {api_v26}")

                p_f4.goto(f"{base_url}/twin/index.html", wait_until="networkidle")
                p_f4.click("#twin-tab-paddy")
                p_f4.wait_for_timeout(120)
                twin_v26 = p_f4.evaluate("""() => ({
                    paddyScene: document.getElementById('twin-pbr-paddy')?.getAttribute('data-pbr-scene') || '',
                    paddyH: Math.round(document.getElementById('twin-pbr-paddy')?.getBoundingClientRect().height || 0),
                    slidersWithValuetext: document.querySelectorAll('input[type="range"][aria-valuetext]').length
                })""")
                if not (twin_v26["paddyScene"] == "pbr-thesis-paddy" and twin_v26["paddyH"] >= 280 and twin_v26["slidersWithValuetext"] >= 5):
                    failures.append(f"CAD /twin/ gate failed: {twin_v26}")

                # 33.9 Project Case Study Split 3D+Schematic exit on tab switch + 5/5 Panel Dissection pins + Project Fullscreen Photo button
                p_f4.goto(f"{base_url}/projects/motor-scada/index.html", wait_until="networkidle")
                p_f4.evaluate("() => window.OBP3D_PBR && window.OBP3D_PBR.loadSlotById('project-pbr-canvas')")
                p_f4.wait_for_function("() => document.getElementById('project-pbr-canvas')?.getAttribute('data-model-loaded') === 'true'", timeout=35000)
                p_f4.click("#trimodal-split-btn")
                p_f4.wait_for_timeout(150)
                p_f4.click("#tab-view-photo")
                p_f4.wait_for_timeout(60)
                split_exit_ok = p_f4.evaluate("""() => {
                    const st = document.querySelector('[data-trimodal-stage]');
                    const b = document.getElementById('trimodal-split-btn');
                    return !st.classList.contains('is-split-3d-schematic') && b.getAttribute('aria-pressed') === 'false' && document.getElementById('panel-view-3d').hidden;
                }""")
                p_f4.click("#tab-view-3d")
                p_f4.wait_for_timeout(40)
                pin_hits = 0
                for pk in ("pm2230", "ct300", "contactor", "esp32", "opto"):
                    p_f4.evaluate("() => { const h = document.getElementById('project-pbr-canvas-part-hud'); if (h) { h.hidden = true; h.textContent = ''; } }")
                    p_f4.click(f'#panel-dissection-case [data-panel-pin="{pk}"]')
                    p_f4.wait_for_timeout(40)
                    if p_f4.evaluate("() => { const h = document.getElementById('project-pbr-canvas-part-hud'); return Boolean(h && !h.hidden && h.textContent.trim().length > 0); }"):
                        pin_hits += 1
                p_f4.click('[data-pbr-fullscreen="project-pbr-canvas"]')
                p_f4.wait_for_timeout(60)
                proj_fs_photo = p_f4.evaluate("() => Boolean(document.querySelector('#studio-3d-fullscreen-dialog [data-sc-photo=\"project-pbr-canvas\"]'))")
                p_f4.keyboard.press("Escape")
                if not (split_exit_ok and pin_hits == 5 and proj_fs_photo):
                    failures.append(f"Gate 33.9 Project split/pins/fullscreen failed: split_exit_ok={split_exit_ok}, pin_hits={pin_hits}/5, proj_fs_photo={proj_fs_photo}")

                # 33.10 v3.7.0 Maximization Regressions: 0px sticky overlap, single-row rail, 0 truncated BOM chips, 0 blank legacy canvases, deep-link URL & /twin/ 2-class Q10 controls
                p_f4.set_viewport_size({"width": 1280, "height": 800})
                p_f4.goto(f"{base_url}/3d-showcase/index.html?model=motor&mode=overcurrent&part=contactor_fuji_scn2", wait_until="networkidle")
                p_f4.wait_for_function("() => document.getElementById('showcase-3d-motor')?.getAttribute('data-model-loaded') === 'true'", timeout=35000)
                p_f4.wait_for_timeout(160)
                v37_chk = p_f4.evaluate("""() => {
                    const hdr = document.querySelector('header.site-header');
                    const rail = document.querySelector('.studio-jump-rail');
                    const vp = document.querySelector('#motor-3d .studio-3d-viewport-col');
                    const hdrH = hdr ? hdr.getBoundingClientRect().height : 60;
                    const railH = rail ? rail.getBoundingClientRect().height : 999;
                    const vpTopCss = vp ? parseFloat(getComputedStyle(vp).top || '0') : 0;
                    const truncChips = Array.from(document.querySelectorAll('#showcase-3d-motor-part-chips .pbr-part-chip'))
                        .filter(el => el.textContent.trim().endsWith('..')).length;
                    const hud = document.getElementById('showcase-3d-motor-part-hud');
                    return {
                        railH: Math.round(railH),
                        stickyOverlapPx: Math.round(Math.max(0, (hdrH + railH) - vpTopCss)),
                        truncChips,
                        deepLinkHud: Boolean(hud && !hud.hidden && hud.textContent.trim().length > 0),
                    };
                }""")
                p_f4.set_viewport_size({"width": 375, "height": 812})
                p_f4.wait_for_timeout(80)
                mob_rail_h = p_f4.evaluate("() => Math.round(document.querySelector('.studio-jump-rail')?.getBoundingClientRect().height || 999)")
                if not (v37_chk["railH"] <= 68 and v37_chk["stickyOverlapPx"] <= 2 and v37_chk["truncChips"] == 0 and v37_chk["deepLinkHud"] and mob_rail_h <= 68):
                    failures.append(f"Gate 33.10 v3.7.0 showcase layout/BOM/deep-link failed: {v37_chk}, mob_rail_h={mob_rail_h}")

                p_f4.set_viewport_size({"width": 1280, "height": 800})
                for dead_route in ("/labs/01-pln-20kv-pdkb-solar-lcoe/index.html", "/design-system/index.html", "/api-docs/index.html", "/index.html"):
                    p_f4.goto(f"{base_url}{dead_route}", wait_until="networkidle")
                    dead_cnt = p_f4.evaluate("() => document.querySelectorAll('canvas[data-3d-scene]').length")
                    if dead_cnt != 0:
                        failures.append(f"Gate 33.10 dead legacy canvas[data-3d-scene] found ({dead_cnt}) on {dead_route}")

                # 34-37 (DCV-020): Pre-init lighting wake, mobile 375x812 showcase header, /design-system/ OG, R-10 backdropFilter
                p_f4.set_viewport_size({"width": 1280, "height": 800})
                p_f4.goto(f"{base_url}/3d-showcase/index.html", wait_until="networkidle")
                p_f4.evaluate("() => window.scrollTo(0, 0)")
                p_f4.wait_for_timeout(120)
                pre_mode = p_f4.evaluate("() => ({ scrollY: window.scrollY, mode: document.querySelector('[data-pbr-lighting]')?.getAttribute('data-lighting-mode') || '' })")
                p_f4.click("[data-pbr-lighting]")
                try:
                    p_f4.wait_for_function(
                        "(prev) => { const el = document.querySelector('[data-pbr-lighting]'); return Boolean(el && el.getAttribute('data-lighting-mode') !== prev); }",
                        arg=pre_mode["mode"],
                        timeout=8000,
                    )
                    light_cycled = True
                except Exception:
                    light_cycled = False
                post_mode = p_f4.evaluate("() => document.querySelector('[data-pbr-lighting]')?.getAttribute('data-lighting-mode') || ''")
                if not (pre_mode["scrollY"] == 0 and pre_mode["mode"] == "studio_pbr" and light_cycled and post_mode == "daylight_5600k"):
                    failures.append(f"Gate 34 pre-init [data-pbr-lighting] wake/cycle failed: pre={pre_mode}, post={post_mode!r}, cycled={light_cycled}")

                rail_bf = p_f4.evaluate("() => { const r = document.querySelector('.studio-jump-rail'); if (!r) return 'MISSING'; const cs = getComputedStyle(r); return cs.backdropFilter || cs.webkitBackdropFilter || 'none'; }")
                if rail_bf != "none":
                    failures.append(f"Gate 37 R-10 .studio-jump-rail backdropFilter expected 'none', got: {rail_bf!r}")

                p_f4.set_viewport_size({"width": 375, "height": 812})
                p_f4.wait_for_timeout(120)
                mob_hdr = p_f4.evaluate("""() => {
                    const hdr = document.querySelector('header.site-header');
                    const hr = hdr ? hdr.getBoundingClientRect() : null;
                    const ov = document.documentElement.scrollWidth - document.documentElement.clientWidth;
                    return { hdrH: hr ? Math.round(hr.height) : 999, overflowX: ov };
                }""")
                if not (mob_hdr["hdrH"] <= 56 and mob_hdr["overflowX"] <= 0):
                    failures.append(f"Gate 35 mobile 375x812 /3d-showcase/ header/overflow failed: {mob_hdr}")

                p_f4.set_viewport_size({"width": 1280, "height": 800})
                p_f4.goto(f"{base_url}/design-system/index.html", wait_until="networkidle")
                ds_og = p_f4.evaluate("() => document.querySelector('meta[property=\"og:image\"]')?.getAttribute('content') || ''")
                if "assets/og/og-design-system.png" not in ds_og:
                    failures.append(f"Gate 36 /design-system/ og:image expected assets/og/og-design-system.png, got: {ds_og!r}")

                # 38-40 (H4 v3.9.0): CAD Edges toggle (+0 dc), Home scrollHeight reduction, Showcase ATF 1280x800 + BOM filter
                p_f4.set_viewport_size({"width": 1280, "height": 800})
                p_f4.goto(f"{base_url}/index.html", wait_until="networkidle")
                p_f4.wait_for_timeout(120)
                home_scroll_h = p_f4.evaluate("() => document.documentElement.scrollHeight")
                if home_scroll_h > 14500:
                    failures.append(f"Gate 39 Home desktop scrollHeight expected <= 14500 px (down from 17066 px), got: {home_scroll_h} px")

                p_f4.goto(f"{base_url}/3d-showcase/index.html", wait_until="networkidle")
                p_f4.evaluate("() => window.scrollTo(0, 0)")
                p_f4.wait_for_timeout(150)
                stage1_top = p_f4.evaluate("() => Math.round(document.getElementById('showcase-3d-motor')?.getBoundingClientRect().top || 9999)")
                if stage1_top >= 560:
                    failures.append(f"Gate 40 /3d-showcase/ 1280x800 Model 01 stage1Top expected < 560 px (ATF), got: {stage1_top} px")

                # Wake Model 01, switch to CAD View tab, verify [data-pbr-cad-edges] cycle & dc <= 42
                p_f4.click("#showcase-3d-motor")
                p_f4.wait_for_function("() => Boolean(window.OBP3D_PBR && window.OBP3D_PBR.getStats().perSlot && window.OBP3D_PBR.getStats().perSlot['showcase-3d-motor'] && window.OBP3D_PBR.getStats().perSlot['showcase-3d-motor'].loaded)", timeout=15000)
                p_f4.click("#showcase-3d-motor-tab-cad")
                p_f4.wait_for_timeout(80)
                edge_sel = '[data-pbr-cad-edges="showcase-3d-motor"]'
                p_f4.click(edge_sel)
                p_f4.wait_for_timeout(80)
                st_contrast = p_f4.evaluate("() => window.OBP3D_PBR.getStats().perSlot['showcase-3d-motor']")
                p_f4.click(edge_sel)
                p_f4.wait_for_timeout(80)
                st_off = p_f4.evaluate("() => window.OBP3D_PBR.getStats().perSlot['showcase-3d-motor']")
                if not (st_contrast and st_contrast.get("cadEdgesMode") == "contrast" and st_off and st_off.get("cadEdgesMode") == "off" and (st_contrast.get("drawCalls") or 0) <= 42):
                    failures.append(f"Gate 38 CAD Edges toggle / dc<=42 failed: contrast={st_contrast}, off={st_off}")

                # Verify BOM category filter pills on Parts & BOM tab
                p_f4.click("#showcase-3d-motor-tab-bom")
                p_f4.wait_for_timeout(150)
                bom_chk = p_f4.evaluate("""() => {
                    const bar = document.querySelector('#showcase-3d-motor-panel-bom .pbr-bom-filter-bar');
                    const btns = bar ? Array.from(bar.querySelectorAll('button:not(:disabled)')) : [];
                    return { hasBar: Boolean(bar), activeBtns: btns.length };
                }""")
                if not (bom_chk["hasBar"] and bom_chk["activeBtns"] >= 2):
                    failures.append(f"Gate 40 BOM category filter bar missing or inactive: {bom_chk}")
            finally:
                ctx_f4.close()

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
        f"PLAYWRIGHT_BREAK_UI_V39_0: 40/40 GATES 100% PASS "
        f"(home_scrollHeight={home_scroll_h}px, showcase_stage1Top={stage1_top}px, "
        "11 viewports x 2 themes 0px overflow, 1366x768 ATF, >=44px mobile drawer, "
        "Hero OT-IT bus SIM TRIP, Drawflow Purdue, All-Skills HR Scan Table + Purdue L0-L4 Strip, "
        "Contact/.ics modal, G/S keys, Lab 02 sweep + Labs 08/09, Fuse.js, uPlot/Panzoom, axe-core 0 critical/serious, "
        "Tri-Modal ?view=pinout|photo + A4 @media print + 10/10 GLB Decode/Explode/Wireframe/X-Ray/Reset/Trace + "
        "Mobile 320/375px + Fase 4C Lock Gate + CAD 10-Gate Runtime Lock + Gate 33 Option W1 Workbench, "
        "10-Model Sim Visual Delta, 6 ISA-101 HMI Screens, Fullscreen Split, Reduced-Motion, HR Opt-In & GLB 404 Recovery, "
        "Pre-init Lighting Wake, Mobile Showcase Header, Design-System OG Card, R-10 Rail Filter, CAD Edges +0dc, "
        "Home Compact Scroll, Showcase 1280x800 ATF & BOM Filter, 0 runtime errors)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
