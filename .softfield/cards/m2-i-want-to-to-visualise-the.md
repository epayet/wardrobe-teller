# Milestone M2: See how the outfit was chosen: the rules as a tree, today's path lit up

> **State:** done · **Area:** product
> **Status: done.** Signed off by the owner on 2026-11-20. Base: git tag `m2-i-want-to-to-visualise-the-start`. Report: [`.softfield/reviews/m2-i-want-to-to-visualise-the.md`](../reviews/m2-i-want-to-to-visualise-the.md).
> Planted by the owner on 2026-11-19.

## Notes
I want to to visualise the decision tree that led to outfit choice. Should be nice looking dthat highlights today's decision and I should be able to browse the whole tree too

## Goal
A page, `/why`, that shows how the day's outfit was picked: the rules' four questions in order, every answer each one can have, today's answers lit up as a path, and any other answer opened with a tap to see what it would give. Reached from a link under the outfit on `/`. Plain rules still (ADR 00 item 3); no JavaScript.

## Done when
- `/why` shows, for today, the path "Cold → Rain likely → Calm → Steady" and the four questions with all their answers, today's marked (m2-02).
- Each answer not taken opens, without JavaScript, to say what it would give: a band's clothes, or what a rain, wind or swing answer changes (m2-01, m2-02).
- Today's answers say what they changed that day, e.g. "Shoes: Ankle boots → Waterproof boots" and "Bring: + Umbrella" (m2-01).
- The page ends on the outfit, the same one `/` shows (m2-02).
- `/why?day=tomorrow` does the same for tomorrow; the tabs on `/why` stay on `/why` (m2-02).
- `/` has a link under the why line, with the path as small chips, to `/why` for the day shown (m2-02).
- With no forecast, `/why` says "No forecast right now", like `/` (m2-02).

## Decisions
1. **The shape: four questions, not a 72-leaf tree.** The rules ask, in order: how warm it feels (6 bands), will it rain (likely, possible, dry), is it windy (windy, calm), will it warm up much (big swing, steady). Drawn as a literal tree that is 6 × 3 × 2 × 2 = 72 leaves, many the same, unreadable on a phone. The page draws each question once with all its answers, and today's path through them, as in `.softfield/cards/m2-mockup/why-page.html`.
2. **The explanation, `wardrobe/outfit.py` (developer, m2-01).** `explain(weather: DayWeather) -> list[Step]`, beside `suggest()`, sharing its rules so they can't drift: the six bands become one module-level table (`BANDS`) and the thresholds named constants, which both functions read. `suggest()`'s results don't change: the existing `tests/test_outfit.py` passes untouched.
   ```python
   @dataclass(frozen=True)
   class Branch:
       name: str   # "Cold", "Rain likely", "Calm", "Steady"
       test: str   # "4 to 9°C", "50% or more, or 1 mm or more", "under 40 km/h", "under 8°"
       gives: str  # what this answer gives, in words (below)
       taken: bool

   @dataclass(frozen=True)
   class Step:
       question: str          # "How warm does it feel?", "Will it rain?", "Is it windy?", "Will it warm up much?"
       reading: str           # the day's value (below)
       branches: list[Branch] # in the order drawn; exactly one taken
       changes: list[str]     # what the taken answer changed that day; [] for the band step and for "Nothing changes."
   ```
   - Branch order and tests: Hot "24°C and above", Warm "19 to 24°C", Mild "14 to 19°C", Cool "9 to 14°C", Cold "4 to 9°C", Freezing "under 4°C"; Rain likely "50% or more, or 1 mm or more", Rain possible "25% or more", Dry "under 25%"; Windy "40 km/h or more", Calm "under 40 km/h"; Big swing "8° or more", Steady "under 8°".
   - `gives`: a band's coat (when it has one), top, bottom, shoes and bring items joined by " · "; Rain likely "Bring an umbrella. Under 19°C, waterproof boots; from 14°C, a light raincoat."; Rain possible "Bring a small umbrella, just in case."; Windy "With rain likely, a hooded raincoat instead of an umbrella. Dry, nothing changes."; Big swing "Bring a layer you can take off."; Dry, Calm and Steady "Nothing changes."
   - `reading`: "6.5°C, halfway between feels like 4 and 9°C" (the dressing temperature to one decimal, the feels whole with `round()`); "100% chance, 7.4 mm"; "12 km/h" (whole); "Feels like 4 to 9°C: 4.5° apart" (the difference to one decimal).
   - `changes`, one line per item changed, "Item: before → after" or "Bring: + item": rain likely in cold gives `["Shoes: Ankle boots → Waterproof boots", "Bring: + Umbrella"]`; in warm `["Coat: none → Light raincoat", "Bring: + Umbrella"]`; windy with rain likely `["Bring: Umbrella → A hooded raincoat: too windy for an umbrella"]`; windy without, `[]`.
3. **The page, `/why` (developer, m2-02):** view `why` in `wardrobe/views.py`, template `wardrobe/templates/wardrobe/why.html`, its own `wardrobe/static/wardrobe/why.css` loaded after `today.css`. It takes the day the way `home` does (`?day=tomorrow`, else today; `[]` gives "No forecast right now"). Answers not taken are `<details>`; no JavaScript. The outfit at the end comes from `suggest()`, not rebuilt from the steps. On `/`, a link under the why line with the taken branches' names as chips, to `/why` (or `/why?day=tomorrow` on the Tomorrow tab).

## Tickets
- m2-01-explain (developer): `explain()` and the shared band table in `wardrobe/outfit.py`.
- m2-02-why-page (developer): `/why` and the link on `/`. After m2-01.

## Before and after
- `/`
- `/why`
- `/why?day=tomorrow`
