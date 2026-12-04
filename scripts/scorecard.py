#!/usr/bin/env python3
"""Weekly outbound scorecard. Does the math so the LLM doesn't.

stdlib only. usage:
  python3 scripts/scorecard.py --stats data/campaign-stats.csv [--people outputs/people.csv]

Diagnosis rules (change the thresholds with flags):
  delivery: bounce > 3% overall
  list:     bounce > 3% in one campaign, or wrong-person replies > 20% of replies
  copy:     delivery fine but reply rate < 1%
  offer:    replies come in but interested / replies < 20%
"""
import argparse
import csv
import json
import os
from collections import defaultdict


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def pct(n, d):
    return round(100 * n / d, 1) if d else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", default="data/campaign-stats.csv")
    ap.add_argument("--people", default="outputs/people.csv")
    ap.add_argument("--min-group", type=int, default=50)
    ap.add_argument("--bounce-max", type=float, default=3.0)
    ap.add_argument("--reply-min", type=float, default=1.0)
    ap.add_argument("--interested-of-replies-min", type=float, default=20.0)
    ap.add_argument("--wrong-person-max", type=float, default=20.0)
    ap.add_argument("--out", default="outputs/scorecard.json")
    a = ap.parse_args()

    rows = load(a.stats)
    people = {}
    if a.people and os.path.exists(a.people):
        people = {r.get("email", "").lower(): r for r in load(a.people)}
    for r in rows:
        p = people.get(r.get("email", "").lower(), {})
        r["title"] = r.get("title") or p.get("title") or "unknown"
        r["segment"] = r.get("segment") or p.get("segment") or "unknown"
        r["status"] = (r.get("status") or "").strip().lower()
        r["reply_label"] = (r.get("reply_label") or "").strip().lower()

    def summarize(group):
        n = len(group)
        bounced = sum(r["status"] == "bounced" for r in group)
        replied = sum(r["status"] == "replied" or bool(r["reply_label"]) for r in group)
        interested = sum(r["reply_label"] == "interested" for r in group)
        wrong = sum(r["reply_label"] == "wrong person" for r in group)
        return {"contacted": n, "bounced": bounced, "replied": replied, "interested": interested,
                "wrong_person": wrong, "bounce_pct": pct(bounced, n), "reply_pct": pct(replied, n),
                "interested_pct": pct(interested, n), "too_small": n < a.min_group}

    total = summarize(rows)
    by = {}
    for key in ("segment", "title", "campaign"):
        g = defaultdict(list)
        for r in rows:
            g[r.get(key) or "unknown"].append(r)
        by[key] = {k: summarize(v) for k, v in sorted(g.items())}

    broke, why = None, ""
    worst = max(by["campaign"].items(), key=lambda kv: kv[1]["bounce_pct"] or 0, default=(None, {}))
    if (total["bounce_pct"] or 0) > a.bounce_max:
        broke, why = "delivery", f"bounce {total['bounce_pct']}% overall (> {a.bounce_max}%)"
    elif worst[0] and (worst[1]["bounce_pct"] or 0) > a.bounce_max:
        broke, why = "list", f"campaign '{worst[0]}' bounced {worst[1]['bounce_pct']}%"
    elif total["replied"] and pct(total["wrong_person"], total["replied"]) > a.wrong_person_max:
        broke, why = "list", f"{total['wrong_person']} of {total['replied']} replies were wrong person"
    elif (total["reply_pct"] or 0) < a.reply_min:
        broke, why = "copy", f"delivery ok but reply rate {total['reply_pct']}% (< {a.reply_min}%)"
    elif total["replied"] and pct(total["interested"], total["replied"]) < a.interested_of_replies_min:
        broke, why = "offer", f"{total['interested']} interested out of {total['replied']} replies"
    else:
        broke, why = "nothing obvious", "all checks inside thresholds"

    out = {"total": total, "by": by, "broke": broke, "why": why,
           "note": f"groups under {a.min_group} people are marked too_small"}
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
    t = total
    print(f"contacted {t['contacted']} | bounce {t['bounce_pct']}% | reply {t['reply_pct']}% | interested {t['interested_pct']}%")
    print(f"step that broke: {broke} ({why})")
    print(f"saved {a.out}")


if __name__ == "__main__":
    main()
