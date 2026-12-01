# Milestone M3: A static HTML and JavaScript edition of the app, hosted on GitHub Pages

> **State:** done · **Area:** product
> **Status: done.** Signed off by the owner on 2026-12-01. Base: git tag `m3-how-hard-would-it-be-to-start`. Report: [`.softfield/reviews/m3-how-hard-would-it-be-to.md`](../reviews/m3-how-hard-would-it-be-to.md).
> Planted by the owner on 2026-11-20.

## Notes
How hard would it be to make a html and JavaScript only version that I could deploy on GitHub pages? Could be a separate page perhaps if we want to improve the backend with ai at some point, a frontend only version might be interesting enough for now

## Goal
A static edition of the app, plain HTML, CSS and JavaScript in `wardrobe/static/edition/`, that GitHub Pages can host: the same `/` and `/why` pages, for today and tomorrow, with no server. The rules' values move to one file both editions read. The Django app's pages stay as they are (ADR 01, Proposed).

## Done when
- `wardrobe/static/rules.json` holds every band, threshold, item and sentence of the rules; `wardrobe/outfit.py` reads it, and `tests/test_outfit.py` passes with its expected values untouched (m3-01).
- The JavaScript rules give the same outfit and the same explanation as `wardrobe/outfit.py` for every band, rain, wind and swing answer and each threshold, checked by pytest on every run (m3-01).
- `/static/edition/index.html?saved=1` on the Django app shows what `/` shows for the saved forecast: "Thursday 19 November", "Wool coat", "Umbrella · Scarf", the why line and the path chips (m3-02).
- `…/index.html?saved=1&day=tomorrow` shows Friday 20 November; the tabs stay on the edition (m3-02).
- Without `?saved=1` the pages read London's forecast from Open-Meteo in the browser; with none, they say "No forecast right now" (m3-02).
- `/static/edition/why.html?saved=1` shows the four questions, all answers, today's path Cold → Rain likely → Calm → Steady, and "Shoes: Ankle boots → Waterproof boots", untaken answers in `<details>` (m3-03).
- A push to `main` on the public GitHub repository publishes `wardrobe/static/` to GitHub Pages (m3-04).

## Decisions
1. **Files (ADR 01).**
   ```
   wardrobe/static/rules.json         the rules' values: bands, thresholds, items, sentences     (lead, m3-01)
   wardrobe/static/edition/
     index.html  why.html             the markup, copied from the Django templates, with slots  (lead m3-02, developer m3-03)
     rules.js                         parse(answer), describe(code), suggest(rules, day), explain(rules, day)  (lead, m3-01)
     views.js                         todayView(rules, days, day), whyView(rules, days, day) -> texts and links  (lead m3-02, developer m3-03)
     main.js                          reads ?saved and ?day, fetches, fills the slots          (lead, m3-02)
     saved-forecast.json              copy of tests/fixtures/open_meteo_london.json            (lead, m3-01)
   ```
   Classic scripts, no modules: `rules.js` sets `globalThis.Wardrobe`, `views.js` sets `globalThis.Views`, so the same files load in the browser and in pytest's `mini-racer`.
2. **`rules.json`'s shape (m3-01).** Keys `bands` (a list, warmest first: `name`, `test`, `lowest` (null for the last band), `coat` (null for none), `top`, `bottom`, `shoes`, `bring`), `thresholds` (`rain_likely_chance`, `rain_likely_mm`, `rain_possible_chance`, `windy_kmh`, `big_swing`), `items` (`umbrella`, `hood`, `small_umbrella`, `layer`, `raincoat`, `rain_shoes`), and `gives` (the sentences for Rain likely, Rain possible, Windy, Big swing and "Nothing changes."). The question titles and the `test` texts of rain, wind and swing are built from the thresholds in code, as today. `outfit.py` reads the file once, at import, into its `Band`s and constants: the names `BANDS`, `HOT`… `UMBRELLA`… stay, so nothing else changes.
3. **Shapes in JavaScript (m3-01).** A day is a plain object with `DayWeather`'s field names in camelCase (`day` as "2026-11-19", `code`, `tempMin`, `tempMax`, `feelsMin`, `feelsMax`, `rainMm`, `rainChance`, `windMax`). `suggest()` gives `Outfit`'s fields (`coat` null when none, `bring` an array); `explain()` gives steps and branches with the Python field names. `parse()` throws on anything `weather.py`'s `_parse` refuses.
4. **Python's rounding, not JavaScript's.** `round()` halves to even (4.5 → 4) where `Math.round` gives 5; `_one_decimal` halves up from the number's own digits (6.45 → 6.5); `:.1f` and `toFixed(1)` differ on exact halves (0.25). `rules.js` copies Python's behaviour, and the parity test includes these values.
5. **Slots, not markup in code.** In the HTML, `data-text="name"` gets the view's text by `textContent`, `data-href="name"` its link, `hidden` when the value is null; a `<template data-list="name">` is cloned once per item of a list, its own slots filled from that item. `main.js` never uses `innerHTML`. A view's object holds texts and links only, never markup.
6. **`day` parameter:** `?day=tomorrow` shows the second day when there is one, else "No forecast right now" (as `home` does); anything else shows today. Links keep `saved=1` when it is set.
7. **The tests** live by the Python they mirror (one test file per module, ADR 00 item 4): the rules in `tests/test_outfit.py`, the views in `tests/test_views.py`, the saved copy in `tests/test_weather.py`; a fixture in `tests/conftest.py` gives a `MiniRacer` with `rules.js` and `views.js` loaded and `rules.json` passed in.

## Tickets
- m3-01-edition-rules (lead): `rules.json` read by `outfit.py`, `mini-racer`, `rules.js`, the saved copy, the parity test.
- m3-02-edition-today (lead): the slots, `main.js`, `index.html` and `todayView()`: the worked example. After m3-01.
- m3-03-edition-why (developer): `why.html` and `whyView()`, following m3-02. After m3-02.
- m3-04-pages-deploy (lead): the GitHub Actions workflow. After m3-03.

## Before and after
No mock-up: the edition's pages are drawn to look exactly like `/` and `/why`, with the same markup and CSS.
- `/static/edition/index.html?saved=1`
- `/static/edition/index.html?saved=1&day=tomorrow`
- `/static/edition/why.html?saved=1`
