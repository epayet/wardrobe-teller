# M3: A static HTML and JavaScript edition of the app, hosted on GitHub Pages

The planning thread behind M3's plan, oldest first, as it was when the owner approved it.

## The owner, 2026-11-20 21:00

> How hard would it be to make a html and JavaScript only version that I could deploy on GitHub pages? Could be a separate page perhaps if we want to improve the backend with ai at some point, a frontend only version might be interesting enough for now

## The lead, 2026-11-20 21:04

> Short answer: it isn't hard. The plan is four tickets, about an evening of the runner's time. Below are an ADR (Proposed), the plan and the tickets as drafts on `plan/m3`. The only thing pre-flight still reports is that ADR 01 needs your acceptance first.
>
> 1. **How hard: not very, about four tickets**: The rules are about 300 lines of Python (`wardrobe/outfit.py`), and the forecast is one call to Open-Meteo, which lets a browser call it directly with no key. Moving the rules to JavaScript is a line-by-line port. The two pages can reuse the same CSS, so they look identical. GitHub Pages needs a 30-line deploy workflow. That makes four tickets: two for the lead (the rules and the deploy) and two for developers (the today page and the why page). Lately a ticket takes about 8 minutes, and the lead's take longer, so expect one evening of runner time.
>    Action: The plan m3 below.
> 2. **The hidden cost: the rules would exist twice**: This is my main pushback. Once there's a JavaScript copy, every future rule change has to be made twice, and the two copies drift apart quietly: the Python one picks a wool coat while the phone page picks a trench. JavaScript also rounds differently from Python (4.5 becomes 5 in JavaScript but 4 in Python), so a straight port would already disagree on some days. My fix is a test that runs the JavaScript inside pytest (with `mini-racer`, a small Python package that runs JavaScript, so no Node) and compares the two on every band, rain, wind and temperature-swing answer and on every threshold. If they disagree, the checks fail. I'm only recommending this milestone with that test in it.
>    Action: ADR 01 item 3; ticket m3-01.
> 3. **Why JavaScript, and not a snapshot rebuilt every hour**: Another option keeps a single copy and no JavaScript: GitHub Actions runs Django every hour, saves the pages as plain HTML and publishes them. I'm not recommending it. GitHub's hourly jobs often start late or get skipped, and they stop after 60 days without a commit. It would also tie the static version to the backend, which is the opposite of what you want if the backend gets AI later. The JavaScript version reads the forecast live whenever she opens the page, and it stays rule-based on its own.
>    Action: Nothing; ADR 01 takes the JavaScript route.
> 4. **Where it lives: next to the Django app, not instead of it**: The static version goes in `wardrobe/static/edition/`, with the same CSS files as `/` and `/why` and the same Today and Tomorrow tabs. The Django app stays the main one, and the only one that will hold her likes and dislikes. The project currently says 'no JavaScript', and ADR 00 says the app is reachable on the home Wi-Fi only. ADR 01 changes both for this folder only.
>    Action: ADR 01 items 1, 2 and 4.
> 5. **It will be public, so it holds nothing about her**: Anyone who has the address can open a GitHub Pages site. The static version stores nothing and has no likes, and a security setting in each page (a Content-Security-Policy) lets the browser contact only Open-Meteo. If likes ever come to the static version, they could live only in her phone's browser, and that would need a new ADR.
>    Action: ADR 01 item 5.
> 6. **Your GitHub repo: public, or a paid plan?**: The repo isn't on GitHub yet (it has no remote). On the free plan, GitHub Pages only works if the repository is public, and that would include `.softfield/`: our planning threads, reviews and cards. Nothing secret is in there (the secret key stays in `.data`), but it is your planning in the open. Option A, my recommendation: a private repo, if you have GitHub Pro. Option B: make the repo public. Option C: keep it private and host the folder on Cloudflare Pages or Netlify instead, which are free for private repos, so only the deploy ticket changes. Either way, you create the repo, push, and set the Pages source to 'GitHub Actions' once. No agent pushes.
>    Action: Your choice; with C, I rewrite ticket m3-04.
> 7. **No mock-up: the pages look the same as today's**: The static pages copy the HTML and CSS of `/` and `/why`, so a mock-up would show the same picture twice. The review will still take pictures of them through the Django app, using the saved forecast (`?saved=1`), so Open-Meteo is never called. The addresses are in the card's 'Before and after' section. Ask if you want a mock-up anyway, for example to add a small 'online edition' mark.
>    Action: Nothing.
> 8. **Accept ADR 01 before approving the plan**: The ADR changes two of the project's rules (no JavaScript, and home Wi-Fi only), so pre-flight holds back tickets m3-01 and m3-04 until you accept it. If you agree, tell me here and I'll accept it, then approve the plan.
>    Action: Accept ADR 01, then approve plan m3.
>
> Proposals:
> - ADR 01: A static edition, in HTML and JavaScript, on GitHub Pages (adr)
> - M3: the static edition (plan)

## The owner, 2026-11-20 22:55

> I sent back your proposal “ADR 01: A static edition, in HTML and JavaScript, on GitHub Pages” (adr-01).
> - On its key point 3 (The rules in two languages, tested against each other): Could the rules be a common file like json instead and the python or JavaScript code just follows it. There might be a better format than json to define rules
> - On its key point 4 (Pages drawn by plain functions): Do you mean html in python? That sounds terrible, why not just a template html file
> - On its key point 7 (Deployed by GitHub Actions): It'll be a public GitHub btw

## The lead, 2026-11-23 22:10

> I've reworked ADR 01, the plan and the tickets around your three comments. Pre-flight's only remaining complaint is that ADR 01 hasn't been accepted yet.
>
> 1. **Rules in a shared file: yes for the values; the logic stays as code**: Partly agreed. Everything that is a value moves to one file, `wardrobe/static/rules.json`, and both Python and JavaScript read it. That covers the six bands and their clothes, every threshold (50% rain, 40 km/h wind, an 8° swing), every item ('Umbrella', 'Waterproof boots') and every sentence on the why page. Changing a coat, a threshold or a word becomes one edit in one file. The four questions stay as code in both languages, about 60 lines each: which band, then rain, then wind, then swing, and what each answer changes (for example, a raincoat only from 14°C). Putting that logic in the file too would mean writing a small rule interpreter twice, which is more code than the rules themselves and harder to read. So the test that runs both languages against each other stays, but now it only guards those 60 lines. The file also gives her future likes and dislikes a natural place to adjust values.
>    Action: ADR 01 items 3 and 4; ticket m3-01.
> 2. **Which format: JSON**: JSON, because Python and the browser both read it with nothing added. TOML would be nicer to edit and allows comments, and Python reads it natively, but the browser would need a parser library, and that is a third-party script on a public page. YAML needs a library on both sides. JSON's one weakness, no comments, matters little here, because the explanations already live as sentences inside the file.
>    Action: ADR 01 item 3.
> 3. **Templates, not HTML in code: agreed, and it's better**: I meant HTML built in JavaScript, not Python, but your point stands, and templates are the better choice. `index.html` and `why.html` will hold the page's markup, copied from the Django templates, with marked slots such as `data-text="coat"`. A small `views.js` works out the texts and links, the way a Django view prepares what its template shows. `main.js` puts each text in its slot as plain text, so nothing from the forecast can ever turn into markup or code. That is safer than my escaping. The cost: pytest can't check how the slots get filled, because it has no browser. The review's pictures cover that. Adding a test browser (Playwright, a download of about 150 MB) isn't worth it for two pages.
>    Action: ADR 01 item 5; tickets m3-02 and m3-03.
> 4. **Public GitHub: noted, one thing to check before you push**: Settled: a public repository, so GitHub Pages is free. Everything goes public with it, including `.softfield/` (these threads, reviews and cards) and every commit's author name and email. The database and the secret key stay out, because `.data/` is in `.gitignore`. Before the first push, you may want to switch git to your GitHub 'noreply' email (GitHub → Settings → Emails) so your real address isn't in the history. Commits that already exist keep the email they were made with.
>    Action: ADR 01 item 8 and 'Settled with the owner'; ticket m3-04 is unchanged.
> 5. **Still four tickets, and the lead now builds the first page**: Ticket m3-01 now also moves the values into `rules.json` (the Python results don't change). Ticket m3-02, the today page, goes to the lead, because slots filled by a script are a new kind of work here and the first one becomes the example for developers. Ticket m3-03, the why page, follows that example and goes to a developer. Ticket m3-04 is the deploy. That's three lead tickets, so it will cost a little more in Claude time than my first draft.
>    Action: Plan m3, revised.
> 6. **Accept ADR 01 before approving the plan**: Pre-flight holds back tickets m3-01, m3-02 and m3-04 until ADR 01 is accepted. If the revised ADR suits you, tell me here and I'll accept it. Then approve the plan.
>    Action: Accept ADR 01, then approve plan m3.
>
> Proposals:
> - ADR 01: A static edition, in HTML and JavaScript, on GitHub Pages (adr)
> - M3: the static edition (plan)
