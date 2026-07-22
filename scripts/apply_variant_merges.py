#!/usr/bin/env python3
"""
Apply variant-merge decisions from the Haiku workflow.

For each confirmed merge:
  - Add other_spellings: [variants...] to the PRIMARY entry
  - Set merged_dialects and merged_eng on primary
  - DELETE all variant entries from their letter files
  - Rewrite any syn_ids / root_id references across ALL files

Input : scripts/_variant_merges.json  ->  {"merges": [...], "skipped": [...]}
Output: updates assets/jsons/<letter>.json in place
"""
import json, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, 'assets', 'jsons')
MERGES_FILE = os.path.join(ROOT, 'scripts', '_variant_merges.json')

KEY_ORDER = ['id','kln','other_spellings','eng','phon','pos','lvl','root_id','is_loan',
             'dialects','plural','syn_ids','ant_ids','topic_ids','cult_id','ex','needs_review']

def reorder(entry):
    ordered = {k: entry[k] for k in KEY_ORDER if k in entry}
    for k in entry:
        if k not in ordered:
            ordered[k] = entry[k]
    return ordered

if not os.path.exists(MERGES_FILE):
    print(f'ERROR: {MERGES_FILE} not found'); sys.exit(1)

payload = json.load(open(MERGES_FILE, encoding='utf-8'))
merges = payload.get('merges', [])
print(f'Merges to apply: {len(merges)}')
if not merges:
    print('Nothing to do.'); sys.exit(0)

# ── Load all files ─────────────────────────────────────────────────────────────
files = {}
for f in sorted(glob.glob(os.path.join(JSON_DIR, '?.json'))):
    letter = os.path.splitext(os.path.basename(f))[0]
    files[letter] = json.load(open(f, encoding='utf-8'))

by_id = {}
for letter, data in files.items():
    for e in data['entries']:
        by_id[e['id']] = e

# ── Build variant → primary ID mapping (for reference rewriting) ───────────────
variant_to_primary = {}
for m in merges:
    pid = m['primary_id']
    for vid in m.get('variant_ids', []):
        variant_to_primary[vid] = pid

# ── Apply each merge ───────────────────────────────────────────────────────────
applied = []
skipped_missing = []

for m in merges:
    if not m.get('confirmed', True):
        print(f'  SKIP (not confirmed): {m.get("primary_id")} - {m.get("skip_reason","")}')
        continue

    pid = m['primary_id']
    variant_ids = m.get('variant_ids', [])
    other_spellings = m.get('other_spellings', [])
    merged_eng = m.get('merged_eng', '')
    merged_dialects = m.get('merged_dialects', [])

    primary = by_id.get(pid)
    if not primary:
        print(f'  SKIP (primary not found): {pid}')
        skipped_missing.append(pid)
        continue

    # Check variants exist
    for vid in variant_ids:
        if vid not in by_id:
            print(f'  WARNING: variant {vid} not found (may already be deleted)')

    # Update primary entry
    if other_spellings:
        existing = primary.get('other_spellings', [])
        new_spellings = existing + [s for s in other_spellings if s not in existing]
        primary['other_spellings'] = new_spellings

    if merged_eng and merged_eng.strip():
        primary['eng'] = merged_eng.strip()

    if merged_dialects:
        existing_dialects = primary.get('dialects', [])
        merged = sorted(set(existing_dialects) | set(merged_dialects))
        primary['dialects'] = merged

    # Remove variant syn_ids from primary (we're merging, not just linking)
    existing_syns = set(primary.get('syn_ids', []))
    for vid in variant_ids:
        existing_syns.discard(vid)
    # Replace any variant refs with primary (itself = skip)
    existing_syns = {variant_to_primary.get(s, s) for s in existing_syns} - {pid}
    primary['syn_ids'] = sorted(existing_syns)

    primary = reorder(primary)
    by_id[pid].clear()
    by_id[pid].update(primary)

    print(f'  MERGE: {pid} <- {variant_ids} | other_spellings={other_spellings}')
    applied.append({'primary': pid, 'removed': variant_ids})

# ── Collect all variant IDs to delete ─────────────────────────────────────────
all_variant_ids = set(vid for m in merges if m.get('confirmed', True)
                       for vid in m.get('variant_ids', []))

# ── Rewrite all syn_ids and root_ids across all entries ───────────────────────
for eid, entry in by_id.items():
    if eid in all_variant_ids:
        continue  # will be deleted

    changed = False

    # syn_ids: replace variant refs with primary
    syns = entry.get('syn_ids', [])
    new_syns = []
    for s in syns:
        replacement = variant_to_primary.get(s, s)
        if replacement == eid:
            pass  # skip self-reference
        elif replacement != s:
            new_syns.append(replacement); changed = True
        else:
            new_syns.append(s)
    if changed or len(new_syns) != len(syns):
        entry['syn_ids'] = sorted(set(new_syns))

    # root_id: if it points to a variant, redirect to primary
    root = entry.get('root_id')
    if root and root in variant_to_primary:
        entry['root_id'] = variant_to_primary[root]

# ── Delete variant entries and write back ─────────────────────────────────────
total_deleted = 0
for letter, data in sorted(files.items()):
    before = len(data['entries'])
    data['entries'] = [e for e in data['entries'] if e['id'] not in all_variant_ids]
    # Also update any changed entries (by ref)
    after = len(data['entries'])
    n_deleted = before - after
    total_deleted += n_deleted
    data['total_words'] = after
    try:
        data['version'] = round(float(data.get('version', 1.0)) + 0.1, 1)
    except Exception:
        data['version'] = 2.1
    path = os.path.join(JSON_DIR, letter + '.json')
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=4)
        fh.write('\n')

print(f'\n=== DONE ===')
print(f'Merges applied : {len(applied)}')
print(f'Entries deleted: {total_deleted}')
print(f'Missing primary : {len(skipped_missing)}')
