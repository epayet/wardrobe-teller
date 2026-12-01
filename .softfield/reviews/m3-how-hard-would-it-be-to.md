# M3 review: A static HTML and JavaScript edition of the app, hosted on GitHub Pages

- **Status:** done, signed off by the owner on 2026-12-01.

**Status:** reviewed (round 1): ready for your sign-off

### 1. What changed
- A second version of the app, with no server: plain HTML and JavaScript pages that GitHub Pages can host, showing today's and tomorrow's outfit and "How it was chosen" exactly as the home app does.
- The rules' clothes, temperatures and sentences now live in one file, `wardrobe/static/rules.json`, that both versions read: changing a band or a word is one edit, and a test fails if the two versions ever disagree.
- Pushing to `main` on the public GitHub repository publishes the pages; the home app, her likes and her data are unchanged and never published.
- The today pages match `/` in the pictures. The why page picture showed only the date and the outfit, with no questions; the review fixed that (and four smaller differences from `/why`), so that picture is out of date.

### 2. How to test it yourself
1. Press Run on wardrobe-teller in the Projects page and open `/static/edition/index.html` on your phone on the home Wi-Fi: it shows today's real London weather and outfit, the same as `/`.
2. Tap Tomorrow, then "How it was chosen": check the four questions, the path of chips with arrows, and that a greyed answer opens with a tap.
3. Tap "Back to the outfit": you stay on the edition, for the same day.
4. Create the public GitHub repository, push `main`, and set Settings → Pages → Source to "GitHub Actions".
5. Open the address GitHub gives (`https://<you>.github.io/<repo>/`) on your phone, away from home: the same pages, no server.

### 3. Done when, as of now
- **Met:** `rules.json` holds every band, threshold, item and sentence; `outfit.py` reads it, and the old outfit tests pass unchanged.
- **Met:** the JavaScript rules give the same outfit and explanation as Python over every band, rain, wind and swing answer, each threshold, and Python's rounding of halves, on every test run.
- **Met:** `index.html?saved=1` shows Thursday 19 November, Wool coat, Umbrella · Scarf, the why line and the chips; `&day=tomorrow` shows Friday 20 November and the tabs stay on the edition (pictures and tests).
- **Met:** with no `?saved=1` the pages ask Open-Meteo from the browser; with no answer they say "No forecast right now" (tested on the views; the pictures use the saved forecast).
- **Met:** `why.html?saved=1` gives the four questions, all answers, the path Cold → Rain likely → Calm → Steady and "Shoes: Ankle boots → Waterproof boots", untaken answers in `<details>`, after the review's fixes (tested against `/why`; the next pictures will show it).
- **Your check:** a push to `main` publishes to GitHub Pages: the workflow is written and tested, but only your public repository can run it.

### 5. Decisions made along the way
- **Each page names its view on `<body data-view>`,** and `main.js` picks it: one script for both pages. *The review, after m3-03.*
- **Lists carry a "separator" flag** so the why page draws the Django page's arrows between chips and line breaks between changes without any markup in the script. *The review.*
- **The site's address opens the edition:** `wardrobe/static/index.html` forwards to `edition/index.html`, as GitHub Pages serves the whole `static/` folder. *The lead, on m3-04.*
- **The deploy workflow is a protected path,** so no developer ticket can change what is published or with which rights. *The lead, on m3-04.*

### 6. What next
- **Product:** the edition is complete as planned. Following from it:
  > Let the edition's page show a small "updated at" time under the date, so she can tell a stale page on her phone from today's forecast.
- **Factory:**
  > When a ticket adds a page that shares a script with another page, list that shared script in the ticket's files, so the developer can wire the new page in rather than leave it drawing the old one.
  > Show the after pictures to the gate of a page ticket before it merges, since m3-03 passed every gate while its picture showed an empty why page.

### 8. How the work went
- The lead's tickets (rules, today page, deploy) were thorough and right first time; the parity tests over every answer and Python's rounding are the milestone's best work.
- m3-03 went to the local model with `main.js` left out of its files, so the why page could never have worked; its tests then asserted what the code did rather than what `/why` shows. The review rebuilt the view and added a test comparing it with `/why`'s own context.

<!-- runner report -->
<!-- /runner report -->
