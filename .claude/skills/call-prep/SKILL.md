---
name: call-prep
description: One-page brief before a call booked from outbound, built from their reply, the why-now signal and the company's last 90 days.
---

# call prep

Ask for the person and company if not given. Read CLAUDE.md, their row in outputs/people.csv, their reply in data/replies.csv and outputs/emails.md.

Use deepline (company enrich, recent news) for anything missing. Show credit cost first if it's more than a couple of calls.

Save `outputs/calls/<company>.md`, one page:
- what they do, size, where (with source)
- why this call exists: their reply word for word, and the why-now signal we used
- who's on the call and what they probably own
- 5 questions to ask, the first 3 about their situation, not our product
- the closest proof from CLAUDE.md, or "no matching proof yet"
- every "not found" collected at the bottom. those are questions for the call.

After the call, if I paste notes, add a "what happened" section: next step, date, and one line for memory/lessons.md if we learned something about who buys.
