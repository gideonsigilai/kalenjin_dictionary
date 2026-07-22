#!/usr/bin/env python3
"""
Read harvested words from workflow output, deduplicate vs existing dictionary,
assign IDs, and insert into the correct letter JSON files.
"""
import json, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, 'assets', 'jsons')
OUTPUT_FILE = r'C:\Users\Gidi\AppData\Local\Temp\claude\D--MyProjects-kalenjin-dic-backend\00aca1bd-5ced-4d4c-ad9e-345240ab2127\tasks\w5t6ymv32.output'

KEY_ORDER = ['id','kln','other_spellings','eng','phon','pos','lvl','root_id','is_loan',
             'dialects','plural','syn_ids','ant_ids','topic_ids','cult_id','ex','needs_review']

def reorder(entry):
    ordered = {k: entry[k] for k in KEY_ORDER if k in entry}
    for k in entry:
        if k not in ordered:
            ordered[k] = entry[k]
    return ordered

def make_id(kln):
    raw = kln.lower().strip()
    raw = raw.replace("ng'", "ng").replace("'", "").replace("'", "")
    raw = re.sub(r"[^a-z0-9]", "_", raw)
    raw = re.sub(r"_+", "_", raw).strip("_")
    return "dict_" + raw

def letter_of(kln):
    ch = kln.strip().lower()
    if ch.startswith("ng'") or ch.startswith("ng’"):
        return 'n'
    return ch[0] if ch else 'a'

# ── Load existing data ────────────────────────────────────────────────────────
files = {}
for f in sorted(glob.glob(os.path.join(JSON_DIR, '?.json'))):
    letter = os.path.splitext(os.path.basename(f))[0]
    files[letter] = json.load(open(f, encoding='utf-8'))

existing_klns = set()
existing_ids  = set()
for data in files.values():
    for e in data['entries']:
        existing_klns.add(e['kln'].lower().strip())
        existing_ids.add(e['id'])

# ── Load workflow results ────────────────────────────────────────────────────
output  = json.load(open(OUTPUT_FILE, encoding='utf-8'))
harvest = output['result']['words']
print(f"Harvested total : {len(harvest)}")

# ── Validate topic IDs ───────────────────────────────────────────────────────
topics_path = os.path.join(ROOT, 'resources', 'topics.json')
valid_topics = set()
if os.path.exists(topics_path):
    tdata = json.load(open(topics_path, encoding='utf-8'))
    for item in tdata:
        valid_topics.add(item.get('id', item) if isinstance(item, dict) else item)

# ── Deduplicate and build entries ────────────────────────────────────────────
to_insert = []
skipped_dup = []
skipped_bad = []

for w in harvest:
    kln = w.get('kln', '').strip()
    if not kln:
        skipped_bad.append(w)
        continue

    # Skip duplicates
    if kln.lower() in existing_klns:
        skipped_dup.append(kln)
        continue

    # Build ID
    entry_id = make_id(kln)
    # Handle ID collisions
    if entry_id in existing_ids:
        entry_id = entry_id + '2'
    existing_ids.add(entry_id)
    existing_klns.add(kln.lower())

    # Validate topic_ids
    raw_topics = w.get('topic_ids', ['topic_general'])
    if valid_topics:
        raw_topics = [t for t in raw_topics if t in valid_topics] or ['topic_general']

    # Build example
    ex = []
    ex_kln = w.get('ex_kln', '').strip()
    ex_eng = w.get('ex_eng', '').strip()
    if ex_kln and ex_eng:
        ex.append({'kln': ex_kln, 'eng': ex_eng})

    entry = {
        'id':       entry_id,
        'kln':      kln,
        'eng':      w.get('eng', '').strip(),
        'phon':     w.get('phon', kln).strip(),
        'pos':      w.get('pos', 'noun'),
        'lvl':      w.get('lvl', 2),
        'dialects': w.get('dialects', ['General']),
        'plural':   '',
        'syn_ids':  [],
        'ant_ids':  [],
        'topic_ids':raw_topics,
        'cult_id':  '',
        'ex':       ex if ex else [{'kln': kln + ' ne amun.', 'eng': 'The ' + w.get('eng','').split(';')[0].strip().lower() + '.'}],
    }
    entry = reorder(entry)
    to_insert.append((letter_of(kln), entry))

print(f"Duplicates skipped  : {len(skipped_dup)}")
print(f"Bad entries skipped : {len(skipped_bad)}")
print(f"New entries to add  : {len(to_insert)}")

if skipped_dup:
    print(f"\nDuplicate klns: {', '.join(sorted(skipped_dup)[:30])}")

# ── Group by letter ──────────────────────────────────────────────────────────
by_letter = {}
for letter, entry in to_insert:
    by_letter.setdefault(letter, []).append(entry)

print("\nNew words by letter:")
for letter in sorted(by_letter):
    words = [e['kln'] for e in by_letter[letter]]
    print(f"  {letter.upper()}: {len(words)}  — {', '.join(words)}")

# ── Insert into files ────────────────────────────────────────────────────────
total_added = 0
for letter, new_entries in sorted(by_letter.items()):
    if letter not in files:
        print(f"  SKIP: no file for letter '{letter}'")
        continue
    data = files[letter]
    data['entries'].extend(new_entries)
    data['total_words'] = len(data['entries'])
    try:
        data['version'] = round(float(data.get('version', 1.0)) + 0.1, 1)
    except Exception:
        data['version'] = 2.1
    path = os.path.join(JSON_DIR, letter + '.json')
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=4)
        fh.write('\n')
    total_added += len(new_entries)
    print(f"  Wrote {letter.upper()}.json (+{len(new_entries)})")

print(f"\n=== DONE: added {total_added} new entries ===")
