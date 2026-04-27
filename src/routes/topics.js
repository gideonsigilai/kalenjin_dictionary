import { getDb } from '../db.js';
import { parsePagination, paginate, json, searchParams } from '../helpers.js';

// ---------------------------------------------------------------------------
// GET /api/topics
// ---------------------------------------------------------------------------
export function listTopics(_req) {
  const db = getDb();
  const rows = db
    .prepare(
      `SELECT topic_id, COUNT(DISTINCT word_id) AS word_count
       FROM topics
       GROUP BY topic_id
       ORDER BY topic_id ASC`
    )
    .all();

  return json({ data: rows, total: rows.length });
}

// ---------------------------------------------------------------------------
// GET /api/topics/:topicId/words
// ---------------------------------------------------------------------------
export function listTopicWords(req, topicId) {
  const db = getDb();
  const sp = searchParams(req);
  const { page, limit, offset } = parsePagination(sp);

  const total = db
    .prepare(
      `SELECT COUNT(*) as cnt
       FROM words w
       JOIN topics t ON w.id = t.word_id
       WHERE t.topic_id = ?`
    )
    .get(topicId).cnt;

  const rows = db
    .prepare(
      `SELECT w.id, w.kln, w.eng, w.phon, w.pos, w.lvl, w.plural
       FROM words w
       JOIN topics t ON w.id = t.word_id
       WHERE t.topic_id = ?
       ORDER BY w.kln ASC
       LIMIT ? OFFSET ?`
    )
    .all(topicId, limit, offset);

  return json({ topic: topicId, ...paginate(rows, total, page, limit) });
}
