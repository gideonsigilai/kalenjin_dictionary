import { describe, test, expect, beforeAll, afterAll } from 'bun:test';
import { startServer, stopServer } from './helpers.js';

let base;
beforeAll(() => { base = startServer(); });
afterAll(() => stopServer());

const get = async (path) => {
  const res = await fetch(base + path);
  return { status: res.status, body: await res.json() };
};

describe('GET /api/topics', () => {
  test('returns list of topics with word counts', async () => {
    const { status, body } = await get('/api/topics');
    expect(status).toBe(200);
    expect(Array.isArray(body.data)).toBe(true);
    expect(body.data.length).toBeGreaterThan(0);
    expect(body.total).toBeGreaterThan(0);
  });

  test('each topic has topic_id and word_count', async () => {
    const { body } = await get('/api/topics');
    for (const t of body.data) {
      expect(t).toHaveProperty('topic_id');
      expect(t).toHaveProperty('word_count');
      expect(typeof t.word_count).toBe('number');
    }
  });

  test('topic_ids use topic_ prefix', async () => {
    const { body } = await get('/api/topics');
    for (const t of body.data) {
      expect(t.topic_id.startsWith('topic_')).toBe(true);
    }
  });
});

describe('GET /api/topics/:topicId/words', () => {
  let firstTopicId;

  beforeAll(async () => {
    const { body } = await get('/api/topics');
    firstTopicId = body.data[0]?.topic_id;
  });

  test('returns paginated words for a valid topic', async () => {
    const { status, body } = await get(`/api/topics/${firstTopicId}/words`);
    expect(status).toBe(200);
    expect(body.topic).toBe(firstTopicId);
    expect(Array.isArray(body.data)).toBe(true);
    expect(body.pagination).toBeDefined();
  });

  test('pagination works for topic words', async () => {
    const { body: p1 } = await get(`/api/topics/${firstTopicId}/words?page=1&limit=3`);
    const { body: p2 } = await get(`/api/topics/${firstTopicId}/words?page=2&limit=3`);
    if (p1.pagination.total > 3) {
      expect(p1.data[0]?.id).not.toBe(p2.data[0]?.id);
    }
  });

  test('unknown topic returns empty data (not 404)', async () => {
    const { status, body } = await get('/api/topics/topic_doesnotexist/words');
    expect(status).toBe(200);
    expect(body.data).toEqual([]);
    expect(body.pagination.total).toBe(0);
  });

  test('each word has id, kln, eng fields', async () => {
    const { body } = await get(`/api/topics/${firstTopicId}/words?limit=5`);
    for (const w of body.data) {
      ['id', 'kln', 'eng'].forEach((f) => expect(w).toHaveProperty(f));
    }
  });
});
