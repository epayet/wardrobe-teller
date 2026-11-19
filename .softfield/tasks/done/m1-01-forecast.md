---
id: m1-01-forecast
milestone: m1-first-version
difficulty: 10
depends_on: []
agent: lead
files:
  - wardrobe/weather.py
  - tests/test_weather.py
  - tests/conftest.py
  - tests/fixtures/open_meteo_london.json
  - .softfield/project.toml
tests:
  - tests/test_weather.py
---

## Goal
Get London's forecast for today and tomorrow from Open-Meteo, in `wardrobe/weather.py`, kept for an hour, with a saved answer that tests and the review's pictures use instead of the web.

## Context
- The shapes and rules are decided in `.softfield/cards/m1-first-version.md`, Decisions 1 and 2: `DayWeather`, `get_forecast()`, `describe()`, the URL and its fields, the hour's cache, `WARDROBE_WEATHER_FILE`.
- `wardrobe/settings.py`: Django's default cache (local memory) is enough; don't change settings.
- `.softfield/project.toml`: `[shots]` `serve` must set `WARDROBE_WEATHER_FILE=tests/fixtures/open_meteo_london.json` next to `WARDROBE_DATA_DIR`.
- Use the standard library (`urllib.request`, `json`): no new dependency. The only host called is `api.open-meteo.com`.
- The saved answer, `tests/fixtures/open_meteo_london.json`, is Open-Meteo's real answer for London on 2026-11-19 (fetched by the planner), word for word:

```json
{"latitude":51.51147,"longitude":-0.13078308,"generationtime_ms":0.22220611572265625,"utc_offset_seconds":0,"timezone":"Europe/London","timezone_abbreviation":"GMT","elevation":16.0,"daily_units":{"time":"iso8601","weather_code":"wmo code","temperature_2m_max":"°C","temperature_2m_min":"°C","apparent_temperature_max":"°C","apparent_temperature_min":"°C","precipitation_sum":"mm","precipitation_probability_max":"%","wind_speed_10m_max":"km/h"},"daily":{"time":["2026-11-19","2026-11-20"],"weather_code":[63,51],"temperature_2m_max":[10.3,9.4],"temperature_2m_min":[6.3,5.1],"apparent_temperature_max":[8.7,6.5],"apparent_temperature_min":[4.2,3.7],"precipitation_sum":[7.40,0.10],"precipitation_probability_max":[100,27],"wind_speed_10m_max":[11.9,14.8]}}
```

## Done when
- `get_forecast()` with the saved file gives two `DayWeather`s, 2026-11-19 then 2026-11-20, with the values above (code 63, 6.3–10.3 °C, feels 4.2–8.7, 7.4 mm, 100 %, 11.9 km/h).
- From the web (the network faked in the tests): one request with the decided URL and fields; a second call within the hour makes no request; after an hour it asks again.
- A network error, a timeout, a non-200 answer, bad JSON or missing fields give `[]`, and nothing is kept, so the next call tries again.
- A `null` in a day's values (Open-Meteo sends them) gives `[]` rather than a crash.
- `describe()` gives the decided word for each group, "Mostly clear" for 1, "Mixed" for an unknown code.
- `tests/conftest.py` sets `WARDROBE_WEATHER_FILE` for every test, so no test can reach the web; `tests/test_views.py` still passes.
- the listed `tests:` pass, and fail without the change
- all gates pass

**Test-first: write `tests/test_weather.py` before `wardrobe/weather.py`; no test may open a real connection.**

```yaml
# --- runner ---
result: done
agent: lead
attempts: 1
```
