#!/usr/bin/env python3
"""PostToolUse on Bash: every deepline command gets logged to
memory/deepline-log.csv so you can see what spent credits."""
import csv
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from _common import ROOT, read_event  # noqa: E402

ev = read_event()
cmd = (ev.get("tool_input") or {}).get("command", "")
if "deepline" not in cmd:
    sys.exit(0)
path = os.path.join(ROOT, "memory", "deepline-log.csv")
new = not os.path.exists(path)
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if new:
        w.writerow(["time", "command"])
    w.writerow([datetime.now().isoformat(timespec="seconds"), cmd[:500]])
