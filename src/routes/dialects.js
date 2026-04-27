import { getDb } from '../db.js';
import { parsePagination, paginate, json, searchParams } from '../helpers.js';

// ---------------------------------------------------------------------------
// GET /api/dialects
// ---------------------------------------------------------------------------
export function listDialects(_req) {
  const db = getDb();
  const rows = db
    .prepare(
      `SELECT dialect, COUNT(DISTINCT word_id) AS word_count
       FROM dialects
       GROUP BY dialect
       ORDER BY dialect ASC`
    )
    .all();

  return json({ data: rows, total: rows.length });
}

// ---------------------------------------------------------------------------
// GET /api/dialects/:dialect/words
// ---------------------------------------------------------------------------
export function listDialectWords(req, dialect) {
  const db = getDb();
  const sp = searchParams(req);
  const { page, limit, offset } = parsePagination(sp);

  const total = db
    .prepare(
      `SELECT COUNT(*) as cnt
       FROM words w
       JOIN dialects d ON w.id = d.word_id
       WHERE d.dialect = ?`
    )
    .get(dialect).cnt;

  const rows = db
    .prepare(
      `SELECT w.id, w.kln, w.eng, w.phon, w.pos, w.lvl, w.plural
       FROM words w
       JOIN dialects d ON w.id = d.word_id
       WHERE d.dialect = ?
       ORDER BY w.kln ASC
       LIMIT ? OFFSET ?`
    )
    .all(dialect, limit, offset);

  return json({ dialect, ...paginate(rows, total, page, limit) });
}
