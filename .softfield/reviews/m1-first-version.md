# M1 review: Today's London weather and an outfit to wear for it

- **Status:** done, signed off by the owner on 2026-11-20.

**Status:** reviewed (round 2): ready for your sign-off

### 1. What changed
- Opening the app now shows today's London weather (the date, a word like "Rain", the temperature, how it feels, rain and wind) and an outfit below it: coat, top, bottom, shoes, what to bring, and one line saying why.
- A Today / Tomorrow switch at the top lets her choose the night before; when the forecast can't be had, the page says "No forecast right now" and suggests nothing.
- The forecast comes from Open-Meteo, kept for an hour; the page credits it at the bottom.
- Matches the mock-up, including the rain figure in bold blue only when rain is likely (Thursday's 100 %, not Friday's 27 %), except that Friday's Bring puts the small umbrella before the scarf, as the card's rules order it (the mock-up had it after).

### 2. How to test it yourself
1. Press Run on wardrobe-teller in the Projects page, then open the app on your phone on the home Wi-Fi.
2. Check the date and the weather against the sky and a weather app: the temperature range and rain chance should be close.
3. Read the outfit: does it suit the day for Mum, and does the "why" line make sense?
4. Tap Tomorrow, then Today: the date, weather and outfit change, and the tapped tab is dark.
5. Reload a few times: the page comes back at once (the forecast is kept for an hour).

### 3. Done when, as of now
- **Met:** the page shows today's date, the weather in a word, the temperature, how it feels, the rain and the wind for London (after pictures, `/`).
- **Met:** below it, coat, top, bottom, shoes and what to bring, with one line saying why.
- **Met:** with no forecast, the page says so plainly and shows no outfit (tested; not in the pictures, whose saved forecast always works).
- **Met:** the weather service is asked at most about once an hour, and the tests and pictures read a saved answer instead (tested). The live server runs two workers, each with its own copy, so up to two asks an hour: still well inside Open-Meteo's free use.
- **Met:** the page credits Open-Meteo.
- **Met:** stretch, the Tomorrow tab.
- **Your check:** that the outfits feel right on a real London morning.

### 5. Decisions made along the way
- **The forecast never leaves api.open-meteo.com.** Redirects are refused and the answer is capped at 1 MB, and the day is part of what's kept, so yesterday's forecast is never shown as today's after midnight. *The lead, m1-01.*
- **"Feels like 11°C" when both ends round the same,** instead of "Feels like 11 to 11°C"; the card's wording didn't cover it. *Developer, m1-02.*
- **Windy and wet keeps the light raincoat as the coat** and adds "A hooded raincoat: too windy for an umbrella" to Bring, so the page can name two raincoats. The card's "the coat stays as the band says" read either way; the other option was the hooded raincoat as the coat itself (suggested below). *Developer, m1-02.*
- **The Today / Tomorrow switch shows on the "No forecast" page too,** so she can go back; the mock-up drew it only with a forecast. *Developer, m1-04.*

### 6. What next
- **Product:** the decision-tree view you planted (M2) builds on these rules. After it, the seed's second half: her likes and dislikes.
  > Let Mum say whether she liked today's outfit, and lean the rules toward what she likes next time.
  > When it's windy and rain is likely, make the coat itself a hooded raincoat instead of listing a raincoat to wear and another to bring.
- **Factory:** the local model's own tests followed the ticket's examples (60 %, 30 %), not its thresholds (50 %, 25 %), and no checkpoint ran during this milestone to notice.
  > When a ticket's Done when has a threshold, the lead names both sides of it (50 % is likely, 49 % isn't) so the developer's tests catch an off-by-one.
  > Make a gate flag any assertion a developer deletes from an existing test, so a fix ticket adds checks beside the old ones instead of swapping them out.

### 7. Left for later
- On a wide screen the outfit card stretches across the whole window; she uses a phone, so it stays.
- If Open-Meteo ever sends only one day, Tomorrow shows "Couldn't get today's weather" with no tab marked; it doesn't send one day in practice.
- `tests/test_weather.py` lists the same timeout failure twice; harmless.

### 8. How the work went
- All three developer tickets passed first time on the local model, at no Claude cost: a card with the exact strings, the rule table and a mock-up drawn from real data left little to guess.
- The developer's tests covered the ticket's examples but not the exact edges; the review added tests at 50/49 %, 25/24 %, 1.0/0.9 mm, wind 39.9 and just under each band.
- The rain-highlight fix passed first time but copied the "rain likely" rule into the view and swapped out an existing test check instead of adding beside it; the review shared the rule (`is_rain_likely`) and put the check back. A fix ticket should say "add to the existing tests, don't replace them".
- The mock-up's Bring order disagreed with the card's own rule; the code followed the rule. Drawing the mock-up's outfits by those rules would avoid that.

<!-- runner report -->
<!-- /runner report -->
