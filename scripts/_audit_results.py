"""
Load agent judgments, find missing entries, apply overrides, produce final remove list.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUTPUT_FILE = r'C:\Users\Gidi\AppData\Local\Temp\claude\D--MyProjects-kalenjin-dic-backend\00aca1bd-5ced-4d4c-ad9e-345240ab2127\tasks\w3nmiq1i6.output'

output = json.load(open(OUTPUT_FILE, encoding='utf-8'))
result = output['result']

all_loans = json.load(open(os.path.join(ROOT, 'scripts', '_all_loans_current.json'), encoding='utf-8'))
all_ids = {e['id'] for e in all_loans}
id_map = {e['id']: e for e in all_loans}

judged = {d['id']: d for d in result['all']}
missing = all_ids - set(judged.keys())

print(f"All loanwords  : {len(all_ids)}")
print(f"Judged         : {len(judged)}")
print(f"Missing        : {len(missing)}")

if missing:
    print("\nMissing entries (will default to KEEP):")
    for mid in sorted(missing):
        e = id_map[mid]
        print(f"  {mid:30} {e['kln']:20} = {e['eng']}")

# ── Override logic ─────────────────────────────────────────────────────────────

# FORCE KEEP — agent got these wrong
force_keep = {
    'dict_paka',          # PRIMARY for cat after variant merge (has other_spellings: ["Baka"])
    'dict_kipingereza',   # "Kip-" is Kalenjin language nominalizer — Kipingereza = "the English language"
    'dict_kipkiswahili',  # "Kip-" is Kalenjin language nominalizer — this is genuine Kalenjin vocabulary
    'dict_mwalimu',       # Teacher — deeply embedded in Kenyan/Kalenjin education life
    'dict_ziwa',          # Lake — Lake Baringo is central to Kalenjin territory; important geographic term
    'dict_nasumnyaanik',  # Looks like native Kalenjin (-anik suffix); not Swahili, wrongly flagged as loan
    'dict_meset',         # "Mesa" + Kalenjin -et suffix = phonological adaptation; keep
}

# FORCE REMOVE — agent kept things it should not have (not used in our list above,
# but leaving hook here for any manual additions)
force_remove = set()

# Build final sets
agent_remove = {d['id'] for d in result['remove']}
final_remove = (agent_remove - force_keep) | (force_remove & all_ids)

# Missing entries default to KEEP
final_keep = (all_ids - final_remove)

print(f"\nAgent remove   : {len(agent_remove)}")
print(f"Force-kept     : {len(agent_remove & force_keep)} (overriding agent remove)")
print(f"Final REMOVE   : {len(final_remove)}")
print(f"Final KEEP     : {len(final_keep)}")

print("\n=== FINAL REMOVE LIST ===")
for eid in sorted(final_remove, key=lambda x: id_map[x]['kln'].lower()):
    e = id_map[eid]
    reason = judged.get(eid, {}).get('reason', 'agent decision')
    print(f"  {eid:30} {e['kln']:20} = {e['eng']}")

out = {'remove': sorted(final_remove), 'keep': sorted(final_keep)}
json.dump(out, open(os.path.join(ROOT, 'scripts', '_loan_audit3.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print(f"\nSaved to scripts/_loan_audit3.json")
