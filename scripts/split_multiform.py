#!/usr/bin/env python3
"""
Normalize multi-form Kalenjin entries.

Many entries cram several dialectal/synonym forms into one headword joined by
". " e.g.  "Cham. Choorokyi. Keechan. Sa" = one meaning.  Per the maintainer:
  * split each such entry into individual per-form entries
  * before adding a form, if that exact form+meaning already exists -> MERGE
    (link as synonym, do not duplicate); if the form exists with a DIFFERENT
    meaning (homograph) -> create a new entry with a disambiguated `_N` id
    (matches existing convention: dict_leb / dict_leb_2, dict_mut_cut ...)
  * cross-link every form in a group via syn_ids
  * drop the original combined entry, redirecting any references to it
    (syn_ids / ant_ids / root_id) to the group's primary (first) form.

Run:
  python split_multiform.py            # DRY RUN (report only, no writes)
  python split_multiform.py --apply    # write changes
"""
import json, glob, os, re, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, "assets", "jsons")
APPLY = "--apply" in sys.argv

WRAP = ['a term meaning ', 'a term for ', 'a word meaning ', 'refers to ',
        'denotes ', 'describes ', 'the act of ', 'means ', 'relating to ',
        'used to ', 'denoting ', 'describing ']

def core_meaning(eng):
    e = (eng or '').strip().lower().rstrip('.').strip()
    changed = True
    while changed:
        changed = False
        for w in WRAP:
            if e.startswith(w):
                e = e[len(w):].strip(); changed = True
    return re.sub(r'\s+', ' ', e)

def norm_id(kln):
    return "dict_" + re.sub(r'[^a-z0-9]', '', kln.lower())

def split_forms(kln):
    parts = [p.strip().strip('.').strip() for p in kln.split('.')]
    out = []
    for p in parts:
        if p and re.search(r'[A-Za-zÀ-ɏḀ-ỿ]', p):
            out.append(p)
    return out


def main():
    files = {}
    letters = []
    for f in sorted(glob.glob(os.path.join(JSON_DIR, "*.json"))):
        letter = os.path.splitext(os.path.basename(f))[0]
        letters.append(letter)
        files[letter] = json.load(open(f, encoding='utf-8'))

    by_id = {}
    used_ids = set()
    # map (form_lower -> list of existing single-form entries)
    single_by_form = defaultdict(list)
    all_entries = []
    for letter in letters:
        for e in files[letter]['entries']:
            by_id[e['id']] = e
            used_ids.add(e['id'])
            all_entries.append((letter, e))
            if '.' not in e['kln']:
                single_by_form[e['kln'].strip().lower()].append(e)

    combined = [(letter, e) for (letter, e) in all_entries if '.' in e['kln']]

    def first_letter(kln):
        for ch in kln.lower():
            if ch in 'abcdefghijklmnopqrstuvwxyz':
                return ch
        return None

    def alloc_id(kln):
        base = norm_id(kln)
        if not base or base == 'dict_':
            base = 'dict_x'
        nid = base
        n = 1
        while nid in used_ids:
            nid = "%s_%d" % (base, n); n += 1
        used_ids.add(nid)
        return nid

    registry = {}          # (form_lower, core_meaning) -> id
    redirect = {}          # old combined id -> primary form id
    new_by_letter = defaultdict(list)
    merges = []            # (existing_id, group) for reporting
    stats = dict(combined=len(combined), created=0, merged=0, homograph=0,
                 groups=0, dropped=0)

    for (letter, E) in combined:
        forms = split_forms(E['kln'])
        if not forms:
            # nothing usable; just drop, redirect to itself removed
            redirect[E['id']] = None
            stats['dropped'] += 1
            continue
        cm = core_meaning(E['eng'])
        group_ids = []
        stats['groups'] += 1
        for F in forms:
            fl = F.strip().lower()
            key = (fl, cm)
            resolved = None
            # 1) exact same form+meaning already emitted this pass
            if key in registry:
                resolved = registry[key]
            else:
                # 2) existing single-form entry with same meaning -> merge
                same = None
                for ex in single_by_form.get(fl, []):
                    if core_meaning(ex['eng']) == cm:
                        same = ex; break
                if same is not None:
                    resolved = same['id']
                    registry[key] = resolved
                    stats['merged'] += 1
                    merges.append((resolved, F, cm))
                else:
                    # 3) create new entry (homograph if bare form exists)
                    is_homograph = fl in single_by_form or any(
                        k[0] == fl for k in registry)
                    nid = alloc_id(F)
                    ne = {
                        'id': nid, 'kln': F, 'eng': E['eng'],
                        'phon': F, 'pos': E.get('pos', 'noun'),
                        'lvl': E.get('lvl', 1), 'root_id': None,
                    }
                    if E.get('is_loan') is True:
                        ne['is_loan'] = True
                    ne['dialects'] = list(E.get('dialects') or ['General'])
                    ne['plural'] = None
                    ne['syn_ids'] = []
                    ne['ant_ids'] = list(E.get('ant_ids') or [])
                    ne['topic_ids'] = list(E.get('topic_ids') or [])
                    ne['cult_id'] = E.get('cult_id')
                    ne['ex'] = [dict(x) for x in (E.get('ex') or [])]
                    fletter = first_letter(F) or letter
                    new_by_letter[fletter].append(ne)
                    by_id[nid] = ne
                    registry[key] = nid
                    resolved = nid
                    stats['created'] += 1
                    if is_homograph:
                        stats['homograph'] += 1
            group_ids.append(resolved)

        # cross-link synonyms within the group
        uniq = []
        for gid in group_ids:
            if gid not in uniq:
                uniq.append(gid)
        for gid in uniq:
            ent = by_id[gid]
            cur = set(ent.get('syn_ids') or [])
            cur.update(x for x in uniq if x != gid)
            ent['syn_ids'] = sorted(cur)
        redirect[E['id']] = uniq[0]

    # ---- delete combined entries, add new ones ----
    combined_ids = {e['id'] for (_, e) in combined}
    for letter in letters:
        files[letter]['entries'] = [e for e in files[letter]['entries']
                                    if e['id'] not in combined_ids]
    for fletter, lst in new_by_letter.items():
        if fletter not in files:
            continue
        files[letter]  # noop
        files[fletter]['entries'].extend(lst)

    # ---- redirect / clean references across all remaining entries ----
    def redirect_id(i):
        seen = set()
        while i in redirect and i not in seen:
            seen.add(i)
            i = redirect[i]
        return i
    dangling_removed = 0
    valid_ids = set()
    for letter in letters:
        for e in files[letter]['entries']:
            valid_ids.add(e['id'])
    for letter in letters:
        for e in files[letter]['entries']:
            for field in ('syn_ids', 'ant_ids'):
                out = []
                for r in (e.get(field) or []):
                    nr = redirect_id(r)
                    if nr and nr != e['id'] and nr in valid_ids and nr not in out:
                        out.append(nr)
                    elif nr is None or nr not in valid_ids:
                        dangling_removed += 1
                e[field] = out
            if e.get('root_id'):
                nr = redirect_id(e['root_id'])
                e['root_id'] = nr if (nr in valid_ids) else None

    # ---- recompute metadata + write ----
    total_after = 0
    for letter in letters:
        data = files[letter]
        total_after += len(data['entries'])

    print("=== SPLIT MULTIFORM %s ===" % ("APPLY" if APPLY else "DRY RUN"))
    print("combined entries processed :", stats['combined'])
    print("synonym groups             :", stats['groups'])
    print("new entries created        :", stats['created'])
    print("   of which homographs     :", stats['homograph'])
    print("merged into existing (same meaning):", stats['merged'])
    print("combined dropped (no usable forms) :", stats['dropped'])
    print("dangling refs cleaned      :", dangling_removed)
    print("total entries before       :", len(all_entries))
    print("total entries after        :", total_after)
    print()
    print("sample new entries:")
    shown = 0
    for fletter, lst in sorted(new_by_letter.items()):
        for ne in lst[:2]:
            print("  [%s] %-22s = %-30s syn=%s" % (
                fletter, ne['kln'], ne['eng'][:30], ne['syn_ids'][:3]))
            shown += 1
        if shown > 24:
            break

    if APPLY:
        for letter in letters:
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
        print("\nWROTE %d letter files." % len(letters))
    else:
        print("\n(DRY RUN - no files written. Re-run with --apply to write.)")


if __name__ == "__main__":
    main()
