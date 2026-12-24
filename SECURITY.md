# Security

Found a problem with [tylerbailey.com](https://tylerbailey.com) or this code? Please tell me privately:

- **On GitHub:** *Report a vulnerability*, on this repo's **Security** tab.
- **By email:** tyler@tylerbailey.com, the address in the site's [security.txt](https://tylerbailey.com/.well-known/security.txt).

Say what you saw, and how to see it again.

**What's here:** a static site. It has no sign-in, no forms and no database, and this repo holds no secrets. The likeliest
problems are in the build workflow (`.github/workflows/`), the response headers (`infra/headers.json`) and the DNS records.

Please don't test with load, scans of other people's systems (GitHub's or Cloudflare's), or social engineering.
