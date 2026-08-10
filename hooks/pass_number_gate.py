#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pass_number_gate.py — a plan without a number is a wish.

Reads a plan file and checks that it declares, before any building starts:
  · at least one measurable pass number
  · what happens to anything irreversible (a stop-conditions section)
  · the execution prompt for the OTHER session

Exit code is always 0 — it prints what is missing and lets a human decide.

    python pass_number_gate.py path/to/plan.md
"""
import re, sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

NUMBERY = re.compile(r"\b\d[\d,.]*\s*(%|ms|s\b|seconds?|px|tests?|checks?|errors?|"
                     r"rows?|users?|days?|MB|KB)|\bunder \d|\bzero \w+|\b0 \w+", re.I)
SECTIONS = {
    "pass numbers": re.compile(r"pass\s*(number|mark|criteria)|definition of done|\bDoD\b", re.I),
    "stop conditions": re.compile(r"stop condition|irreversible|pending\.md|queue.*approv", re.I),
    "execution prompt": re.compile(r"execution prompt|terminal b|/loop|/goal|session b", re.I),
}


def main():
    if len(sys.argv) < 2:
        print("usage: pass_number_gate.py <plan.md>")
        return 0
    try:
        text = open(sys.argv[1], encoding="utf-8").read()
    except OSError as e:
        print("cannot read plan: %s" % e)
        return 0

    missing = [name for name, rx in SECTIONS.items() if not rx.search(text)]
    numbers = NUMBERY.findall(text)

    print("plan check — %s" % sys.argv[1])
    print("  measurable pass numbers found: %d" % len(numbers))
    if not numbers:
        print('  ⚠  No measurable pass number. "It should be fast" is not one.')
        print('     Try: "loads under 2s at 1440px and 390px, zero console errors".')
    for name in missing:
        print("  ⚠  No %s section." % name)
    if not missing and numbers:
        print("  ✓ plan declares pass numbers, stop conditions and a handoff prompt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
