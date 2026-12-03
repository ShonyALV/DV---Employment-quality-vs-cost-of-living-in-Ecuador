"""Measure interaction latency of the dashboard (algorithm level of the evaluation) with Playwright.

What is measured
----------------
For every input event of an interaction (each mouse move while dragging the brush, each click, each Enter key),
the time from the event's own timestamp (`event.timeStamp`, set by the browser when the input arrives) to the
first moment after the next frame has been rendered. The page is not modified: a listener registered in the
capture phase stores the timestamp, then waits for `requestAnimationFrame` (the next frame starts; the
dashboard's synchronous update has already run) and a `MessageChannel` message (runs after that frame was
rendered). This is "input to next frame", the same idea as the browser's Event Timing API, measured by hand
so that fast events (< 16 ms, which Event Timing does not report) are also counted.

D3 transitions (400-500 ms animations) continue after that first frame; they are a design choice, not
waiting time, and are not part of the number. Page load is measured separately (navigation start to the
moment the page sets `body.is-ready`, polled once per frame).

Limits: headless Chromium driven by Playwright, synthetic input, one machine. These are not latencies
perceived by people; they show whether the recomputation of views C and D is fast enough to feel direct.

Run:
    python -m src.measure_latency                 # local copy of web/ (served on a free port)
    python -m src.measure_latency --url <URL>     # also measure a deployed copy (e.g. GitHub Pages)

Writes docs/evaluation/latency_samples.csv (every sample), latency_results.csv (summary) and latency.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import http.server
import os
import platform
import statistics
import threading

import pandas as pd
from playwright.sync_api import sync_playwright

from src.common import ROOT

OUT_DIR = ROOT / "docs" / "evaluation"
REPS = 30            # clicks / key presses per interaction
DRAGS = 10           # brush drags; each drag has STEPS mouse moves
STEPS = 20
LOADS = 10           # page loads, each in a fresh browser context (empty cache)

# Injected before the page's own scripts: measures input -> next rendered frame for one event type at a time.
PROBE = """
window.__lat = [];
window.__type = null;                       // which event type is being measured right now
for (const type of ['mousemove', 'click', 'keydown']) {
  window.addEventListener(type, (e) => {
    if (window.__type !== type) return;
    if (type === 'mousemove' && e.buttons === 0) return;   // only moves while dragging the brush
    const t0 = e.timeStamp;                 // same clock as performance.now()
    requestAnimationFrame(() => {           // the next frame begins (the D3 update has already run)
      const ch = new MessageChannel();
      ch.port1.onmessage = () => window.__lat.push(performance.now() - t0);   // after that frame
      ch.port2.postMessage(0);
    });
  }, { capture: true });
}
"""


# ---------------------------------------------------------------- machine description
def machine() -> dict[str, str]:
    info = {"os": f"{platform.system()} {platform.release()} ({platform.version()})",
            "python": platform.python_version(),
            "logical_cpus": str(os.cpu_count())}
    cpu = platform.processor()
    if platform.system() == "Windows":
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            cpu = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
            import ctypes

            class MEM(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = MEM()
            m.dwLength = ctypes.sizeof(MEM)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            info["ram_gb"] = f"{m.ullTotalPhys / 2**30:.1f}"
        except OSError:
            pass
    info["cpu"] = cpu or "unknown"
    return info


# ---------------------------------------------------------------- local server
def serve_web():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = functools.partial(Quiet, directory=str(ROOT / "web"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


# ---------------------------------------------------------------- interactions
def open_dashboard(browser, url):
    ctx = browser.new_context(viewport={"width": 1280, "height": 1000})
    page = ctx.new_page()
    page.add_init_script(PROBE)
    page.goto(f"{url}/index.html")
    page.wait_for_selector("body.is-ready")
    page.wait_for_timeout(500)
    return ctx, page


def collect(page, event_type, action) -> list[float]:
    """Run `action` with the probe listening to `event_type`; return the latencies in ms."""
    page.evaluate(f"window.__lat = []; window.__type = '{event_type}';")
    action()
    page.wait_for_timeout(300)                    # let the last frame and message arrive
    out = page.evaluate("window.__lat.slice()")
    page.evaluate("window.__type = null;")
    return out


def brush_drags(page) -> list[float]:
    box = page.locator("#viewA .chart svg").bounding_box()
    left, inner_w, y = box["x"] + 40, box["width"] - 40 - 12, box["y"] + box["height"] / 2   # margins of view A

    def act():
        for i in range(DRAGS):
            a = 0.10 + 0.03 * i                       # different period each drag
            page.mouse.move(left + inner_w * a, y)
            page.mouse.down()
            page.mouse.move(left + inner_w * (a + 0.40), y, steps=STEPS)
            page.mouse.up()
            page.wait_for_timeout(600)
    return collect(page, "mousemove", act)


def preset_clicks(page) -> list[float]:
    labels = ["2021", "2022", "2023", "2024", "2025", "All"]

    def act():
        for i in range(REPS):
            page.locator("#period-controls .preset", has_text=labels[i % len(labels)]).click()
            page.wait_for_timeout(600)
    return collect(page, "click", act)


def city_clicks(page) -> list[float]:
    cities = ["Guayaquil", "Cuenca", "Machala", "Ambato", "Quito"]

    def act():
        for i in range(REPS):
            page.locator("#viewC g.city-row", has_text=cities[i % len(cities)]).click()
            page.wait_for_timeout(600)
    return collect(page, "click", act)


def city_keys(page) -> list[float]:
    cities = ["Guayaquil", "Cuenca", "Machala", "Ambato", "Quito"]

    def act():
        for i in range(REPS):
            page.locator("#viewC g.city-row", has_text=cities[i % len(cities)]).focus()
            page.keyboard.press("Enter")
            page.wait_for_timeout(600)
    return collect(page, "keydown", act)


def chip_clicks(page) -> list[float]:
    groups = ["Urban", "Rural", "Men", "Women", "National"]

    def act():
        for i in range(REPS):
            page.click(f"#group-chips [data-group='{groups[i % len(groups)]}']")
            page.wait_for_timeout(600)
    return collect(page, "click", act)


def page_loads(browser, url) -> list[float]:
    out = []
    for _ in range(LOADS):
        ctx = browser.new_context(viewport={"width": 1280, "height": 1000})   # fresh context = empty cache
        page = ctx.new_page()
        page.goto(f"{url}/index.html")
        page.wait_for_function("document.body.classList.contains('is-ready')", polling="raf")
        out.append(page.evaluate("performance.now()"))   # ms since navigation start
        ctx.close()
    return out


INTERACTIONS = [
    ("brush drag (each mouse move)", "Brush on view A: recomputes B, C and D on every move", brush_drags),
    ("period preset click", "Year buttons: recompute B, C and D", preset_clicks),
    ("city click in view C", "Updates view D", city_clicks),
    ("city Enter key in view C", "Updates view D (keyboard)", city_keys),
    ("group chip click", "Updates view A", chip_clicks),
]


def measure(browser, target, url) -> list[dict]:
    rows = []
    for name, _, fn in INTERACTIONS:
        ctx, page = open_dashboard(browser, url)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        values = fn(page)
        ctx.close()
        if errors:
            raise SystemExit(f"page errors during '{name}': {errors}")
        rows += [{"target": target, "interaction": name, "sample": i + 1, "latency_ms": round(v, 2)}
                 for i, v in enumerate(values)]
    rows += [{"target": target, "interaction": "page load to ready", "sample": i + 1, "latency_ms": round(v, 2)}
             for i, v in enumerate(page_loads(browser, url))]
    return rows


def summarise(samples: pd.DataFrame) -> pd.DataFrame:
    def p95(s):
        return float(s.quantile(0.95))
    g = samples.groupby(["target", "interaction"], sort=False).latency_ms
    return g.agg(n="count", median_ms="median", p95_ms=p95, max_ms="max").round(1).reset_index()


def write_md(summary: pd.DataFrame, info: dict, urls: dict, when: str) -> None:
    lines = [
        "# Interaction latency (algorithm level)",
        "",
        f"_Generated by `src/measure_latency.py` on {when}. Every number below was measured by that script; "
        "nothing here comes from people._",
        "",
        "## What was measured and how",
        "",
        "- **Latency** = time from the input event's timestamp (`event.timeStamp`) to just after the next frame "
        "was rendered (`requestAnimationFrame` followed by a `MessageChannel` message), measured inside the "
        "page by a listener added before the page's own scripts. The dashboard code was not changed.",
        f"- **Brush:** {DRAGS} drags × {STEPS} mouse moves; each move recomputes views B, C and D. "
        f"**Clicks and keys:** {REPS} repetitions each, cycling through presets, cities or groups. "
        f"**Page load:** {LOADS} loads, each in a new browser context (empty cache), from navigation start to "
        "the moment the page marks itself ready (polled once per frame).",
        "- D3 transitions (400–500 ms) run after the first frame and are not counted.",
        "- The browser renders at most one frame every ~16.7 ms (60 Hz), so values around 16–17 ms mean the "
        "update was ready for the next frame; values near 33 ms mean one frame was missed.",
        "- p95 = 95th percentile. Viewport 1280 × 1000.",
        "",
        "## Machine",
        "",
        f"- CPU: {info['cpu']} ({info['logical_cpus']} logical CPUs)",
        f"- RAM: {info.get('ram_gb', 'unknown')} GB",
        f"- OS: {info['os']}",
        f"- Browser: {info['browser']} (headless, driven by Playwright), Python {info['python']}",
        "- The machine was not dedicated to the measurement (a normal desktop session; background load not controlled).",
        "",
        "## Targets",
        "",
    ]
    lines += [f"- **{k}:** {v}" for k, v in urls.items()]
    lines += ["", "## Results", "", "| Target | Interaction | n | Median (ms) | p95 (ms) | Max (ms) |",
              "|---|---|---|---|---|---|"]
    for r in summary.itertuples():
        lines.append(f"| {r.target} | {r.interaction} | {r.n} | {r.median_ms} | {r.p95_ms} | {r.max_ms} |")
    lines += [
        "",
        "## Limits",
        "",
        "- One machine, headless Chromium, synthetic input from Playwright: not the latency people perceive, "
        "and not representative of slower devices or other browsers (not measured).",
        "- Page load on the published site depends on the network at the time of the run.",
        "- Raw samples: `latency_samples.csv`; summary: `latency_results.csv`.",
        "",
    ]
    (OUT_DIR / "latency.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", help="also measure a deployed copy (e.g. the GitHub Pages site)")
    args = ap.parse_args()
    server, local = serve_web()
    urls = {"local": f"{local} (web/ served by Python's http.server on the same machine)"}
    info = machine()
    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        info["browser"] = f"Chromium {browser.version}"
        rows += measure(browser, "local", local)
        if args.url:
            urls["published"] = args.url
            rows += measure(browser, "published", args.url.rstrip("/"))
        browser.close()
    server.shutdown()
    samples = pd.DataFrame(rows)
    summary = summarise(samples)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    samples.to_csv(OUT_DIR / "latency_samples.csv", index=False, lineterminator="\n")
    summary.to_csv(OUT_DIR / "latency_results.csv", index=False, lineterminator="\n")
    when = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    write_md(summary, info, urls, when)
    print(summary.to_string(index=False))
    print(f"\nMachine: {info}")


if __name__ == "__main__":
    main()
