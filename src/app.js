import { json } from './helpers.js';
import { listWords, randomWord, getWord } from './routes/words.js';
import { searchWords } from './routes/search.js';
import { listTopics, listTopicWords } from './routes/topics.js';
import { listDialects, listDialectWords } from './routes/dialects.js';
import { getMetadata, getLettersMetadata } from './routes/metadata.js';

/**
 * Main request dispatcher — matches URL patterns to handler functions.
 * Returns a Response for every request.
 */
export async function handleRequest(req) {
  const url = new URL(req.url);
  const { pathname } = url;

  // CORS preflight
  if (req.method === 'OPTIONS') {
    return new Response(null, {
      status: 204,
      headers: {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type',
      },
    });
  }

  if (req.method !== 'GET') {
    return json({ error: 'Method not allowed' }, 405);
  }

  try {
    // ── Health ──────────────────────────────────────────────────────────────
    if (pathname === '/api/health') {
      return json({ status: 'ok', timestamp: new Date().toISOString() });
    }

    // ── Search ──────────────────────────────────────────────────────────────
    if (pathname === '/api/search') return searchWords(req);

    // ── Metadata ────────────────────────────────────────────────────────────
    if (pathname === '/api/metadata') return getMetadata(req);
    if (pathname === '/api/metadata/letters') return getLettersMetadata(req);

    // ── Topics ──────────────────────────────────────────────────────────────
    if (pathname === '/api/topics') return listTopics(req);
    {
      const m = pathname.match(/^\/api\/topics\/([^/]+)\/words$/);
      if (m) return listTopicWords(req, decodeURIComponent(m[1]));
    }

    // ── Dialects ────────────────────────────────────────────────────────────
    if (pathname === '/api/dialects') return listDialects(req);
    {
      const m = pathname.match(/^\/api\/dialects\/([^/]+)\/words$/);
      if (m) return listDialectWords(req, decodeURIComponent(m[1]));
    }

    // ── Words ───────────────────────────────────────────────────────────────
    if (pathname === '/api/words') return listWords(req);
    if (pathname === '/api/words/random') return randomWord(req);
    {
      const m = pathname.match(/^\/api\/words\/(.+)$/);
      if (m) return getWord(req, decodeURIComponent(m[1]));
    }

    // ── 404 ─────────────────────────────────────────────────────────────────
    return json({ error: 'Route not found' }, 404);
  } catch (err) {
    console.error(err);
    return json({ error: 'Internal server error', message: err.message }, 500);
  }
}
