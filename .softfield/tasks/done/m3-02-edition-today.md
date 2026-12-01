---
id: m3-02-edition-today
milestone: m3-how-hard-would-it-be-to
difficulty: 6
agent: lead
depends_on: [m3-01-edition-rules]
files:
  - wardrobe/static/edition/index.html
  - wardrobe/static/edition/views.js
  - wardrobe/static/edition/main.js
  - tests/conftest.py
  - tests/test_views.py
tests:
  - tests/test_views.py
---

## Goal
The edition's today page, built as the worked example for the edition: `index.html` holds the markup with slots, `todayView()` gives its texts and links, `main.js` fetches and fills them in.

## Context
- `.softfield/adr/01-static-edition-on-github-pages.md` (items 2, 5, 6 and 7) and `.softfield/cards/m3-how-hard-would-it-be-to.md`, Decisions 1, 5, 6 and 7.
- The markup to copy, with its class names, so `wardrobe/static/wardrobe/today.css` styles it unchanged: `wardrobe/templates/wardrobe/today.html`; `home` in `wardrobe/views.py` for what each slot holds.
- `index.html` links the shared CSS by relative path (../wardrobe/today.css), carries a CSP meta (`default-src 'self'; connect-src 'self' https://api.open-meteo.com`), and loads rules.js, views.js and main.js in that order.
- `main.js` fetches ../rules.json and either saved-forecast.json (with saved=1) or Open-Meteo's URL as `wardrobe/weather.py` builds it (`redirect: "error"`); any failure gives `[]`.
## Done when
- `todayView(rules, days, "today")` for the saved forecast gives "Thursday 19 November", "Wool coat", "Umbrella · Scarf", the why line `/` shows, and the chips Cold, Rain likely, Calm, Steady with the link why.html.
- With "tomorrow": "Friday 20 November", the Tomorrow tab active, the why link why.html?day=tomorrow; links keep saved=1 when it is set.
- With `[]`, or "tomorrow" and one day: "No forecast right now" and no outfit.
- `/static/edition/index.html` answers 200 from the Django app, and has no inline script.
- `main.js` never uses `innerHTML`.
- the listed `tests:` pass, and fail without the change
- all gates pass

**The view gives texts and links only; the markup stays in `index.html`.**

```yaml
# --- runner ---
result: done
agent: lead
attempts: 1
```
