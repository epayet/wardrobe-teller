# Milestone M1-FIRST-VERSION: runner metrics

- Tasks merged: 5; escalated at least once: 0 (escalation rate 0%)
- Attempts per task: [1, 1, 1, 1, 1] (average 1.0)
- Review rounds: 2; actionable findings per round: [1, 0]
- Headless Claude runs: 5
- Loop stopped because: clean

**Who did the work in M1-FIRST-VERSION.** The local model built 5 task(s) (forecast, outfit-rules, today-page, tomorrow-tab, rain-highlight) using 3.0M tokens, free on your GPU. Claude spent **≈1.1M token-equivalents** over 73 steps (≈15k a step; 39% of it re-reading the conversation). That includes preparing, reviewing and fixing the local model's work. Doing those 5 tasks directly would have cost Claude roughly **367k** (about 5 steps each at today's step cost), **34%** of what it spent. Delegating only saves allowance when preparing a task costs Claude less than that.
