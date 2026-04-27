import { getDb } from '../db';
import { json } from '../helpers';

/**
 * GET /api/metadata
 */
export function getMetadata(_req: Request) {
  const db = getDb();

  const total_words    = (db.prepare('SELECT COUNT(*) as cnt FROM words').get() as any).cnt;
  const total_dialects = (db.prepare('SELECT COUNT(*) as cnt FROM dialects').get() as any).cnt;
  const total_synonyms = (db.prepare('SELECT COUNT(*) as cnt FROM synonyms').get() as any).cnt;
  const total_antonyms = (db.prepare('SELECT COUNT(*) as cnt FROM antonyms').get() as any).cnt;
  const total_topics   = (db.prepare('SELECT COUNT(*) as cnt FROM topics').get() as any).cnt;
  const total_examples = (db.prepare('SELECT COUNT(*) as cnt FROM examples').get() as any).cnt;

  const pos_breakdown = db
    .prepare(
      `SELECT pos, COUNT(*) as count
       FROM words
       GROUP BY pos
       ORDER BY count DESC`
    )
    .all();

  const level_breakdown = db
    .prepare(
      `SELECT lvl, COUNT(*) as count
       FROM words
       GROUP BY lvl
       ORDER BY lvl ASC`
    )
    .all();

  return json({
    total_words,
    total_dialects,
    total_synonyms,
    total_antonyms,
    total_topics,
    total_examples,
    pos_breakdown,
    level_breakdown,
  });
}

/**
 * GET /api/metadata/letters
 */
export function getLettersMetadata(_req: Request) {
  const db = getDb();

  const rows = db
    .prepare(
      `SELECT letter, total_words, module_id, version
       FROM metadata
       ORDER BY letter ASC`
    )
    .all() as any[];

  const liveCounts = db
    .prepare(
      `SELECT LOWER(SUBSTR(kln,1,1)) as letter, COUNT(*) as live_count
       FROM words
       WHERE kln IS NOT NULL AND kln != ''
       GROUP BY letter`
    )
    .all() as any[];

  const liveMap = Object.fromEntries(liveCounts.map((r) => [r.letter, r.live_count]));

  const data = rows.map((r) => ({ ...r, live_count: liveMap[r.letter] ?? 0 }));

  return json({ data, total_letters: data.length });
}
