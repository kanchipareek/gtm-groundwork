#!/usr/bin/env python3
"""PostToolUse on Write|Edit: anything written to outputs/ that uses a phrase
from CLAUDE.md's "Never say:" line gets sent back to Claude to fix."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _common import banned_phrases, block, read_event, rel, written_text  # noqa: E402

ev = read_event()
path = (ev.get("tool_input") or {}).get("file_path", "")
if not rel(path).startswith("outputs" + os.sep) or not path.endswith((".md", ".csv", ".txt")):
    sys.exit(0)
text = written_text(ev).lower()
hits = []
for p in banned_phrases():
    if p and re.search(r"(?<![a-z])" + re.escape(p) + r"(?![a-z])", text):
        hits.append(p)
if "—" in text:
    hits.append("em dash (—)")
if hits:
    block(f"voice guard: {rel(path)} uses banned wording from CLAUDE.md: {', '.join(hits)}. "
          "rewrite those lines without them.")
