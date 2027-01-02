"""Page templates for tylerbailey.com, fed by site.json through build.H.

Each page function returns a dict that build.document() wraps in the shared <head>: path, title, og_title, description,
cls and body, and optionally theme, noindex, person and og_type.
Every internal link is root-absolute ("/privacy/"), because GitHub Pages serves 404.html at any depth.
Jobs, skills and clients live on LinkedIn and in the resume, a one-page PDF that's made elsewhere and committed here.
"""


def foot(h, e, here):
    links = "".join(f'<a href="{p}">{t}</a>' for p, t in (("/", "Home"), ("/privacy/", "Privacy"), ("/terms/", "Terms")) if p != here)
    return f'<footer class="foot"><div class="in"><span>© {h.year} {e(h.name)}</span><nav aria-label="Site">{links}</nav></div></footer>'


# ---------------------------------------------------------------- /: the splash page, which every unknown address shows too

def home(h, e, path="/"):
    """His name, his email, LinkedIn and the resume, over a moving field of uptime ticks (js/field.js)."""
    title = f'{h.name} · {h.S["title"]}'
    body = f"""<canvas class="field" aria-hidden="true"></canvas>
<main class="splash"><div>
<p class="ok"><span class="dot"></span>{e(h.S["url"].split("//", 1)[1])}</p>
<h1>{e(h.name)}</h1>
<p class="links"><a href="{h.mailto}">{e(h.S["email"])}</a><a href="{e(h.S["linkedin"])}" target="_blank" rel="me noopener">LinkedIn</a><a href="{h.pdf}" target="_blank">Resume</a></p>
</div></main>
{foot(h, e, "/")}
<script src="/js/field.js" defer></script>"""
    return dict(path=path, title=title, og_title=title, description=f'{h.name}, {h.S["title"]} in {h.S["location"]["city"]}: {h.S["skills"]}.',
                cls="splash-page", body=body, theme="dark", person=path == "/", noindex=path != "/", og_type="profile")


def resume(h, e):
    """An address that never changes, for LinkedIn and anywhere else: the splash page, which opens the PDF by itself."""
    return dict(home(h, e, "/resume/"), title=f"Resume · {h.name}", og_title=f"{h.name}: resume", description=f"The one-page resume of {h.name}.", refresh=h.pdf)


# ---------------------------------------------------------------- /privacy/ and /terms/: the Google app's policies

def legal(h, e, name, content, meta):
    path = f"/{name}/"
    links = "".join(f'<a href="{p}"{" aria-current=" + chr(34) + "page" + chr(34) if p == path else ""}>{t}</a>'
                    for p, t in (("/", "Home"), ("/privacy/", "Privacy"), ("/terms/", "Terms")))
    body = f"""<header class="top"><div class="in"><a class="brand" href="/"><span class="dot"></span>{e(h.name)}</a><nav aria-label="Site">{links}</nav></div></header>
<main class="band legal"><div class="in"><article>
{content}</article></div></main>
{foot(h, e, path)}"""
    return dict(path=path, title=meta["title"], og_title=meta["title"], description=meta["description"], cls="legal-page", body=body)
