# Kale Dictionary API

A fast, read-only REST API for the **Kalenjin language dictionary**, built with [Bun](https://bun.sh) and SQLite (`bun:sqlite`). Zero native-compilation dependencies — everything runs through Bun's built-in runtime.

## Project Structure

```
kalenjin_dic_backend/
├── .github/
│   └── workflows/
│       └── ci.yml               # GitHub Actions CI
├── assets/
│   ├── database_conv/
│   │   ├── kale_dictionary.db   # SQLite database (source of truth)
│   │   ├── create_kale_dictionary.py  # Build DB from JSON letter files
│   │   └── verify_db.py         # Inspect DB tables & sample data
│   ├── jsons/                   # Raw a.json–z.json letter files
│   ├── resources/               # cultural_notes.json, topics.json
│   └── tools/
│       ├── audit_dictionary.py  # Audit JSON files for indexing errors
│       ├── compare_words.py     # Diff index.json vs new_words.json
│       ├── create_index.py      # Flatten all letter files → index.json
│       └── verify_comparison.py # Spot-check comparison output
├── src/
│   ├── app.js                   # Request dispatcher (routing table)
│   ├── db.js                    # SQLite singleton (bun:sqlite)
│   ├── helpers.js               # json(), paginate(), parsePagination()
│   ├── server.js                # Bun.serve() entry point
│   └── routes/
│       ├── words.js             # /api/words, /api/words/:id, /api/words/random
│       ├── search.js            # /api/search
│       ├── topics.js            # /api/topics, /api/topics/:id/words
│       ├── dialects.js          # /api/dialects, /api/dialects/:id/words
│       └── metadata.js          # /api/metadata, /api/metadata/letters
├── tests/
│   ├── helpers.js               # startServer() / stopServer() for tests
│   ├── words.test.js
│   ├── search.test.js
│   ├── topics.test.js
│   ├── dialects.test.js
│   └── metadata.test.js
└── package.json
```

## Prerequisites

- **[Bun](https://bun.sh) ≥ 1.0** — install with `curl -fsSL https://bun.sh/install | bash`

No other dependencies. The database is bundled at `assets/database_conv/kale_dictionary.db`.

## Getting Started

```bash
# Clone
git clone <repo-url>
cd kalenjin_dic_backend

# Run (development — auto-restarts on file change)
bun run dev

# Run (production)
bun run start

# Default port: 3000
# Override: PORT=8080 bun run start
```

## API Reference

All endpoints return `application/json`. All list endpoints are paginated.

### Pagination parameters (all list endpoints)

| Param | Default | Max | Description |
|-------|---------|-----|-------------|
| `page` | `1` | — | Page number |
| `limit` | `20` | `100` | Items per page |

Paginated responses follow this envelope:

```json
{
  "data": [...],
  "pagination": {
    "total": 4200,
    "page": 1,
    "limit": 20,
    "total_pages": 210,
    "has_next": true,
    "has_prev": false
  }
}
```

---

### `GET /api/health`

```json
{ "status": "ok", "timestamp": "2026-04-27T05:00:00.000Z" }
```

---

### `GET /api/words`

List words with optional filters.

| Param | Type | Description |
|-------|------|-------------|
| `letter` | `string` | Filter by starting letter (e.g. `K`) |
| `pos` | `string` | Part of speech (`noun`, `verb`, `adj`, …) |
| `lvl` | `1–5` | Difficulty/frequency level |
| `topic` | `string` | Topic ID (e.g. `topic_animals`) |
| `dialect` | `string` | Dialect name (e.g. `Nandi`) |
| `sort` | `kln\|eng\|lvl\|id` | Sort column (default `kln`) |
| `order` | `asc\|desc` | Sort direction (default `asc`) |

```http
GET /api/words?letter=K&pos=noun&lvl=1&limit=10
```

---

### `GET /api/words/random`

Returns a random word with full details (dialects, synonyms, antonyms, topics, examples).

---

### `GET /api/words/:id`

Returns a single word by its ID with all related data.

```http
GET /api/words/dict_0001_a
```

```json
{
  "id": "dict_0001_a",
  "kln": "...",
  "eng": "...",
  "phon": "...",
  "pos": "noun",
  "lvl": 1,
  "dialects": ["Nandi", "Kipsigis"],
  "synonyms": [{ "id": "...", "kln": "...", "eng": "..." }],
  "antonyms": [],
  "topics": ["topic_nature"],
  "examples": [{ "kln": "...", "eng": "..." }]
}
```

---

### `GET /api/search?q=<term>`

Full-text search across Kalenjin (`kln`) and English (`eng`) fields.

| Param | Description |
|-------|-------------|
| `q` | **Required.** Search term |
| `pos` | Filter by part of speech |
| `lvl` | Filter by level |

```http
GET /api/search?q=water&pos=noun&limit=10
```

---

### `GET /api/topics`

List all topics with word counts.

```json
{
  "data": [
    { "topic_id": "topic_animals", "word_count": 142 }
  ],
  "total": 34
}
```

---

### `GET /api/topics/:topicId/words`

Paginated list of words belonging to a topic.

```http
GET /api/topics/topic_animals/words?page=1&limit=20
```

---

### `GET /api/dialects`

List all dialects with word counts.

```json
{
  "data": [
    { "dialect": "Nandi", "word_count": 1230 }
  ],
  "total": 8
}
```

---

### `GET /api/dialects/:dialect/words`

Paginated list of words for a specific dialect.

```http
GET /api/dialects/Nandi/words?page=1&limit=20
```

---

### `GET /api/metadata`

Database-wide statistics.

```json
{
  "total_words": 4200,
  "total_dialects": 3850,
  "total_synonyms": 410,
  "total_antonyms": 90,
  "total_topics": 1100,
  "total_examples": 830,
  "pos_breakdown": [{ "pos": "noun", "count": 2100 }],
  "level_breakdown": [{ "lvl": 1, "count": 900 }]
}
```

---

### `GET /api/metadata/letters`

Per-letter breakdown comparing source metadata against live DB counts.

```json
{
  "data": [
    { "letter": "a", "total_words": 310, "live_count": 308, "module_id": "...", "version": 1.0 }
  ],
  "total_letters": 24
}
```

---

## Running Tests

All tests use Bun's native test runner and spin up a real in-process HTTP server on a random port.

```bash
bun test
```

The test suite covers 36 tests across 5 files:
- `words.test.js` — list, filter, sort, paginate, get-by-id, random
- `search.test.js` — query validation, results, pagination, filters
- `topics.test.js` — list topics, topic word listing, pagination
- `dialects.test.js` — list dialects, dialect word listing, pagination
- `metadata.test.js` — global stats, per-letter breakdown

## Python Utility Scripts

All scripts resolve paths relative to their own location — they can be run from **any working directory**.

### `assets/database_conv/create_kale_dictionary.py`

Builds `kale_dictionary.db` from the JSON letter files (`a.json`–`z.json`) in the same folder.

```bash
python assets/database_conv/create_kale_dictionary.py
```

### `assets/database_conv/verify_db.py`

Prints table schemas and sample rows from the database.

```bash
python assets/database_conv/verify_db.py
```

### `assets/tools/audit_dictionary.py`

Audits the JSON letter files for indexing mismatches and missing entries. Writes `dictionary_audit_report.md`.

```bash
python assets/tools/audit_dictionary.py
```

### `assets/tools/create_index.py`

Flattens all `a.json`–`z.json` letter files into a single `index.json` word list.

```bash
python assets/tools/create_index.py
```

### `assets/tools/compare_words.py`

Diffs `index.json` vs `new_words.json` and writes `to_be_added.json` with words not yet in the index.

```bash
python assets/tools/compare_words.py
```

### `assets/tools/verify_comparison.py`

Spot-checks the first 10 entries across `new_words.json` and `index.json` for a visual sanity check.

```bash
python assets/tools/verify_comparison.py
```

## CI / GitHub Actions

The `.github/workflows/ci.yml` workflow runs on every push and pull request to `main`:

1. Checks out the repository
2. Installs the latest Bun
3. Validates `kale_dictionary.db` exists at the expected path
4. Runs `bun test`

## Database Schema

| Table | Description |
|-------|-------------|
| `words` | Core entries: `id, kln, eng, phon, pos, lvl, root_id, plural, cult_id` |
| `dialects` | Dialect variants per word |
| `synonyms` | Synonym pairs (`word_id → syn_id`) |
| `antonyms` | Antonym pairs (`word_id → ant_id`) |
| `topics` | Topic tag per word (`word_id → topic_id`) |
| `examples` | Usage examples (`word_id, kln, eng`) |
| `metadata` | Per-letter stats (`letter, total_words, module_id, version`) |

## License

MIT
