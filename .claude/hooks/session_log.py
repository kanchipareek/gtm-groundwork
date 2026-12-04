#!/usr/bin/env python3
"""Stop hook: appends what this session produced to memory/session-log.md,
so the next session knows where things are."""
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from _common import ROOT, read_event, rel  # noqa: E402

ev = read_event()
if ev.get("stop_hook_active"):
    sys.exit(0)
tp = ev.get("transcript_path") or ""
files, cmds, asks = [], 0, ""
try:
    with open(tp, encoding="utf-8") as f:
        for line in f:
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            m = msg.get("message") or {}
            content = m.get("content")
            if msg.get("type") == "user" and isinstance(content, str) and not asks:
                asks = content.strip().splitlines()[0][:120] if content.strip() else ""
            if not isinstance(content, list):
                continue
            for c in content:
                if not isinstance(c, dict) or c.get("type") != "tool_use":
                    continue
                inp = c.get("input") or {}
                if c.get("name") in ("Write", "Edit", "MultiEdit") and inp.get("file_path"):
                    p = rel(inp["file_path"])
                    if p not in files:
                        files.append(p)
                elif c.get("name") == "Bash" and "deepline" in inp.get("command", ""):
                    cmds += 1
except (FileNotFoundError, OSError):
    pass

if not files and not cmds:
    sys.exit(0)
log = os.path.join(ROOT, "memory", "session-log.md")
first = not os.path.exists(log)
with open(log, "a", encoding="utf-8") as f:
    if first:
        f.write("# session log\n\nwritten by the Stop hook. newest at the bottom.\n")
    f.write(f"\n## {datetime.now():%Y-%m-%d %H:%M}\n")
    if asks:
        f.write(f"- started with: {asks}\n")
    if files:
        f.write(f"- files changed: {', '.join(files[:20])}\n")
    if cmds:
        f.write(f"- deepline calls: {cmds} (see memory/deepline-log.csv)\n")
