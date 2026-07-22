#!/usr/bin/env python3
"""Apply deterministic fixes to all needs_review entries."""
import json, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_DIR = os.path.join(ROOT, "assets", "jsons")

# Load all files
files = {}
by_id = {}
for f in sorted(glob.glob(os.path.join(JSON_DIR, "?.json"))):
    letter = os.path.splitext(os.path.basename(f))[0]
    data = json.load(open(f, encoding="utf-8"))
    files[letter] = data
    for e in data["entries"]:
        by_id[e["id"]] = e

KEY_ORDER = ["id","kln","eng","phon","pos","lvl","root_id","is_loan",
             "dialects","plural","syn_ids","ant_ids","topic_ids","cult_id","ex","needs_review"]

def apply(eid, **kwargs):
    e = by_id.get(eid)
    if not e:
        print(f"  SKIP unknown: {eid}"); return
    for k, v in kwargs.items():
        if v is None and k in e:
            del e[k]
        elif v is not None:
            e[k] = v
    # Reorder keys
    ordered = {k: e[k] for k in KEY_ORDER if k in e}
    for k in e:
        if k not in ordered:
            ordered[k] = e[k]
    e.clear(); e.update(ordered)
    print(f"  FIXED {eid}: {kwargs}")

print("=== Applying needs_review fixes ===\n")

# ── POS: Y-words marked noun but have verb glosses ─────────────────────────
for eid in ["dict_yn","dict_yaangta","dict_yabaay","dict_yku","dict_ytyt",
            "dict_yum_1","dict_yooych","dict_yoob","dict_yon"]:
    apply(eid, pos="verb", needs_review=None)

# ── Typos & gloss wrappers ──────────────────────────────────────────────────
apply("dict_olany",  eng="To climb (plural form)", needs_review=None)
apply("dict_rirei",  eng="To cry; crying",          needs_review=None)
apply("dict_ropta",  eng="Rain",                    needs_review=None)
apply("dict_uut",    pos="verb", eng="To make animal sounds; to moo, wail or bleat", needs_review=None)
apply("dict_unak",   pos="noun", eng="Excessive bleeding; haemorrhage", needs_review=None)

# ── Loanword corrections ────────────────────────────────────────────────────
# Choo = native Kalenjin "to come" — is_loan was wrongly removed flag; just clear flag
apply("dict_choo",   needs_review=None)

# Guniet = native Kalenjin form; no is_loan
e = by_id.get("dict_guniet")
if e: e.pop("is_loan", None)
apply("dict_guniet", needs_review=None)

# Gunia comes from Swahili 'gunia' (gunny sack) — confirmed loanword
apply("dict_gunia",  is_loan=True, eng="Gunny sack; sack (loanword from Swahili)", needs_review=None)

# Waget = native Kalenjin lunar month — remove is_loan
e = by_id.get("dict_waget")
if e: e.pop("is_loan", None)
apply("dict_waget",  needs_review=None)

# Habari = Swahili loanword (from Arabic); keep is_loan:true, fix to noun only
apply("dict_habari", eng="News", pos="noun", needs_review=None)

# V* words — all confirmed Swahili loanwords (is_loan:true already set)
# vile/vuka/vumilia/vuna/vunja: pos is already verb, just clear flags
apply("dict_vile",    pos="adverb", eng="How; in what way", needs_review=None)
apply("dict_vuka",    pos="verb",   needs_review=None)
apply("dict_vumilia", pos="verb",   needs_review=None)
apply("dict_vuna",    pos="verb",   needs_review=None)
apply("dict_vunja",   pos="verb",   needs_review=None)

# ── Write back all files ────────────────────────────────────────────────────
for letter, data in sorted(files.items()):
    data["total_words"] = len(data["entries"])
    try:
        data["version"] = round(float(data.get("version", 1.0)) + 0.1, 1)
    except Exception:
        data["version"] = 2.1
    path = os.path.join(JSON_DIR, letter + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=4)
        fh.write("\n")

# Remaining flagged (sent to Haiku agent)
remaining = ["dict_gongoroit", "dict_iletneya", "dict_subay", "dict_suub"]
print(f"\nRemaining for Haiku review: {remaining}")
print("Done.")
