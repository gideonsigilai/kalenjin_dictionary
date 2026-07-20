import { handleRequest } from './app';

const PORT = parseInt(process.env.PORT ?? '4242', 10);

const server = Bun.serve({
  port: PORT,
  fetch: handleRequest,
});

console.log(`Kale Dictionary API running on http://localhost:${server.port}`);
console.log(`  UI:       http://localhost:${server.port}/`);
console.log(`  Health:   GET /api/health`);
console.log(`  Words:    GET /api/words`);
console.log(`  Search:   GET /api/search?q=<term>`);
console.log(`  Topics:   GET /api/topics`);
console.log(`  Dialects: GET /api/dialects`);
console.log(`  Metadata: GET /api/metadata`);
