#!/usr/bin/env python3
"""Build tylerbailey.com from career.json, with the Python standard library only.

    python3 build.py            build the site into dist/
    python3 build.py --pdf      build, then print /resume/ to dist/downloads/Tyler_Bailey_Resume.pdf
                                (needs Chrome or Chromium: CHROME_BIN, google-chrome, chromium)
    python3 build.py --check    check dist/: required pages, every internal link and #anchor,
                                the Google app wording on /privacy/, no em dashes, no client names
    python3 build.py --serve    build, then serve dist/ like GitHub Pages on http://127.0.0.1:8000
                                (PORT to change it; unknown paths get 404.html)

The switch: site-switch.txt says on (the site) or off (a splash page with just the name at every address but
/privacy/ and /terms/, and no resume PDF). SITE_SWITCH=off in the environment previews it locally.

Pages: / (the status page), /resume/ (the printed CV, which is also the PDF), /privacy/ and
/terms/ (the "Tyler Bailey" Google app's policies, wording unchanged), /404.html.
Words live in career.json; layout in pages.py and css/. Clients are described, never named.
"""
import datetime
import functools
import hashlib
import html
import http.server
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import threading

HERE = pathlib.Path(__file__).resolve().parent
DIST = HERE / "dist"
SITE = "https://tylerbailey.com"
PDF_PATH = "downloads/Tyler_Bailey_Resume.pdf"
PRIVATE_NAMES = HERE.parent / "career" / "PRIVATE-client-names.md"  # local only, never in the repo
HEADERS = HERE / "infra" / "headers.json"  # the response headers Cloudflare adds; --serve sends them too
SWITCH = HERE / "site-switch.txt"  # on = the site; off = the splash page everywhere but /privacy/ and /terms/


def switch():
    """on or off: SITE_SWITCH from the environment (a local preview), else site-switch.txt, else on."""
    raw = os.environ.get("SITE_SWITCH") or (SWITCH.read_text(encoding="utf-8") if SWITCH.exists() else "on")
    word = raw.strip().lower()
    if word not in ("on", "off"):
        sys.exit(f"site-switch.txt must say on or off, not {raw.strip()!r}")
    return word


def e(s):
    return html.escape(str(s), quote=True)


def yrs(start, end):
    if end is None:
        return f"{start} – Present"
    return str(start) if start == end else f"{start} – {end}"


class H:
    """Everything a page needs: the career data and the shared links."""

    def __init__(self):
        self.C = json.loads((HERE / "career.json").read_text(encoding="utf-8"))
        self.B, self.S = self.C["basics"], self.C["x-site"]
        self.LI, self.GH = self.prof("LinkedIn"), self.prof("GitHub")
        self.REPO = f"{self.GH}/tylerbailey.com"
        today = datetime.date.today()
        self.now, self.year = (today.year, today.month), today.year

    def prof(self, network):
        return next(p["url"] for p in self.B["profiles"] if p["network"] == network)

    @property
    def mailto(self):
        return f"mailto:{self.B['email']}"

    def address(self, cls="addr"):
        return f'<a class="{cls}" href="mailto:{e(self.B["email"])}">{e(self.B["email"])}</a>'

    def ext(self, url, label, cls=""):
        c = f' class="{cls}"' if cls else ""
        return f'<a{c} href="{e(url)}" target="_blank" rel="noopener">{e(label)}</a>'

    def groups(self):
        order, g = [], {}
        for w in self.C["work"]:
            if w.get("x-kind") != "job":
                continue
            k = w.get("x-org") or w["name"]
            if k not in g:
                g[k] = []
                order.append(k)
            g[k].append(w)
        out = []
        for k in order:
            roles = g[k]
            start = min(int(r["startDate"][:4]) for r in roles)
            end = None if any("endDate" not in r for r in roles) else max(int(r["endDate"][:4]) for r in roles)
            out.append(dict(key=k, name=roles[0]["name"], was=roles[0].get("x-was"), start=start, end=end,
                            years=yrs(start, end), roles=roles))
        return out

    def rows(self, kinds):
        return [w for w in self.C["work"] if w.get("x-kind") in kinds]


@functools.lru_cache(maxsize=None)
def version(name):
    return hashlib.sha256((HERE / "css" / f"{name}.css").read_bytes()).hexdigest()[:10]


def person(h):
    B, loc = h.B, h.B["location"]
    ld = {"@context": "https://schema.org", "@type": "Person", "name": B["name"], "jobTitle": B["label"],
          "url": f"{SITE}/", "image": f"{SITE}/assets/photo.jpg", "sameAs": [h.LI, h.GH],
          "address": {"@type": "PostalAddress", "addressLocality": loc["city"], "addressRegion": loc["region"],
                      "addressCountry": loc["countryCode"]}}
    return '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


def document(h, p):
    url = SITE + p["path"]
    meta = '<meta name="robots" content="noindex">' if p.get("noindex") else f'<link rel="canonical" href="{url}">'
    css = "".join(f'<link rel="stylesheet" href="/css/{n}.css?v={version(n)}">\n' for n in p["css"])
    fonts = "".join(f'<link rel="preload" href="/assets/fonts/{n}.woff2" as="font" type="font/woff2" crossorigin>\n' for n in p["fonts"])
    ld = person(h) if p.get("person") else ""
    theme = p.get("theme")  # "dark" pins the dark colours, whatever the visitor's setting
    root = f' data-theme="{theme}"' if theme else ""
    tc = ('<meta name="theme-color" content="#0d1117">' if theme == "dark" else
          '<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">\n'
          '<meta name="theme-color" content="#0d1117" media="(prefers-color-scheme: dark)">')
    img = ('<meta name="twitter:card" content="summary">' if p.get("noimage") else
           f'<meta property="og:image" content="{SITE}/assets/og.png">\n'
           '<meta property="og:image:width" content="1200">\n'
           '<meta property="og:image:height" content="630">\n'
           f'<meta property="og:image:alt" content="{e(h.B["name"])}, {e(h.B["label"])}.">\n'
           '<meta name="twitter:card" content="summary_large_image">')
    return f"""<!DOCTYPE html>
<html lang="en-CA"{root}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["description"])}">
{meta}
{tc}
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<meta property="og:type" content="{p.get("og_type", "website")}">
<meta property="og:site_name" content="{e(h.B["name"])}">
<meta property="og:title" content="{e(p["og_title"])}">
<meta property="og:description" content="{e(p["description"])}">
<meta property="og:url" content="{url}">
{img}
{fonts}{css}{ld}</head>
<body class="{p["cls"]}">
{p["body"]}
</body>
</html>
"""


def ico(png):
    """A one-image .ico around a 32 x 32 PNG, for what still asks for /favicon.ico."""
    return struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", 32, 32, 0, 0, 1, 32, len(png), 22) + png


def security_txt(h):
    """/.well-known/security.txt (RFC 9116): who to tell about a security problem. It expires a year after the build."""
    until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=364)
    return (f"Contact: {h.mailto}\nExpires: {until:%Y-%m-%dT%H:%M:%SZ}\nPreferred-Languages: en\n"
            f"Canonical: {SITE}/.well-known/security.txt\n")


def headers_for(path):
    """The headers Cloudflare adds to one address: some everywhere, the content policy on everything but /downloads/."""
    rules = json.loads(HEADERS.read_text(encoding="utf-8"))
    return {**rules["everywhere"], **({} if path.startswith("/downloads/") else rules["pages"])}


def out_file(path):
    rel = path.lstrip("/")
    return DIST / (rel + "index.html" if rel == "" or rel.endswith("/") else rel)


def build():
    sys.path.insert(0, str(HERE))
    import pages
    h = H()
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "css").mkdir(parents=True)
    meta = json.loads((HERE / "content" / "meta.json").read_text(encoding="utf-8"))
    off = switch() == "off"
    if off:  # switched off: the splash page at every address but the two policies
        built = [pages.splash(h, e, path) for path in ("/", "/resume/", "/404.html")]
    else:
        built = [pages.home(h, e), pages.resume(h, e), pages.not_found(h, e)]
    for name in ("privacy", "terms"):
        built.append(pages.legal(h, e, name, (HERE / "content" / f"{name}.html").read_text(encoding="utf-8"), meta[name]))
    for p in built:
        p["noimage"] = p.get("noimage") or off  # the card shows the career: not while the site is off
        f = out_file(p["path"])
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(document(h, p), encoding="utf-8")
    for c in (HERE / "css").glob("*.css"):
        shutil.copy(c, DIST / "css" / c.name)
    shutil.copytree(HERE / "assets", DIST / "assets")
    (DIST / "favicon.ico").write_bytes(ico((HERE / "assets" / "favicon-32.png").read_bytes()))
    (DIST / ".well-known").mkdir()
    (DIST / ".well-known" / "security.txt").write_text(security_txt(h), encoding="utf-8")
    if off:
        (DIST / "assets" / "og.png").unlink()
        shutil.copytree(HERE / "js", DIST / "js")
    listed = [p["path"] for p in built if not p.get("noindex")]
    day = h.C.get("meta", {}).get("lastModified", datetime.date.today().isoformat())[:10]
    urls = "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{day}</lastmod></url>\n" for u in listed)
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"built {len(built)} pages into {DIST}" + (" (switched off: the splash page)" if off else "")
          + ": " + ", ".join(p["path"] for p in built))


class Pages(http.server.SimpleHTTPRequestHandler):
    """Serve dist/ the way GitHub Pages does: /x/ -> /x/index.html, unknown paths -> 404.html with status 404."""

    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(DIST), **k)

    def send_head(self):
        target = pathlib.Path(self.translate_path(self.path))
        if not target.exists() and not (target.is_dir() and (target / "index.html").exists()):
            body = (DIST / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return None
        return super().send_head()

    def end_headers(self):
        for k, v in headers_for(self.path).items():
            self.send_header(k, v)
        super().end_headers()

    def log_message(self, *a):
        pass


def serve(port):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Pages)
    return srv, threading.Thread(target=srv.serve_forever, daemon=True)


def chrome():
    found = [os.environ.get("CHROME_BIN")] + [shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")]
    for c in found:
        if c and os.access(c, os.X_OK):
            return c
    sys.exit("No Chrome or Chromium found: set CHROME_BIN to one.")


def pdf_pages(data):
    return len(re.findall(rb"/Type\s*/Page[^s]", data))


def pdf():
    if switch() == "off":
        print("the site is switched off: no resume PDF")
        return
    srv, t = serve(0)
    t.start()
    out = DIST / PDF_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    url = f"http://127.0.0.1:{srv.server_address[1]}/resume/"
    cmd = [chrome(), "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run", "--no-pdf-header-footer",
           "--print-to-pdf-no-header", "--virtual-time-budget=15000", f"--print-to-pdf={out}", url]
    try:
        subprocess.run(cmd, check=True, timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        srv.shutdown()
    data = out.read_bytes() if out.exists() else b""
    pages_n = pdf_pages(data)
    if len(data) < 20000 or pages_n == 0:
        sys.exit(f"The PDF didn't print properly ({len(data)} bytes).")
    print(f"printed /resume/ to {out.relative_to(HERE)}: {pages_n} pages, {len(data) // 1024} KB")


def check():
    problems = []
    need = ["index.html", "resume/index.html", "privacy/index.html", "terms/index.html", "404.html",
            "robots.txt", "sitemap.xml", "favicon.ico", ".well-known/security.txt",
            "assets/photo.jpg", "assets/og.png", "assets/favicon.svg"]
    if switch() == "off":
        need.remove("assets/og.png")
    problems += [f"missing {n}" for n in need if not (DIST / n).exists()]
    docs = {f: f.read_text(encoding="utf-8") for f in DIST.rglob("*.html")}
    pdf_text = ""
    if (DIST / PDF_PATH).exists() and shutil.which("pdftotext"):
        pdf_text = subprocess.run(["pdftotext", "-layout", str(DIST / PDF_PATH), "-"], capture_output=True, text=True).stdout
    for f, doc in docs.items():
        rel = f.relative_to(DIST)
        ids = set(re.findall(r'\bid="([^"]+)"', doc))
        for ref in re.findall(r'\b(?:href|src)="([^"]+)"', doc):
            if ref.startswith("#"):
                if len(ref) > 1 and ref[1:] not in ids:
                    problems.append(f"{rel}: no #{ref[1:]} on the page")
            elif ref.startswith("/") and not ref.startswith("//"):
                path = ref.split("#")[0].split("?")[0]
                if not out_file(path).exists():
                    problems.append(f"{rel}: broken link {ref}")
        for tag in re.findall(r"<(?:link|script|img|iframe|source)\b[^>]*>", doc):  # the content policy would block these
            if 'rel="canonical"' not in tag and re.search(r'\b(?:src|href)="(?:https?:)?//', tag):
                problems.append(f"{rel}: loads something from another site: {tag[:90]}")
        if re.search(r'<script(?![^>]*(?:\bsrc=|application/ld\+json))[^>]*>|\son[a-z]+="|<style\b', doc):
            problems.append(f"{rel}: an inline script or style block, which the content policy blocks")
        if "—" in html.unescape(doc):
            problems.append(f"{rel}: em dash on the page")
        for ld in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, flags=re.S):
            try:
                json.loads(ld)
            except ValueError as err:
                problems.append(f"{rel}: the JSON-LD doesn't parse ({err})")
    if (DIST / PDF_PATH).exists() and pdf_pages((DIST / PDF_PATH).read_bytes()) > 3:
        problems.append(f"{PDF_PATH}: more than 3 pages, so the print layout needs a trim")
    if "—" in pdf_text:
        problems.append(f"{PDF_PATH}: em dash in the PDF")
    priv = docs.get(DIST / "privacy" / "index.html", "")
    for words in ("Google API Services User Data Policy", "Limited Use requirements"):
        if words not in priv:
            problems.append(f"privacy/index.html: lost the wording {words!r}")
    if PRIVATE_NAMES.exists():  # local only: the key to client names never leaves the laptop
        names = set()
        for line in PRIVATE_NAMES.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if line.startswith("|") and len(cells) >= 2 and not set(cells[1]) <= set("-: ") and cells[1] != "Name":
                for n in re.split(r"\s*[/,]\s*", cells[1].strip("*` ")):
                    if len(n) >= 3:
                        names.add(n)
        texts = [html.unescape(d).lower() for d in docs.values()] + [pdf_text.lower()]
        texts += [(HERE / n).read_text(encoding="utf-8").lower() for n in ("career.json", "README.md") if (HERE / n).exists()]
        hits = sorted(n for n in names if any(n.lower() in t for t in texts))
        problems += [f"client name on the site: {n}" for n in hits]
        print(f"client names checked: {len(names)} (pages, PDF {'included' if pdf_text else 'not built'}), found: {len(hits)}")
    off = switch() == "off"
    for n in ("index.html", "resume/index.html", "404.html"):
        doc = docs.get(DIST / n, "")
        if off:
            for need, what in (('<main class="splash">', "the splash page"), ('href="/privacy/"', "a link to /privacy/"),
                               ('href="/terms/"', "a link to /terms/"), ('content="noindex"', "noindex")):
                if need not in doc:
                    problems.append(f"{n}: the site is switched off, but this page lacks {what}")
        elif '<main class="splash">' in doc:
            problems.append(f"{n}: the site is switched on, but this page shows the splash page")
    if off and (DIST / PDF_PATH).exists():
        problems.append("the site is switched off, but the resume PDF is published")
    if off and ((DIST / "assets" / "og.png").exists() or any("og.png" in d for d in docs.values())):
        problems.append("the site is switched off, but the link-preview card (it shows the career) is published")
    for p in problems:
        print("PROBLEM:", p)
    print(f"checked {len(docs)} pages: " + ("all good" if not problems else f"{len(problems)} problems"))
    return not problems


if __name__ == "__main__":
    args = sys.argv[1:]
    if args != ["--check"]:       # on its own, --check tests what's in dist/ already
        build()
        if "--pdf" in args:
            pdf()
    if "--check" in args:
        sys.exit(0 if check() else 1)
    if "--serve" in args:
        port = int(os.environ.get("PORT", "8000"))
        srv, _ = serve(port)
        print(f"serving {DIST} on http://127.0.0.1:{port}/ (Ctrl+C to stop)")
        srv.serve_forever()
