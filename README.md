# tylerbailey.com

Tyler Bailey's website, laid out as a service status page with his career as the services. One Python
script builds it from `career.json` using only the standard library. GitHub Actions publishes it to
GitHub Pages, and Cloudflare sits in front.

## Pages

| Address | What it is | Made by |
|---|---|---|
| `/` | The status page: AI platforms, security, uptime board from 2008, completed migrations, services, changelog, clients by industry, stack | `pages.home` |
| `/resume/` | The CV. Printed, it becomes `/downloads/Tyler_Bailey_Resume.pdf` (3 pages, letter) | `pages.resume` |
| `/privacy/`, `/terms/` | The policies of the "Tyler Bailey" Google sign-in app. Its Google settings link to these two addresses, so keep both addresses and keep the wording as it is | `content/*.html` |
| `/404.html` | Page not found | `pages.not_found` |
| `/.well-known/security.txt` | Who to tell about a security problem. It expires a year after each build | `build.security_txt` |

## Build

```sh
python3 build.py            # build into dist/
python3 build.py --pdf      # also print the resume PDF (needs Chrome or Chromium; set CHROME_BIN to pick one)
python3 build.py --check    # links and #anchors, required files, the policy wording, valid JSON-LD, a 3-page PDF at most,
                            # and nothing the content policy would block (other sites' files, inline scripts)
python3 build.py --serve    # serve dist/ on http://127.0.0.1:8000 (PORT to change it), 404s like GitHub Pages
```

## Where things live

- **Words:** `career.json`, in [JSON Resume](https://jsonresume.org/schema) format plus a few `x-` fields:
  - `x-site`: the home page's wording, including the status card's headline and line.
  - `x-ai`, `x-security`: the two sections of those names.
  - `x-clients`: clients, grouped by how the work came in.
  - Clients are described by industry and never named.
- **Layout:**
  - `pages.py` builds each page.
  - `css/site.css` styles every page but the resume.
  - `css/resume.css` styles the resume and its print layout.
  - On phones, long lists sit behind one line that opens (`pages.fold`, `.fold` in the css). There's no script on the site,
    except `js/field.js` on the splash page.
- **Fonts:** `assets/fonts/`, all under the SIL Open Font License (texts beside them). Geist and Geist Mono are cut from
  the originals to Latin letters plus arrows.
- **Images:** `assets/`.
  - The icons and the link-preview card (`og.png`) are drawn by `tools/make_images.py`.
  - Run it by hand after changing the name, title or status line, then commit the results.

## Publishing

`.github/workflows/pages.yml` runs on every push to `main`. It builds the pages, prints the PDF with the
runner's Chrome, runs the checks and deploys to GitHub Pages.

Repository settings, set once:
- Settings > Pages > Source: **GitHub Actions**.
- Custom domain: `tylerbailey.com`.
- Enforce HTTPS stays off: Cloudflare's proxy sits in front, so GitHub can't issue a certificate.
  Cloudflare serves HTTPS (SSL mode Full).

DNS stays at Cloudflare.

## Cloudflare settings and headers

`infra/` holds them as OpenTofu code: https only (with HSTS), TLS 1.2 or newer, and the security headers. The headers
themselves are in `infra/headers.json`, which `build.py --serve` also sends, so a local preview shows what the content
policy would block.

```sh
cd infra
export CLOUDFLARE_API_TOKEN=... TF_VAR_zone_id=...
tofu init && tofu plan      # then tofu apply
```

The state is a local file and stays out of git. DNS and mail routing aren't managed here.

The content policy allows the site's own files and Cloudflare's page counter, nothing else. A page that needs another
site's file needs a change there first, published before the page.

## Turning the site on and off

`site-switch.txt` holds one word:

- `on`: the site as described above.
- `off`: a dark splash page with just the name and the email, at `/`, `/resume/` and every unknown
  address.
  - `/privacy/` and `/terms/` stay up, because the Google sign-in app needs them.
  - The resume PDF and the link-preview card come down; the card shows the career.
  - Search engines are asked not to index the splash.

To flip it, change the word and commit to `main`. On github.com that's the pencil on the file. The
workflow publishes the change in about two minutes.

Any other word stops the build. `--check` fails if the splash shows while the site is on, or if any
of the site shows while it's off.

Preview the splash locally with `SITE_SWITCH=off python3 build.py --serve`.
