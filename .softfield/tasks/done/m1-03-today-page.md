---
id: m1-03-today-page
milestone: m1-first-version
difficulty: 7
depends_on: [m1-01-forecast, m1-02-outfit-rules]
files:
  - wardrobe/views.py
  - wardrobe/templates/wardrobe/today.html
  - wardrobe/static/wardrobe/today.css
  - tests/test_views.py
tests:
  - tests/test_views.py
---

## Goal
Replace the "is set up" placeholder at `/` with the page: today's London weather and the outfit for it.

## Context
- The picture to build: `.softfield/cards/m1-mockup/today-page.html`, Proposed, states "Thu 19 Nov (rain)" and "Forecast missing". Copy its look (the `.app` styles) into `wardrobe/static/wardrobe/today.css`; leave out the mock-up's marks, notes and switch, and the Today/Tomorrow tabs (that's m1-04).
- `.softfield/cards/m1-first-version.md`, Decision 4.
- `wardrobe/views.py`: `home`, the view to change. wardrobe/weather.py (from m1-01-forecast): `get_forecast()` and `describe()`. wardrobe/outfit.py (from m1-02-outfit-rules): `suggest()`.
- Load the CSS with `{% load static %}` and `{% static 'wardrobe/today.css' %}`; WhiteNoise serves it. The page has a `<meta name="viewport">` for phones.
- tests/conftest.py (from m1-01-forecast) already points every test at the saved forecast of 2026-11-19: the page under test shows that day.

## Done when
- `/` shows "Thursday 19 November", "Rain", "6–10°C", "feels like 4–9°C", "rain 100% · 7.4 mm" and "wind 12 km/h" (whole degrees with `round()`).
- It shows the outfit under "Wear": Coat "Wool coat", Top, Bottom, Shoes "Waterproof boots", Bring "Umbrella · Scarf", then the `why` line. With no coat (`None`), the Coat row is left out; with nothing to bring, the Bring row is left out.
- It credits "Weather data by Open-Meteo.com" at the bottom.
- When `get_forecast()` gives `[]` (patch it in the test), the page shows "No forecast right now" and "Couldn't get today's weather for London. Try again in a few minutes.", no outfit, and still answers 200.
- "wardrobe-teller is set up" no longer appears; the old placeholder test is replaced by these.
- the listed `tests:` pass, and fail without the change
- all gates pass

**No JavaScript, and nothing the view does may call the web itself: only `get_forecast()` does.**

```yaml
# --- runner ---
result: done
attempts: 1
duration_s: 506
gate_failures: []
tokens: 683473
```
