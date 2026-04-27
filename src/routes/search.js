import { getDb } from '../db.js';
import { parsePagination, paginate, json, searchParams } from '../helpers.js';

// ---------------------------------------------------------------------------
// GET /api/search?q=<term>&page&limit&pos&lvl
// ---------------------------------------------------------------------------
export function searchWords(req) {
  const db = getDb();
  const sp = searchParams(req);
  const q = (sp.get('q') ?? '').trim();

  if (!q) return json({ error: 'Query parameter "q" is required' }, 400);

  const { page, limit, offset } = parsePagination(sp);
  const term = `%${q}%`;

  const conditions = ['(w.kln LIKE ? OR w.eng LIKE ?)'];
  const params = [term, term];

  const pos = sp.get('pos');
  const lvl = sp.get('lvl');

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

  const where = `WHERE ${conditions.join(' AND ')}`;

  const total = db
    .prepare(`SELECT COUNT(*) as cnt FROM words w ${where}`)
    .get(...params).cnt;

  const rows = db
    .prepare(
      `SELECT w.id, w.kln, w.eng, w.phon, w.pos, w.lvl, w.plural
       FROM words w
       ${where}
       ORDER BY w.kln ASC
       LIMIT ? OFFSET ?`
    )
    .all(...params, limit, offset);

  return json({ query: q, ...paginate(rows, total, page, limit) });
}
