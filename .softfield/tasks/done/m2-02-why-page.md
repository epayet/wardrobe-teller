---
id: m2-02-why-page
milestone: m2-i-want-to-to-visualise-the
difficulty: 6
depends_on: [m2-01-explain]
files:
  - wardrobe/views.py
  - wardrobe/urls.py
  - wardrobe/templates/wardrobe/why.html
  - wardrobe/templates/wardrobe/today.html
  - wardrobe/static/wardrobe/why.css
  - tests/test_views.py
tests:
  - tests/test_views.py
---

## Goal
Add the page `/why`, how the day's outfit was chosen, and a link to it under the outfit on `/`.

## Context
- The picture to build: `.softfield/cards/m2-mockup/why-page.html`, Proposed, all four states. Copy its new styles (path, chips, tree, dots, branches, `.howlink`, `.back`, `.title`) into `wardrobe/static/wardrobe/why.css`, loaded after `wardrobe/static/wardrobe/today.css`; leave out the mock-up's marks, notes and switch.
- `.softfield/cards/m2-i-want-to-to-visualise-the.md`, Decision 3.
- `wardrobe/views.py`: follow `home` for picking the day (`?day=tomorrow`, else today) and for "No forecast right now". `wardrobe/outfit.py` (from m2-01-explain): `explain()` gives the steps; the outfit at the end comes from `suggest()`.
- `wardrobe/templates/wardrobe/today.html`: the page to copy the header, tabs and footer from, and where the link goes, under the why line, to `/why` or `/why?day=tomorrow` for the day shown.
- Answers not taken are `<details>` with the name and test in `<summary>` and `gives` inside; the taken one is shown open, marked, with its `changes` (or "Nothing changes." when there are none).
- `tests/conftest.py` already points every test at the saved forecast of 2026-11-19.

## Done when
- `/why` answers 200 with "How it was chosen", "Thursday 19 November", the path Cold, Rain likely, Calm, Steady, the four questions, all six bands and "Shoes: Ankle boots → Waterproof boots".
- Untaken answers are in `<details>` ("Mild", "14 to 19°C" and its clothes are on the page); the outfit at the end shows "Wool coat" and "Umbrella &middot; Scarf".
- `/why?day=tomorrow` shows "Friday 20 November" and "Rain possible" taken; its tabs link to `/why` and `/why?day=tomorrow`, and its back link to `/?day=tomorrow`.
- `/` shows a link to `/why` with the chips; `/?day=tomorrow` links to `/why?day=tomorrow`.
- With `get_forecast()` patched to `[]`, `/why` answers 200 with "No forecast right now" and no steps.
- the listed `tests:` pass, and fail without the change
- all gates pass

**No JavaScript: the branches open with plain `<details>`.**

```yaml
# --- runner ---
result: done
attempts: 1
duration_s: 903
gate_failures: []
tokens: 1189899
```
