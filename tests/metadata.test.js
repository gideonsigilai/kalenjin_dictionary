import { describe, test, expect, beforeAll, afterAll } from 'bun:test';
import { startServer, stopServer } from './helpers.js';

let base;
beforeAll(() => { base = startServer(); });
afterAll(() => stopServer());

const get = async (path) => {
  const res = await fetch(base + path);
  return { status: res.status, body: await res.json() };
};

describe('GET /api/metadata', () => {
  test('returns all expected top-level stats', async () => {
    const { status, body } = await get('/api/metadata');
    expect(status).toBe(200);
    ['total_words', 'total_dialects', 'total_synonyms', 'total_antonyms',
     'total_topics', 'total_examples'].forEach((k) => {
      expect(body[k]).toBeGreaterThan(0);
    });
  });

  test('pos_breakdown is a non-empty array with pos/count', async () => {
    const { body } = await get('/api/metadata');
    expect(Array.isArray(body.pos_breakdown)).toBe(true);
    expect(body.pos_breakdown.length).toBeGreaterThan(0);
    for (const e of body.pos_breakdown) {
      expect(e).toHaveProperty('pos');
      expect(e).toHaveProperty('count');
    }
  });

  test('level_breakdown includes level 1', async () => {
    const { body } = await get('/api/metadata');
    const levels = body.level_breakdown.map((e) => e.lvl);
    expect(levels).toContain(1);
  });

  test('total_words is in expected range (3000–10000)', async () => {
    const { body } = await get('/api/metadata');
    expect(body.total_words).toBeGreaterThan(3000);
    expect(body.total_words).toBeLessThan(10000);
  });
});

describe('GET /api/metadata/letters', () => {
  test('returns per-letter breakdown', async () => {
    const { status, body } = await get('/api/metadata/letters');
    expect(status).toBe(200);
    expect(Array.isArray(body.data)).toBe(true);
    expect(body.total_letters).toBeGreaterThan(0);
  });

  test('each entry has letter, total_words, live_count', async () => {
    const { body } = await get('/api/metadata/letters');
    for (const e of body.data) {
      ['letter', 'total_words', 'live_count'].forEach((f) => expect(e).toHaveProperty(f));
    }
  });

  test('covers at least 20 letters', async () => {
    const { body } = await get('/api/metadata/letters');
    expect(body.total_letters).toBeGreaterThanOrEqual(20);
  });
});
