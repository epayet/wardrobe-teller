---
id: m3-04-pages-deploy
milestone: m3-how-hard-would-it-be-to
difficulty: 3
agent: lead
depends_on: [m3-03-edition-why]
files:
  - .github/workflows/pages.yml
  - wardrobe/static/index.html
tests:
  - tests/test_views.py
---

## Goal
Publish the static edition to GitHub Pages, from the public repository, on every push to `main`.

## Context
- `.softfield/adr/01-static-edition-on-github-pages.md`, items 2, 6 and 8.
- GitHub's own Pages actions only (`actions/checkout`, `actions/configure-pages`, `actions/upload-pages-artifact` with `path: wardrobe/static`, `actions/deploy-pages`), pinned to a major version; permissions `contents: read`, `pages: write`, `id-token: write`; on push to `main` and by hand (`workflow_dispatch`). Nothing else from the repo is uploaded.
- `wardrobe/static/index.html`: a one-line redirect (`<meta http-equiv="refresh">`) to edition/index.html, so the site's address opens the edition.

## Done when
- `.github/workflows/pages.yml` uploads `wardrobe/static` and nothing else, and needs no secret.
- `wardrobe/static/index.html` sends the browser to edition/index.html (a test in `tests/test_views.py` reads it).
- the listed `tests:` pass, and fail without the change
- all gates pass

**No agent pushes or enables Pages: the owner does, once.**

```yaml
# --- runner ---
result: done
agent: lead
attempts: 1
```
