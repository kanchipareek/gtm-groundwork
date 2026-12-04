# gtm-groundwork

a claude code workspace for running cold outbound, start to finish. open the folder in claude code, type `/outbound`, and it walks you through it and asks before every step.

![workspace](docs/workspace-tree.png)

inspired by michel lieben's "how to use claude code for gtm" article. built around three opinions:
1. **python does the counting, claude does the judgement.** every number in an output file comes from a script.
2. **deliverability first.** domains get checked before anything is written.
3. **nothing sends from claude.** the last step is a csv for your own sender.

## what's in it

- `CLAUDE.md`: what you sell, who buys, proof you can use, banned words, sending caps. fill it with `/new-client`.
- `memory/`: session log, do-not-contact list, lessons. hooks keep these updated.
- `.claude/skills/`: outbound, who-buys, inbox-health, find-people, write-emails, cold-review, reply-desk, call-prep, monday-scorecard
- `.claude/commands/`: new-client, one-account, weekly-checkup
- `.claude/hooks/` (wired up in `.claude/settings.json`):
  - `prospect_gate.py`: PreToolUse on Write blocks prospect/send lists with anyone on the do-not-contact list, customers, open deals or never-email domains. PostToolUse scrub catches lists written any other way and moves bad rows to outputs/removed-by-gate.csv
  - `voice_guard.py`: PostToolUse, sends anything in outputs/ with a banned phrase or em dash back to claude
  - `sequence_check.py`: PostToolUse, runs word count / link / facts-list checks on outputs/emails*.md
  - `credit_log.py`: PostToolUse on Bash, logs every deepline command to memory/deepline-log.csv
  - `session_log.py`: Stop, writes what the session changed to memory/session-log.md
- `scripts/`: icp_lift.py, inbox_health.py, review_check.py, scorecard.py (python 3, stdlib only)
- `docs/connections.md`: deepline, dns, sender, crm exports

claude code asks you to trust the folder the first time. hooks only run after you say yes.

## setup

1. download this folder, `cd` into it in terminal, run `claude`, say yes to trusting the folder
2. type `/outbound` (or `/new-client` first if you're setting it up for someone else)
3. windows: if `python3` prints "Python was not found", change `python3` to `python` in `.claude/settings.json`
4. for lookups install the deepline cli and log in. for sending, load `outputs/send-ready.csv` into your sender

## inbox health

```
python3 scripts/inbox_health.py --inboxes data/inboxes.example.csv --sends data/sends.example.csv --main-domain acme.com
```

the example files are fake. on them it flags one inbox at 10.71% bounce (pause), one inbox sending 32 in a day with a 40/day limit (over the 25 cap), and a domain with 4 inboxes on it.

blacklists like spamhaus refuse lookups from big public dns resolvers. when that happens the script says "couldn't check" instead of pretending it passed.

## why the shuffle test

the usual rule is "keep traits at least 2x more common in won deals, then test on 10 held-out deals." i ran that rule on fake deals where won and lost came from the exact same distribution, so the right answer was "nothing." results from `experiments/noise_test.py` (1000 runs, 50 won / 50 lost, 5 columns):

- the rule still kept a median of 4 "best fit" traits. only 3 of 1000 runs came back empty
- the 10-deal holdout had won deals scoring higher than lost in 418 of 1000 runs
- adding "must show up in 5+ won deals" barely helped (median 3)

so the script also relabels your deals at random 500 times and asks: does any trait in a random relabel get a gap this big? if yes, the trait gets marked "could be chance."

on the same fake no-pattern data, 4 of 691 kept traits got marked "holds up". with a real pattern planted in half the won deals, it kept and confirmed it in 195 of 200 runs, while 6 of 465 fake traits slipped through.

limits, honestly: the planted pattern was strong (in roughly 58% of won deals vs 16% of lost in the sample file). a weaker real pattern with only 50 deals each will often get marked "could be chance". that's the test telling you to get more deals, not that the trait is fake.

all data in `data/` and `experiments/` is synthetic. no real deals.

## run the experiment yourself

```
python3 experiments/noise_test.py
```
