# /// script
# dependencies = ["playwright"]
# ///
"""Headless check of out/viewer.html: fails on console errors/warnings, saves screenshots.
Also checks the "Get the files" panel on a 390x844 phone screen: it lists every file in
out/, stays clear of the playback controls, and each kind of button really downloads
(served over http, like GitHub Pages, and from file://).

Run:  uv run tools/check_viewer.py
(first time: uv run --with playwright playwright install chromium)
"""
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent.parent
out = root / "out"
problems = []

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1400, "height": 950})
    # "GPU stall due to ReadPixels" is a driver performance note from the software GL used for
    # headless screenshots, not a page problem, so it is the one message ignored.
    page.on("console", lambda m: problems.append(f"{m.type}: {m.text}")
            if m.type in ("error", "warning") and "GPU stall due to ReadPixels" not in m.text else None)
    page.on("pageerror", lambda e: problems.append(f"pageerror: {e}"))
    page.on("requestfailed", lambda r: problems.append(f"requestfailed: {r.url}"))
    page.goto((out / "viewer.html").as_uri())
    try:
        page.wait_for_function("window.viewer && window.viewer.ready", timeout=30000)
    except Exception:
        print("viewer never became ready. Collected messages:\n" + "\n".join(problems))
        sys.exit(1)
    page.wait_for_timeout(800)

    for name, t in [("viewer_pulling.png", 1.4), ("viewer_peeling.png", 2.6)]:
        page.evaluate("t => window.viewer.setTime(t)", t)
        page.wait_for_timeout(400)
        page.screenshot(path=str(out / name))

    # side view with a see-through dispenser to show the liner path
    page.evaluate("""() => {
        const v = window.viewer; v.setGhost(true); v.setTime(2.2);
        v.camera.position.set(280, 80, -55); v.controls.target.set(0, 45, -40); v.controls.update();
    }""")
    page.wait_for_timeout(400)
    page.screenshot(path=str(out / "viewer_liner_path.png"))

    # exercise the UI controls too
    page.click("#play"); page.click("#play")
    page.click("#showRoll"); page.wait_for_timeout(200); page.click("#showRoll")
    page.fill("#scrub", "500")
    page.wait_for_timeout(300)

    # ---- "Get the files" on a phone-sized screen ----
    expected = sorted(p.name for p in out.iterdir() if p.suffix in (".stl", ".3mf"))
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = functools.partial(QuietHandler, directory=str(out))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for label, url in [("http", f"http://127.0.0.1:{server.server_port}/viewer.html"),
                       ("file", (out / "viewer.html").as_uri())]:
        phone = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                 is_mobile=True, has_touch=True, accept_downloads=True)
        phone.on("console", lambda m: problems.append(f"{label} {m.type}: {m.text}")
                 if m.type in ("error", "warning") and "GPU stall due to ReadPixels" not in m.text else None)
        phone.on("pageerror", lambda e: problems.append(f"{label} pageerror: {e}"))
        phone.goto(url)
        phone.wait_for_function("window.viewer && window.viewer.ready", timeout=30000)
        phone.evaluate("window.viewer.setTime(2.6)")
        phone.click("#dlToggle")
        phone.wait_for_timeout(500)
        listed = sorted(phone.eval_on_selector_all(".dl-btn", "bs => bs.map(b => b.dataset.file)"))
        if listed != expected:
            problems.append(f"{label}: download list {listed} != files in out/ {expected}")
        dl = phone.locator("#dlPanel").bounding_box()
        ctl = phone.locator(".panel").bounding_box()
        if dl["y"] + dl["height"] > ctl["y"]:
            problems.append(f"{label}: download panel (bottom {dl['y'] + dl['height']:.0f}px) "
                            f"overlaps the controls (top {ctl['y']:.0f}px)")
        if label == "http":
            phone.screenshot(path=str(out / "viewer_downloads.png"))
        # each kind of file must actually download (no share sheet in headless Chromium)
        for name in ["sticker_dispenser_plate.3mf", "base.stl"]:
            with phone.expect_download(timeout=15000) as info:
                phone.click(f'.dl-btn[data-file="{name}"]')
            got = Path(info.value.path()).stat().st_size
            want = (out / name).stat().st_size
            # on file:// the STL is rebuilt from the embedded (binary) geometry, so only check it is non-empty
            ok = got == want if label == "http" else got > 0
            if not ok:
                problems.append(f"{label}: {name} downloaded {got} bytes, expected {want}")
            print(f"  {label}: {name} downloaded ({got} bytes)")
        phone.close()
    server.shutdown()
    browser.close()

if problems:
    print("PROBLEMS:\n" + "\n".join(problems))
    sys.exit(1)
print("viewer OK: no console errors or warnings; screenshots written to out/")
