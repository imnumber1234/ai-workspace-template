#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
readiness_gate.py — refuse to let "done" mean nothing.

Fires on a prompt that looks like build / plan / ship intent, and reminds the agent that
its reply must carry an honest status and a measurable pass number. Warn-only, exit 0.

Why: "it works now" is not a status. GREEN / BLOCKED / NOT READY forces the agent to say
which one, and a pass number forces "works" to be a thing you can check.

    python readiness_gate.py < payload.json
"""
import json, re, sys

if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

BUILD = re.compile(r"\b(build|implement|ship|deploy|fix|plan|refactor|migrate|launch|"
                   r"add (a|the)|make (a|the)|xây|làm|sửa|triển khai)\b", re.I)
TRIVIAL = re.compile(r"\b(what is|explain|show me|list|where is|read|why does|how does)\b", re.I)

BANNER = """
  ── readiness gate ─────────────────────────────────────────────
  Build intent detected. Your reply must open with these 3 lines:

    1. Goal   — restate the ask in ONE line.
    2. Risk   — name ONE risk, or a better path. "none" only if true.
    3. Status — GREEN READY / YELLOW BLOCKED / RED NOT READY.

  And before any code: write the PASS NUMBER. One measurable way
  we will know it worked, decided BEFORE the work starts.

  Never invent a percentage. If a human must decide something
  (product, scope, visual, anything irreversible), ask now or
  queue it in pending.md — do not guess it mid-build.
  ───────────────────────────────────────────────────────────────
"""


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    prompt = payload.get("prompt") or payload.get("user_prompt") or ""
    if not prompt or len(prompt) < 12:
        return 0
    if TRIVIAL.search(prompt) and not BUILD.search(prompt):
        return 0
    if BUILD.search(prompt):
        print(BANNER, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
