"""Draw the site's icons and its link-preview card into assets/ (run by hand; the results are committed).

    python3 -m pip install playwright && python3 -m playwright install chromium   (once)
    python3 tools/make_images.py

assets/favicon.svg        the tab icon: the status page's green "operational" dot
assets/favicon-32.png     the same for browsers without SVG icons
assets/apple-touch-icon.png   180 x 180, square (iOS rounds the corners itself)
assets/og.png             1200 x 630, the card LinkedIn, Slack and messages show for a shared link: the splash page itself
Uses Playwright's own headless Chromium (or CHROME_BIN), never a browser someone is using.
"""
import base64
import os
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

ASSETS = ROOT / "assets"
ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="{rx}" fill="#0d1117"/>
<circle cx="32" cy="32" r="21" fill="#3fb950" fill-opacity=".24"/>
<circle cx="32" cy="32" r="12.5" fill="#3fb950"/>
</svg>
"""


def data_uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def main():
    (ASSETS / "favicon.svg").write_text(ICON.format(rx=14), encoding="utf-8")
    build.build()
    srv, thread = build.serve(0)  # any free port
    thread.start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_BIN") or None)
        pg = b.new_page(viewport={"width": 1200, "height": 630}, reduced_motion="reduce")  # one still frame of the ticks
        for name, rx, size in (("favicon-32.png", 14, 32), ("apple-touch-icon.png", 0, 180)):
            pg.set_content(f'<body style="margin:0"><img id="i" src="{data_uri(ICON.format(rx=rx))}" width="{size}" height="{size}" style="display:block"></body>')
            pg.locator("#i").screenshot(path=str(ASSETS / name), omit_background=True)
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/")
        pg.evaluate("document.querySelectorAll('.links, .foot').forEach(n => n.remove())")  # nobody can click them on a card
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(ASSETS / "og.png"))
        b.close()
    srv.shutdown()
    for n in ("favicon.svg", "favicon-32.png", "apple-touch-icon.png", "og.png"):
        print(f"assets/{n}: {(ASSETS / n).stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
