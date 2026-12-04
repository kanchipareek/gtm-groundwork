#!/usr/bin/env python3
"""What does "keep traits 2x more common in won deals" find when there is NO pattern?

Makes fake won and lost deals from the exact same distribution (so the true
answer is: nothing separates them), then applies the rule many times.

Run 1 = the rule as usually written (2x, no minimum count).
Run 2 = same rule but a trait must show up in at least 5 won deals.
Run 3 = a planted real pattern, to check the rule can still find real signal.

All data here is synthetic. Nothing in this file is a real deal.
"""
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from icp_lift import run  # noqa: E402

COLS = ["industry", "company_size", "region", "tools", "signer_title"]
INDUSTRY = ["saas", "fintech", "healthtech", "ecommerce", "agency", "logistics", "edtech", "cybersecurity"]
SIZE = ["1-10", "11-50", "51-200", "201-500", "500+"]
REGION = ["us", "uk", "eu", "apac"]
TOOLS = ["hubspot", "salesforce", "apollo", "outreach", "gong", "instantly", "pipedrive", "segment", "zapier", "notion"]
TITLE = ["ceo", "founder", "vp sales", "head of growth", "cro", "revops lead", "marketing director", "sdr manager"]


def deal(rng, i, boost=None):
    tools = rng.sample(TOOLS, rng.randint(1, 3))
    d = {"company": f"co-{i}", "industry": rng.choice(INDUSTRY), "company_size": rng.choice(SIZE),
         "region": rng.choice(REGION), "tools": ";".join(tools), "signer_title": rng.choice(TITLE)}
    if boost and rng.random() < 0.5:  # half of boosted deals get the real trait
        d[boost[0]] = boost[1]
    return d


def trial(seed, n=50, min_won=1, plant=False):
    rng = random.Random(seed)
    won = [deal(rng, i, ("industry", "fintech") if plant else None) for i in range(n)]
    lost = [deal(rng, 1000 + i) for i in range(n)]
    kept, test = run(won, lost, COLS, 5, 2.0, min_won, seed)
    w = [s for lab, _, s in test if lab == "won"]
    l = [s for lab, _, s in test if lab == "lost"]
    passed_holdout = statistics.mean(w) > statistics.mean(l)
    found_plant = any(k["trait"] == "industry=fintech" for k in kept)
    return len(kept), passed_holdout, found_plant


def report(name, results, plant=False):
    counts = [r[0] for r in results]
    print(f"\n{name}")
    print(f"  runs: {len(results)}")
    print(f"  traits kept: median {statistics.median(counts)}, min {min(counts)}, max {max(counts)}")
    print(f"  runs with zero traits kept: {sum(c == 0 for c in counts)}")
    print(f"  runs where held-out won deals scored higher than lost: {sum(r[1] for r in results)}")
    if plant:
        print(f"  runs that found the planted trait (industry=fintech): {sum(r[2] for r in results)}")


if __name__ == "__main__":
    N = 1000
    report("1) no real pattern, rule as written (2x, no minimum)", [trial(s) for s in range(N)])
    report("2) no real pattern, 2x + seen in >= 5 won deals", [trial(s, min_won=5) for s in range(N)])
    report("3) planted pattern (fintech), 2x + >= 5 won", [trial(s, min_won=5, plant=True) for s in range(N)], plant=True)


def shuffle_check_trial(seed, plant):
    from icp_lift import trait_pvalues, holdout_split
    rng = random.Random(seed)
    won = [deal(rng, i, ("industry", "fintech") if plant else None) for i in range(50)]
    lost = [deal(rng, 1000 + i) for i in range(50)]
    kept, _ = run(won, lost, COLS, 5, 2.0, 5, seed)
    r2 = random.Random(seed)
    wt, _ = holdout_split(won, 5, r2)
    lt, _ = holdout_split(lost, 5, r2)
    pv = trait_pvalues(wt, lt, COLS, kept, 300, seed)
    return [(t, p) for t, p in pv.items()]


if __name__ == "__main__":
    M = 200
    noise = [x for s in range(M) for x in shuffle_check_trial(s, False)]
    print(f"\n4) shuffle check, no real pattern, {M} runs")
    print(f"  traits the 2x rule kept: {len(noise)}")
    print(f"  of those, marked 'holds up' (p < 0.05): {sum(p < 0.05 for _, p in noise)}")
    planted = [shuffle_check_trial(s, True) for s in range(M)]
    flat = [x for run_ in planted for x in run_]
    print(f"\n5) shuffle check, planted fintech pattern, {M} runs")
    print(f"  runs where fintech kept AND marked 'holds up': {sum(any(t == 'industry=fintech' and p < 0.05 for t, p in r) for r in planted)}")
    print(f"  other (fake) traits kept: {sum(t != 'industry=fintech' for t, _ in flat)}, marked 'holds up': {sum(t != 'industry=fintech' and p < 0.05 for t, p in flat)}")
