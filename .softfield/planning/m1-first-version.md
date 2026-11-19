# M1: Today's London weather and an outfit to wear for it

The planning thread behind M1's plan, oldest first, as it was when the owner approved it.

## The lead, 2026-11-19 21:14

> I've set wardrobe-teller up and committed it on `main`. Nothing of the idea is built yet. `softfield check-all` passes, and I tested the review's picture setup: it made a throwaway database, started the app and the placeholder page loaded. I didn't run Docker, so the stack is only proven once you press Run.
>
> 1. **What it's built with**: Python 3.13 with uv and Django, using its built-in pages and a small SQLite database. Remembering what she likes and dislikes needs a small database whose changes are safe to apply, and Django handles that without extra parts. The factory can also only check Python projects today. There's no JavaScript framework and no build step.
>    Action: Written into ADR 00, item 2.
> 2. **How I read your idea**: 'Simple at first': M1 is one page with today's London forecast and a womenswear outfit suggestion, worked out by fixed rules from temperature, rain and wind. Drawing the outfit and saying 'like it / don't' come in later milestones, which make the rules lean towards what she likes. 'No AI yet': no AI model or service is used anywhere until an ADR allows it. 'Woman only': womenswear suggestions, with no gender choice.
>    Action: Written into ADR 00, items 1 and 3, and 'What stays out'. The lead plans M1 from your words once you approve.
> 3. **Where the weather comes from**: Open-Meteo: a free forecast service that needs no key and no account. It's asked about London's fixed position only, so nothing about her is sent. The app asks at most about once an hour and says plainly when it can't get a forecast. Tests and the review's pictures never call it; they use a saved forecast.
>    Action: ADR 00, items 5 and 6. The weather code is protected, so only the lead can change it.
> 4. **Ready-made clothing types, or her own clothes?**: I recommend ready-made types for now ('light trench, jumper, ankle boots, umbrella'). It keeps M1 simple and fits 'simple at first'. The other options: (a) she enters her own clothes once and the suggestions pick from them; this is more personal but needs a wardrobe page before any advice. (b) Both: ready-made types now, her own clothes as a later card.
>    Action: If you agree, M1 uses ready-made types and her own clothes become a later card. Otherwise tell me (a) or (b) and I'll update ADR 00 and the card.
> 5. **What's protected, and why**: Only the lead may change: the dependencies; the settings (secret key, where the data is stored, the app being open to anyone on the home Wi-Fi with no login); the code that stores her likes and dislikes and the code that changes its structure (one bad change could lose them); the weather code (the only part that goes online); and the files that run the app (they store her data and keep it out of the built app).
>    Action: Listed in .softfield/protected-paths.txt and in ADR 00.
> 6. **Running it**: Run on the Projects page builds and starts the app at port 8140 on this machine, keeping its data in its own folder. For now it shows only the plain page 'wardrobe-teller is set up'. No agent runs Docker, so pressing Run is the check that the app starts.
>    Action: Press Run once after approving and check you see that page.
> 7. **What approving does**: The runner checks the project, adds it to the factory, and asks the lead to plan M1 on this thread. The plan comes back here for your yes, with a mock-up of the page, and nothing is built before that. Until then, Run shows only the placeholder page.
>    Action: Approve ADR 00 below when you're happy with it.
>
> Proposals:
> - ADR 00: Initial decisions (adr)

## The lead, 2026-11-19 21:53

> Approved by the owner on 2026-11-19: accepted .softfield/adr/00-initial.md; wardrobe-teller is in the factory; the lead is asked to plan its first card

## The owner, 2026-11-19 21:53

> Plan this card.

## The lead, 2026-11-19 21:57

> I've drafted M1's plan on its branch. All its tickets passed the factory's pre-flight check. The plan is one lead ticket (fetching the forecast), two developer tickets, one stretch ticket and a mock-up of the page.
>
> 1. **What M1 covers**: This is the 'simple at first' part of your idea. One page, opened on her phone, shows today's London weather and a womenswear outfit for it: coat, top, bottom, shoes, what to bring, and one line saying why. It uses general clothing types, not her own clothes. Nobody objected to that in the setup round, so I've taken it as agreed. Drawing the outfit and her likes and dislikes come later (point 7).
>    Action: Written as M1's Goal and Done when in its card doc.
> 2. **How the outfit is picked**: Plain rules, no AI. The app averages the day's lowest and highest 'feels like' temperatures. That puts the day in one of six bands, from hot (24°C and up) to freezing (under 4°C), and each band has a set outfit. Rain likely (50% or more, or 1 mm or more): bring an umbrella, swap to a light raincoat in warmer bands and waterproof boots in cooler ones. Rain possible (25% or more): 'a small umbrella, just in case'. Wind of 40 km/h or more with rain: a hooded raincoat instead of an umbrella. A swing of 8°C or more: 'a layer you can take off'. One thing to watch: these words are mine, written in a man's voice, and she is the one who'll read them every morning. They are all in one table in the card's Decisions, so changing them is cheap.
>    Action: Read the table in the card doc (Decisions, item 3) and tell me any word or threshold she'd change. I'll fold it in before you approve.
> 3. **The page, drawn**: In the mock-up, Today is the current placeholder ('wardrobe-teller is set up'). Proposed is the new page, filled in with the real London forecast for 19 November: rain, 6–10°C, feels like 4–9°C. The suggestion is wool coat, warm jumper, waterproof boots, umbrella and scarf. Buttons at the top switch to the 'forecast missing' state and to the stretch Tomorrow tab. It's calm and light, phone-first, with no factory theme: the product keeps its own look (ADR 00 item 8). Every change is outlined and labelled with the ticket that builds it.
>    Action: Look at the mock-up and say what you'd change; the page tickets point at it as the picture to build.
> 4. **The tickets, in order**: 1) m1-01-forecast, lead ticket: gets the forecast from Open-Meteo and keeps it for an hour. It also adds a saved forecast that tests and review pictures use instead of the internet. This is my ticket because the weather code is protected (it's the only part that goes online), and it's written test-first. 2) m1-02-outfit-rules, developer: the rules in point 2. 3) m1-03-today-page, developer: the page. 4) m1-04-tomorrow-tab, stretch, developer: a Tomorrow tab so she can choose the night before. Everything waits on m1-01. That's unavoidable here, and it's a small ticket.
>    Action: Queued in this order when you approve.
> 5. **Open-Meteo asks for credit**: Open-Meteo's free service needs no key, but its licence (CC BY 4.0) asks apps to credit it, and its free tier is for non-commercial use. A personal app is fine. So the page's footer says 'Weather data by Open-Meteo.com'. Source: https://open-meteo.com/en/licence and https://open-meteo.com/en/terms
>    Action: It's in m1-03's Done when.
> 6. **Review pictures always show the same day**: The review's before-and-after pictures, and every test, use Open-Meteo's real answer for 19 and 20 November, saved in the repo, never the live service. So the pictures always show that rainy Thursday, whatever the date. That's on purpose: it lets the pictures match the mock-up line for line. The card lists / and /?day=tomorrow for the pictures.
>    Action: m1-01 points the review pictures' setup at the saved forecast.
> 7. **What comes after M1, ready to plant**: Two ideas from your seed, as text to paste into the Plant box. (a) 'See the outfit: draw today's suggestion as a simple illustrated figure, our own drawings, no AI images.' (b) 'Like it or not: a thumbs up or down on the day's outfit, remembered, so the next suggestions lean towards what she liked.' Your seed puts the drawing first. I'd suggest (b) first instead: she can rate a written outfit just as well. It also starts gathering her taste sooner, and it's the more valuable part. It needs the app's first database tables, which is lead work.
>    Action: Plant both when you're ready, in the order you prefer. Nothing is queued for them now.
> 8. **What approving does**: Approving the plan puts the four tickets in the queue and merges the mock-up and card doc. The runner starts with m1-01. Nothing is built before you press Approve.
>    Action: Approve the plan and the mock-up when you're happy, or tell me what to change first.
>
> Proposals:
> - M1: Today's London weather and an outfit for it (plan)
> - M1 mock-up: the today page (mockup)
