#!/usr/bin/env python3
"""
Find g/k and p/b initial-consonant variant pairs across all letter files.
These represent dialectal alternations (e.g. Nandi 'g' vs Kipsigis 'k').
"""
import json, glob, os, re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, "assets", "jsons")

def norm_initial(kln):
    """Normalise initial consonant: g→k, p→b (both → single canonical form)."""
    k = kln.strip().lower()
    if not k:
        return k
    if k[0] == 'g':
        return 'k' + k[1:]
    if k[0] == 'p':
        return 'b' + k[1:]
    return k

all_entries = {}
by_norm = defaultdict(list)

for f in sorted(glob.glob(os.path.join(JSON_DIR, "?.json"))):
    letter = os.path.splitext(os.path.basename(f))[0]
    for e in json.load(open(f, encoding='utf-8'))['entries']:
        entry = {
            'id': e['id'], 'kln': e['kln'], 'eng': e['eng'], 'letter': letter,
            'pos': e.get('pos', ''), 'dialects': e.get('dialects', []),
            'syn_ids': e.get('syn_ids', []),
        }
        all_entries[e['id']] = entry
        nk = norm_initial(e['kln'])
        by_norm[nk].append(entry)

pairs = []
for nk, group in by_norm.items():
    if len(group) < 2:
        continue
    initials = set(e['kln'][0].lower() for e in group)
    if ('g' in initials and 'k' in initials):
        cands = [e for e in group if e['kln'][0].lower() in ('g', 'k')]
        if len(cands) >= 2:
            ids = [e['id'] for e in cands]
            already = any(other in cands[0]['syn_ids'] for other in ids[1:])
            pairs.append({
                'type': 'g/k',
                'entries': [{'id': e['id'], 'kln': e['kln'], 'eng': e['eng'],
                             'dialects': e['dialects']} for e in cands],
                'already_linked': already,
            })
    if ('p' in initials and 'b' in initials):
        cands = [e for e in group if e['kln'][0].lower() in ('p', 'b')]
        if len(cands) >= 2:
            ids = [e['id'] for e in cands]
            already = any(other in cands[0]['syn_ids'] for other in ids[1:])
            pairs.append({
                'type': 'p/b',
                'entries': [{'id': e['id'], 'kln': e['kln'], 'eng': e['eng'],
                             'dialects': e['dialects']} for e in cands],
                'already_linked': already,
            })

# Group by letter
by_letter = defaultdict(list)
for p in pairs:
    letters = set(all_entries[e['id']]['letter'] for e in p['entries'])
    for l in letters:
        by_letter[l].append(p)

print(f"Total variant pair groups found : {len(pairs)}")
gk = sum(1 for p in pairs if p['type'] == 'g/k')
pb = sum(1 for p in pairs if p['type'] == 'p/b')
print(f"  g/k alternations              : {gk}")
print(f"  p/b alternations              : {pb}")
print(f"Already linked                  : {sum(1 for p in pairs if p['already_linked'])}")
print()
print("Sample pairs:")
for p in pairs[:10]:
    print(" ", p['type'], ":", [(e["kln"], e["eng"][:35]) for e in p['entries']])

out = {'pairs': pairs, 'by_letter': {k: v for k, v in sorted(by_letter.items())}}
out_path = os.path.join(ROOT, "scripts", "_variant_pairs.json")
json.dump(out, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f"\nSaved {out_path}")
