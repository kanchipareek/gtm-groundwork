#!/usr/bin/env python3
"""Mechanical checks on drafted emails before the LLM review.

Expects outputs/emails.md with one section per email:
  ## <person> @ <company> | step 1
  <email body>
  facts used:
  - <fact> (<link>)

Checks: word count, links in the body, banned phrases from the
"Never say:" line in CLAUDE.md. stdlib only.
"""
import argparse
import re


def banned_phrases(path):
    try:
        text = open(path, encoding="utf-8").read()
    except FileNotFoundError:
        return []
    m = re.search(r"^Never say:\s*(.+)$", text, re.M | re.I)
    if not m:
        return []
    return [p.strip().strip('"').lower() for p in re.split(r"[,;]", m.group(1)) if p.strip() and "[" not in p]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("emails", nargs="?", default="outputs/emails.md")
    ap.add_argument("--claude-md", default="CLAUDE.md")
    ap.add_argument("--max-words", type=int, default=90)
    a = ap.parse_args()

    text = open(a.emails, encoding="utf-8").read()
    banned = banned_phrases(a.claude_md)
    sections = re.split(r"^## ", text, flags=re.M)[1:]
    fails = 0
    for s in sections:
        header, _, rest = s.partition("\n")
        body = re.split(r"^facts used:", rest, flags=re.M | re.I)[0].strip()
        words = len(body.split())
        problems = []
        if words > a.max_words:
            problems.append(f"{words} words (max {a.max_words})")
        if re.search(r"https?://|www\.", body):
            problems.append("has a link")
        low = body.lower()
        problems += [f'says "{b}"' for b in banned if b and b in low]
        if not re.search(r"^facts used:", rest, re.M | re.I):
            problems.append("no 'facts used' list")
        status = "FAIL" if problems else "ok"
        fails += bool(problems)
        print(f"[{status}] {header.strip()} ({words} words){': ' + '; '.join(problems) if problems else ''}")
    print(f"\n{len(sections)} emails, {fails} with mechanical problems")


if __name__ == "__main__":
    main()
