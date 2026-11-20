# Milestone M1: Today's London weather and an outfit to wear for it

> **State:** done · **Area:** product
> **Status: done.** Signed off by the owner on 2026-11-20. Base: git tag `m1-first-version-start`. Report: [`.softfield/reviews/m1-first-version.md`](../reviews/m1-first-version.md).
> Started by the owner from the Projects page on 2026-11-19.

## Notes
Suggest how to dress given today's weather in London. Somethint simple at first but later you can visualise it and say if you like it or not for next time. No ai yet. Woman only

Built with: what the lead recommends · an app, opened in a browser

## Goal
The "simple at first" part of the seed: one page, opened on her phone, with today's London weather and a womenswear outfit for it, picked by plain rules (ADR 00 items 1, 3 and 5). Ready-made clothing types, not her own clothes (setup thread, point 4). Drawing the outfit and her likes and dislikes come in later cards.

## Done when
- Opening the app shows today's date, the weather in a word, the temperature, how it feels, the rain and the wind for London (m1-03).
- Below it, an outfit: coat, top, bottom, shoes and what to bring, with one line saying why (m1-02, m1-03).
- When the forecast can't be had, the page says so plainly and suggests no outfit (m1-01, m1-03).
- The weather service is asked at most about once an hour; tests and the review's pictures never ask it (m1-01).
- The page credits Open-Meteo, as its licence asks (m1-03).
- Stretch: a Tomorrow tab, to choose the night before (m1-04).

## Decisions
1. **The forecast, `wardrobe/weather.py` (lead, m1-01).** `get_forecast() -> list[DayWeather]`: today first, then tomorrow; `[]` when it can't be had (network error, 5-second timeout, bad answer). One request to `https://api.open-meteo.com/v1/forecast` for London (`latitude=51.5072`, `longitude=-0.1276`, `timezone=Europe/London`, `forecast_days=2`), daily fields `weather_code, temperature_2m_max, temperature_2m_min, apparent_temperature_max, apparent_temperature_min, precipitation_sum, precipitation_probability_max, wind_speed_10m_max`. A good answer is kept in Django's cache for an hour; a failure isn't kept.
   ```python
   @dataclass(frozen=True)
   class DayWeather:
       day: date
       code: int  # WMO weather code
       temp_min: float  # °C
       temp_max: float
       feels_min: float  # apparent temperature, °C
       feels_max: float
       rain_mm: float  # precipitation_sum
       rain_chance: int  # precipitation_probability_max, %
       wind_max: float  # km/h
   ```
   `describe(code: int) -> str`, the weather in a word: 0 Clear, 1–3 Cloudy (1 "Mostly clear"), 45 and 48 Fog, 51–57 Drizzle, 61–67 Rain, 71–77 Snow, 80–82 Showers, 85–86 Snow showers, 95–99 Thunder; anything else "Mixed".
2. **The saved forecast.** When the environment sets `WARDROBE_WEATHER_FILE`, `get_forecast()` reads that file (a saved Open-Meteo answer) instead of the web, with no cache. `tests/conftest.py` sets it for every test to `tests/fixtures/open_meteo_london.json` (the real answer of 2026-11-19), and `[shots]` `serve` sets it too, so neither ever calls the web.
3. **The outfit, `wardrobe/outfit.py` (developer, m1-02).** `suggest(weather: DayWeather) -> Outfit`:
   ```python
   @dataclass(frozen=True)
   class Outfit:
       coat: str | None  # None: no coat needed
       top: str
       bottom: str
       shoes: str
       bring: list[str]  # in this order: umbrella or hood first, then the rest
       why: str
   ```
   The rules, in plain code, no AI (ADR 00 item 3). The dressing temperature is `(feels_min + feels_max) / 2`:

   | Band | Dressing temperature | Coat | Top | Bottom | Shoes | Bring |
   |---|---|---|---|---|---|---|
   | hot | 24 and above | none | Light top or vest | Summer dress, or linen trousers | Sandals | |
   | warm | 19 to under 24 | none | T-shirt or blouse | Skirt, or light trousers | Trainers or flats | |
   | mild | 14 to under 19 | Light jacket | Long-sleeve top | Jeans or trousers | Trainers or loafers | |
   | cool | 9 to under 14 | Trench coat | Knit jumper | Jeans or trousers | Ankle boots | |
   | cold | 4 to under 9 | Wool coat | Warm jumper over a long-sleeve top | Trousers, or a wool skirt with thick tights | Ankle boots | Scarf |
   | freezing | under 4 | Padded coat | Thermal layer and a thick jumper | Lined trousers, or a wool skirt with thick tights | Warm boots | Scarf, Gloves, Hat |

   - **Rain likely** (`rain_chance >= 50` or `rain_mm >= 1.0`): bring "Umbrella"; in hot, warm and mild the coat becomes "Light raincoat"; in mild and colder the shoes become "Waterproof boots".
   - **Rain possible** (`rain_chance >= 25`, not likely): bring "A small umbrella, just in case"; nothing else changes.
   - **Windy** (`wind_max >= 40`): with rain likely, "Umbrella" becomes "A hooded raincoat: too windy for an umbrella" and the coat stays as the band says; without rain, nothing changes.
   - **A big swing** (`feels_max - feels_min >= 8`): bring "A layer you can take off".
   - `why`: "Feels like {min} to {max}°C" then ", and rain is likely." / ", with a chance of rain." / "." , then " Windy too." when windy. Degrees are shown whole, with Python's `round()`.
4. **The page, `/` (developer, m1-03),** is `wardrobe/templates/wardrobe/today.html` with `wardrobe/static/wardrobe/today.css`, as drawn in `.softfield/cards/m1-mockup/today-page.html` (Proposed). No JavaScript. The view `home` in `wardrobe/views.py` takes the first `DayWeather` and its `Outfit`; with `[]`, it shows "No forecast right now" and no outfit. It replaces the "is set up" placeholder.
5. **Tomorrow (stretch, m1-04):** `/?day=tomorrow` shows the second day; any other value shows today. Two plain links, no JavaScript.

## Tickets
- m1-01-forecast (lead): `wardrobe/weather.py`, the saved forecast, `[shots]`.
- m1-02-outfit-rules (developer): `wardrobe/outfit.py`. After m1-01.
- m1-03-today-page (developer): the page. After m1-01 and m1-02.
- m1-04-tomorrow-tab (developer, stretch): After m1-03.

## Before and after
- `/`
- `/?day=tomorrow`
