#!/usr/bin/env python3
"""Compare won vs lost deals and keep only traits that separate them.

The counting is done here, in code, so the numbers in icp.md are real counts
and not an LLM's estimate. Claude reads the output and does the judgement part
(naming disqualifiers, checking they make sense).

Also runs a shuffle test: it randomly relabels won/lost many times and counts
how many traits pass the same rule by pure chance. If your real run finds about
as many traits as the shuffled runs, your "ICP" is probably noise.

stdlib only. usage:
  python3 scripts/icp_lift.py --won data/closed-won.csv --lost data/closed-lost.csv
"""
import argparse
import csv
import json
import os
import random
import statistics
from collections import Counter

DEFAULT_COLS = ["industry", "company_size", "region", "tools", "signer_title"]
MULTI_SEP = ";"  # for columns like tools: "hubspot;apollo"


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def traits(row, cols):
    out = set()
    for c in cols:
        raw = (row.get(c) or "").strip()
        if not raw:
            continue
        for v in raw.split(MULTI_SEP):
            v = v.strip().lower()
            if v:
                out.add(f"{c}={v}")
    return out


def find_traits(won, lost, cols, min_lift, min_won):
    wc, lc = Counter(), Counter()
    for r in won:
        wc.update(traits(r, cols))
    for r in lost:
        lc.update(traits(r, cols))
    nw, nl = max(len(won), 1), max(len(lost), 1)
    kept = []
    for t, w in wc.items():
        l = lc.get(t, 0)
        wr, lr = w / nw, l / nl
        # a trait never seen in lost deals has infinite lift; still needs min_won
        lift = float("inf") if lr == 0 else wr / lr
        if w >= min_won and lift >= min_lift:
            kept.append({"trait": t, "won": w, "lost": l,
                         "won_pct": round(100 * wr), "lost_pct": round(100 * lr),
                         "lift": None if lift == float("inf") else round(lift, 2)})
    kept.sort(key=lambda k: (-(k["lift"] or 99), -k["won"]))
    return kept


def score(row, kept, cols):
    names = {k["trait"] for k in kept}
    return len(traits(row, cols) & names)


def holdout_split(rows, n, rng):
    rows = rows[:]
    rng.shuffle(rows)
    return rows[n:], rows[:n]


def run(won, lost, cols, holdout, min_lift, min_won, seed):
    rng = random.Random(seed)
    won_train, won_test = holdout_split(won, holdout, rng)
    lost_train, lost_test = holdout_split(lost, holdout, rng)
    kept = find_traits(won_train, lost_train, cols, min_lift, min_won)
    test = ([("won", r, score(r, kept, cols)) for r in won_test] +
            [("lost", r, score(r, kept, cols)) for r in lost_test])
    return kept, test


def shuffle_baseline(won, lost, cols, holdout, min_lift, min_won, rounds, seed):
    """Relabel deals at random, rerun the same rule, count traits that pass."""
    rng = random.Random(seed + 1)
    allrows = won + lost
    counts, test_wins = [], 0
    for i in range(rounds):
        rows = allrows[:]
        rng.shuffle(rows)
        fake_won, fake_lost = rows[:len(won)], rows[len(won):]
        kept, test = run(fake_won, fake_lost, cols, holdout, min_lift, min_won, seed + 100 + i)
        counts.append(len(kept))
        w = [s for lab, _, s in test if lab == "won"]
        l = [s for lab, _, s in test if lab == "lost"]
        if w and l and statistics.mean(w) > statistics.mean(l):
            test_wins += 1
    return counts, test_wins


def trait_pvalues(won, lost, cols, kept, rounds, seed):
    """For each kept trait: how often does a random relabel produce ANY trait
    with a won-vs-lost gap this big? Comparing against the biggest gap in each
    shuffle (not just the same trait) matters, because you're testing ~40
    traits at once and some will look great by luck."""
    rng = random.Random(seed + 2)
    rows = [traits(r, cols) for r in won + lost]
    nw = len(won)
    alltraits = set().union(*rows) if rows else set()
    gap = {k["trait"]: k["won_pct"] - k["lost_pct"] for k in kept}
    hits = Counter()
    for _ in range(rounds):
        rng.shuffle(rows)
        fw, fl = rows[:nw], rows[nw:]
        wc, lc = Counter(), Counter()
        for r in fw:
            wc.update(r)
        for r in fl:
            lc.update(r)
        biggest = max((round(100 * wc[t] / max(len(fw), 1)) - round(100 * lc[t] / max(len(fl), 1))
                       for t in alltraits), default=0)
        for t, g in gap.items():
            if biggest >= g:
                hits[t] += 1
    return {t: round(hits[t] / rounds, 3) for t in gap}


def name_of(row):
    for k in ("company", "company_name", "name", "account", "deal_name"):
        if row.get(k):
            return row[k]
    return "?"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--won", default="data/closed-won.csv")
    ap.add_argument("--lost", default="data/closed-lost.csv")
    ap.add_argument("--cols", default=",".join(DEFAULT_COLS))
    ap.add_argument("--holdout", type=int, default=5)
    ap.add_argument("--min-lift", type=float, default=2.0)
    ap.add_argument("--min-won", type=int, default=5,
                    help="ignore traits seen in fewer won deals than this")
    ap.add_argument("--shuffles", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default="outputs/icp-counts.json")
    a = ap.parse_args()

    cols = [c.strip() for c in a.cols.split(",") if c.strip()]
    won, lost = load(a.won), load(a.lost)
    missing = [c for c in cols if won and c not in won[0]]
    if missing:
        raise SystemExit(f"columns not in {a.won}: {missing}. pass --cols")

    kept, test = run(won, lost, cols, a.holdout, a.min_lift, a.min_won, a.seed)
    base, base_test_wins = shuffle_baseline(won, lost, cols, a.holdout, a.min_lift,
                                            a.min_won, a.shuffles, a.seed)
    rng = random.Random(a.seed)
    won_train, _ = holdout_split(won, a.holdout, rng)
    lost_train, _ = holdout_split(lost, a.holdout, rng)
    pv = trait_pvalues(won_train, lost_train, cols, kept, max(a.shuffles, 500), a.seed)
    for k in kept:
        k["p_shuffle"] = pv[k["trait"]]
        k["verdict"] = "holds up" if pv[k["trait"]] < 0.05 else "could be chance"
    real_n = len(kept)
    beaten = sum(1 for b in base if b >= real_n)

    w = [s for lab, _, s in test if lab == "won"]
    l = [s for lab, _, s in test if lab == "lost"]
    result = {
        "deals": {"won": len(won), "lost": len(lost), "holdout_each": a.holdout},
        "rule": {"min_lift": a.min_lift, "min_won": a.min_won},
        "traits": kept,
        "holdout": [{"label": lab, "company": name_of(r), "score": s} for lab, r, s in test],
        "holdout_avg": {"won": round(statistics.mean(w), 2) if w else None,
                        "lost": round(statistics.mean(l), 2) if l else None},
        "shuffle_test": {
            "rounds": a.shuffles,
            "real_traits_found": real_n,
            "shuffled_median_traits": statistics.median(base) if base else None,
            "shuffled_max_traits": max(base) if base else None,
            "pct_shuffles_with_as_many_traits": round(100 * beaten / max(len(base), 1)),
            "pct_shuffles_where_holdout_won_scored_higher": round(100 * base_test_wins / max(len(base), 1)),
        },
    }
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(result, f, indent=2)

    st = result["shuffle_test"]
    print(f"{len(won)} won / {len(lost)} lost, {a.holdout}+{a.holdout} held out")
    print(f"traits passing (lift >= {a.min_lift}, seen in >= {a.min_won} won): {real_n}")
    for k in kept:
        print(f"  {k['trait']}: won {k['won']} ({k['won_pct']}%) vs lost {k['lost']} ({k['lost_pct']}%)"
              f"  shuffle p={k['p_shuffle']} -> {k['verdict']}")
    print(f"holdout avg score: won {result['holdout_avg']['won']} vs lost {result['holdout_avg']['lost']}")
    print(f"shuffle test: random labels found a median of {st['shuffled_median_traits']} traits "
          f"(max {st['shuffled_max_traits']}). {st['pct_shuffles_with_as_many_traits']}% of shuffles "
          f"found at least as many as your real data.")
    print(f"saved {a.out}")


if __name__ == "__main__":
    main()
