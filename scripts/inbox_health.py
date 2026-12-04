#!/usr/bin/env python3
"""Inbox health check for cold email sending domains and inboxes.

Part 1, DNS (per sending domain): MX, SPF, DKIM, DMARC, domain blacklists.
Part 2, sending data (per inbox and per domain): bounce rate, emails per day,
inboxes per domain. Flags what to pause.

No installs needed. DNS lookups use, in order: dnspython if installed, the
`dig` command if present, or Google's DNS-over-HTTPS.

usage:
  python3 scripts/inbox_health.py --inboxes data/inboxes.csv [--sends data/sends.csv]
  python3 scripts/inbox_health.py --domains trygetacme.com,getacmehq.com --main-domain acme.com

data/inboxes.csv columns: email, daily_limit (optional)
data/sends.csv columns:   inbox, status (sent / bounced / replied / ...), sent_at (YYYY-MM-DD...)
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta

DKIM_SELECTORS = ["google", "selector1", "selector2", "default", "k1", "s1", "s2",
                  "mail", "dkim", "zoho", "zmail", "mxvault"]
# Domain blocklists. Spamhaus and URIBL refuse queries from big public resolvers
# and answer with special codes instead; those come back as "couldn't check".
BLOCKLISTS = {
    "dbl.spamhaus.org": {"error": {"127.255.255.252", "127.255.255.254", "127.255.255.255"}},
    "multi.surbl.org": {"error": set()},
    "multi.uribl.com": {"error": {"127.0.0.1"}},
}


# ---------- DNS ----------

def _q_dnspython(name, rtype):
    import dns.resolver  # type: ignore
    try:
        ans = dns.resolver.resolve(name, rtype, lifetime=8)
    except Exception as e:
        if e.__class__.__name__ in ("NXDOMAIN", "NoAnswer"):
            return []
        raise
    out = []
    for r in ans:
        if rtype == "TXT":
            out.append(b"".join(r.strings).decode("utf-8", "replace"))
        elif rtype == "MX":
            out.append(f"{r.preference} {str(r.exchange).rstrip('.')}")
        else:
            out.append(str(r).rstrip("."))
    return out


def _q_dig(name, rtype):
    p = subprocess.run(["dig", "+short", "+time=5", "+tries=2", name, rtype],
                       capture_output=True, text=True, timeout=20)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip() or "dig failed")
    lines = [l.strip() for l in p.stdout.splitlines() if l.strip() and not l.startswith(";")]
    if rtype == "TXT":
        # dig splits long TXT into "a" "b" chunks
        return ["".join(re.findall(r'"((?:[^"\\]|\\.)*)"', l)) or l for l in lines]
    return [l.rstrip(".") for l in lines]


def _q_doh(name, rtype):
    url = "https://dns.google/resolve?" + urllib.parse.urlencode({"name": name, "type": rtype})
    with urllib.request.urlopen(url, timeout=10) as r:
        data = json.load(r)
    if data.get("Status") == 3:  # NXDOMAIN
        return []
    code = {"TXT": 16, "MX": 15, "A": 1, "CNAME": 5}[rtype]
    out = []
    for a in data.get("Answer", []):
        if a.get("type") != code:
            continue
        v = a["data"]
        if rtype == "TXT":
            v = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', v)) or v.strip('"')
        out.append(v.rstrip("."))
    return out


def pick_resolver():
    try:
        import dns.resolver  # noqa: F401
        return "dnspython", _q_dnspython
    except ImportError:
        pass
    if shutil.which("dig"):
        return "dig", _q_dig
    return "google-doh", _q_doh


RESOLVER_NAME, _query = pick_resolver()


def q(name, rtype):
    try:
        return _query(name, rtype), None
    except Exception as e:  # network, timeout, etc
        return [], f"{type(e).__name__}: {e}"


# ---------- checks ----------

def spf_lookups(record, depth=0, seen=None):
    """Count DNS-lookup mechanisms in SPF, following includes. Limit is 10."""
    seen = seen or set()
    if depth > 6:
        return 0
    n = 0
    for term in record.split()[1:]:
        t = term.lstrip("+-~?").lower()
        if t.startswith(("include:", "redirect=")):
            n += 1
            target = t.split(":", 1)[1] if ":" in t else t.split("=", 1)[1]
            if target in seen:
                continue
            seen.add(target)
            recs, _ = q(target, "TXT")
            sub = [r for r in recs if r.lower().startswith("v=spf1")]
            if sub:
                n += spf_lookups(sub[0], depth + 1, seen)
        elif t.startswith(("a", "mx", "exists:", "ptr")) and not t.startswith("all"):
            n += 1
    return n


def check_domain(domain, main_domain=None, selectors=None):
    res = {"domain": domain, "checks": [], "fails": 0, "warns": 0}

    def add(name, status, detail, fix=""):
        res["checks"].append({"check": name, "status": status, "detail": detail, "fix": fix})
        if status == "fail":
            res["fails"] += 1
        elif status == "warn":
            res["warns"] += 1

    if main_domain and domain.lower() == main_domain.lower():
        add("not main domain", "fail", f"{domain} is the company's main domain",
            "send cold email from separate lookalike domains, never the main one")

    mx, err = q(domain, "MX")
    if err:
        add("mx", "error", err)
    elif not mx:
        add("mx", "fail", "no MX record, so replies can't be received",
            "add the MX records from your inbox provider (google workspace or microsoft 365)")
    else:
        prov = "google" if any("google" in m.lower() for m in mx) else \
               "microsoft" if any("outlook" in m.lower() or "protection" in m.lower() for m in mx) else "other"
        add("mx", "pass", f"{len(mx)} record(s), provider looks like {prov}")
        res["provider"] = prov

    txt, err = q(domain, "TXT")
    spf = [t for t in txt if t.lower().startswith("v=spf1")]
    if err:
        add("spf", "error", err)
    elif not spf:
        hint = {"google": "v=spf1 include:_spf.google.com ~all",
                "microsoft": "v=spf1 include:spf.protection.outlook.com -all"}.get(res.get("provider"), "v=spf1 include:<your provider> ~all")
        add("spf", "fail", "no SPF record", f'add TXT on {domain}: "{hint}"')
    elif len(spf) > 1:
        add("spf", "fail", f"{len(spf)} SPF records, receivers treat this as broken",
            "merge them into one v=spf1 record")
    else:
        rec = spf[0]
        n = spf_lookups(rec)
        if re.search(r"(^|\s)\+?all\b", rec) and "-all" not in rec and "~all" not in rec and "?all" not in rec:
            add("spf", "fail", f"'{rec}' allows anyone to send as you (+all)", "end the record with ~all or -all")
        elif n > 10:
            add("spf", "fail", f"{n} DNS lookups (limit is 10): {rec}", "remove includes you don't send from")
        elif "?all" in rec or not re.search(r"[~-]all", rec):
            add("spf", "warn", f"no ~all or -all at the end: {rec}", "end the record with ~all")
        else:
            add("spf", "pass", f"{rec} ({n} lookups)")

    sels = selectors or DKIM_SELECTORS
    found = []
    for s in sels:
        recs, _ = q(f"{s}._domainkey.{domain}", "TXT")
        if any("p=" in r for r in recs):
            found.append(s)
            continue
        cname, _ = q(f"{s}._domainkey.{domain}", "CNAME")
        if cname:
            found.append(f"{s} (cname)")
    if found:
        add("dkim", "pass", f"found selector(s): {', '.join(found)}")
    else:
        add("dkim", "fail", f"no DKIM key under common selectors ({', '.join(sels[:5])}...)",
            "turn on DKIM in your inbox provider's admin and add the TXT it gives you. "
            "if you use a custom selector, pass --selectors")

    dm, err = q(f"_dmarc.{domain}", "TXT")
    dm = [d for d in dm if d.lower().startswith("v=dmarc1")]
    if err:
        add("dmarc", "error", err)
    elif not dm:
        add("dmarc", "fail", "no DMARC record (gmail and outlook require one for bulk senders)",
            f'add TXT on _dmarc.{domain}: "v=DMARC1; p=none; rua=mailto:dmarc@{domain}"')
    else:
        rec = dm[0]
        p = re.search(r"\bp=(\w+)", rec)
        pol = p.group(1).lower() if p else "missing"
        if pol not in ("none", "quarantine", "reject"):
            add("dmarc", "fail", f"policy p= is {pol}: {rec}", "set p=none to start")
        elif "rua=" not in rec:
            add("dmarc", "warn", f"p={pol} but no rua= reports address: {rec}",
                "add rua=mailto:<address> so you get reports")
        else:
            add("dmarc", "pass", f"p={pol}: {rec}")

    for bl, meta in BLOCKLISTS.items():
        ans, err = q(f"{domain}.{bl}", "A")
        if err:
            add(f"blacklist {bl}", "error", err)
        elif not ans:
            add(f"blacklist {bl}", "pass", "not listed")
        elif set(ans) & meta["error"]:
            add(f"blacklist {bl}", "unknown",
                f"list refused the lookup (answer {ans[0]}), usually because you're on a public DNS resolver",
                "check by hand on the list's website")
        else:
            add(f"blacklist {bl}", "fail", f"listed (answer {', '.join(ans)})",
                "stop sending from this domain and look up the delisting steps on the list's site")
    return res


def load_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def parse_day(s):
    s = (s or "").strip()[:10]
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None


def check_sending(inboxes, sends, days, bounce_pause, bounce_watch, max_per_day, max_per_domain):
    out = {"inboxes": [], "domains": [], "window_days": days}
    by_domain = defaultdict(list)
    for i in inboxes:
        by_domain[i["email"].split("@")[-1].lower()].append(i)

    stats = defaultdict(lambda: {"sent": 0, "bounced": 0, "days": defaultdict(int)})
    dated = [parse_day(s.get("sent_at")) for s in sends]
    latest = max([d for d in dated if d], default=date.today())
    since = latest - timedelta(days=days - 1)
    for s, d in zip(sends, dated):
        if d and d < since:
            continue
        inbox = (s.get("inbox") or "").lower()
        st = stats[inbox]
        st["sent"] += 1
        if (s.get("status") or "").strip().lower() == "bounced":
            st["bounced"] += 1
        if d:
            st["days"][d] += 1

    def verdict(sent, bounced):
        if sent == 0:
            return "no sends", None
        r = round(100 * bounced / sent, 2)
        if r > bounce_pause:
            return "pause", r
        if r > bounce_watch:
            return "watch", r
        return "ok", r

    inbox_emails = {i["email"].lower() for i in inboxes} | set(stats)
    for e in sorted(inbox_emails):
        st = stats.get(e, {"sent": 0, "bounced": 0, "days": {}})
        v, r = verdict(st["sent"], st["bounced"])
        peak = max(st["days"].values(), default=0)
        limit = next((int(i.get("daily_limit") or 0) for i in inboxes if i["email"].lower() == e), 0)
        notes = []
        if peak > max_per_day:
            notes.append(f"peak {peak}/day is over {max_per_day}")
        if limit > max_per_day:
            notes.append(f"daily_limit {limit} is over {max_per_day}")
        if st["sent"] and st["sent"] < 50:
            notes.append("under 50 sends, bounce rate is noisy")
        if v == "ok" and (peak > max_per_day or limit > max_per_day):
            v = "watch"
        out["inboxes"].append({"inbox": e, "sent": st["sent"], "bounced": st["bounced"],
                               "bounce_pct": r, "verdict": v, "peak_per_day": peak, "notes": notes})

    doms = defaultdict(lambda: {"sent": 0, "bounced": 0, "inboxes": 0})
    for row in out["inboxes"]:
        d = row["inbox"].split("@")[-1]
        doms[d]["sent"] += row["sent"]
        doms[d]["bounced"] += row["bounced"]
        doms[d]["inboxes"] += 1
    for d, st in sorted(doms.items()):
        v, r = verdict(st["sent"], st["bounced"])
        notes = []
        if st["inboxes"] > max_per_domain:
            notes.append(f"{st['inboxes']} inboxes on one domain (keep it to {max_per_domain})")
        out["domains"].append({"domain": d, "inboxes": st["inboxes"], "sent": st["sent"],
                               "bounced": st["bounced"], "bounce_pct": r, "verdict": v, "notes": notes})
    tot_s = sum(x["sent"] for x in out["inboxes"])
    tot_b = sum(x["bounced"] for x in out["inboxes"])
    v, r = verdict(tot_s, tot_b)
    out["total"] = {"sent": tot_s, "bounced": tot_b, "bounce_pct": r, "verdict": v,
                    "from": str(since), "to": str(latest)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inboxes", help="csv with an email column (and optional daily_limit)")
    ap.add_argument("--domains", help="comma separated sending domains, if no inboxes csv")
    ap.add_argument("--sends", help="csv of sends from your sender: inbox, status, sent_at")
    ap.add_argument("--main-domain", help="the company's real domain, which should NOT be sending")
    ap.add_argument("--selectors", help="comma separated DKIM selectors to try")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--bounce-pause", type=float, default=2.0)
    ap.add_argument("--bounce-watch", type=float, default=1.0)
    ap.add_argument("--max-per-day", type=int, default=25)
    ap.add_argument("--max-per-domain", type=int, default=3)
    ap.add_argument("--skip-dns", action="store_true")
    ap.add_argument("--out", default="outputs/inbox-health.json")
    a = ap.parse_args()

    inboxes = load_csv(a.inboxes) if a.inboxes else []
    domains = sorted({i["email"].split("@")[-1].lower() for i in inboxes if i.get("email")})
    if a.domains:
        domains = sorted(set(domains) | {d.strip().lower() for d in a.domains.split(",") if d.strip()})
    if not domains:
        raise SystemExit("give --inboxes or --domains")

    report = {"resolver": RESOLVER_NAME, "dns": [], "sending": None}
    if not a.skip_dns:
        sels = [s.strip() for s in a.selectors.split(",")] if a.selectors else None
        for d in domains:
            report["dns"].append(check_domain(d, a.main_domain, sels))
    if a.sends:
        report["sending"] = check_sending(inboxes, load_csv(a.sends), a.days, a.bounce_pause,
                                          a.bounce_watch, a.max_per_day, a.max_per_domain)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(report, f, indent=2)

    if report["dns"]:
        print(f"dns via {RESOLVER_NAME}")
    for r in report["dns"]:
        tag = "FAIL" if r["fails"] else ("warn" if r["warns"] else "ok")
        print(f"\n[{tag}] {r['domain']}")
        for c in r["checks"]:
            print(f"  {c['status']:<7} {c['check']}: {c['detail']}")
            if c["fix"] and c["status"] in ("fail", "warn", "unknown"):
                print(f"          fix: {c['fix']}")
    s = report["sending"]
    if s:
        t = s["total"]
        print(f"\nsending {t['from']} to {t['to']}: {t['sent']} sent, {t['bounced']} bounced "
              f"({t['bounce_pct']}%) -> {t['verdict']}")
        for i in s["inboxes"]:
            if i["verdict"] in ("pause", "watch") or i["notes"]:
                print(f"  {i['verdict']:<6} {i['inbox']}: {i['bounced']}/{i['sent']} bounced "
                      f"({i['bounce_pct']}%) {'; '.join(i['notes'])}")
        for d in s["domains"]:
            if d["verdict"] in ("pause", "watch") or d["notes"]:
                print(f"  {d['verdict']:<6} {d['domain']} (domain): {d['bounce_pct']}% {'; '.join(d['notes'])}")
    print(f"\nsaved {a.out}")


if __name__ == "__main__":
    main()
