---
id: m3-03-edition-why
milestone: m3-how-hard-would-it-be-to
difficulty: 5
depends_on: [m3-02-edition-today]
files:
  - wardrobe/static/edition/why.html
  - wardrobe/static/edition/views.js
  - tests/test_views.py
tests:
  - tests/test_views.py
---

## Goal
The edition's why page: `why.html` holds the markup with slots, and `whyView()` in `wardrobe/static/edition/views.js` gives its texts and links.

## Context
- The example to follow, from m3-02: index.html, `todayView()` and main.js in `wardrobe/static/edition/`, and their tests in `tests/test_views.py`.
- `.softfield/cards/m3-how-hard-would-it-be-to.md`, Decisions 5 and 6; `.softfield/cards/m2-i-want-to-to-visualise-the.md`, Decision 3, for what the page holds.
- The markup to copy, with its class names, so `wardrobe/static/wardrobe/why.css` styles it unchanged: `wardrobe/templates/wardrobe/why.html`; `why` in `wardrobe/views.py` for what each slot holds.
- `Wardrobe.explain()` gives the steps; the outfit at the end comes from `Wardrobe.suggest()`. Each step and each branch is a `<template data-list>` cloned per item.
- Links go to why.html and why.html?day=tomorrow for the tabs, back to index.html (or index.html?day=tomorrow), keeping saved=1 when set.

## Done when
- `whyView(rules, days, "today")` for the saved forecast gives "How it was chosen", "Thursday 19 November", the four questions, all six bands, the path Cold, Rain likely, Calm, Steady, and "Shoes: Ankle boots → Waterproof boots".
- Untaken answers are drawn in `<details>` ("Mild", "14 to 19°C" and its clothes in the view); the outfit at the end gives "Wool coat" and "Umbrella · Scarf".
- With "tomorrow": "Friday 20 November", "Rain possible" taken, the back link index.html?day=tomorrow.
- With `[]`: "No forecast right now" and no steps.
- `/static/edition/why.html` answers 200 from the Django app, and has no inline script.
- the listed `tests:` pass, and fail without the change
- all gates pass

**The view gives texts and links only; the markup stays in `why.html`, and answers open with plain `<details>`.**

```yaml
# --- runner ---
result: done
attempts: 1
duration_s: 1377
gate_failures: []
tokens: 2289884
```
