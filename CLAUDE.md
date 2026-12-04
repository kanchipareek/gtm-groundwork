# About us
We sell: [your product in one sentence]
Price: [price or deal size]
We help: [who] get [result]
Website: [main domain, this one never sends cold email]

# Who we sell to
Best fit: [fill in after /who-buys. only traits marked "holds up"]
Never sell to: [type of company], because [reason]
Never email domains: [comma separated, e.g. competitor.com, bigcustomer.com]

# Proof we can use
[customer, result, allowed to name them: yes or no]
Use only the proof on this list.

# How we write
Voice samples: data/voice.txt
Email rules: under 90 words, plain text, no links, one fact the buyer can check, one useful free offer.
Never say: [comma separated phrases, e.g. quick question, hope this finds you well, game changer]

# Sending
Sending domains: [comma separated, never the main domain]
Caps: 25 emails per inbox per day, 3 inboxes per domain, pause any inbox over 2% bounces.
New domains warm up 2 to 4 weeks before real sends. Watch Google Postmaster Tools: spam rate under 0.1%, never 0.3%.
Sender: my own python sender. Nothing is sent from Claude. The handoff file is outputs/send-ready.csv.

# Tools
Lookups: deepline cli (`deepline tools execute <tool_id> --input '<json>' --json`). Check price with `deepline describe <tool_id> --json`. Show the total before any batch, and wait for a yes.

# Memory
memory/session-log.md: what past sessions did. read it at the start.
memory/do-not-contact.csv: never email anyone on it. the prospect gate hook enforces this.
memory/lessons.md: what we learned about who buys.

# Working rules
1. Never invent a fact, a number, a name or a quote.
2. Write "not found" for anything you can't confirm, and link the source for everything you can.
3. Counting and rates come from the scripts in scripts/. Don't do math by hand.
4. Ask before every step that spends credits or writes something a prospect will read.
5. Nothing gets sent without a person.
