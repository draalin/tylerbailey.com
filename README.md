# tylerbailey.com

[![Site](https://github.com/draalin/tylerbailey.com/actions/workflows/pages.yml/badge.svg?branch=main)](https://github.com/draalin/tylerbailey.com/actions/workflows/pages.yml)

Tyler Bailey's website, a splash page over a moving field of status-page uptime ticks: **[tylerbailey.com](https://tylerbailey.com)**

It has his name, his email, a link to LinkedIn and a one-page resume. Jobs, skills and clients live in those two, so a
change there needs none in the code here: only the PDF is swapped.

One Python script builds it from one JSON file, with nothing but the standard library. GitHub Actions checks and
publishes it, and Cloudflare sits in front with HTTPS and strict security headers.

```mermaid
flowchart TB
  src["site.json (the words), pages.py and css/ (the layout)"] -->|"each push"| build["build.py makes the pages"]
  build -->|"on main, when every check passes"| ghp["GitHub Pages"]
  infra["infra/: Cloudflare's settings as code"] -.->|"tofu apply, by hand"| cf
  ghp --> cf["Cloudflare adds HTTPS and the security headers"]
  live["build.py --live, after a publish and on Mondays"] -.->|checks| cf
  cf --> visitor(["Visitor"])
```

## Pages

| Address | What it is | Made by |
|---|---|---|
| `/` | The splash page: name, email, LinkedIn, resume | `pages.home` |
| `/resume/` | Opens the PDF. This address never changes, so other sites can link to it | `pages.resume` |
| `/downloads/Tyler_Bailey_Resume.pdf` | The one-page resume. Printed elsewhere from the same source as the one he sends out, then committed | `downloads/` |
| `/404.html` | The splash page again, for every unknown address | `pages.home` |
| `/privacy/`, `/terms/` | The policies of the "Tyler Bailey" Google sign-in app. Its Google settings link to these two addresses, so both the addresses and the wording stay as they are | `pages.legal`, from `content/` |
| `/.well-known/security.txt` | Who to tell about a security problem. It runs out a year after each build | `build.security_txt` |

## Build it

```sh
python3 build.py            # build into dist/
python3 build.py --serve    # build, then serve on http://127.0.0.1:8000 (PORT to change it), 404s and headers like the live site
python3 build.py --check    # check what's in dist/
python3 build.py --live     # check the published site
git config core.hooksPath .githooks    # once per clone: the commit checks below
```

## What's checked

| When | What | Where |
|---|---|---|
| each commit | no secrets (gitleaks), and no private client's name in the files or the message | `.githooks/` |
| each push | every link and #anchor, required files, the policy wording, a one-page PDF with no phone number, and nothing the content policy would block | `build.py --check` |
| each push | no secrets in the whole history, the workflow's own security (zizmor), and the Cloudflare code (`tofu validate`) | `.github/workflows/pages.yml` |
| each push, and weekly | security bugs in the code and the workflow | CodeQL (repository settings) |
| after a publish, and on Mondays | the live site: every address, the redirects to HTTPS, the security headers, and `security.txt`'s expiry | `build.py --live` |
| monthly | newer versions of the actions, tools and Cloudflare provider, in one pull request | `.github/dependabot.yml` |

A failed check on `main` stops the publish, and the site stays as it was. GitHub pauses the Monday run after 60 days
without a commit, and emails first.

## Where things live

- **Words:** `site.json`, all of them but the two policies in `content/`.
- **Layout:** `pages.py` builds each page, `css/site.css` styles them all, and `js/field.js` draws the splash page's moving ticks.
- **Fonts:** `assets/fonts/`, all under the SIL Open Font License (texts beside them). Geist and Geist Mono are cut from
  the originals to Latin letters plus arrows.
- **Images:** `assets/`. `tools/make_images.py` draws the icons and the link-preview card (`og.png`): run it by hand after
  changing how the splash page looks, then commit the results.

## Publishing

A push to `main` publishes: `.github/workflows/pages.yml` builds the pages, runs the checks and deploys to GitHub Pages, in
about two minutes. A push to any other branch only runs the checks.

The workflow holds no secrets. Its jobs can only read the code, except the publish job, which runs one action, GitHub's
own. `.github/workflows/actions.lock` records the exact commit of every action, so a moved tag can't change what runs.
After changing a `uses:` line, run `gh actions-lock` ([GitHub's extension](https://github.com/github/gh-actions-lock)).

Repository settings, set once:
- **Pages:** the source is GitHub Actions and the custom domain is `tylerbailey.com`. *Enforce HTTPS* stays off: Cloudflare's
  proxy sits in front, so GitHub can't issue a certificate. Cloudflare serves HTTPS (SSL mode Full).
- **Actions:** only GitHub's own actions may run, each at an exact commit, and an outsider's pull request waits for approval.
- **Branches:** `main` can't be deleted or force-pushed.
- **Security:** secret scanning with push protection, Dependabot alerts, CodeQL, and private vulnerability reports.

## Cloudflare

`infra/` holds the settings as OpenTofu code: HTTPS only (with HSTS), TLS 1.2 or newer, and the security headers. The headers
themselves are in `infra/headers.json`. `build.py --serve` sends them too, so a local preview shows what the content policy
would block, and `build.py --live` compares them with what the live site sends.

```sh
cd infra
export CLOUDFLARE_API_TOKEN=... TF_VAR_zone_id=...
tofu init && tofu plan      # then tofu apply
```

The state is a local file and stays out of git. DNS and mail routing aren't managed here.

The content policy allows the site's own files and Cloudflare's page counter, nothing else. A page that needs another
site's file needs a change there first, applied before the page is published.
