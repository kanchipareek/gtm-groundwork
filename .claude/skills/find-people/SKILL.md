---
name: find-people
description: Find companies that fit the ICP, one reason to email each of them now, and 1 to 3 verified people per company, using the deepline cli. Shows the credit cost before spending.
---

# find people

1. Read CLAUDE.md (best fit, never sell to, never email domains) and outputs/icp.md if it exists.
2. Plan a batch. Default 10 companies, up to 3 people each. Ask before going bigger.
3. Use the deepline cli. Find the right tools for company search, signals (hiring, funding, news from the last 90 days), people search and email find + verify with deepline's own help. For each tool you plan to use run `deepline describe <tool_id> --json` and note the credit price.
4. Show the estimated total credits as a small table (tool, calls, price, total). Wait for a yes.
5. Run it. For every company write one "why now" line with the exact quote and link it came from. If you find nothing in the last 90 days, write "no live signal" instead of stretching an old one.
6. Keep only emails deepline marks valid. Write "not found" for the rest. Catch-all goes in its own column, not counted as valid.
7. Save `outputs/people.csv`: company, domain, why_now, why_now_link, name, title, why_them, email, email_status, linkedin, source.
   The prospect gate hook will block the write if anyone is on the do-not-contact list, a customer, an open deal, or a never-email domain. If it blocks, remove those rows and write again. Never work around it.
8. Say how many companies, people, valid emails, and how many rows the gate removed.
