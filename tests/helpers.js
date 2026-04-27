import { handleRequest } from '../src/app.js';

let server;

export function startServer() {
  server = Bun.serve({ port: 0, fetch: handleRequest });
  return `http://localhost:${server.port}`;
}

export function stopServer() {
  server?.stop(true);
}
