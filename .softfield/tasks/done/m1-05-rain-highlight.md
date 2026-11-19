---
id: m1-05-rain-highlight
milestone: m1-first-version
difficulty: 2
depends_on: []
files:
  - wardrobe/templates/wardrobe/today.html
  - wardrobe/views.py
  - tests/test_views.py
tests:
  - tests/test_views.py
finding: m1-first-version-F1
area: product
---

## Goal
Show the rain line in the weather facts in blue and bold only when rain is likely, as the mock-up draws it, not on every day.

## Context
- `wardrobe/templates/wardrobe/today.html`: the facts list always gives the rain `<li>` the class `wet`.
- `.softfield/cards/m1-mockup/today-page.html`: Thursday (100 %, rain likely) has `class="wet"`; Friday (27 %, only a chance) has none.
- "Rain likely" is the rule in `.softfield/cards/m1-first-version.md` Decision 3: `rain_chance >= 50` or `rain_mm >= 1.0`. Pass a `rain_likely` boolean from the view `home` in `wardrobe/views.py` to the template; don't repeat the rule in the template.

## Done when
- `/` (the saved forecast's Thursday, 100 %, 7.4 mm) has `<li class="wet">rain 100%`.
- `/?day=tomorrow` (Friday, 27 %, 0.1 mm) has the rain `<li>` without the `wet` class.
- the listed `tests:` pass, and fail without the change
- all gates pass

```yaml
# --- runner ---
result: done
attempts: 1
duration_s: 183
gate_failures: []
tokens: 188998
```
