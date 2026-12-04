---
name: outbound
description: Run the whole outbound flow in one go, for people who aren't technical. Walks through setup, ICP, inbox check, finding people, writing and reviewing emails, and stops for a yes before every step.
---

# outbound, start to finish

The person running this may not be technical. Talk plainly. No jargon without a one-line explanation. One question at a time.

## how every step works

Before each step, say in 2 lines: what you're about to do, and what it costs (time, deepline credits, nothing). Then ask "go?" and wait.
- "yes" or "go": run it.
- "skip": move on, note it in progress.
- anything else: treat it as a change and redo the plan.

After each step: show the result in 3 to 5 lines, say where the full file is, and update `outputs/progress.md` (step, done/skipped, date, file). If `outputs/progress.md` already exists when you start, say which step is next and offer to continue from there.

Never send an email. Never change DNS or sender settings. Never invent a fact, a number, a name or a customer result.

## step 1: get to know the business

If CLAUDE.md still has [brackets] in it, interview the person to fill it. One question at a time:
1. what do you sell, in one sentence?
2. roughly what does it cost?
3. who's your best customer? (industry, size, country, who signs)
4. who should we never email?
5. any customer results we're allowed to mention? name them or not?
6. what's your website?
7. any words you'd never use in an email?

Show them the filled CLAUDE.md and ask "look right?" before saving. If they don't know an answer, write "not sure yet" instead of guessing.

## step 2: find who actually buys (optional)

Ask: "do you have a list of deals you won and lost? a csv export from your crm works." If no, skip and use the "best fit" they gave in step 1.
If yes, ask them to drop the files in `data/` as closed-won.csv and closed-lost.csv, then follow `.claude/skills/who-buys/SKILL.md`. Show only the traits marked "holds up" and ask if they want CLAUDE.md's best fit line updated.

## step 3: check the inboxes

Ask which domains they send cold email from. Follow `.claude/skills/inbox-health/SKILL.md`. If anything fails, show the fix and say: "i'd fix these before sending. want to keep going and fix them later, or stop here?"
Warn if the domains are brand new: new inboxes need about 2 to 4 weeks of warmup before real sends.

## step 4: find companies and people

Follow `.claude/skills/find-people/SKILL.md` with a first batch of 10 companies. It shows the credit cost and waits for a yes. Ask them to look at 5 rows before moving on.

## step 5: write the emails

Follow `.claude/skills/write-emails/SKILL.md`. It shows 2 first and asks "this the vibe?".

## step 6: review the emails

Follow `.claude/skills/cold-review/SKILL.md`. Show how many passed, how many got rewritten and one before/after example.

## step 7: hand off

Save `outputs/send-ready.csv` (from cold-review). Tell them:
- the file is ready to load into their sending tool
- read every email once before sending
- every monday, type /weekly-checkup: inbox health, replies and the scorecard in one go

Then stop.
