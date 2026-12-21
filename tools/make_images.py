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
    e = html.escape
    rows = pages.uptime_rows(h)[:4]
    photo = data_uri("image/jpeg", (ASSETS / "photo.jpg").read_bytes())

    def row(r):
        ticks = "".join('<i class="on"></i>' if t else "<i></i>" for t in r["ticks"])
        when = f'<span class="dot"></span>Since {r["start"]}' if r["end"] is None else e(pages.span_years(r["start"], r["end"]))
        cls = ' class="cur"' if r["end"] is None else ""
        return f'<li{cls}><b>{e(r["name"])}</b><div class="strip">{ticks}</div><span class="when">{when}</span></li>'

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{pages.SITE_FONTS}">
<style>
*{{box-sizing:border-box;margin:0}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{background:#fff;color:#1f2328;font-family:Geist,system-ui,sans-serif;padding:56px 64px 0;position:relative}}
.id{{display:grid;grid-template-columns:150px 1fr;column-gap:36px;align-items:center}}
img{{width:150px;height:150px;border-radius:50%;object-fit:cover;object-position:50% 30%;grid-row:span 3}}
h1{{font-size:68px;font-weight:700;letter-spacing:-.025em;line-height:1}}
.role{{font-size:27px;color:#59636e;margin-top:10px}}
.ok{{display:inline-flex;align-items:center;gap:14px;margin-top:20px;color:#1a7f37;font-size:26px;font-weight:600;
  padding:10px 22px 10px 18px;border-radius:999px;border:2px solid #a9d8b6;background:#f0f9f2;justify-self:start}}
.dot{{width:14px;height:14px;border-radius:50%;background:#1a7f37;flex:none;box-shadow:0 0 0 5px #c9ebd2}}
ol{{list-style:none;padding:0;margin-top:40px;border:2px solid #d8dee4;border-radius:16px;overflow:hidden}}
li{{display:grid;grid-template-columns:300px 1fr 150px;gap:24px;align-items:center;padding:13px 24px;border-bottom:2px solid #d8dee4}}
li:last-child{{border-bottom:0}}
li b{{font-size:21px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.strip{{display:flex;gap:2px;height:30px}}
.strip i{{flex:1;border-radius:2px;background:#e3e8ee}}
.strip i.on{{background:#2da44e}}
.when{{display:flex;justify-content:flex-end;align-items:center;gap:10px;font:500 19px "Geist Mono",monospace;color:#59636e;white-space:nowrap}}
.cur .when{{color:#1a7f37}}
.when .dot{{width:10px;height:10px;box-shadow:none}}
.url{{position:absolute;right:64px;bottom:30px;font:500 22px "Geist Mono",monospace;color:#59636e}}
.cap{{position:absolute;left:64px;bottom:30px;font-size:20px;color:#59636e}}
</style></head><body>
<div class="id"><img src="{photo}" alt="">
<h1>{e(h.B["name"])}</h1>
<p class="role">{e(h.B["label"])}</p>
<p class="ok"><span class="dot"></span>{e(h.S["status"]["headline"])}</p></div>
<ol>{"".join(row(r) for r in rows)}</ol>
<p class="cap">Uptime, {pages.Y0} to today</p>
<p class="url">{e(h.B["url"].split("//", 1)[1])}</p>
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
