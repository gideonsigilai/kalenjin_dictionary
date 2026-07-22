#!/usr/bin/env python3
"""Count total words across all Kalenjin dictionary letter files."""
import json, glob, os

DIR = os.path.dirname(os.path.abspath(__file__))

total = 0
print(f"{'Letter':<8} {'Words':>6}")
print("-" * 16)
for f in sorted(glob.glob(os.path.join(DIR, "?.json"))):
    letter = os.path.splitext(os.path.basename(f))[0]
    count = len(json.load(open(f, encoding="utf-8"))["entries"])
    total += count
    print(f"{letter.upper():<8} {count:>6}")
print("-" * 16)
print(f"{'TOTAL':<8} {total:>6}")
