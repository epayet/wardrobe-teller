# wardrobe-teller: the rules that hold here only

Softfield's own rules reach every job it starts, in its system prompt. These are this project's, for every role, and they win over Softfield's (ADR 41), except a rule a gate enforces.

## The product
- **For one woman, in London.** Advice is womenswear only, for London's weather (Europe/London time). No location lookup, no other cities, no accounts.
- **Simple first.** Plain words, one clear suggestion per day, readable on a phone at a glance before going out. The product keeps a calm, light look: no factory theme here.
- **No AI.** Suggestions come from plain rules in the code (temperature, rain, wind), never from a model or an AI service. Her likes and dislikes adjust those rules, nothing more.
- **Her data stays home.** Likes and dislikes live in the SQLite database in the data folder only; nothing is sent anywhere.

## The code
- Python 3.13, Django, uv. One Django package, `wardrobe/`, which is both the project and its only app. Server-rendered templates; no JavaScript framework, and no JavaScript at all unless a ticket says why.
- The weather comes from Open-Meteo (no key), only in `wardrobe/weather.py`. Tests and the review's pictures never call it: they use a saved forecast.
- One test file per module: `tests/test_<module>.py` for `wardrobe/<module>.py`. Use pytest-django's `client` for pages.
- English only.
