import { Database } from 'bun:sqlite';
import { resolve, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const DB_PATH = resolve(__dirname, '../assets/database_conv/kale_dictionary.db');

let _db: Database | null = null;

export function getDb(): Database {
  if (!_db) {
    _db = new Database(DB_PATH, { readonly: true });
    // Only read-compatible pragmas on a readonly connection
    _db.run('PRAGMA cache_size = -32000'); // 32 MB page cache (read-only pragma)
  }
  return _db;
}
