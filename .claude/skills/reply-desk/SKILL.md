---
name: reply-desk
description: Label every reply from data/replies.csv, draft answers for the ones worth answering, and move unsubscribes to the do-not-contact list. Sends nothing.
---

# reply desk

Input: `data/replies.csv` (email, name, company, reply_text, date). If it's missing, ask me to export replies from the sender or paste them.

1. Label each reply, one of: interested, question, not now, wrong person, not interested, out of office, unsubscribe.
2. Every unsubscribe and every "not interested": append to `memory/do-not-contact.csv` (email, domain, reason, date) today. Say how many you added.
3. Draft an answer for interested, question and wrong person:
   - answer what they asked first, in under 60 words
   - if they said yes to the free thing, write that thing
   - wrong person: ask who owns it, one line
   - write NEEDS A PERSON where it needs a price, a date, a promise or a fact CLAUDE.md doesn't have
4. "not now": note the month they mentioned, if any, in `memory/follow-up-later.csv`.
5. Save `outputs/reply-drafts.md`: unsubscribes at the top, then each reply with label, their words, and the draft.

Send nothing.
