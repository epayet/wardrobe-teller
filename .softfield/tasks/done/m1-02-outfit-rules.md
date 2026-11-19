---
id: m1-02-outfit-rules
milestone: m1-first-version
difficulty: 5
depends_on: [m1-01-forecast]
files:
  - wardrobe/outfit.py
  - tests/test_outfit.py
tests:
  - tests/test_outfit.py
---

## Goal
Pick a womenswear outfit for a day's weather by plain rules: `suggest(weather) -> Outfit` in a new `wardrobe/outfit.py`.

## Context
- `.softfield/cards/m1-first-version.md`, Decision 3: the `Outfit` dataclass, the dressing temperature, the band table, and the rain, wind and swing rules, with their exact wording. Follow them word for word: the page shows these strings as they are.
- wardrobe/weather.py (from m1-01-forecast): `DayWeather`, the input. Build test days with it directly; don't call `get_forecast()`.
- No AI, no web, no database: a pure function (ADR 00 item 3).

## Done when
- Each band gives its row of the table, tested at its edges: dressing temperature 24 is hot and 23.9 warm; 19, 14, 9 and 4 the same way; -5 is freezing.
- Rain likely (`rain_chance` 50, or 1.0 mm with a low chance) brings "Umbrella", turns the coat into "Light raincoat" in hot, warm and mild, and the shoes into "Waterproof boots" in mild and colder.
- Rain possible (25 to 49 %, under 1.0 mm) brings only "A small umbrella, just in case".
- Windy (40 km/h and more) with rain likely: "A hooded raincoat: too windy for an umbrella" instead of "Umbrella"; windy and dry changes no clothes.
- A swing of 8 °C or more between `feels_min` and `feels_max` brings "A layer you can take off".
- `bring` puts the umbrella or hood first, then the band's own items, then the layer.
- `why` reads "Feels like 4 to 9°C, and rain is likely." for feels 4.2–8.7 and 100 %, "Feels like 4 to 6°C, with a chance of rain." for 3.7–6.5 and 27 %, ends "." when dry, and adds " Windy too." when windy.
- the listed `tests:` pass, and fail without the change
- all gates pass

**Nothing visible yet: no view or template uses `suggest()` in this ticket.**

```yaml
# --- runner ---
result: done
attempts: 1
duration_s: 1792
gate_failures: []
tokens: 1756684
```
