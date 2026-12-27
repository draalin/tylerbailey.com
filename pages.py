"""Page templates for tylerbailey.com, fed by site.json through build.H.

Each page function returns a dict that build.document() wraps in the shared <head>: path, title, og_title, description,
cls and body, and optionally theme, noindex, person and og_type.
Every internal link is root-absolute ("/privacy/"), because GitHub Pages serves 404.html at any depth.
Jobs, skills and clients live on LinkedIn, so a change there needs none here.
"""


def foot(h, e, here):
    links = "".join(f'<a href="{p}">{t}</a>' for p, t in (("/", "Home"), ("/privacy/", "Privacy"), ("/terms/", "Terms")) if p != here)
    return f'<footer class="foot"><div class="in"><span>© {h.year} {e(h.name)}</span><nav aria-label="Site">{links}</nav></div></footer>'


# ---------------------------------------------------------------- /: the splash page, which every unknown address shows too

def home(h, e, path="/"):
    """His name, his email and LinkedIn, over a moving field of uptime ticks (js/field.js)."""
    title = f'{h.name} · {h.S["title"]}'
    body = f"""<canvas class="field" aria-hidden="true"></canvas>
<main class="splash"><div>
<p class="ok"><span class="dot"></span>{e(h.S["url"].split("//", 1)[1])}</p>
<h1>{e(h.name)}</h1>
<p class="links"><a href="{h.mailto}">{e(h.S["email"])}</a><a href="{e(h.S["linkedin"])}" target="_blank" rel="me noopener">LinkedIn</a></p>
</div></main>
{foot(h, e, "/")}
<script src="/js/field.js" defer></script>"""
    return dict(path=path, title=title, og_title=title, description=f'{h.name}, {h.S["title"]} in {h.S["location"]["city"]}.',
                cls="splash-page", body=body, theme="dark", person=path == "/", noindex=path != "/", og_type="profile")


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
