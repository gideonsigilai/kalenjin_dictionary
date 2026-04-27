import { describe, test, expect, beforeAll, afterAll } from 'bun:test';
import { startServer, stopServer } from './helpers.js';

let base;
beforeAll(() => { base = startServer(); });
afterAll(() => stopServer());

const get = async (path) => {
  const res = await fetch(base + path);
  return { status: res.status, body: await res.json() };
};

describe('GET /api/dialects', () => {
  test('returns list of dialects with word counts', async () => {
    const { status, body } = await get('/api/dialects');
    expect(status).toBe(200);
    expect(Array.isArray(body.data)).toBe(true);
    expect(body.data.length).toBeGreaterThan(0);
    expect(body.total).toBeGreaterThan(0);
  });

  test('each dialect has dialect and word_count', async () => {
    const { body } = await get('/api/dialects');
    for (const d of body.data) {
      expect(d).toHaveProperty('dialect');
      expect(d).toHaveProperty('word_count');
      expect(typeof d.dialect).toBe('string');
      expect(typeof d.word_count).toBe('number');
    }
  });

  test('Nandi dialect is present', async () => {
    const { body } = await get('/api/dialects');
    const nandi = body.data.find((d) => d.dialect === 'Nandi');
    expect(nandi).toBeDefined();
    expect(nandi.word_count).toBeGreaterThan(0);
  });
});

describe('GET /api/dialects/:dialect/words', () => {
  test('returns paginated words for Nandi', async () => {
    const { status, body } = await get('/api/dialects/Nandi/words');
    expect(status).toBe(200);
    expect(body.dialect).toBe('Nandi');
    expect(Array.isArray(body.data)).toBe(true);
    expect(body.data.length).toBeGreaterThan(0);
    expect(body.pagination).toBeDefined();
  });

  test('pagination works', async () => {
    const { body: p1 } = await get('/api/dialects/Nandi/words?page=1&limit=5');
    const { body: p2 } = await get('/api/dialects/Nandi/words?page=2&limit=5');
    if (p1.pagination.total > 5) {
      expect(p1.data[0]?.id).not.toBe(p2.data[0]?.id);
    }
  });

  test('unknown dialect returns empty data (not 404)', async () => {
    const { status, body } = await get('/api/dialects/UnknownDialect/words');
    expect(status).toBe(200);
    expect(body.data).toEqual([]);
    expect(body.pagination.total).toBe(0);
  });

  test('each word has id, kln, eng', async () => {
    const { body } = await get('/api/dialects/Nandi/words?limit=3');
    for (const w of body.data) {
      ['id', 'kln', 'eng'].forEach((f) => expect(w).toHaveProperty(f));
    }
  });
});
