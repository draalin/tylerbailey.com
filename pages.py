"""Page templates for tylerbailey.com, fed by site.json through build.H.

Each page function returns a dict that build.document() wraps in the shared <head>: path, title, og_title, description,
cls and body, and optionally theme, noindex, person and refresh.
Every internal link is root-absolute ("/privacy/"), because GitHub Pages serves 404.html at any depth.
Jobs, clients and skills live on LinkedIn and in the resume, so a change there needs none here.
"""
import math

PDF = "/downloads/Tyler_Bailey_Resume.pdf"
PHOTO = "/assets/photo.jpg"


def foot(h, e, here):
    links = "".join(f'<a href="{p}">{t}</a>' for p, t in (("/", "Home"), ("/privacy/", "Privacy"), ("/terms/", "Terms")) if p != here)
    return f'<footer class="foot"><div class="in"><span>© {h.year} {e(h.name)}</span><nav aria-label="Site">{links}</nav></div></footer>'


def simple_top(h, e, here):
    """The header of the privacy, terms and 404 pages."""
    current = {here: ' aria-current="page"'}
    links = "".join(f'<a href="{p}"{current.get(p, "")}>{t}</a>' for p, t in (("/", "Home"), ("/privacy/", "Privacy"), ("/terms/", "Terms")))
    return (f'<header class="top"><div class="in"><a class="brand" href="/"><img src="{PHOTO}" alt="" width="30" height="30">{e(h.name)}</a>'
            f'<nav aria-label="Site">{links}</nav></div></header>')


# ---------------------------------------------------------------- the skyline: Toronto in status-page uptime bars

STEP, BAR, BASE, TALL = 11, 7, 312, 372  # one bar every 11 units, 7 wide; the ground, and the height with the reflection
# bar heights from west to east, the stadium's dome (15 bars) and the CN Tower's gap left open
WEST = [26, 30, 30, 22, 38, 38, 44, 28, 34, 34, 48, 48, 30, 40, 40, 52, 36, 44, 44, 58, 58, 40, 50, 50, 64, 64, 46, 72, 72, 84,
        58, 96, 96, 96, 70, 112, 112, 82, 124, 124, 90, 104, 138, 138, 118, 150, 150, 98, 132, 132, 146, 108, 74]
DOME = [round(34 + 58 * math.sqrt(max(0, 1 - ((k - 7) / 7.6) ** 2))) for k in range(15)]
EAST = [128, 160, 160, 142, 184, 184, 184, 150, 214, 214, 214, 214, 166, 196, 196, 208, 172, 172, 232, 232, 204, 204, 158, 186,
        186, 200, 146, 168, 168, 134, 152, 152, 124, 138, 108, 118, 92, 108, 108, 82, 126, 126, 134, 88, 102, 102, 78, 118, 118,
        84, 70, 82, 82, 60, 94, 94, 66, 54, 68, 68, 46, 56, 56, 40, 48, 36, 42, 30]
SUBURB = 74  # more low bars on each side, for wide screens


def skyline():
    """An inline SVG with the tower in the middle, so a phone sees the tower and downtown, and a wide screen the suburbs too."""
    low = [round(16 + 24 * abs(math.sin(k * 1.9) * math.cos(k * .53))) for k in range(SUBURB)]
    west, east = low[::-1] + WEST + DOME, EAST + low
    at = {-3 - k: v for k, v in enumerate(reversed(west))} | {3 + k: v for k, v in enumerate(east)}
    at |= {-2: 30, -1: 58, 1: 58, 2: 30}  # the tower's feet

    def bar(i, v):
        x, r = i * STEP - BAR / 2, 2.5
        return f"M{x:g} {BASE}v{r - v:g}q0-{r} {r}-{r}h{BAR - 2 * r:g}q{r} 0 {r} {r}v{v - r:g}z"

    waves = {}  # (how far from the tower, how bright): the bars rise from the middle outwards (site.css: .rise)
    for i, v in sorted(at.items()):
        waves.setdefault((min(15, abs(i) // 9), 1 if v > 150 else .84 if v > 80 else .66), []).append(bar(i, v))
    paths = "".join(f'<path class="rise" style="--w:{w}" opacity="{o}" d="{"".join(d)}"/>' for (w, o), d in sorted(waves.items()))

    def box(x, top, w, tall, r=2.5):
        return f'<rect x="{x:g}" y="{BASE - top:g}" width="{w:g}" height="{tall:g}" rx="{r}"/>'

    tower = box(-3.5, 238, 7, 238) + box(-1.5, 300, 3, 64, 1.5) + box(-9, 236, 18, 8)
    tower += "".join(box(d * STEP - 3.5, b, 7, b - a) for d, a, b in ((-1, 176, 202), (1, 176, 202), (-2, 182, 196), (2, 182, 196)))
    half = (len(west) + 3) * STEP
    return f"""<div class="sky" aria-hidden="true"><svg viewBox="{-half} 0 {2 * half} {TALL}" xmlns="http://www.w3.org/2000/svg"><defs>
<linearGradient id="sky-green" gradientUnits="userSpaceOnUse" x1="0" y1="12" x2="0" y2="{BASE}"><stop offset="0" stop-color="#7ee787"/><stop offset=".45" stop-color="#3fb950"/><stop offset="1" stop-color="#1f7a35"/></linearGradient>
<linearGradient id="sky-fade" gradientUnits="userSpaceOnUse" x1="0" y1="{BASE}" x2="0" y2="{TALL}"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="sky-water" maskUnits="userSpaceOnUse" x="{-half}" y="{BASE}" width="{2 * half}" height="{TALL - BASE}"><rect x="{-half}" y="{BASE}" width="{2 * half}" height="{TALL - BASE}" fill="url(#sky-fade)"/></mask></defs>
<g id="sky-bars" fill="url(#sky-green)">{paths}<g class="rise" style="--w:0">{tower}</g></g>
<g mask="url(#sky-water)"><use href="#sky-bars" transform="matrix(1 0 0 -1 0 {2 * BASE + 4})"/></g></svg></div>"""


# ---------------------------------------------------------------- /: who he is and how to reach him

def home(h, e):
    S, half = h.S, len(h.S["skills"]) // 2
    profiles = "".join(f'<a class="btn ghost" href="{e(url)}" target="_blank" rel="me noopener">{e(name)}</a>' for name, url in S["profiles"].items())
    # the two halves of a line stack on a phone, and the dot between them goes (site.css: .pair)
    role = f'<span>{e(S["title"])}</span><i> · </i><span>{e(S["location"]["city"])}, {e(S["location"]["region"])}</span>'
    skills = "<i> · </i>".join(f'<span>{e(" · ".join(part))}</span>' for part in (S["skills"][:half], S["skills"][half:]))
    body = f"""<main>
<p class="ok"><span class="dot"></span>{e(S["status"])}</p>
<img class="face" src="{PHOTO}" alt="" width="112" height="112">
<h1>{e(h.name)}</h1>
<p class="role pair">{role}</p>
<p class="lede">{e(S["intro"])}</p>
<p class="skills pair">{skills}</p>
<div class="reach"><a class="btn" href="{h.mailto}">{e(S["email"])}</a>{profiles}<a class="btn ghost" href="{PDF}">Resume</a></div>
</main>
{skyline()}
{foot(h, e, "/")}"""
    return dict(path="/", title=f"{h.name} · DevOps and cloud engineer", og_title=f'{h.name}: {S["title"]}',
                description=S["description"], cls="home", body=body, person=True, og_type="profile", theme="dark")


# ---------------------------------------------------------------- /resume/: it was a page until 2027, and old links still open it

def resume(h, e):
    body = f"""{simple_top(h, e, "")}
<main class="band lost"><div class="in">
<h1>The resume is a PDF now</h1>
<p class="ok">It opens by itself in a moment.</p>
<p class="acts"><a class="btn" href="{PDF}">Open it now</a><a class="btn ghost" href="/">Home</a></p>
</div></main>
{foot(h, e, "")}"""
    return dict(path="/resume/", title=f"Resume · {h.name}", og_title=f"{h.name}: resume", description=f"The resume of {h.name}, as a PDF.",
                cls="lost-page", body=body, noindex=True, refresh=PDF)


# ---------------------------------------------------------------- /privacy/ and /terms/: the Google app's policies

def legal(h, e, name, content, meta):
    path = f"/{name}/"
    body = f"""{simple_top(h, e, path)}
<main class="band legal"><div class="in"><article>
{content}</article></div></main>
{foot(h, e, path)}"""
    return dict(path=path, title=meta["title"], og_title=meta["title"], description=meta["description"], cls="legal-page", body=body)


# ---------------------------------------------------------------- /404.html

def not_found(h, e):
    body = f"""{simple_top(h, e, "")}
<main class="band lost"><div class="in">
<p class="code">404</p>
<h1>This page isn't here</h1>
<p class="ok"><span class="dot"></span>Everything else is operational.</p>
<p class="acts"><a class="btn" href="/">Home</a></p>
</div></main>
{foot(h, e, "")}"""
    return dict(path="/404.html", title=f"Page not found · {h.name}", og_title=h.name, description="This page isn't here.",
                cls="lost-page", body=body, noindex=True)


# ---------------------------------------------------------------- the switch: the site turned off

def splash(h, e, path):
    """What /, /resume/ and every unknown address show while site-switch.txt says off: the name, nothing more."""
    body = f"""<canvas class="field" aria-hidden="true"></canvas>
<main class="splash"><div>
<p class="ok"><span class="dot"></span>tylerbailey.com</p>
<h1>{e(h.name)}</h1>
<p class="mail"><a href="{h.mailto}">{e(h.S["email"])}</a></p>
</div></main>
<footer class="foot"><div class="in"><span>© {h.year} {e(h.name)}</span><nav aria-label="Site"><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a></nav></div></footer>
<script src="/js/field.js" defer></script>"""
    return dict(path=path, title=h.name, og_title=h.name, description=h.name, cls="splash-page", body=body, noindex=True, theme="dark")
