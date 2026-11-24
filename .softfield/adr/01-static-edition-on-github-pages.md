# ADR 01: A static edition, in HTML and JavaScript, on GitHub Pages

- **Status:** Accepted (by the owner, 2026-11-24)
- **Date:** 2026-11-20 (revised 2026-11-23 with the owner)
- **Deciders:** project owner (accepts), Claude (drafts)
- **Evidence:** the owner's note on M3 (`.softfield/cards/m3-how-hard-would-it-be-to.md`): "a html and JavaScript only version that I could deploy on GitHub pages … if we want to improve the backend with ai at some point, a frontend only version might be interesting enough for now".

## Context
The app is Django, served from the home machine, reachable on the home Wi-Fi only (ADR 00 items 2, 7 and 8), with no JavaScript (`.softfield/project.md`). The owner wants a version with no server that GitHub Pages can host, so it opens anywhere, and that stays rule-based if the Django app later gets AI. The rules are about 300 lines of Python (`wardrobe/outfit.py`), the forecast one call to Open-Meteo, which answers browsers directly with no key.

## Decisions
1. **A second edition, beside the Django app, not instead of it.** Plain HTML, CSS and JavaScript in `wardrobe/static/edition/`: no framework, no build step, no package manager, no third-party script. It shows `/` and `/why` as the Django app does, for today and tomorrow. The Django app stays the main one and the only one with her data. This amends ADR 00 item 2 and the project rule "no JavaScript": JavaScript is allowed in `wardrobe/static/edition/` only.
2. **The CSS is shared, not copied.** The edition's pages link `../wardrobe/today.css` and `../wardrobe/why.css`; the whole `wardrobe/static/` folder is what GitHub Pages serves, so both editions always look the same.
3. **The rules' values live in one file, `wardrobe/static/rules.json`, read by both languages.** The six bands and their clothes, every threshold, every item and every sentence the rules say. `wardrobe/outfit.py` and `wardrobe/static/edition/rules.js` each keep only the four questions' logic (about 60 lines each), which read that file. JSON because both languages read it with nothing added (TOML and YAML need a parser library in the browser). Changing a band, a threshold or a word is one edit in one file.
4. **The logic is checked across the two languages.** `tests/test_outfit.py` runs `rules.js` inside pytest with `mini-racer` (a dev dependency: V8 in a Python wheel, no Node) over every band, rain, wind and swing answer and each threshold, and fails when the two disagree.
5. **The markup is in the HTML files, the script only fills in text.** `index.html` and `why.html` hold the page's markup, copied from the Django templates, with marked slots (`data-text="coat"`) and `<template>` elements for lists. `views.js` turns a forecast into a plain object of texts and links, as a Django view gives its template a context; `main.js` puts each text in its slot with `textContent`, never `innerHTML`, so nothing in a forecast can become markup or code. The views are tested in pytest like the rules; the filling-in is checked by the review's pictures.
6. **The edition is public and holds nothing about her.** Anyone with the address can open it; it stores nothing, has no likes or dislikes, and the browser calls only `https://api.open-meteo.com` (a Content-Security-Policy in each page allows that host and the site itself, nothing else; redirects are refused). If likes ever come to the edition, they need a new ADR: they could only live in her phone's browser.
7. **Tests and the review's pictures never call Open-Meteo.** With `?saved=1` the edition reads `wardrobe/static/edition/saved-forecast.json`, a copy of `tests/fixtures/open_meteo_london.json` that a test keeps identical. The Django app serves the edition at `/static/edition/…`, so the review's pictures (`[shots]`) need no second server.
8. **Deployed by GitHub Actions from a public repository.** `.github/workflows/pages.yml` publishes `wardrobe/static/` to GitHub Pages on every push to `main`, and nothing else from the repo. The owner creates the public GitHub repository, pushes, and sets Pages' source to "GitHub Actions"; no agent pushes.

## Settled with the owner (2026-11-23)
- The rules as a shared file, not two copies (item 3): the values move to `rules.json`; the four questions stay code in both languages, because a rule engine that reads conditions from a file would be more code, in two languages, than the rules themselves.
- Templates, not HTML in code (item 5): the markup stays in HTML files.
- The repository is public (item 8): `.softfield/` and the commit history are public with it; nothing secret is committed (`.data/` is ignored).

## Cost and risk
- The four questions' logic still exists twice; the parity test makes a slip fail the checks, not her morning.
- The edition's markup is a copy of the Django templates: a change to one page's layout is two edits, which the review's pictures compare.
- One small dev dependency (`mini-racer`); if it has no wheel for this machine, `quickjs` is the fallback, same use.

## What doesn't change
- The Django app's pages, its data and its home-Wi-Fi reach; `suggest()` and `explain()` give the same results as today.
- No AI anywhere (ADR 00 item 3); the edition is rules only, by design.
- London only, womenswear only, the calm light look.
