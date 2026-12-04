---
name: inbox-health
description: Check cold email sending domains and inboxes before launch and every day after. DNS (MX, SPF, DKIM, DMARC, blacklists) plus bounce rate and volume per inbox, with what to pause and the exact fix.
---

# inbox health

1. Find the inputs:
   - `data/inboxes.csv` with an `email` column (and `daily_limit` if you have it). If it's missing, ask me for the sending domains and use `--domains`.
   - `data/sends.csv` exported from the sender: `inbox, status, sent_at`. If it's missing, skip the sending part and say so.
   - the company's main domain from CLAUDE.md ("We sell" / website). Pass it as `--main-domain` so the script fails if it's being used to send.

2. Run:
   `python3 scripts/inbox_health.py --inboxes data/inboxes.csv --sends data/sends.csv --main-domain <domain> --out outputs/inbox-health-$(date +%F).json`
   Add `--selectors <name>` if the inbox provider uses a custom DKIM selector. Don't edit the numbers or verdicts it prints.

3. Write `outputs/inbox-health-<date>.md`:
   - **pause today**: every inbox or domain with verdict "pause", and every DNS "fail". One line each with the fix the script gave.
   - **watch**: verdict "watch" and DNS "warn".
   - **couldn't check**: anything marked "error" or "unknown" (blacklists often refuse lookups from public DNS). Say how to check it by hand. Never mark these as passed.
   - **all clear**: one line listing what passed.
   - the date range the bounce numbers cover, and which inboxes have under 50 sends (their rate is noisy).

4. If something needs pausing, tell me the inbox names first, then stop. Don't change sender settings or DNS yourself.

Rules the thresholds come from (keep these in mind when explaining, don't add new ones):
- gmail requires SPF and DKIM, From aligned with one of them, and a DMARC record for bulk senders (5,000+ a day to personal gmail), and asks for a spam rate under 0.1%, never 0.3%.
- bounce over 3% = pause, over 2% = watch (change with --bounce-pause / --bounce-watch).
- 25 emails per inbox per day and 3 inboxes per domain are this setup's caps (change with --max-per-day / --max-per-domain).
