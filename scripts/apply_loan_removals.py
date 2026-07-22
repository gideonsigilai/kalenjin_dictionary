#!/usr/bin/env python3
"""
Apply loanword removal decisions from the Haiku audit workflow.
Input : scripts/_loan_removals.json -> {"remove": [ids...], "keep": [ids...]}
Output: updates assets/jsons/<letter>.json in place; prints summary
"""
import json, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, "assets", "jsons")
REMOVALS_FILE = os.path.join(ROOT, "scripts", "_loan_removals.json")

if not os.path.exists(REMOVALS_FILE):
    print(f"ERROR: {REMOVALS_FILE} not found"); sys.exit(1)

data = json.load(open(REMOVALS_FILE, encoding="utf-8"))
remove_ids = set(data.get("remove", []))
print(f"IDs to remove: {len(remove_ids)}")
if not remove_ids:
    print("Nothing to remove."); sys.exit(0)

total_removed = 0
total_kept = 0
removed_words = []

for f in sorted(glob.glob(os.path.join(JSON_DIR, "?.json"))):
    letter = os.path.splitext(os.path.basename(f))[0]
    obj = json.load(open(f, encoding="utf-8"))
    before = len(obj["entries"])
    removed_here = [e for e in obj["entries"] if e["id"] in remove_ids]
    obj["entries"] = [e for e in obj["entries"] if e["id"] not in remove_ids]
    after = len(obj["entries"])
    n_removed = before - after
    if n_removed > 0:
        total_removed += n_removed
        for e in removed_here:
            removed_words.append({"id": e["id"], "kln": e["kln"], "eng": e["eng"], "letter": letter})
            print(f"  REMOVE [{letter.upper()}] {e['id']}: {e['kln']} = {e['eng']}")
        obj["total_words"] = after
        try:
            obj["version"] = round(float(obj.get("version", 1.0)) + 0.1, 1)
        except Exception:
            obj["version"] = 2.1
        with open(f, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=4)
            fh.write("\n")
        total_kept += after
    else:
        total_kept += after

# Check for IDs that were in remove_ids but not found
all_removed_ids = {e["id"] for e in removed_words}
not_found = remove_ids - all_removed_ids
if not_found:
    print(f"\n  WARNING: {len(not_found)} IDs not found in any file:")
    for nf in sorted(not_found):
        print(f"    {nf}")

# Save removal log
log = {
    "total_removed": total_removed,
    "total_kept": total_kept,
    "removed_words": removed_words,
    "not_found_ids": sorted(not_found),
}
log_path = os.path.join(ROOT, "scripts", "_loan_removal_log.json")
json.dump(log, open(log_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(f"\n=== DONE ===")
print(f"Removed : {total_removed}")
print(f"Remaining: {total_kept}")
print(f"Log saved: {log_path}")
