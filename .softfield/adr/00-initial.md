# ADR 00: Initial decisions (wardrobe-teller)

- **Status:** Accepted (by the owner, 2026-11-19)
- **Date:** 2026-11-19
- **Deciders:** project owner (accepts), Claude (drafts)
- **Evidence:** the owner's idea, word for word in [`seed.md`](../seed.md), and the form on the Projects page (an app opened in a browser; "built with" left to the lead).

## Context
The owner wants an app that says how to dress for today's weather in London. Simple at first; later it shows the outfit as a picture and she says whether she likes it, so the next suggestion takes it into account. No AI for now, and womenswear only.

## Decisions
1. **What it is:** one page, opened from a phone, that reads today's London forecast and suggests a womenswear outfit (layers, shoes, umbrella and the like) from plain rules in the code. Later milestones draw the outfit and let her mark it liked or not, and the rules lean on those marks.
2. **The stack is Python 3.13 with uv and Django 6.1,** server-rendered Django templates, SQLite, gunicorn and WhiteNoise. Why: her likes and dislikes need a small database with safe migrations, Django gives that with no extra parts, and the factory's checks run Python with uv only today. No JavaScript framework and no build step.
3. **No AI.** Suggestions come from rules over temperature, rain and wind; her likes and dislikes adjust those rules, nothing more. No model or AI service is called, at any point, until an ADR says otherwise.
4. **The layout is one package that grows by module:**
   ```
   manage.py
   wardrobe/
     settings.py   data folder, secret key, hosts                 (protected)
     urls.py  views.py  wsgi.py
     weather.py    the forecast from Open-Meteo, the only web call   (protected, when it comes)
     models.py  migrations/   her likes and dislikes              (protected, when they come)
     templates/  static/
   tests/          one test_<module>.py per module in wardrobe/
   ```
   `wardrobe/` is the Django project and its only app. Today it holds settings, urls, wsgi and a placeholder view with its test; the rest is where each part goes when its card comes.
5. **The weather comes from Open-Meteo,** a free forecast service with no key and no account, for London's fixed coordinates: nothing about her is sent. It is fetched at most about once an hour and kept, and the page says plainly when the forecast can't be had.
6. **Testing:** pytest with pytest-django, ruff and strict mypy (django-stubs), through `softfield check-all`; one test file per module. Tests and the review's pictures never call the weather service: they use a saved forecast. Pictures (`[shots]`) run on a throwaway database.
7. **How it runs:** `docker compose up -d` (`compose.yaml` at the root) builds, migrates and serves on port **8140**, with its data in `./.data` (`APP_DATA` on the factory). The Projects page's Run starts it; the owner proves the stack by pressing Run, since no agent runs `docker`. Locally, `uv run python manage.py runserver` works too.
8. **For one woman, on the home Wi-Fi, with no login.** Her data (likes, dislikes) stays in the SQLite file in the data folder and is never sent anywhere. The look is calm and light, phone-first; the first card with a page gets a mock-up.

## Protected paths (`.softfield/protected-paths.txt`)
- `pyproject.toml`, `uv.lock`, `.python-version`: dependencies change only through a ticket that says so.
- `wardrobe/settings.py`: security and privacy. The secret key, the data folder, and who can reach the app (the whole home Wi-Fi, no login).
- `wardrobe/models.py`, `wardrobe/migrations/**`: data loss. A bad migration can lose her likes and dislikes.
- `wardrobe/weather.py`: security. The only code that calls the web, and the one host it may call.
- `Dockerfile`, `compose.yaml`, `.dockerignore`: data loss. They migrate and mount her data and keep it out of the image.

## What stays out
- Any AI: models, AI services, generated images.
- Other cities, location lookup, and menswear or a gender choice.
- Accounts, logins and other users.
- Shopping, brands and links to buy clothes.
- Notifications and a phone app: it is a web page she opens.
