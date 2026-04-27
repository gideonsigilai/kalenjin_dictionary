import { describe, test, expect, beforeAll, afterAll } from 'bun:test';
import { startServer, stopServer } from './helpers.js';

let base;
beforeAll(() => { base = startServer(); });
afterAll(() => stopServer());

const get = async (path) => {
  const res = await fetch(base + path);
  return { status: res.status, body: await res.json() };
};

// ── Health ──────────────────────────────────────────────────────────────────

describe('Health', () => {
  test('GET /api/health returns 200 ok', async () => {
    const { status, body } = await get('/api/health');
    expect(status).toBe(200);
    expect(body.status).toBe('ok');
    expect(body.timestamp).toBeDefined();
  });
});

// ── GET /api/words ───────────────────────────────────────────────────────────

describe('GET /api/words', () => {
  test('returns default page of words', async () => {
    const { status, body } = await get('/api/words');
    expect(status).toBe(200);
    expect(Array.isArray(body.data)).toBe(true);
    expect(body.data.length).toBeGreaterThan(0);
    expect(body.pagination.page).toBe(1);
    expect(body.pagination.limit).toBe(20);
  });

  test('page=2 returns different results than page=1', async () => {
    const { body: p1 } = await get('/api/words?page=1&limit=5');
    const { body: p2 } = await get('/api/words?page=2&limit=5');
    expect(p1.data[0]?.id).not.toBe(p2.data[0]?.id);
  });

  test('limit is capped at 100', async () => {
    const { body } = await get('/api/words?limit=9999');
    expect(body.pagination.limit).toBe(100);
  });

  test('filter by letter=K returns only K words', async () => {
    const { body } = await get('/api/words?letter=K&limit=50');
    expect(body.data.length).toBeGreaterThan(0);
    for (const w of body.data) {
      expect(w.kln.toUpperCase().startsWith('K')).toBe(true);
    }
  });

  test('filter by pos=verb', async () => {
    const { body } = await get('/api/words?pos=verb&limit=20');
    expect(body.data.length).toBeGreaterThan(0);
    for (const w of body.data) expect(w.pos).toBe('verb');
  });

  test('filter by lvl=1', async () => {
    const { body } = await get('/api/words?lvl=1&limit=20');
    expect(body.data.length).toBeGreaterThan(0);
    for (const w of body.data) expect(w.lvl).toBe(1);
  });

  test('filter by dialect=Nandi', async () => {
    const { body } = await get('/api/words?dialect=Nandi&limit=10');
    expect(body.data.length).toBeGreaterThan(0);
  });

  test('sort by lvl desc orders correctly', async () => {
    const { body } = await get('/api/words?sort=lvl&order=desc&limit=5');
    const levels = body.data.map((w) => w.lvl);
    for (let i = 1; i < levels.length; i++) {
      expect(levels[i]).toBeLessThanOrEqual(levels[i - 1]);
    }
  });

  test('combined filters: letter + pos + lvl', async () => {
    const { status } = await get('/api/words?letter=A&pos=noun&lvl=1&limit=20');
    expect(status).toBe(200);
  });

  test('response shape has all expected fields', async () => {
    const { body } = await get('/api/words?limit=1');
    const word = body.data[0];
    expect(word).toHaveProperty('id');
    expect(word).toHaveProperty('kln');
    expect(word).toHaveProperty('eng');
    expect(word).toHaveProperty('phon');
    expect(word).toHaveProperty('pos');
    expect(word).toHaveProperty('lvl');
  });

  test('pagination metadata is correct', async () => {
    const { body } = await get('/api/words?page=1&limit=10');
    const { pagination: p } = body;
    expect(p.total).toBeGreaterThan(0);
    expect(p.total_pages).toBe(Math.ceil(p.total / 10));
    expect(p.has_prev).toBe(false);
    if (p.total > 10) expect(p.has_next).toBe(true);
  });
});

// ── GET /api/words/:id ────────────────────────────────────────────────────────

describe('GET /api/words/:id', () => {
  test('returns full details for known id', async () => {
    const { body: list } = await get('/api/words?limit=1');
    const wordId = list.data[0]?.id;
    expect(wordId).toBeDefined();

    const { status, body } = await get(`/api/words/${wordId}`);
    expect(status).toBe(200);
    expect(body.id).toBe(wordId);
    expect(Array.isArray(body.dialects)).toBe(true);
    expect(Array.isArray(body.synonyms)).toBe(true);
    expect(Array.isArray(body.antonyms)).toBe(true);
    expect(Array.isArray(body.topics)).toBe(true);
    expect(Array.isArray(body.examples)).toBe(true);
  });

  test('returns 404 for non-existent id', async () => {
    const { status, body } = await get('/api/words/dict_nonexistent_xyz');
    expect(status).toBe(404);
    expect(body.error).toBeDefined();
  });
});

// ── GET /api/words/random ─────────────────────────────────────────────────────

describe('GET /api/words/random', () => {
  test('returns a word with all detail arrays', async () => {
    const { status, body } = await get('/api/words/random');
    expect(status).toBe(200);
    expect(body.id).toBeDefined();
    expect(body.kln).toBeDefined();
    expect(Array.isArray(body.examples)).toBe(true);
  });

  test('consecutive calls return different words (statistical)', async () => {
    const calls = await Promise.all(Array.from({ length: 5 }, () => get('/api/words/random')));
    const ids = new Set(calls.map((c) => c.body.id));
    expect(ids.size).toBeGreaterThan(1);
  });
});
