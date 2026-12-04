#!/usr/bin/env python3
"""PostToolUse on Write|Edit: when outputs/emails*.md changes, run the
mechanical email checks (word count, links, banned phrases, facts list)."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _common import ROOT, block, read_event, rel  # noqa: E402

ev = read_event()
path = (ev.get("tool_input") or {}).get("file_path", "")
name = os.path.basename(path)
if not (rel(path).startswith("outputs" + os.sep) and name.startswith("emails") and name.endswith(".md")):
    sys.exit(0)
p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "review_check.py"), path,
                    "--claude-md", os.path.join(ROOT, "CLAUDE.md")],
                   capture_output=True, text=True)
fails = [l for l in p.stdout.splitlines() if l.startswith("[FAIL]")]
if fails:
    block("sequence check failed. fix these emails:\n" + "\n".join(fails))
