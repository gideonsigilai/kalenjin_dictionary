import { json, html } from './helpers';
import { listWords, randomWord, getWord } from './routes/words';
import { searchWords } from './routes/search';
import { listTopics, listTopicWords } from './routes/topics';
import { listDialects, listDialectWords } from './routes/dialects';
import { getMetadata, getLettersMetadata } from './routes/metadata';
import { renderHomePage } from './views/index';

/**
 * Main request dispatcher — matches URL patterns to handler functions.
 * Returns a Response for every request.
 */
export async function handleRequest(req: Request): Promise<Response> {
  const url = new URL(req.url);
  const { pathname } = url;

  // CORS preflight
  if (req.method === 'OPTIONS') {
    return new Response(null, {
      status: 204,
      headers: {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type',
      },
    });
  }

  try {
    // ── UI Home ─────────────────────────────────────────────────────────────
    if (pathname === '/') {
      return html(renderHomePage());
    }

    if (req.method !== 'GET') {
      return json({ error: 'Method not allowed' }, 405);
    }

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
  } catch (err: any) {
    console.error(err);
    return json({ error: 'Internal server error', message: err.message }, 500);
  }
}
