"""Page templates for tylerbailey.com, all fed by career.json through build.H.

Each page function returns a dict that build.document() wraps in the shared <head>:
path, title, og_title, description, css (list), fonts, cls, body, and optionally noindex / person.
Every internal link is root-absolute ("/resume/"), because GitHub Pages serves 404.html at any depth.
Clients are described by industry; most names stay private.
"""
PDF = "/downloads/Tyler_Bailey_Resume.pdf"
PHOTO = "/assets/photo.jpg"


# assets/fonts/, loaded early; the @font-face rules are in the page's own css
SITE_FONTS = ("geist", "geist-mono")
RESUME_FONTS = ("instrument-sans", "instrument-serif")


def ym(s, month=1):
    s = str(s)
    return (int(s[:4]), int(s[5:7]) if len(s) >= 7 else month)


def span_years(a, b):
    if b is None:
        return f"{a} – Present"
    return str(a) if a == b else f"{a} – {b}"


def lis(items, e):
    return "".join(f"<li>{e(x)}</li>" for x in items)


def fold(e, label, inner):
    """On a phone, one line that opens; on wider screens, just the content (site.css: .fold). No script."""
    return f'<details class="fold"><summary>{e(label)}</summary>{inner}</details>'


def tags(items, e):
    return f'<span class="tags">{"".join(f"<span>{e(t)}</span>" for t in items)}</span>'


def newest(h):
    return list(reversed(h.C["projects"]))


def side_rows(h):
    return sorted(h.rows(("side",)), key=lambda w: w.get("endDate") is not None)


def anchors(items):
    return "".join(f'<a href="#{a}">{t}</a>' for a, t in items)


def user(h, network):
    return next(p["username"] for p in h.B["profiles"] if p["network"] == network)


def clients_sub(h):
    """Most clients stay unnamed, so this links the one a visitor can check (above the lists: phones fold those)."""
    return ("Contract clients by industry. Most names stay private; "
            + h.ext("https://tediware.com/company", "Tediware lists me on its company page") + ".")


def clients(h, e, wide=6):
    out = []
    for c in h.C["x-clients"]:
        cls = ' class="wide"' if len(c["items"]) > wide else ""
        ul = f'<ul>{lis(c["items"], e)}</ul>'
        if len(c["items"]) > 4:
            ul = fold(e, f'Show all {len(c["items"])}', ul)
        out.append(f'<div{cls}><h3>{e(c["via"])}</h3>{ul}</div>')
    return "".join(out)


def skills_dl(h, e, wrap=True):
    out = []
    for s in h.C["skills"]:
        row = f'<dt>{e(s["name"])}</dt><dd>{e(", ".join(s["keywords"]))}</dd>'
        out.append(f"<div>{row}</div>" if wrap else row)
    return "".join(out)


def site_nav(here):
    """The small header nav used by the privacy, terms and 404 pages."""
    out = []
    for path, label in (("/", "Home"), ("/resume/", "Resume"), ("/privacy/", "Privacy"), ("/terms/", "Terms")):
        cur = ' aria-current="page"' if path == here else ""
        out.append(f'<a href="{path}"{cur}>{label}</a>')
    return "".join(out)


def foot(h, e, here):
    links = "".join(f'<a href="{p}">{t}</a>' for p, t in (("/", "Home"), ("/resume/", "Resume"), ("/privacy/", "Privacy"), ("/terms/", "Terms"))
                    if p != here)
    return f'<footer class="foot"><div class="in"><span>© {h.year} {e(h.B["name"])}</span><nav aria-label="Site">{links}</nav></div></footer>'


def simple_top(h, e, here):
    return (f'<header class="top"><div class="in"><a class="brand" href="/"><img src="{PHOTO}" alt="" width="30" height="30">{e(h.B["name"])}</a>'
            f'<nav aria-label="Site">{site_nav(here)}</nav></div></header>')


# ---------------------------------------------------------------- home: the status page

Y0 = 2008  # the uptime board starts here


def uptime_rows(h):
    """The uptime board's rows, newest first: dict(name, sub, start, end, ticks) with one bool per quarter from Y0."""
    now = h.now

    def iv(w):
        return (ym(w["startDate"]), ym(w["endDate"], 12) if w.get("endDate") else None)

    def ticks(ivs):
        out = []
        for y in range(Y0, now[0] + 1):
            for q in range(4):
                a, b = (y, 3 * q + 1), (y, 3 * q + 3)
                out.append(any(s <= b and (en or now) >= a for s, en in ivs))
        return out

    rows = []
    for g in h.groups():
        n = len(g["roles"])
        sub = f'{n} roles, {g["was"]}' if n > 1 else g["roles"][0]["position"]
        rows.append(dict(name=g["name"], sub=sub, ivs=[iv(r) for r in g["roles"]], start=g["start"], end=g["end"]))
    for w in side_rows(h):
        rows.append(dict(name=w["name"], sub="Own business", ivs=[iv(w)], start=int(w["startDate"][:4]),
                         end=int(w["endDate"][:4]) if w.get("endDate") else None))
    early = h.rows(("early",))
    rows.append(dict(name="Earlier roles", sub=f'{early[0]["name"]} and {len(early) - 1} co-op terms',
                     ivs=[iv(w) for w in early], start=min(int(w["startDate"][:4]) for w in early),
                     end=max(int(w["endDate"][:4]) for w in early)))
    ed = h.C["education"]
    rows.append(dict(name="Education", sub=" and ".join(d["institution"].split()[0] for d in ed),
                     ivs=[(ym(d["startDate"], 9), ym(d["endDate"], 4)) for d in ed],
                     start=min(int(d["startDate"]) for d in ed), end=max(int(d["endDate"]) for d in ed)))
    rows.sort(key=lambda r: (r["end"] is not None, -(r["end"] or 9999), -r["start"]))
    # Dec 13, Tyler: "maybe also list Toptal and 10x?": the networks his contracts come through, as on LinkedIn,
    # each on its own row right under the practice they belong to
    for g in h.groups():
        via = [v for r in g["roles"] for v in r.get("x-via", [])]
        if via:
            at = next(i for i, r in enumerate(rows) if r["name"] == g["name"]) + 1
            rows[at:at] = [dict(name=v["name"], sub=v["position"], ivs=[iv(v)], start=int(v["startDate"][:4]),
                                end=int(v["endDate"][:4]) if v.get("endDate") else None)
                           for v in sorted(via, key=lambda v: v["startDate"])]
    for r in rows:
        r["ticks"] = ticks(r.pop("ivs"))
    return rows


# ---------------------------------------------------------------- home: AI platforms (mock, Dec 17)

# The diagram: agents -> MCP servers -> one approval gate -> the systems they reach.
# Two drawings of the same thing: wide for laptops, compact for phones. Beams move along the wires;
# with reduced motion they stand still (css: .beam).
FLOW = {
    "lg": dict(w=1100, h=330, fs=15, sfs=12, dot=13, tx=24,
               agents=["Claude Code", "Antigravity", "Codex", "Copilot · Cursor · Kiro"],
               a=[(0, 25 + i * 70, 200, 46) for i in range(4)], hub=(330, 123, 190, 60), gate=(625, 117, 215, 72),
               t=[(920, 6 + j * 66, 180, 42) for j in range(5)], vertical=False),
    "sm": dict(w=360, h=290, fs=11.5, sfs=9.5, dot=11, tx=21,
               agents=["Claude Code", "Antigravity", "Codex", "Copilot"],
               a=[(0, 20 + i * 62, 100, 40) for i in range(4)], hub=(128, 56, 100, 52), gate=(128, 170, 100, 60),
               t=[(254, 6 + j * 56, 106, 40) for j in range(5)], vertical=True),
}
TARGETS = ["AWS", "Google Cloud", "Azure", "GitHub", "Cloudflare"]


def flow_svg(e, v):
    f = FLOW[v]
    fs, sfs = f["fs"], f["sfs"]
    out, wires, beams = [], [], []

    def node(box, label, sub="", gate=False):
        x, y, w, hh = box
        cy = y + hh / 2
        ly = cy - (sfs * 0.75 if sub else 0)
        s = (f'<rect class="node{" gate" if gate else ""}" x="{x}" y="{y}" width="{w}" height="{hh}" rx="9"/>'
             f'<circle class="dotn" cx="{x + f["dot"]}" cy="{ly:.1f}" r="{3.5 if fs > 13 else 3}"/>'
             f'<text class="lbl" x="{x + f["tx"]}" y="{ly:.1f}" dominant-baseline="central" style="font-size:{fs}px">{e(label)}</text>')
        if sub:
            s += f'<text class="nsub" x="{x + f["tx"]}" y="{cy + sfs * 0.95:.1f}" dominant-baseline="central" style="font-size:{sfs}px">{e(sub)}</text>'
        return s

    def curve(x1, y1, x2, y2):
        dx = (x2 - x1) * 0.55
        return f"M{x1} {y1:.1f}C{x1 + dx:.1f} {y1:.1f} {x2 - dx:.1f} {y2:.1f} {x2} {y2:.1f}"

    hx, hy, hw, hh = f["hub"]
    gx, gy, gw, gh = f["gate"]
    paths = [curve(x + w, y + bh / 2, hx, hy + hh / 2) for (x, y, w, bh) in f["a"]]
    if f["vertical"]:
        paths.append(f"M{hx + hw / 2} {hy + hh}L{gx + gw / 2} {gy}")
    else:
        paths.append(f"M{hx + hw} {hy + hh / 2}L{gx} {gy + gh / 2}")
    paths += [curve(gx + gw, gy + gh / 2, x, y + bh / 2) for (x, y, w, bh) in f["t"]]
    for i, d in enumerate(paths):
        wires.append(f'<path class="wire" d="{d}"/>')
        beams.append(f'<path class="beam" d="{d}" pathLength="100" style="--d:{(i * 0.37) % 2.6:.2f}s"/>')
    out += wires + beams
    out += [node(b, lbl) for b, lbl in zip(f["a"], f["agents"])]
    out.append(node(f["hub"], "MCP servers", "" if f["vertical"] else "built and wired in"))
    out.append(node(f["gate"], "My go-ahead", "for changes" if f["vertical"] else "for anything destructive", gate=True))
    out += [node(b, lbl) for b, lbl in zip(f["t"], TARGETS)]
    return (f'<svg class="{v}" viewBox="0 0 {f["w"]} {f["h"]}" width="{f["w"]}" height="{f["h"]}" aria-hidden="true" focusable="false">'
            + "".join(out) + "</svg>")


def ai_section(h, e):
    A = h.C.get("x-ai")
    if not A:
        return ""
    plats = "".join(f'<li><div><b>{e(p["name"])}<span class="by">{e(p["by"])}</span></b><span>{e(p["text"])}</span></div>'
                    f'<span class="where">{e(p["where"])}</span></li>' for p in A["platforms"])
    rules = "".join(f'<li>{e(r["text"])}{tags(r["tags"], e)}</li>' for r in A["practices"])
    plats = fold(e, f'The {len(A["platforms"])} platforms', f'<ul class="comp plat">{plats}</ul>')
    return f"""<section class="band sec ai" id="ai"><div class="in">
<h2>AI platforms</h2>
<p class="sub">{e(A["sub"])}</p>
<figure class="flowfig">{flow_svg(e, "lg")}{flow_svg(e, "sm")}<figcaption>{e(A["caption"])}</figcaption></figure>
<div class="cols">
<div>{plats}</div>
<aside class="panel guard">
<h3>How I run AI agents</h3>
<ul class="rules">{rules}</ul>
<p class="src">Tags name the risk each habit answers, from OWASP's <a href="https://genai.owasp.org/llm-top-10/">Top 10 for LLM apps</a> and <a href="https://owasp.org/www-project-mcp-top-10/">MCP Top 10</a>.</p>
</aside>
</div>
</div></section>
"""


# ---------------------------------------------------------------- home: security

def security_section(h, e):
    X = h.C.get("x-security")
    if not X:
        return ""
    rows = "".join(f'<li><div><b>{e(r["name"])}</b><span>{e(r["text"])}</span>{tags(r["tags"], e)}</div></li>' for r in X["practice"])
    c = X["case"]
    figs = "".join(f'<p class="res"><b>{e(n)}</b>{e(label)}</p>' for n, label in c["figures"])
    return f"""<section class="band sec" id="security"><div class="in">
<h2>Security</h2>
<p class="sub">{e(X["sub"])}</p>
<div class="cols">
<ul class="comp guards">{rows}</ul>
<div class="proof">
<article class="note"><h3>{e(c["name"])}</h3>
<p class="meta"><span class="pill">Completed</span>{e(c["when"])}</p>
<div class="figs">{figs}</div>
<p>{e(c["text"])}</p></article>
<p class="own">{e(X["site"])} <a href="{e(h.REPO)}/tree/main/infra">{e(X["site_link"])}</a></p>
</div>
</div>
</div></section>
"""


# ---------------------------------------------------------------- home: the page

def home(h, e):
    B, S, C = h.B, h.S, h.C
    y0, now = Y0, h.now
    nq = (now[0] - y0 + 1) * 4
    rows = uptime_rows(h)
    early, ed = h.rows(("early",)), C["education"]

    def up(r):
        if r["end"] is None:
            when, cls = f'<span class="dot"></span>Since {r["start"]}', ' class="cur"'
        else:
            when, cls = e(span_years(r["start"], r["end"])), ""
        strip = "".join('<i class="on"></i>' if t else "<i></i>" for t in r["ticks"])
        return (f'<li{cls}><div class="who"><b>{e(r["name"])}</b><span>{e(r["sub"])}</span></div>'
                f'<div class="strip" aria-hidden="true">{strip}</div><div class="when">{when}</div></li>')

    marks = "".join(f'<span style="left:{(y - y0) * 4 / nq * 100:.2f}%">{y}</span>' for y in range(y0, now[0] - 2, 4))
    board = "".join(up(r) for r in rows) + f'<li class="ax" aria-hidden="true"><div class="axis">{marks}<span class="end">Today</span></div></li>'

    def note(p):
        more = f'<p class="more">{e(p["x-result"])}</p>' if p.get("x-result") else ""
        how = fold(e, "How it was done", f'<ul>{lis(p["highlights"], e)}</ul>{more}')
        return (f'<article class="note"><h3>{e(p["name"])}</h3>'
                f'<p class="meta"><span class="pill">Completed</span>{e(", ".join(x for x in (p["entity"], p["x-years"]) if x))}</p>'
                f'<p class="res"><b>{e(p["x-figure"])}</b>{e(p["x-figure-label"])}</p>'
                f'<p>{e(p["description"])}</p>{how}</article>')

    notes = "".join(note(p) for p in newest(h))
    comps = "".join(f'<li><div><b>{e(s["name"])}</b><span>{e(s["text"])}</span></div>'
                    f'<span class="ok"><span class="dot"></span>Available</span></li>' for s in S["services"])

    today = h.groups()[0]["roles"][0]  # today's job stays open on a phone; the others fold

    def roles(g):
        multi, out = len(g["roles"]) > 1, []
        for r in g["roles"]:
            yr = f'<span class="yr">{e(r["x-years"])}</span>' if multi else ""
            sm = f'<p>{e(r["summary"])}</p>' if r.get("summary") else ""
            hl = f'<ul>{lis(r["highlights"], e)}</ul>' if r.get("highlights") else ""
            if hl and r is not today:
                hl = fold(e, "What I did", hl)
            out.append(f'<div class="role"><h4>{e(r["position"])}{yr}</h4>{sm}{hl}</div>')
        return "".join(out)

    def job(g):
        cls = ' class="now"' if g["end"] is None else ""
        was = f' <span class="was">{e(g["was"])}</span>' if g.get("was") else ""
        return f'<li{cls}><p class="v">{e(g["years"])}</p><div><h3>{e(g["name"])}{was}</h3>{roles(g)}</div></li>'

    def simple(when, title, sub, text=None, current=False):
        cls = ' class="now"' if current else ""
        t = f"<p>{e(text)}</p>" if text else ""
        return f'<li{cls}><p class="v">{e(when)}</p><div><h3>{e(title)}</h3><p class="pos">{e(sub)}</p>{t}</div></li>'

    jobs = "".join(job(g) for g in h.groups())
    side = "".join(simple(w["x-years"], w["name"], w["position"], w.get("summary"), not w.get("endDate")) for w in side_rows(h))
    earlier = "".join(simple(w["x-years"], w["name"], w["position"], w.get("summary")) for w in early)
    earlier = fold(e, f"{len(early)} roles before 2013", f'<ol class="log">{earlier}</ol>')
    edu = "".join(simple(f'{d["startDate"]} – {d["endDate"]}', d["institution"], f'{d["studyType"]}, {d["area"]}') for d in ed)
    g0 = h.groups()[0]
    via = S["how"][-1].rstrip(".")
    loc = B["location"]
    nav = anchors((("ai", "AI"), ("security", "Security"), ("uptime", "Uptime"), ("maintenance", "Projects"), ("components", "Services"),
                   ("work", "Experience"), ("clients", "Clients"), ("stack", "Stack"))) + '<a href="/resume/">Resume</a>'
    li, gh = h.ext(h.LI, "LinkedIn", "btn ghost"), h.ext(h.GH, "GitHub", "btn ghost")
    body = f"""<header class="top"><div class="in">
<a class="brand" href="#top"><img src="{PHOTO}" alt="" width="30" height="30">{e(B["name"])}</a>
<nav aria-label="Sections">{nav}</nav>
<a class="btn" href="{h.mailto}">Email me</a>
</div></header>
<main id="top">
<section class="band hero"><div class="in">
<div class="id">
<img class="face" src="{PHOTO}" alt="{e(B["name"])}" width="96" height="96">
<h1>{e(B["name"])}</h1>
<p class="role">{e(B["label"])}</p>
<p class="lede">{e(S["intro"])}</p>
</div>
<aside class="state" aria-label="Status">
<p class="ok"><span class="dot"></span>{e(S["status"]["headline"])}</p>
<dl>
<div><dt>Based in</dt><dd>{e(loc["city"])}, {e(loc["region"])}</dd></div>
<div><dt>Full-time</dt><dd>{e(g0["name"])}, since {g0["start"]}</dd></div>
<div><dt>Contracts</dt><dd>{e(via)}</dd></div>
</dl>
<p class="hello">{e(S["status"]["text"])}</p>
<p class="acts"><a class="btn" href="{h.mailto}">Email me</a>{li}{gh}</p>
</aside>
</div></section>
{ai_section(h, e)}{security_section(h, e)}<section class="band" id="uptime"><div class="in">
<div class="board">
<div class="bhead"><h2>Uptime, {y0} to today</h2><p class="legend"><i class="on"></i>In the role<i></i>Before or after</p></div>
<ol class="up">{board}</ol>
</div>
</div></section>
<section class="band sec" id="maintenance"><div class="in">
<h2>Completed projects</h2>
<p class="sub">Four moves, each planned and finished.</p>
<div class="notes">{notes}</div>
</div></section>
<section class="band sec" id="components"><div class="in cols">
<div>
<h2>Services</h2>
<p class="sub">What I take on as a contractor.</p>
<ul class="comp">{comps}</ul>
</div>
<aside class="panel">
<h3>How engagements run</h3>
<ul>{lis(S["how"], e)}</ul>
<h3>To start</h3>
<p>{e(S["start"])}</p>
<a class="btn" href="{h.mailto}">Email me</a>
</aside>
</div></section>
<section class="band sec" id="work"><div class="in">
<h2>Experience</h2>
<p class="sub">Every job, newest first. The same history as a printable page: <a href="/resume/">resume</a>.</p>
<ol class="log">{jobs}</ol>
<h3 class="part">Own businesses</h3>
<ol class="log">{side}</ol>
<h3 class="part">Earlier roles</h3>
{earlier}
<h3 class="part">Education</h3>
<ol class="log">{edu}</ol>
</div></section>
<section class="band sec" id="clients"><div class="in duo">
<div>
<h2>Clients</h2>
<p class="sub">{clients_sub(h)}</p>
<div class="cl">{clients(h, e)}</div>
</div>
<div id="stack">
<h2>Stack</h2>
<p class="sub">What I use day to day.</p>
<dl class="stack">{skills_dl(h, e)}</dl>
</div>
</div></section>
<section class="band contact" id="contact"><div class="in">
<div><h2>Get in touch</h2><p>{e(S["start"])}</p><p>{h.address()}</p></div>
<p class="acts"><a class="btn" href="{h.mailto}">Email me</a>{li}{gh}<a class="btn ghost" href="/resume/">Resume</a></p>
</div></section>
</main>
{foot(h, e, "/")}"""
    return dict(path="/", title=f'{B["name"]} · DevOps and cloud engineer', og_title=f'{B["name"]}: {B["label"]}',
                description=S["description"], css=["site"], fonts=SITE_FONTS, cls="home", body=body, person=True, og_type="profile")


# ---------------------------------------------------------------- /resume/: the printed CV

def resume(h, e):
    B, S, C = h.B, h.S, h.C
    a0, a1 = 2008.0, float(h.now[0] + 1)
    short = {"Postmedia Network": "Postmedia", "Mohawk College": "Mohawk", "McMaster University": "McMaster"}

    def dec(s, month=1, end=False):
        y, m = ym(s, month)
        return y + (m if end else m - 1) / 12

    def pack(bars):
        ends, out = [], []
        for name, a, b, off in sorted(bars, key=lambda t: t[1]):
            for k, last in enumerate(ends):
                if a >= last - 1 / 12 - 1e-6:
                    ends[k] = b
                    break
            else:
                k = len(ends)
                ends.append(b)
            out.append((name, a, b, off, k))
        return out, len(ends)

    groups = h.groups()
    jobs = []
    for g in groups:
        if g["key"] == "practice":
            continue
        a = min(dec(r["startDate"]) for r in g["roles"])
        b = a1 if g["end"] is None else max(dec(r["endDate"], end=True) for r in g["roles"])
        jobs.append((g["name"], a, b, False))
    jobs += [(w["name"], dec(w["startDate"]), dec(w["endDate"], end=True), False) for w in h.rows(("early",))]
    pr = next(g for g in groups if g["key"] == "practice")
    lanes = [("Jobs", jobs), ("Freelance", [(pr["name"], min(dec(r["startDate"]) for r in pr["roles"]), a1, False)]),
             ("Own business", [(w["name"], dec(w["startDate"]), dec(w["endDate"], end=True) if w.get("endDate") else a1, False) for w in side_rows(h)]),
             ("School", [(d["institution"], dec(d["startDate"], 9), dec(d["endDate"], 4, True), True) for d in C["education"]])]

    def lane(label, bars):
        placed, n = pack(bars)
        out = []
        for name, a, b, off, k in placed:
            lab = short.get(name, name)
            need = len(lab) * 7.3 + 14
            cls = " ".join(c for c, on in (("off", off), ("sm", (b - a) * 12 < need)) if on)
            text = e(lab) if (b - a) * 34 >= need else ""
            cattr = f' class="{cls}"' if cls else ""
            out.append(f'<b{cattr} style="left:{(a - a0) / (a1 - a0) * 100:.2f}%;width:{(b - a) / (a1 - a0) * 100:.2f}%;top:{k * 22}px" title="{e(name)}">{text}</b>')
        return f'<div class="lane"><span>{e(label)}</span><div class="track" style="height:{n * 22 - 4}px">{"".join(out)}</div></div>'

    ticks = "".join(f'<span{"" if (y - 2008) % 6 == 0 else " class=mn"} style="left:{(y - a0) / (a1 - a0) * 100:.2f}%">{y}</span>'
                    for y in range(2008, int(a1), 2))
    strip = "".join(lane(l, b) for l, b in lanes) + f'<div class="yrs"><span></span><div>{ticks}</div></div>'

    def group(g):
        was = f' <span class="was">({e(g["was"])})</span>' if g.get("was") else ""
        multi, rs = len(g["roles"]) > 1, []
        for r in g["roles"]:
            y = f'<span class="y">{e(r["x-years"])}</span>' if multi else ""
            sm = f'<p>{e(r["summary"])}</p>' if r.get("summary") else ""
            hl = f'<ul>{lis(r["highlights"], e)}</ul>' if r.get("highlights") else ""
            rs.append(f'<p class="pos">{e(r["position"])}{y}</p>{sm}{hl}')
        return f'<div class="ent"><div class="eh"><h3>{e(g["name"])}{was}</h3><span class="y">{e(g["years"])}</span></div>{"".join(rs)}</div>'

    def proj(p):
        more = f' {e(p["x-result"])}' if p.get("x-result") else ""
        return (f'<div class="ent"><div class="eh"><h3>{e(p["name"])}</h3><span class="y">{e(p["x-years"])}</span></div>'
                f'<p class="pos">{e(p["entity"])}</p><p>{e(p["description"])} {e(" ".join(p["highlights"]))}</p>'
                f'<p><span class="fig">{e(p["x-figure"])} {e(p["x-figure-label"])}.</span>{more}</p></div>')

    def small(name, years, pos, text=None):
        t = f"<p>{e(text)}</p>" if text else ""
        return f'<div class="ent"><div class="eh"><h3>{e(name)}</h3><span class="y">{e(years)}</span></div><p class="pos">{e(pos)}</p>{t}</div>'

    own = "".join(small(w["name"], w["x-years"], w["position"], w.get("summary")) for w in side_rows(h))
    earlier = "".join(small(w["name"], w["x-years"], w["position"], w.get("summary")) for w in h.rows(("early",)))
    edu = "".join(small(d["institution"], f'{d["startDate"]} – {d["endDate"]}', f'{d["studyType"]}, {d["area"]}') for d in C["education"])
    svc = "".join(f'<dt>{e(s["name"])}</dt><dd>{e(s["text"])}</dd>' for s in S["services"])
    loc = B["location"]
    nav = anchors((("work", "Experience"), ("projects", "Projects"), ("skills", "Skills"), ("clients", "Clients"), ("contract", "Contract work")))
    site = B["url"].split("//", 1)[1]
    body = f"""<div class="desk" id="top">
<header class="bar"><a class="nm" href="/">{e(B["name"])}</a><nav aria-label="Sections">{nav}</nav><a class="pdf" href="{PDF}">Download PDF</a></header>
<main class="sheet">
<header class="cvh">
<div><h1>{e(B["name"])}</h1><p class="role">{e(B["label"])}</p><p class="where">{e(loc["city"])}, {e(loc["region"])}</p></div>
<div class="me"><img src="{PHOTO}" alt="{e(B["name"])}" width="96" height="114">
<ul><li>{h.address()}</li><li><a href="{e(B["url"])}/">{e(site)}</a></li><li>{h.ext(h.LI, "linkedin.com/in/" + user(h, "LinkedIn"))}</li><li>{h.ext(h.GH, "github.com/" + user(h, "GitHub"))}</li></ul></div>
</header>
<section class="tl" aria-label="Timeline, 2008 to today">{strip}</section>
<section class="sec"><h2>Summary</h2><div><p class="lead">{e(B["summary"])}</p></div></section>
<section class="sec" id="work"><h2>Experience</h2><div>{"".join(group(g) for g in groups)}</div></section>
<section class="sec web" id="projects"><h2>Projects</h2><div>{"".join(proj(p) for p in newest(h))}</div></section>
<section class="sec short"><h2>Own businesses</h2><div>{own}</div></section>
<section class="sec short"><h2>Earlier roles</h2><div>{earlier}</div></section>
<section class="sec short"><h2>Education</h2><div>{edu}</div></section>
<section class="sec" id="skills"><h2>Skills</h2><dl class="skills">{skills_dl(h, e, wrap=False)}</dl></section>
<section class="sec web" id="clients"><h2>Clients</h2><div><p>{clients_sub(h)}</p><div class="cl">{clients(h, e)}</div></div></section>
<section class="sec web" id="contract"><h2>Contract work</h2><div>
<dl class="svc">{svc}</dl>
<div class="two"><div><h3>How I work</h3><ul>{lis(S["how"], e)}</ul></div>
<div><h3>To start</h3><p>{e(S["start"])}</p><p>{h.address()}</p></div></div>
</div></section>
</main>
<footer class="dfoot"><span>© {h.year} {e(B["name"])}</span><nav aria-label="Site"><a href="/">Home</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></nav></footer>
</div>"""
    return dict(path="/resume/", title=f'Resume · {B["name"]}', og_title=f'{B["name"]}: resume',
                description=f'Resume of {B["name"]}, {B["label"]} in {loc["city"]}: experience, projects, skills and education.',
                css=["resume"], fonts=RESUME_FONTS, cls="resume", body=body, person=True)


# ---------------------------------------------------------------- /privacy/ and /terms/: the Google app's policies

def legal(h, e, name, content, meta):
    path = f"/{name}/"
    body = f"""{simple_top(h, e, path)}
<main class="band legal"><div class="in"><article>
{content}</article></div></main>
{foot(h, e, path)}"""
    return dict(path=path, title=meta["title"], og_title=meta["title"], description=meta["description"],
                css=["site"], fonts=SITE_FONTS, cls="legal-page", body=body)


# ---------------------------------------------------------------- /404.html

def not_found(h, e):
    body = f"""{simple_top(h, e, "")}
<main class="band lost"><div class="in">
<p class="code">404</p>
<h1>This page isn't here</h1>
<p class="ok"><span class="dot"></span>Everything else is operational.</p>
<p class="acts"><a class="btn" href="/">Home</a><a class="btn ghost" href="/resume/">Resume</a></p>
</div></main>
{foot(h, e, "")}"""
    return dict(path="/404.html", title=f'Page not found · {h.B["name"]}', og_title=f'{h.B["name"]}', description="This page isn't here.",
                css=["site"], fonts=SITE_FONTS, cls="lost-page", body=body, noindex=True)



# ---------------------------------------------------------------- the switch: the site turned off

def splash(h, e, path):
    """What /, /resume/ and every unknown address show while site-switch.txt says off: the name, nothing more."""
    name = e(h.B["name"])
    body = f"""<canvas class="field" aria-hidden="true"></canvas>
<main class="splash"><div>
<p class="ok"><span class="dot"></span>tylerbailey.com</p>
<h1>{name}</h1>
<p class="reach"><a href="{e(h.mailto)}">{e(h.B["email"])}</a></p>
</div></main>
<footer class="foot"><div class="in"><span>© {h.year} {name}</span><nav aria-label="Site"><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></nav></div></footer>
<script src="/js/field.js" defer></script>"""
    return dict(path=path, title=h.B["name"], og_title=h.B["name"], description=h.B["name"],
                css=["site"], fonts=SITE_FONTS, cls="splash-page", body=body, noindex=True, theme="dark")
