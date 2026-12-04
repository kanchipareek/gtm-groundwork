---
name: monday-scorecard
description: Weekly outbound scorecard from data/campaign-stats.csv. A script does the math and names the step that broke; Claude writes the one change for next week.
---

# monday scorecard

1. Check `data/campaign-stats.csv` exists with columns: email, campaign, status (sent / bounced / replied), reply_label (blank, or interested / question / not now / wrong person / not interested / out of office / unsubscribe). Optional: title, segment. If title or segment are missing and `outputs/people.csv` exists, the script joins on email.

2. Run:
   `python3 scripts/scorecard.py --stats data/campaign-stats.csv --people outputs/people.csv --out outputs/scorecard-$(date +%F).json`
   Don't recompute anything by hand.

3. Write `outputs/scorecard-<date>.md` from the json:
   - contacted, bounce rate, reply rate, interested rate
   - interested rate by segment and by title. Copy the "too small" flags as is. Don't draw conclusions from a group marked too small.
   - the step that broke, with the numbers the script gave for it
   - one change for next week. One. So you can tell what moved the number.

4. Add one line to the end of CLAUDE.md under "# Lessons", dated. If the lesson contradicts outputs/icp.md, put "CONFLICTS WITH ICP" in front of it.

5. Show me one rate worked out by hand (numerator / denominator) so I can check it.
