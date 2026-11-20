---
id: m2-01-explain
milestone: m2-i-want-to-to-visualise-the
difficulty: 5
depends_on: []
files:
  - wardrobe/outfit.py
  - tests/test_outfit.py
tests:
  - tests/test_outfit.py
---

## Goal
Add `explain(weather)` to `wardrobe/outfit.py`: the four questions the rules ask, every answer each can have, which one the day took and what it changed, sharing one set of rules with `suggest()`.

## Context
- `.softfield/cards/m2-i-want-to-to-visualise-the.md`, Decisions 1 and 2: the `Step` and `Branch` dataclasses, the branch names, tests, `gives`, `reading` and `changes` texts, word for word.
- `wardrobe/outfit.py`: `suggest()` and `Outfit`. Move the six bands into one module-level table, `BANDS`, and the thresholds (24, 19, 14, 9, 4; 50 and 1.0; 25; 40; 8) into named constants; `suggest()` and `explain()` both read them.
- `tests/test_outfit.py`: the existing tests stay as they are and must still pass; add the new ones beside them. Its `_day()` helper builds a `DayWeather`.
- The saved forecast's two days (`tests/fixtures/open_meteo_london.json`): 19 Nov feels 4.2 to 8.7, 100%, 7.4 mm, 11.9 km/h; 20 Nov feels 3.7 to 6.5, 27%, 0.1 mm, 14.8 km/h.

## Done when
- For 19 Nov, `explain()` gives four steps whose taken branches are Cold, Rain likely, Calm, Steady; readings "6.5°C, halfway between feels like 4 and 9°C", "100% chance, 7.4 mm", "12 km/h", "Feels like 4 to 9°C: 4.5° apart"; the rain step's `changes` are `["Shoes: Ankle boots → Waterproof boots", "Bring: + Umbrella"]`.
- For 20 Nov: Cold, Rain possible (`changes` `["Bring: + A small umbrella, just in case"]`), Calm, Steady.
- Each step has exactly one taken branch, in the order the card lists; the band step has six branches, each band's `gives` listing its clothes.
- Warm with rain likely changes "Coat: none → Light raincoat"; windy with rain likely changes "Bring: Umbrella → A hooded raincoat: too windy for an umbrella"; windy and dry changes nothing.
- At each band edge (24, 19, 14, 9, 4) the band `explain()` marks taken gives the same coat, top, bottom and shoes as the band `suggest()` picks, before rain.
- the listed `tests:` pass, and fail without the change
- all gates pass

**`suggest()` must give exactly what it gives today: don't edit or delete any existing test in `tests/test_outfit.py`.**

```yaml
# --- runner ---
result: escalated
reason: gates failed 3x (last: protected-paths)
attempts: 3
tokens: 4224840
logs: .softfield/var/runs/20261119-234150/m2-01-explain
```

```yaml
# --- runner ---
result: done
finished_by: lead
```
