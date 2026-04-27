import { getDb } from '../db';
import { parsePagination, paginate, json, searchParams } from '../helpers';
import type { Database } from 'bun:sqlite';

/**
 * Helper: fetch related rows for a word
 */
function getWordDetails(db: Database, wordId: string) {
  const dialects = db
    .prepare('SELECT dialect FROM dialects WHERE word_id = ?')
    .all(wordId)
    .map((r: any) => r.dialect);

  const synonyms = db
    .prepare(
      `SELECT w.id, w.kln, w.eng
       FROM synonyms s
       JOIN words w ON s.syn_id = w.id
       WHERE s.word_id = ?`
    )
    .all(wordId);

  const antonyms = db
    .prepare(
      `SELECT w.id, w.kln, w.eng
       FROM antonyms a
       JOIN words w ON a.ant_id = w.id
       WHERE a.word_id = ?`
    )
    .all(wordId);

  const topics = db
    .prepare('SELECT topic_id FROM topics WHERE word_id = ?')
    .all(wordId)
    .map((r: any) => r.topic_id);

  const examples = db
    .prepare('SELECT kln, eng FROM examples WHERE word_id = ?')
    .all(wordId);

  return { dialects, synonyms, antonyms, topics, examples };
}

/**
 * GET /api/words — list with pagination + filters
 */
export function listWords(req: Request) {
  const db = getDb();
  const sp = searchParams(req);
  const { page, limit, offset } = parsePagination(sp);

  const letter   = sp.get('letter');
  const pos      = sp.get('pos');
  const lvl      = sp.get('lvl');
  const topic    = sp.get('topic');
  const dialect  = sp.get('dialect');
  const sort     = sp.get('sort');
  const order    = sp.get('order');

  const ALLOWED_SORT = new Set(['kln', 'eng', 'lvl', 'id']);
  const sortCol = ALLOWED_SORT.has(sort!) ? sort : 'kln';
  const sortDir = order === 'desc' ? 'DESC' : 'ASC';

  const conditions: string[] = [];
  const params: any[] = [];

  if (letter) {
    conditions.push('w.kln LIKE ?');
    params.push(`${letter.toUpperCase()}%`);
  }
  if (pos) {
    conditions.push('w.pos = ?');
    params.push(pos.toLowerCase());
  }
  if (lvl) {
    const lvlNum = parseInt(lvl, 10);
    if (lvlNum >= 1 && lvlNum <= 5) {
      conditions.push('w.lvl = ?');
      params.push(lvlNum);
    }
  }

  let topicJoin = '';
  if (topic) {
    topicJoin = 'JOIN topics t ON w.id = t.word_id';
    conditions.push('t.topic_id = ?');
    params.push(topic);
  }

  let dialectJoin = '';
  if (dialect) {
    dialectJoin = 'JOIN dialects d ON w.id = d.word_id';
    conditions.push('d.dialect = ?');
    params.push(dialect);
  }

  const where = conditions.length ? `WHERE ${conditions.join(' AND ')}` : '';
  const baseQuery = `FROM words w ${topicJoin} ${dialectJoin} ${where}`;

  const total = (db
    .prepare(`SELECT COUNT(DISTINCT w.id) as cnt ${baseQuery}`)
    .get(...params) as any).cnt;

  const rows = db
    .prepare(
      `SELECT DISTINCT w.id, w.kln, w.eng, w.phon, w.pos, w.lvl, w.plural, w.root_id, w.cult_id
       ${baseQuery}
       ORDER BY w.${sortCol} ${sortDir}
       LIMIT ? OFFSET ?`
    )
    .all(...params, limit, offset);

  return json(paginate(rows, total, page, limit));
}

/**
 * GET /api/words/random
 */
export function randomWord(_req: Request) {
  const db = getDb();
  const word = db
    .prepare('SELECT id, kln, eng, phon, pos, lvl, plural FROM words ORDER BY RANDOM() LIMIT 1')
    .get() as any;

  if (!word) return json({ error: 'No words found' }, 404);

  return json({ ...word, ...getWordDetails(db, word.id) });
}

/**
 * GET /api/words/:id
 */
export function getWord(req: Request, id: string) {
  const db = getDb();
  const word = db.prepare('SELECT * FROM words WHERE id = ?').get(id) as any;

  if (!word) return json({ error: 'Word not found' }, 404);

  return json({ ...word, ...getWordDetails(db, word.id) });
}
