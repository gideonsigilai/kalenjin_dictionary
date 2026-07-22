#!/usr/bin/env python3
"""Remove loanwords decided by round-3 audit from all letter JSON files."""
import json, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, 'assets', 'jsons')
DECISIONS_FILE = os.path.join(ROOT, 'scripts', '_loan_audit3.json')

decisions = json.load(open(DECISIONS_FILE, encoding='utf-8'))
remove_ids = set(decisions['remove'])
print(f'Entries to remove: {len(remove_ids)}')

total_deleted = 0
for f in sorted(glob.glob(os.path.join(JSON_DIR, '?.json'))):
    letter = os.path.splitext(os.path.basename(f))[0]
    data = json.load(open(f, encoding='utf-8'))
    before = len(data['entries'])

    removed_here = [e for e in data['entries'] if e['id'] in remove_ids]
    data['entries'] = [e for e in data['entries'] if e['id'] not in remove_ids]

    after = len(data['entries'])
    n = before - after
    if n:
        total_deleted += n
        data['total_words'] = after
        try:
            data['version'] = round(float(data.get('version', 1.0)) + 0.1, 1)
        except Exception:
            data['version'] = 2.1
        with open(f, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, ensure_ascii=False, indent=4)
            fh.write('\n')
        for e in removed_here:
            print(f'  REMOVED ({letter.upper()}): {e["id"]:30} {e["kln"]:20} = {e.get("eng","")}')

print(f'\n=== DONE: removed {total_deleted} entries ===')
