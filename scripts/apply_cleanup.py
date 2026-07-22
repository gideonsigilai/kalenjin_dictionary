#!/usr/bin/env python3
"""
Apply cleanup changes from the 52-agent Haiku cleanup workflow.

Input : scripts/_cleanup_changes.json  -> {"changeList": [{id, is_loan, add_syn_ids, eng, pos, needs_review}, ...]}
Output: updates assets/jsons/<letter>.json in place, writes scripts/_cleanup_report.json
"""
import json, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, "assets", "jsons")
CHANGES_FILE = os.path.join(ROOT, "scripts", "_cleanup_changes.json")
REPORT_FILE = os.path.join(ROOT, "scripts", "_cleanup_report.json")

def load_files():
    files = {}
    for f in sorted(glob.glob(os.path.join(JSON_DIR, "?.json"))):
        letter = os.path.splitext(os.path.basename(f))[0]
        files[letter] = json.load(open(f, encoding='utf-8'))
    return files

def main():
    if not os.path.exists(CHANGES_FILE):
        print("ERROR: %s not found" % CHANGES_FILE); sys.exit(1)
    payload = json.load(open(CHANGES_FILE, encoding='utf-8'))
    change_list = payload.get('changeList', [])
    print("Changes to apply:", len(change_list))

    files = load_files()

    # Build id -> entry map
    by_id = {}
    for letter, data in files.items():
        for e in data['entries']:
            by_id[e['id']] = e

    valid_ids = set(by_id.keys())
    report = {
        'loan_added': [], 'loan_removed': [], 'variants_linked': [],
        'gloss_fixed': [], 'pos_fixed': [], 'needs_review_flagged': [],
        'skipped_unknown_id': [], 'skipped_bad_syn': [],
    }

    for ch in change_list:
        eid = ch.get('id')
        if not eid or eid not in by_id:
            report['skipped_unknown_id'].append(eid)
            continue
        e = by_id[eid]

        # --- is_loan ---
        loan = ch.get('is_loan')
        if loan is True and not e.get('is_loan'):
            e['is_loan'] = True
            report['loan_added'].append(eid)
        elif loan is False and e.get('is_loan'):
            e.pop('is_loan', None)
            report['loan_removed'].append(eid)

        # --- add_syn_ids (variant linking, bidirectional) ---
        new_syns = [s for s in (ch.get('add_syn_ids') or []) if s in valid_ids and s != eid]
        for sid in new_syns:
            # Forward: add sid to e
            cur = set(e.get('syn_ids') or [])
            if sid not in cur:
                cur.add(sid)
                e['syn_ids'] = sorted(cur)
                report['variants_linked'].append((eid, sid))
            # Backward: add eid to other entry
            other = by_id[sid]
            ocur = set(other.get('syn_ids') or [])
            if eid not in ocur:
                ocur.add(eid)
                other['syn_ids'] = sorted(ocur)
            # If adding a variant link, update dialects to specific dialect
            # (only if currently set to General and we know variant type)

        if new_syns and eid not in [x[0] for x in report['variants_linked']]:
            pass  # already handled above

        # --- eng fix ---
        new_eng = ch.get('eng')
        if new_eng and isinstance(new_eng, str) and new_eng.strip() and new_eng != e.get('eng'):
            e['eng'] = new_eng.strip()
            report['gloss_fixed'].append(eid)

        # --- pos fix ---
        VALID_POS = {'noun','verb','adjective','adverb','pronoun','preposition','conjunction',
                     'interjection','numeral','number','particle','phrase','greeting','prefix',
                     'article','interrogative','determiner'}
        new_pos = ch.get('pos')
        if new_pos and new_pos in VALID_POS and new_pos != e.get('pos'):
            e['pos'] = new_pos
            report['pos_fixed'].append(eid)

        # --- needs_review ---
        nr = ch.get('needs_review')
        if nr and isinstance(nr, str) and nr.strip():
            e['needs_review'] = nr.strip()
            report['needs_review_flagged'].append(eid)
        elif 'needs_review' in e and (nr is None or nr == ''):
            pass  # don't remove existing flags unless explicitly told to

    # Re-enforce key order on changed entries (is_loan must come after root_id, before dialects)
    KEY_ORDER = ['id','kln','eng','phon','pos','lvl','root_id','is_loan',
                 'dialects','plural','syn_ids','ant_ids','topic_ids','cult_id','ex','needs_review']
    changed_ids = set(
        [x for x in report['loan_added']] +
        [x for x in report['loan_removed']] +
        [x[0] for x in report['variants_linked']] +
        [x[1] for x in report['variants_linked']] +
        report['gloss_fixed'] + report['pos_fixed'] + report['needs_review_flagged']
    )

    for eid in changed_ids:
        if eid not in by_id:
            continue
        e = by_id[eid]
        ordered = {}
        for k in KEY_ORDER:
            if k in e:
                ordered[k] = e[k]
        for k in e:
            if k not in ordered:
                ordered[k] = e[k]
        by_id[eid].clear()
        by_id[eid].update(ordered)

    # Write back
    letters_written = []
    for letter, data in sorted(files.items()):
        data['total_words'] = len(data['entries'])
        try:
            data['version'] = round(float(data.get('version', 1.0)) + 0.1, 1)
        except Exception:
            data['version'] = 2.1
        path = os.path.join(JSON_DIR, letter + ".json")
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, ensure_ascii=False, indent=4)
            fh.write("\n")
        letters_written.append(letter)

    report['summary'] = {
        'loan_added': len(report['loan_added']),
        'loan_removed': len(report['loan_removed']),
        'variant_pairs_linked': len(report['variants_linked']),
        'gloss_fixed': len(report['gloss_fixed']),
        'pos_fixed': len(report['pos_fixed']),
        'needs_review_flagged': len(report['needs_review_flagged']),
        'skipped_unknown_id': len(report['skipped_unknown_id']),
    }

    json.dump(report, open(REPORT_FILE, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print("\n=== CLEANUP APPLIED ===")
    for k, v in report['summary'].items():
        print("  %-30s: %s" % (k, v))
    print("\nReport:", REPORT_FILE)

if __name__ == "__main__":
    main()
