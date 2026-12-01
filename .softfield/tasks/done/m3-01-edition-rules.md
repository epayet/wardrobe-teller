---
id: m3-01-edition-rules
milestone: m3-how-hard-would-it-be-to
difficulty: 7
agent: lead
depends_on: []
files:
  - pyproject.toml
  - uv.lock
  - wardrobe/static/rules.json
  - wardrobe/outfit.py
  - wardrobe/static/edition/rules.js
  - wardrobe/static/edition/saved-forecast.json
  - tests/conftest.py
  - tests/test_outfit.py
  - tests/test_weather.py
tests:
  - tests/test_outfit.py
  - tests/test_weather.py
commands: [uv add]
---

## Goal
Put the rules' values in one file, `wardrobe/static/rules.json`, read by `wardrobe/outfit.py` and by a JavaScript port of the four questions, with a test that keeps the two languages equal.

## Context
- `.softfield/adr/01-static-edition-on-github-pages.md` (items 3, 4 and 7) and `.softfield/cards/m3-how-hard-would-it-be-to.md`, Decisions 1–4 and 7: the file's shape, the JavaScript shapes, the rounding.
- `wardrobe/outfit.py`: `BANDS`, the constants and the `gives` sentences move to `wardrobe/static/rules.json`; the module reads it once at import and keeps its names, so `wardrobe/views.py` doesn't change.
- `wardrobe/static/edition/rules.js` ports `suggest()`, `explain()` and their helpers line by line, taking the parsed `rules.json` as an argument; it also ports `_parse`, `_day` and `describe()` from `wardrobe/weather.py`.
- Add `mini-racer` as a dev dependency (`uv add --dev mini-racer`); if it has no wheel here, use `quickjs` the same way. A fixture in `tests/conftest.py` gives a context with `rules.js` loaded and `rules.json` passed in; m3-02 adds the views to it.

## Done when
- `tests/test_outfit.py`'s existing tests pass with their expected values untouched.
- No band name, clothing item, threshold or `gives` sentence is left as a literal in `wardrobe/outfit.py`.
- `tests/test_outfit.py` runs `suggest()` and `explain()` in both languages over every band × rain likely (by chance, by mm) / possible / dry × windy / calm × big swing / steady, each threshold exactly and just under it, and the halves 4.5, 0.25 and 6.45, and the results are equal field by field.
- `parse()` in JavaScript gives the same days as `_parse` for `tests/fixtures/open_meteo_london.json`, and throws on a missing field, a null, a boolean and a non-whole code; `describe()` agrees with Python's for every code from 0 to 99.
- `wardrobe/static/edition/saved-forecast.json` is byte for byte `tests/fixtures/open_meteo_london.json` (`tests/test_weather.py`).
- the listed `tests:` pass, and fail without the change
- all gates pass

**Python's rounding, not JavaScript's: `round()` halves to even, so a port with `Math.round` is wrong.**

```yaml
# --- runner ---
result: done
agent: lead
attempts: 1
```
