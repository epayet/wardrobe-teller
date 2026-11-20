# M2 review: See how the outfit was chosen: the rules as a tree, today's path lit up

- **Status:** done, signed off by the owner on 2026-11-20.

**Status:** reviewed (round 1): ready for your sign-off

### 1. What changed
- A new page, "How it was chosen", shows the four questions the rules ask (how warm it feels, rain, wind, warming up), every possible answer, and the day's answers lit up as a path, ending on the same outfit as the front page.
- Any answer not taken opens with a tap to show what it would have given; the taken ones say what they changed that day, e.g. "Shoes: Ankle boots → Waterproof boots".
- Under the outfit on the front page, a row of small chips (Cold · Rain likely · Calm · Steady) links to the page for the day shown; Today and Tomorrow work on both pages.
- Matches the mock-up after the review's fixes. The after pictures were taken before them and show three differences, now fixed: the chips on `/` were plain unstyled text, the chosen band said "Nothing changes." instead of its clothes, and the tick touched the answer's name.

### 2. How to test it yourself
1. Press Run on wardrobe-teller in the Projects page and open the app on your phone on the home Wi-Fi.
2. Under the outfit, check the chips sit in small blue pills above "How it was chosen →", then tap it.
3. Check the path at the top matches the day, and that the lit answer under "How warm does it feel?" lists the same clothes as the outfit before any rain changes.
4. Tap a few greyed answers (say Mild, or Rain possible): each opens to say what it would give, and closes again.
5. Tap Tomorrow: you stay on this page, for tomorrow; "Back to the outfit" takes you to tomorrow's outfit.

### 3. Done when, as of now
- **Met:** `/why` shows today's path "Cold → Rain likely → Calm → Steady" and the four questions with all their answers, today's marked (pictures, and a test on the saved forecast).
- **Met:** each answer not taken opens without JavaScript and says what it would give (nine plain `<details>`, no script on the page; tested).
- **Met:** today's answers say what they changed, "Shoes: Ankle boots → Waterproof boots" and "Bring: + Umbrella" (tested); the chosen temperature band now lists its clothes, fixed by the review.
- **Met:** the page ends on the same outfit as `/`, taken from the same rules.
- **Met:** `/why?day=tomorrow` does the same for Friday, and the tabs stay on `/why`.
- **Met:** `/` has the chips and the link under the why line, to the day shown (styled since the review's fix).
- **Met:** with no forecast, `/why` says "No forecast right now" (tested; the saved forecast always works, so not in the pictures).
- **Your check:** whether the page reads clearly for Mum on her phone.

### 5. Decisions made along the way
- **Ruff no longer checks the factory's own files** (`extend-exclude = [".softfield"]`). The card's Python sample broke `ruff format` on main, and fixing it would have meant editing a protected card. *The lead, on m2-01-explain.*
- **The temperature reading rounds half up** (4.2 and 8.7 read 6.5°C, not 6.4) using exact decimals, so the page's numbers match the card's. *The lead, on m2-01-explain.*
- **The chosen temperature band shows its clothes** rather than "Nothing changes.", as the mock-up drew it; the card's `changes` stays empty for that step and the page shows the band's list instead. *The review.*

### 6. What next
- **Product:** the page is complete as planned. When her likes and dislikes come in, this page is the natural place to show what each one changed.
- **Factory:**
  > Make `softfield check-all --fix` leave protected paths alone, and run `ruff format --check` on main before a ticket is queued, so a red main shows before any attempt is spent.
  > For page tickets, add a checkpoint that compares the after pictures with the mock-up before merge, since m2-02 passed every gate with an unstyled link and a wrong label that the pictures showed plainly.

### 8. How the work went
- m2-01 was lost to a red main nobody could fix from a ticket (ruff formatting a protected card), on top of a developer that planned in its head for two attempts without writing; the lead finished it, and the developer note #1 now says to copy Done when values into tests word for word.
- m2-02 passed first time on the local model, but its tests only checked that words appeared on the page, so a mislabelled answer and an unstyled link merged; the review added tests that pin what each taken answer says.

### 9. What clogged the factory line
- m2-01-explain: 1 h 34 of three failed local attempts (09:06–10:40), two with no edit and the third refused by protected paths because main's `ruff format` was red; fixed by the exclude above, and by the factory suggestion in 6.

<!-- runner report -->
<!-- /runner report -->
