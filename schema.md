# Kalenjin Dictionary — Canonical Entry Schema

This document is the single source of truth for the entry format used in `assets/jsons/<letter>.json`.

---

## File Structure

Each letter file is a JSON object:

```json
{
  "module_id": "kalenjin_dict_a",
  "version": 2.3,
  "total_words": 312,
  "entries": [ <Entry>, <Entry>, ... ]
}
```

`total_words` must equal `entries.length`. `version` increments by 0.1 on each write.

---

## Entry Schema

Keys **must appear in this exact order**:

| # | Key | Type | Required | Description |
|---|-----|------|----------|-------------|
| 1 | `id` | string | ✅ | Unique entry ID. Format: `"dict_"` + lowercase-alphanumeric of `kln`. Homographs get `_2`, `_3` suffix. |
| 2 | `kln` | string | ✅ | The Kalenjin headword. First letter capitalised. Diacritics preserved (ā ē ō ng' ch). Single form only — no dot-joined multi-forms. |
| 3 | `eng` | string | ✅ | English gloss. Concise and direct — **no** "A term meaning…", "Refers to…", "Denotes…" wrappers. |
| 4 | `phon` | string | ✅ | Syllable-hyphenated pronunciation, e.g. `"A-cha-min"`. Use the `kln` form itself if phonetic breakdown is unavailable. |
| 5 | `pos` | string | ✅ | Part of speech. One of: `noun` `verb` `adjective` `adverb` `pronoun` `preposition` `conjunction` `interjection` `numeral` `particle` `phrase` `greeting` `prefix` `article` `interrogative` `determiner` |
| 6 | `lvl` | integer | ✅ | Difficulty level: `1` = basic/everyday, `2` = intermediate, `3` = advanced/rare. Clamped to 1–3. |
| 7 | `root_id` | string\|null | ✅ | ID of the root/stem entry this word derives from, or `null`. |
| 8 | `is_loan` | boolean | ⚠️ | **Only present when `true`**. Omit this key entirely for native Kalenjin words. Set to `true` for loanwords from Swahili, English, Arabic, or other languages. |
| 9 | `dialects` | string[] | ✅ | Array of dialects where this form is attested. Values: `"General"` `"Nandi"` `"Kipsigis"` `"Tugen"` `"Keiyo"` `"Marakwet"` `"Sabaot"` `"Pokot"`. Use `["General"]` for pan-dialectal words. |
| 10 | `plural` | string\|null | ✅ | Plural form of the headword, or `null` if not applicable (verbs, particles, etc.). |
| 11 | `syn_ids` | string[] | ✅ | IDs of synonym entries. Also used for **dialectal variant forms** (e.g. a Nandi `g-` form linked to its Kipsigis `k-` equivalent). Always bidirectional — if A lists B, B must list A. |
| 12 | `ant_ids` | string[] | ✅ | IDs of antonym entries. Bidirectional. |
| 13 | `topic_ids` | string[] | ✅ | Topic category IDs from `assets/resources/topics.json`. At least one required. Use `"topic_general"` as fallback. |
| 14 | `cult_id` | string\|null | ✅ | ID of a related cultural note from `assets/resources/cultural_notes.json`, or `null`. |
| 15 | `ex` | object[] | ✅ | Usage examples. Each object: `{"kln": "...", "eng": "..."}`. Empty array `[]` is valid. |
| 16 | `needs_review` | string\|null | — | **Editorial flag only — omit when null/resolved.** Set to a short string explaining what needs checking (e.g. `"uncertain loanword status"`, `"gloss may be dialect-specific"`, `"example sentence grammatically dubious"`). Remove this key once resolved. |

---

## Dialect Phonological Notes

Kalenjin dialects show systematic consonant alternations. These are **not errors** — they are valid dialectal variants of the same root. When two entries are variants, link them via `syn_ids` and label each with its specific dialect:

| Nandi | Kipsigis / General | Example |
|-------|--------------------|---------|
| `B-` | `P-` | *Bek* (Nandi) = *Pek* (General) = "water" |
| `G-` | `K-` | *Gaa* (Nandi) = *Kaa* (General) |
| `J-` | `Ch-` | *Jep-* (Nandi) = *Chep-* (General) = female prefix |

When both forms exist as entries, set `dialects` to the specific dialect for each, and cross-link via `syn_ids`.

---

## Loanword Identification

Set `is_loan: true` when the word is borrowed from another language and has not been fully nativised. Common sources:

| Source | Examples |
|--------|---------|
| **Swahili** | Shule (school), Hospitali (hospital), Soko (market) |
| **English** | Kaa (car), Kompyuta (computer), Fomu (form) |
| **Arabic** (via Swahili) | Kitabu (book), Wakati (time) |

Native Kalenjin words **omit** the `is_loan` key entirely (do not set it to `false`).

---

## Canonical Example Entry

```json
{
    "id": "dict_achamin",
    "kln": "Achamin",
    "eng": "To feel pain; to ache",
    "phon": "A-cha-min",
    "pos": "verb",
    "lvl": 1,
    "root_id": null,
    "dialects": ["General"],
    "plural": null,
    "syn_ids": ["dict_name"],
    "ant_ids": [],
    "topic_ids": ["topic_health", "topic_body"],
    "cult_id": null,
    "ex": [
        {
            "kln": "Achaminye ne ketwet.",
            "eng": "My wrist aches."
        }
    ]
}
```

Note: `is_loan` is absent (native word). `needs_review` is absent (entry is clean).

---

## Entry with `needs_review` flag

```json
{
    "id": "dict_kirwok",
    "kln": "Kirwok",
    "eng": "Ritual purity; state of being spiritually clean",
    "phon": "Kir-wok",
    "pos": "noun",
    "lvl": 3,
    "root_id": null,
    "dialects": ["Nandi", "Kipsigis"],
    "plural": null,
    "syn_ids": [],
    "ant_ids": [],
    "topic_ids": ["topic_culture", "topic_rituals"],
    "cult_id": "cult_rituals",
    "ex": [],
    "needs_review": "gloss is approximate — confirm precise ritual meaning with a Nandi elder"
}
```

---

## Entry with `is_loan`

```json
{
    "id": "dict_hospitali",
    "kln": "Hospitali",
    "eng": "Hospital",
    "phon": "Hos-pi-ta-li",
    "pos": "noun",
    "lvl": 1,
    "root_id": null,
    "is_loan": true,
    "dialects": ["General"],
    "plural": null,
    "syn_ids": [],
    "ant_ids": [],
    "topic_ids": ["topic_health"],
    "cult_id": null,
    "ex": []
}
```

---

## Key Constraints

- `id` values are globally unique across all letter files.
- Every `syn_id`, `ant_id`, `root_id`, and `cult_id` must resolve to an existing entry / note (no dangling refs).
- `is_loan` must be **omitted** (not set to `false`) for native words.
- `needs_review` must be **omitted** (not set to `null`) once an entry is clean.
- `kln` must not contain `.` characters (no multi-form headwords).
- Each entry belongs in the file for its first Latin letter (`kln[0].lower()`).

---

## ID Convention

```
id = "dict_" + re.sub(r'[^a-z0-9]', '', kln.lower())
```

Homograph disambiguation:
- First entry: `dict_leb`
- Second (different meaning): `dict_leb_2`
- Third: `dict_leb_3`

---

*Last updated: 2026-07-22. Total entries at time of writing: 7,265.*
