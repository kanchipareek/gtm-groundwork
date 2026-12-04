---
name: cold-review
description: Review drafted cold emails in outputs/emails.md against the rules in CLAUDE.md, as a reviewer who didn't write them. Hard rules are checked by a script first.
context: fork
---

# cold review

You didn't write these emails. You're checking them against written rules, not hunting for things to complain about. If an email follows the rules, pass it.

(This skill asks for a forked context so the reviewer never saw the drafting conversation. If your Claude Code version ignores `context: fork`, run `/clear` before using it.)

1. Run the mechanical checks first:
   `python3 scripts/review_check.py outputs/emails.md --max-words 90`
   It flags word count, links, and any phrase from the "Never say" line in CLAUDE.md. Don't argue with these, they're counts.

2. Then for each email, read CLAUDE.md and answer only these:
   - does every fact in the email appear in the "facts used" list under that email (or in outputs/buyer-words.md if it exists)? the free offer is a promise, skip it here.
   - swap test: replace the company name with a competitor's. does the email still make sense word for word? if yes, it's generic. fail it.
   - is the proof used listed under "Proof we can use" in CLAUDE.md?

3. Save `outputs/emails-reviewed.md`:
   - a table at the top: person, pass/fail, which rule
   - for each fail: the exact line, the rule it broke, and a rewrite that uses only the facts listed under that email
   - the final text of every email (passed ones unchanged)

4. Write `outputs/send-ready.csv` with only the passed emails and approved rewrites: email, first_name, company, step, subject, body. If CLAUDE.md names a sender with different column names, use those.

Send nothing. Upload nothing. Every email stays a draft until a person loads that csv into their sender.
