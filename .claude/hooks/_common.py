"""Shared helpers for the workspace hooks. stdlib only."""
import csv
import json
import os
import re
import sys

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def read_event():
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def rel(path):
    try:
        return os.path.relpath(path, ROOT)
    except ValueError:
        return path


def claude_md():
    try:
        return open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read()
    except FileNotFoundError:
        return ""


def banned_phrases():
    m = re.search(r"^Never say:\s*(.+)$", claude_md(), re.M | re.I)
    if not m:
        return []
    return [p.strip().strip('"').lower() for p in re.split(r"[,;]", m.group(1))
            if p.strip() and "[" not in p]


def written_text(event):
    """Full text of the file after a Write/Edit (falls back to what was sent)."""
    ti = event.get("tool_input", {}) or {}
    path = ti.get("file_path", "")
    if path and os.path.exists(path):
        try:
            return open(path, encoding="utf-8").read()
        except Exception:
            pass
    return ti.get("content") or ti.get("new_string") or ""


def load_csv(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return []
    with open(full, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def block(msg):
    """exit 2 = Claude sees the message and has to deal with it."""
    print(msg, file=sys.stderr)
    sys.exit(2)
