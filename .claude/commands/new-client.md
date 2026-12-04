---
description: Set up this workspace for a new client or a new offer. Interviews you and fills CLAUDE.md.
---

Set this workspace up for a new client: $ARGUMENTS

1. Ask the 7 questions from step 1 of .claude/skills/outbound/SKILL.md, one at a time. Also ask: which domains will send, and which domains or companies should never be emailed.
2. Show the filled CLAUDE.md and ask "look right?" before saving.
3. Make sure memory/do-not-contact.csv exists with headers email,domain,reason,date. Ask if they have customers or open deals to export into data/.
4. Run the DNS part of /inbox-health on their sending domains and show what's missing.
5. Tell them the next step is /outbound.
