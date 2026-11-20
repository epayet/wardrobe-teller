# M2: See how the outfit was chosen: the rules as a tree, today's path lit up

The planning thread behind M2's plan, oldest first, as it was when the owner approved it.

## The owner, 2026-11-19 23:16

> I want to to visualise the decision tree that led to outfit choice. Should be nice looking dthat highlights today's decision and I should be able to browse the whole tree too

## The lead, 2026-11-19 23:34

> I've drafted M2 on plan/m2: a "How it was chosen" page, a mock-up, and two developer tickets. All three wait for your Approve.
>
> 1. **A real tree is too big for a phone, so I'm proposing four questions instead**: The rules ask four things in order: how warm it feels (6 bands), will it rain (3 answers), is it windy (2) and will it warm up much (2). Drawn as a real branching tree, that is 6 × 3 × 2 × 2 = 72 leaves, many of them the same outfit. You'd have to pan around it on a phone. I recommend drawing each question once, with every possible answer listed under it, and today's answers lit up as one path down the page. You still see the whole tree, just folded up. The other option is a full tree drawing you scroll sideways: it costs more to build and is hard to read on a phone.
>    Action: Decision 1 in the card doc; the mock-up shows it.
> 2. **Today's decision is shown as a path, plus what each answer changed**: At the top is a row of chips: Cold → Rain likely → Calm → Steady. Down the page, a line joins the four questions. Today's answer to each is ticked and says what it changed, for example 'Shoes: Ankle boots → Waterproof boots' and 'Bring: + Umbrella'. The page ends on the same outfit that / shows.
>    Action: m2-01 works out the steps; m2-02 draws them.
> 3. **You browse the rest of the tree by tapping an answer**: Every answer the day didn't take can be tapped open to show what it would give. For a band that is its clothes (Mild: Light jacket · Long-sleeve top · …); for the other questions it is what changes. This uses plain HTML, so the page still needs no JavaScript, as the project's rules say. See 'Browsing other branches' in the mock-up.
>    Action: In m2-02.
> 4. **The picture and the rules can't drift apart**: If the page described the rules separately from the code that applies them, it would slowly go wrong as the rules change. So m2-01 moves the six bands and the thresholds into one table in wardrobe/outfit.py, and both the outfit picker and the new explanation read it. The existing outfit tests must pass untouched, which proves today's suggestions don't change.
>    Action: Decision 2; the developer's ticket m2-01.
> 5. **How she gets there: a link on /, and Tomorrow works too**: Under the why line on /, the path chips and a 'How it was chosen →' link go to /why. On the Tomorrow tab the link goes to /why?day=tomorrow. The Today and Tomorrow tabs on /why stay on /why. With no forecast, /why says 'No forecast right now', like /.
>    Action: In m2-02.
> 6. **Later: her likes will need a place in this tree**: When the likes-and-dislikes card comes, her marks will change the rules. The explanation is built as a list of steps, so that card can add a fifth step, such as 'You said no to skirts', without redrawing the page. Nothing to build now.
>    Action: Nothing now; I'll raise it when that card is planned.
>
> Proposals:
> - M2: How the outfit was chosen (/why) (plan)
> - M2 mock-up: how the outfit was chosen (mockup)
