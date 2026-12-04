# DEMO BUSINESS. everything in this file is made up, for testing the workspace.

# About us
We sell: crm cleanup for small b2b sales teams (demo)
Price: around $2k one time (demo)
We help: sales teams of 5 to 30 people get a crm they actually trust
Website: demo-cleanup.example

# Who we sell to
Best fit: fintech and saas, 11 to 200 people, us and uk, signed by a head of growth or revops lead (demo)
Never sell to: companies over 500 people, because they have their own revops team
Never email domains: rival-test.com, bigcustomer-test.com

# Proof we can use
none yet. don't use any proof.
Use only the proof on this list.

# How we write
Voice samples: data/voice.txt
Email rules: under 90 words, plain text, no links, one fact the buyer can check, one useful free offer.
Never say: quick question, hope this finds you well, game changer, just checking in

# Sending
Sending domains: none yet (demo)
Caps: 25 emails per inbox per day, 3 inboxes per domain, pause any inbox over 2% bounces.
New domains warm up 2 to 4 weeks before real sends. Watch Google Postmaster Tools: spam rate under 0.1%, never 0.3%.
Sender: my own python sender. Nothing is sent from Claude. The handoff file is outputs/send-ready.csv.

# Tools
Lookups: deepline cli. Check price with `deepline describe <tool_id> --json`. Show the total before any batch, and wait for a yes.

# Memory
memory/session-log.md, memory/do-not-contact.csv, memory/lessons.md

# Working rules
1. Never invent a fact, a number, a name or a quote.
2. Write "not found" for anything you can't confirm, and link the source for everything you can.
3. Counting and rates come from the scripts in scripts/. Don't do math by hand.
4. Ask before every step that spends credits or writes something a prospect will read.
5. Nothing gets sent without a person.
