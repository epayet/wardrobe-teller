---
id: m1-04-tomorrow-tab
milestone: m1-first-version
difficulty: 5
depends_on: [m1-03-today-page]
files:
  - wardrobe/views.py
  - wardrobe/templates/wardrobe/today.html
  - wardrobe/static/wardrobe/today.css
  - tests/test_views.py
tests:
  - tests/test_views.py
---

## Goal
Add Today and Tomorrow tabs to the page, so she can choose her clothes the night before.

## Context
- The picture: `.softfield/cards/m1-mockup/today-page.html`, Proposed, states "Thu 19 Nov (rain)" and "Tomorrow tab (stretch)": the two tabs under the header.
- `.softfield/cards/m1-first-version.md`, Decision 5.
- `wardrobe/views.py`: `home`. `get_forecast()` in wardrobe/weather.py already gives today then tomorrow.
- The saved forecast in tests has tomorrow as 2026-11-20.

## Done when
- `/` and `/?day=anything-else` show today, with the Today tab marked as the current one.
- `/?day=tomorrow` shows "Friday 20 November", "Drizzle", "5–9°C", "feels like 4–6°C", Shoes "Ankle boots", Bring "Scarf · A small umbrella, just in case", with the Tomorrow tab marked.
- The tabs are plain links (`/` and `/?day=tomorrow`), with no JavaScript.
- When the forecast has only one day, or none, `/?day=tomorrow` shows "No forecast right now" and still answers 200.
- the listed `tests:` pass, and fail without the change
- all gates pass

**Keep today's page exactly as m1-03 left it apart from the tabs.**

```yaml
# --- runner ---
result: done
attempts: 1
duration_s: 363
gate_failures: []
tokens: 400431
```
