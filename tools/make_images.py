"""Draw the site's icons and its link-preview card into assets/ (run by hand; the results are committed).

    python3 -m pip install playwright && python3 -m playwright install chromium   (once)
    python3 tools/make_images.py

assets/favicon.svg        the tab icon: the status page's green "operational" dot
assets/favicon-32.png     the same for browsers without SVG icons
assets/apple-touch-icon.png   180 x 180, square (iOS rounds the corners itself)
assets/og.png             1200 x 630, the card LinkedIn, Slack and messages show for a shared link
Uses Playwright's own headless Chromium (or CHROME_BIN), never a browser someone is using.
"""
import base64
import html
import os
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import pages  # noqa: E402

ASSETS = ROOT / "assets"
ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="{rx}" fill="#0d1117"/>
<circle cx="32" cy="32" r="21" fill="#3fb950" fill-opacity=".24"/>
<circle cx="32" cy="32" r="12.5" fill="#3fb950"/>
</svg>
"""


def data_uri(mime, raw):
    return f"data:{mime};base64," + base64.b64encode(raw).decode()


def card(h):
    """The home page's look on a card: photo, name, title and status over the same skyline."""
    e = html.escape
    fonts = "".join(f'@font-face{{font-family:"{n}";font-weight:100 900;src:url({data_uri("font/woff2", (ASSETS / "fonts" / f).read_bytes())})}}'
                    for n, f in (("Geist", "geist.woff2"), ("Geist Mono", "geist-mono.woff2")))
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{fonts}
*{{box-sizing:border-box;margin:0}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{background:#0d1117;color:#e6edf3;font-family:Geist,sans-serif;padding:60px 64px 0;position:relative}}
.ok{{display:flex;align-items:center;gap:16px;color:#3fb950;font-size:27px;font-weight:600}}
.dot{{width:16px;height:16px;border-radius:50%;background:#3fb950;box-shadow:0 0 0 7px #3fb95038}}
.id{{display:grid;grid-template-columns:150px 1fr;column-gap:34px;align-items:center;margin-top:40px}}
img{{width:150px;height:150px;border-radius:50%;object-fit:cover;object-position:50% 30%}}
h1{{font-size:88px;font-weight:600;letter-spacing:-.045em;line-height:1}}
.role{{font-size:29px;color:#9198a1;margin-top:12px}}
.sky{{position:absolute;left:0;right:0;bottom:0;height:300px;overflow:hidden;background:radial-gradient(ellipse 46% 74% at 52% 84%,#17321f,transparent)}}
.sky svg{{position:absolute;left:50%;bottom:0;height:100%;transform:translateX(-50%)}}
.url{{position:absolute;right:64px;top:62px;font:500 24px "Geist Mono",monospace;color:#9198a1}}
</style></head><body>
<p class="ok"><span class="dot"></span>{e(h.S["status"])}</p>
<div class="id"><img src="{data_uri("image/jpeg", (ASSETS / "photo.jpg").read_bytes())}" alt=""><div><h1>{e(h.name)}</h1><p class="role">{e(h.S["title"])}</p></div></div>
<p class="url">{e(h.S["url"].split("//", 1)[1])}</p>
{pages.skyline()}
</body></html>"""


def main():
    (ASSETS / "favicon.svg").write_text(ICON.format(rx=14), encoding="utf-8")
    square = data_uri("image/svg+xml", ICON.format(rx=0).encode())
    rounded = data_uri("image/svg+xml", ICON.format(rx=14).encode())
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_BIN") or None)
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        for name, src, size in (("favicon-32.png", rounded, 32), ("apple-touch-icon.png", square, 180)):
            pg.set_content(f'<body style="margin:0"><img id="i" src="{src}" width="{size}" height="{size}" style="display:block"></body>')
            pg.locator("#i").screenshot(path=str(ASSETS / name), omit_background=True)
        pg.set_content(card(build.H()))
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(ASSETS / "og.png"))
        b.close()
    for n in ("favicon.svg", "favicon-32.png", "apple-touch-icon.png", "og.png"):
        print(f"assets/{n}: {(ASSETS / n).stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
