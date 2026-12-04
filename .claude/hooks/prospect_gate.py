#!/usr/bin/env python3
"""Prospect gate. Keeps anyone on the do-not-contact list, current customers,
open deals and CLAUDE.md's "Never email domains:" out of prospect/send lists.

PreToolUse on Write: blocks the write before it happens.
PostToolUse on Bash|Write|Edit (run with --scrub): checks the watched files on
disk, moves any bad rows to outputs/removed-by-gate.csv, and tells Claude.
The second part catches files written some other way, like a shell command."""
import csv
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _common import block, claude_md, load_csv, read_event, rel  # noqa: E402

WATCHED = ("people", "send-ready", "accounts", "prospects")

from _common import ROOT  # noqa: E402

SCRUB = "--scrub" in sys.argv
ev = read_event()
ti = ev.get("tool_input") or {}
path = ti.get("file_path", "")
name = os.path.basename(path)
if not SCRUB and not (rel(path).startswith("outputs" + os.sep) and name.endswith(".csv")
                      and name.startswith(WATCHED)):
    sys.exit(0)


def dom(v):
    v = (v or "").strip().lower()
    if "@" in v:
        v = v.split("@", 1)[1]
    v = re.sub(r"^https?://", "", v).split("/")[0]
    return v[4:] if v.startswith("www.") else v


emails, domains, why = set(), set(), {}
for src, label in [("memory/do-not-contact.csv", "do-not-contact list"),
                   ("data/customers.csv", "current customer"),
                   ("data/open-deals.csv", "open deal")]:
    for r in load_csv(src):
        e = (r.get("email") or "").strip().lower()
        d = dom(r.get("domain") or r.get("website") or "")
        if e:
            emails.add(e)
            why[e] = label
        if d:
            domains.add(d)
            why[d] = label
m = re.search(r"^Never email domains:\s*(.+)$", claude_md(), re.M | re.I)
if m:
    for d in re.split(r"[,\s]+", m.group(1)):
        if d and "[" not in d:
            domains.add(dom(d))
            why[dom(d)] = "CLAUDE.md never-email list"

if not emails and not domains:
    sys.exit(0)

def bad(r):
    e = (r.get("email") or "").strip().lower()
    d = dom(r.get("domain") or r.get("website") or e)
    if e in emails:
        return f"{e} ({why[e]})"
    if d and d in domains:
        return f"{r.get('company') or d} ({why[d]})"
    return None


if not SCRUB:
    rows = list(csv.DictReader(io.StringIO(ti.get("content") or "")))
    hits = [h for h in map(bad, rows) if h]
    if hits:
        block(f"prospect gate: {rel(path)} has {len(hits)} row(s) you must not contact:\n  "
              + "\n  ".join(hits[:25]) + "\nremove them and write the file again.")
    sys.exit(0)

outdir = os.path.join(ROOT, "outputs")
removed_total = []
for fn in sorted(os.listdir(outdir)) if os.path.isdir(outdir) else []:
    if not (fn.endswith(".csv") and fn.startswith(WATCHED)):
        continue
    fp = os.path.join(outdir, fn)
    with open(fp, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields, rows = reader.fieldnames or [], list(reader)
    keep, gone = [], []
    for r in rows:
        h = bad(r)
        (gone if h else keep).append((r, h))
    if not gone:
        continue
    with open(fp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(r for r, _ in keep)
    log = os.path.join(outdir, "removed-by-gate.csv")
    new = not os.path.exists(log)
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["file", "row", "reason"])
        for r, h in gone:
            w.writerow([fn, json.dumps(r), h])
    removed_total += [f"{fn}: {h}" for _, h in gone]
if removed_total:
    block("prospect gate removed rows you must not contact (saved in outputs/removed-by-gate.csv):\n  "
          + "\n  ".join(removed_total[:25]) + "\ntell the user what was removed. don't add them back.")
