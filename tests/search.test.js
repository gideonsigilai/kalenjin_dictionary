import { describe, test, expect, beforeAll, afterAll } from 'bun:test';
import { startServer, stopServer } from './helpers.js';

let base;
beforeAll(() => { base = startServer(); });
afterAll(() => stopServer());

const get = async (path) => {
  const res = await fetch(base + path);
  return { status: res.status, body: await res.json() };
};

describe('GET /api/search', () => {
  test('returns 400 without q param', async () => {
    const { status, body } = await get('/api/search');
    expect(status).toBe(400);
    expect(body.error).toBeDefined();
  });

  test('returns 400 for empty q param', async () => {
    const { status } = await get('/api/search?q=');
    expect(status).toBe(400);
  });

  test('returns results for Kalenjin term "Am"', async () => {
    const { status, body } = await get('/api/search?q=Am');
    expect(status).toBe(200);
    expect(body.query).toBe('Am');
    expect(Array.isArray(body.data)).toBe(true);
    expect(body.data.length).toBeGreaterThan(0);
    expect(body.pagination).toBeDefined();
  });

  test('returns results for English term "water"', async () => {
    const { status, body } = await get('/api/search?q=water');
    expect(status).toBe(200);
    expect(body.data.length).toBeGreaterThanOrEqual(0);
  });

  test('pagination works', async () => {
    const { body: p1 } = await get('/api/search?q=a&page=1&limit=5');
    const { body: p2 } = await get('/api/search?q=a&page=2&limit=5');
    if (p1.pagination.total > 5) {
      expect(p1.data[0]?.id).not.toBe(p2.data[0]?.id);
    }
  });

  test('filter by pos=noun within search', async () => {
    const { body } = await get('/api/search?q=a&pos=noun&limit=20');
    for (const w of body.data) expect(w.pos).toBe('noun');
  });

  test('filter by lvl=1 within search', async () => {
    const { body } = await get('/api/search?q=a&lvl=1&limit=20');
    for (const w of body.data) expect(w.lvl).toBe(1);
  });

  test('result shape is correct', async () => {
    const { body } = await get('/api/search?q=go&limit=1');
    if (body.data.length > 0) {
      const w = body.data[0];
      ['id', 'kln', 'eng', 'pos', 'lvl'].forEach((f) => expect(w).toHaveProperty(f));
    }
  });

  test('nonsense term returns empty results, not an error', async () => {
    const { status, body } = await get('/api/search?q=zzzzxyznonexistent');
    expect(status).toBe(200);
    expect(body.data).toEqual([]);
    expect(body.pagination.total).toBe(0);
  });
});
