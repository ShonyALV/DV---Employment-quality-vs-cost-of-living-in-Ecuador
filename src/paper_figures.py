"""Screenshots of the D3 dashboard for the paper (light theme), taken with Playwright in headless Chromium.

Figures written to paper/figures/:
  fig_dashboard_staged.png    the whole dashboard in a staged state (period 2024, group Urban, city Guayaquil);
                              not used by the paper since the cut to 12 pages
  fig_dashboard_annotated.png F2: the same state with labels for views A-D, the controls and R1-R5
  fig_coord_full.png          F3a: view cards B, C, D for the whole period (default city Quito)
  fig_coord_2021.png          F3b: the same cards after selecting 2021 (C uses two quarters; D averages 12 months)
  fig_coord_2024.png          F3c: the same cards after selecting 2024 and clicking Guayaquil in C

Run:  python -m src.paper_figures            (serves web/ locally on a free port)
      python -m src.paper_figures --url URL  (uses a deployed copy, e.g. GitHub Pages)

The script only reads the page; it does not change the dashboard code. The annotation boxes of F2 are
added to the DOM of the screenshot session only.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import threading

from playwright.sync_api import Page, sync_playwright

from src.common import ROOT

OUT = ROOT / "paper" / "figures"
VIEWPORT = {"width": 1536, "height": 730}   # one of the one-screen sizes checked by the browser tests
SCALE = 2                                    # device pixels per CSS pixel: sharp text in the PDF


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve_web() -> tuple[http.server.ThreadingHTTPServer, str]:
    handler = functools.partial(QuietHandler, directory=str(ROOT / "web"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def open_dashboard(page: Page, url: str) -> None:
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"{url}/index.html")
    page.wait_for_selector("body.is-ready")
    page.wait_for_timeout(800)
    if errors:
        raise SystemExit(f"page errors: {errors}")
    assert page.locator("html").get_attribute("data-theme") == "light", "figures must use the light theme"


def set_period(page: Page, start: str, end: str) -> None:
    # Same order as the browser tests: end first, so the start is never after the end.
    page.select_option("#period-end", end)
    page.select_option("#period-start", start)
    page.wait_for_timeout(900)                 # let the D3 transitions finish


def select_city(page: Page, city: str) -> None:
    page.locator("#viewC g.city-row", has_text=city).click()
    page.wait_for_timeout(900)


def stage(page: Page) -> None:
    """State used by F2 and F3: task T4 (year 2024, lowest city Guayaquil) with the Urban group chip."""
    set_period(page, "2024-01-01", "2024-12-01")
    page.click("#group-chips [data-group='Urban']")
    page.wait_for_timeout(600)
    select_city(page, "Guayaquil")
    page.mouse.move(2, 2)                      # no hover tooltip in the screenshot


ANNOTATE_JS = """
(items) => {
  for (const [selector, label] of items) {
    const el = document.querySelector(selector);
    if (!el) throw new Error('missing ' + selector);
    const r = el.getBoundingClientRect();
    const box = document.createElement('div');
    box.className = 'paper-annotation';
    Object.assign(box.style, {
      position: 'absolute', left: (r.left + window.scrollX - 3) + 'px', top: (r.top + window.scrollY - 3) + 'px',
      width: (r.width + 6) + 'px', height: (r.height + 6) + 'px', border: '3px solid #D55E00',
      borderRadius: '8px', pointerEvents: 'none', zIndex: 9999, boxSizing: 'border-box'
    });
    const tag = document.createElement('span');
    tag.textContent = label;
    Object.assign(tag.style, {
      position: 'absolute', right: '6px', top: '-3px', transform: 'translateY(-55%)',
      background: '#D55E00', color: '#fff', font: '700 13px/1.2 system-ui, sans-serif',
      padding: '3px 7px', borderRadius: '5px', whiteSpace: 'nowrap'
    });
    box.appendChild(tag);
    document.body.appendChild(box);
  }
}
"""

ANNOTATIONS = [
    ("#group-chips", "Group chips · R2"),
    ("#period-controls", "Period selectors and presets · R5"),
    ("#viewA", "A · stacked area + brush · R1, R5"),
    ("#viewB", "B · basket vs. minimum wage · R3"),
    ("#viewC", "C · income / basket by city · R4"),
    ("#viewD", "D · basket by spending group · R4"),
]


def coordination_shot(page: Page, name: str) -> None:
    """Screenshot of the area that holds cards B, C and D (the views that respond to the period)."""
    boxes = [page.locator(f"#view{v}").bounding_box() for v in "BCD"]
    x0 = min(b["x"] for b in boxes) - 4
    y0 = min(b["y"] for b in boxes) - 4
    x1 = max(b["x"] + b["width"] for b in boxes) + 4
    y1 = max(b["y"] + b["height"] for b in boxes) + 4
    page.screenshot(path=str(OUT / name), clip={"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0})
    print(f"  wrote paper/figures/{name}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", help="dashboard URL (default: serve web/ locally)")
    args = ap.parse_args()
    server = None
    url = args.url.rstrip("/") if args.url else None
    if url is None:
        server, url = serve_web()
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE, color_scheme="light")
            page = ctx.new_page()

            # F2 and F3
            open_dashboard(page, url)
            stage(page)
            page.screenshot(path=str(OUT / "fig_dashboard_staged.png"), full_page=True)
            print("  wrote paper/figures/fig_dashboard_staged.png")
            page.evaluate(ANNOTATE_JS, ANNOTATIONS)
            page.screenshot(path=str(OUT / "fig_dashboard_annotated.png"), full_page=True)
            print("  wrote paper/figures/fig_dashboard_annotated.png")

            # F4: one selection at a time, starting from the default state
            open_dashboard(page, url)
            page.mouse.move(2, 2)
            coordination_shot(page, "fig_coord_full.png")
            set_period(page, "2021-01-01", "2021-12-01")
            page.mouse.move(2, 2)
            coordination_shot(page, "fig_coord_2021.png")
            set_period(page, "2024-01-01", "2024-12-01")
            select_city(page, "Guayaquil")
            page.mouse.move(2, 2)
            coordination_shot(page, "fig_coord_2024.png")
            browser.close()
    finally:
        if server:
            server.shutdown()


if __name__ == "__main__":
    main()
