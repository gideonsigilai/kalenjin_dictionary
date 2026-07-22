export const meta = {
  name: 'variant-merge',
  description: 'Merge Kalenjin dialectal variant pairs (B/P, G/K, J/Ch, D/T) into single entries with other_spellings attribute',
  phases: [
    { title: 'Review', detail: '3 Haiku agents review variant groups and produce merge instructions' },
  ],
};

const MERGE_SCHEMA = {
  type: 'object',
  properties: {
    merges: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          primary_id: { type: 'string', description: 'ID of the entry to KEEP as the main entry' },
          variant_ids: { type: 'array', items: { type: 'string' }, description: 'IDs of entries to DELETE (variants)' },
          other_spellings: { type: 'array', items: { type: 'string' }, description: 'The kln spellings of the deleted variants to add to primary entry' },
          merged_eng: { type: 'string', description: 'Best combined English gloss for the primary' },
          merged_dialects: { type: 'array', items: { type: 'string' }, description: 'Union of all dialects across all variants' },
          confirmed: { type: 'boolean', description: 'true = confirmed same word; false = skip this pair (different meanings)' },
          skip_reason: { type: 'string', description: 'If confirmed=false, explain why' },
        },
        required: ['primary_id', 'variant_ids', 'other_spellings', 'merged_eng', 'merged_dialects', 'confirmed'],
      },
    },
  },
  required: ['merges'],
};

const DICT_PATH = 'D:\\\\MyProjects\\\\kalenjin_dic_backend\\\\assets\\\\jsons';

// The 31 variant groups split into 3 batches
const BATCHES = [
  {
    name: 'batch1',
    groups: [
      {norm:'al', ids:['dict_bal','dict_pal']},
      {norm:'anan', ids:['dict_banan','dict_panan']},
      {norm:'ar', ids:['dict_bar','dict_par']},
      {norm:'arak', ids:['dict_barak','dict_parak']},
      {norm:'ek', ids:['dict_bek','dict_pek']},
      {norm:'el', ids:['dict_bel','dict_pel']},
      {norm:'enda', ids:['dict_benda','dict_penda']},
      {norm:'etut', ids:['dict_betut','dict_petut']},
      {norm:'ik', ids:['dict_bik','dict_pik']},
      {norm:'ir', ids:['dict_bir','dict_pir']},
      {norm:'it', ids:['dict_bit','dict_pit']},
    ],
  },
  {
    name: 'batch2',
    groups: [
      {norm:'oiyot', ids:['dict_boiyot','dict_poiyot']},
      {norm:'ol', ids:['dict_bol','dict_pol']},
      {norm:'or', ids:['dict_bor','dict_por']},
      {norm:'oriot', ids:['dict_boriot','dict_poriot']},
      {norm:'ot', ids:['dict_bot','dict_pot']},
      {norm:'uch', ids:['dict_buch','dict_puch']},
      {norm:'unyot', ids:['dict_bunyot','dict_punyot']},
      {norm:'wa', ids:['dict_bwa','dict_pwa']},
      {norm:'uruk', ids:['dict_buruk','dict_puruk']},
      {norm:'an', ids:['dict_ban','dict_pan']},
      {norm:'unu', ids:['dict_bunu','dict_punu']},
    ],
  },
  {
    name: 'batch3',
    groups: [
      {norm:'aka', ids:['dict_baka','dict_paka']},
      {norm:'oriet', ids:['dict_boriet','dict_poriet']},
      {norm:'amongo', ids:['dict_bamongo','dict_pamongo']},
      {norm:'hwan', ids:['dict_chwan','dict_gwan','dict_kwan']},
      {norm:'umatatu', ids:['dict_chumatatu','dict_jumatatu']},
      {norm:'aa', ids:['dict_gaa','dict_kaa']},
      {norm:'ari', ids:['dict_gari','dict_kari']},
      {norm:'ei', ids:['dict_gei','dict_kei']},
      {norm:'ogo', ids:['dict_gogo','dict_kogo']},
    ],
  },
];

phase('Review');

const results = await parallel(BATCHES.map(batch => () =>
  agent(
    `You are reviewing Kalenjin dialectal variant pairs for a KALENJIN dictionary.

Your task: For each group of entries, decide whether they represent the SAME word in different
dialects, or DIFFERENT words that just happen to sound similar. If the same word, produce merge
instructions. If different, skip.

Dictionary path: ${DICT_PATH}

Read each entry's full data from its letter file. The entries are grouped by their normalised
initial consonant (B/P, G/K, J/Ch alternations in Kalenjin dialects).

## Kalenjin Dialect Alternations (these are REGULAR, SYSTEMATIC sound changes)
- Nandi dialect:    B-initial  ←→  Kipsigis/General: P-initial   (e.g. Bek/Pek = water)
- Nandi dialect:    G-initial  ←→  Kipsigis/General: K-initial   (e.g. Gaa/Kaa = home)
- Some dialects:    J-initial  ←→  other dialects:   Ch-initial  (e.g. Jumatatu/Chumatatu)
- Some dialects:    Gw-initial ←→  other dialects:   Kw-initial

When two entries have these alternating initials AND similar/overlapping English glosses,
they are ALMOST CERTAINLY the same word. Confirm and merge.

## Merge Rules — which entry becomes PRIMARY:
1. If one entry has dialects: ["General"] or ["Kipsigis"], it is PRIMARY.
   If the other has dialects: ["Nandi"], it is the VARIANT.
2. If dialecting is unclear: the P-initial form is PRIMARY over B-initial (P = General standard).
   The K-initial is PRIMARY over G-initial. The Ch-initial is PRIMARY over J-initial.
3. If one entry has better content (more examples, fuller gloss, phonetic spelling), prefer it.
4. If they have empty dialects [], check which letter file they're in:
   - B file entry = usually Nandi form = VARIANT
   - P file entry = usually General form = PRIMARY

## SKIP (set confirmed=false) if:
- The English glosses describe clearly different things (not just paraphrase of same concept)
- They are proper names vs common nouns
- Bamongo ("respectful address by son to his father") vs Pamongo ("father-in-law") → SKIP
  (these have genuinely different meanings, just similar sound)

## For confirmed merges, produce:
- primary_id: the entry to KEEP
- variant_ids: entries to DELETE
- other_spellings: the KLN spellings of deleted entries (e.g. ["Bek"] if deleting dict_bek)
- merged_eng: best combined English gloss (use the more complete one, remove "(variant)"/"(dialect)" notes)
- merged_dialects: union of all dialects (e.g. if primary=["Kipsigis"], variant=["Nandi"] → ["Kipsigis","Nandi"])

## Groups to review for batch ${batch.name}:
${batch.groups.map(g => `- norm="${g.norm}": ${g.ids.join(', ')}`).join('\\n')}

Read each entry's full data (id, kln, eng, phon, pos, dialects, syn_ids, ex) from the files.
For each group, produce one merge object. Return ALL groups — either as a confirmed merge or a skip.`,
    { label: `variant-${batch.name}`, phase: 'Review', schema: MERGE_SCHEMA, model: 'claude-haiku-4-5-20251001' }
  )
));

const allMerges = results.filter(Boolean).flatMap(r => r.merges);
const confirmed = allMerges.filter(m => m.confirmed);
const skipped = allMerges.filter(m => !m.confirmed);

log(`Variant review: ${confirmed.length} merges confirmed, ${skipped.length} skipped`);
return { merges: confirmed, skipped };
