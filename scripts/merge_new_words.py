#!/usr/bin/env python3
"""
Merge verified new Kalenjin words (from the harvest workflow) into the per-letter
JSON dictionary files, preserving the exact existing schema and conventions.

Input : scripts/_new_words.json  -> {"words": [ {kln,eng,phon,pos,lvl,dialects,
                                    plural,is_loan,topic_ids,ex,confidence,_domain}, ... ]}
Output: updates assets/jsons/<letter>.json in place (append entries, bump
        total_words + version), and writes scripts/_merge_report.json.

Conventions matched from existing data:
  - id = "dict_" + re.sub(non-alphanumeric,'',kln.lower()); "_N" suffix on collision
  - key order: id,kln,eng,phon,pos,lvl,root_id,[is_loan],dialects,plural,
               syn_ids,ant_ids,topic_ids,cult_id,ex
  - is_loan present only when True (native words omit it)
  - lvl clamped to 1..3
  - UTF-8, ensure_ascii=False, indent=4
"""
import json, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, "assets", "jsons")
RES_DIR = os.path.join(ROOT, "assets", "resources")
NEW_FILE = os.path.join(ROOT, "scripts", "_new_words.json")
REPORT = os.path.join(ROOT, "scripts", "_merge_report.json")

VALID_POS = {'noun','verb','adjective','adverb','pronoun','preposition','conjunction',
             'interjection','numeral','number','particle','phrase','greeting','prefix',
             'article','interrogative','determiner'}
VALID_DIALECTS = {'General','Nandi','Kipsigis','Tugen','Marakwet','Keiyo','Sabaot','Pokot'}


def norm_id(kln):
    return "dict_" + re.sub(r'[^a-z0-9]', '', kln.lower())


def load_existing():
    files = {}          # letter -> parsed json
    kln_set = set()     # lowercased existing kln
    id_set = set()      # existing ids
    for f in sorted(glob.glob(os.path.join(JSON_DIR, "*.json"))):
        letter = os.path.splitext(os.path.basename(f))[0]
        if len(letter) != 1 or not letter.isalpha():
            continue  # skip helper files like _all_klns.json
        data = json.load(open(f, encoding='utf-8'))
        files[letter] = data
        for e in data['entries']:
            kln_set.add(e['kln'].strip().lower())
            id_set.add(e['id'])
    return files, kln_set, id_set


def valid_topics():
    t = json.load(open(os.path.join(RES_DIR, "topics.json"), encoding='utf-8'))['topics']
    return {x['id'] for x in t}


def build_entry(w, new_id):
    entry = {}
    entry['id'] = new_id
    entry['kln'] = w['kln']
    entry['eng'] = w['eng']
    entry['phon'] = w.get('phon') or w['kln']
    pos = w.get('pos', 'noun')
    entry['pos'] = pos if pos in VALID_POS else 'noun'
    lvl = w.get('lvl', 2)
    try:
        lvl = int(lvl)
    except Exception:
        lvl = 2
    entry['lvl'] = max(1, min(3, lvl))
    entry['root_id'] = None
    if w.get('is_loan') is True:
        entry['is_loan'] = True
    dialects = [d for d in (w.get('dialects') or []) if d in VALID_DIALECTS]
    entry['dialects'] = dialects or ['General']
    plural = w.get('plural')
    entry['plural'] = plural if (isinstance(plural, str) and plural.strip()) else None
    entry['syn_ids'] = []
    entry['ant_ids'] = []
    vt = build_entry.valid_topics
    tids = [t for t in (w.get('topic_ids') or []) if t in vt]
    entry['topic_ids'] = tids or ['topic_general']
    entry['cult_id'] = None
    ex = []
    for x in (w.get('ex') or []):
        if isinstance(x, dict) and x.get('kln') and x.get('eng'):
            ex.append({'kln': x['kln'], 'eng': x['eng']})
    entry['ex'] = ex
    return entry


def first_letter(kln):
    for ch in kln.lower():
        if ch.isalpha() and ch in 'abcdefghijklmnopqrstuvwxyz':
            return ch
    return None


def main():
    if not os.path.exists(NEW_FILE):
        print("ERROR: %s not found" % NEW_FILE); sys.exit(1)
    payload = json.load(open(NEW_FILE, encoding='utf-8'))
    new_words = payload.get('words', payload if isinstance(payload, list) else [])

    files, kln_set, id_set = load_existing()
    build_entry.valid_topics = valid_topics()

    added_by_letter = {}
    seen_new_kln = set()
    report = {'added': [], 'skipped_dup': [], 'skipped_nolatin': [], 'skipped_lowconf': []}
    used_ids = set(id_set)

    for w in new_words:
        kln = (w.get('kln') or '').strip()
        if not kln:
            continue
        klow = kln.lower()
        if klow in kln_set or klow in seen_new_kln:
            report['skipped_dup'].append(kln); continue
        letter = first_letter(kln)
        if letter is None:
            report['skipped_nolatin'].append(kln); continue
        if letter not in files:
            report['skipped_nolatin'].append(kln); continue
        # assign unique id
        base = norm_id(kln)
        nid = base; n = 1
        while nid in used_ids:
            nid = "%s_%d" % (base, n); n += 1
        used_ids.add(nid)
        seen_new_kln.add(klow)
        entry = build_entry(w, nid)
        files[letter]['entries'].append(entry)
        added_by_letter.setdefault(letter, 0)
        added_by_letter[letter] += 1
        report['added'].append({'kln': kln, 'eng': entry['eng'], 'letter': letter,
                                'id': nid, 'domain': w.get('_domain')})

    # write back changed files, bump metadata
    for letter, cnt in sorted(added_by_letter.items()):
        data = files[letter]
        data['total_words'] = len(data['entries'])
        try:
            data['version'] = round(float(data.get('version', 1.0)) + 0.1, 1)
        except Exception:
            data['version'] = 2.1
        path = os.path.join(JSON_DIR, letter + ".json")
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, ensure_ascii=False, indent=4)
            fh.write("\n")

    report['summary'] = {
        'input_words': len(new_words),
        'added': len(report['added']),
        'skipped_dup': len(report['skipped_dup']),
        'skipped_nolatin': len(report['skipped_nolatin']),
        'added_by_letter': added_by_letter,
    }
    json.dump(report, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print("Input words      :", len(new_words))
    print("Added            :", len(report['added']))
    print("Skipped (dup)    :", len(report['skipped_dup']))
    print("Skipped (nolatin):", len(report['skipped_nolatin']))
    print("By letter        :", dict(sorted(added_by_letter.items())))
    print("Report written   :", REPORT)


if __name__ == "__main__":
    main()
