---
name: who-buys
description: Build outputs/icp.md from closed-won vs closed-lost deal CSVs. Counting is done by a script with a shuffle test, so only traits that beat random chance make it in.
---

# icp from won vs lost deals

1. Check `data/closed-won.csv` and `data/closed-lost.csv` exist. Print their column names. If the default columns (industry, company_size, region, tools, signer_title) aren't there, pick the closest matches and tell me which ones you mapped. Multi-value cells (like tools) should be split with `;`.

2. Run the counting script. Do not count by hand and do not change its numbers:
   `python3 scripts/icp_lift.py --won data/closed-won.csv --lost data/closed-lost.csv --cols <cols> --out outputs/icp-counts.json`

3. Read `outputs/icp-counts.json` and write `outputs/icp.md`:
   - **best fit**: only traits with verdict "holds up". For each: won count, lost count, the percentages, the shuffle p.
   - **maybe, needs more deals**: traits marked "could be chance". Say plainly these passed the 2x rule but random labels produce gaps this big too.
   - **disqualifiers**: 3 to 5 traits much more common in lost deals. Get them by rerunning the script with `--won` and `--lost` swapped. Same "holds up" rule. For each, list the lost deals that show it and a reason. If you can't tell the reason from the data, write "reason: ask the team", don't guess.
   - **holdout test**: the 10 held-out deals and their scores, copied from the json.
   - **shuffle test**: one line with the median traits random labels found vs how many the real data found.

4. If zero traits hold up, say so at the top. That's a real answer: either the deals don't separate on these columns, or there aren't enough deals yet.

5. Don't edit CLAUDE.md yourself. Tell me what the "best fit" line should say and let me paste it.

Never invent a trait, a count or a reason.
