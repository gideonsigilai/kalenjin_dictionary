# Kale Dictionary Database - Developer Guide

## Overview
This guide provides everything you need to build an app using the `kale_dictionary.db` SQLite database containing Kalenjin-English dictionary data.

## Database Statistics
- **Total Words**: 3,437
- **Dialects**: 6,252 entries
- **Synonyms**: 5,525 relationships
- **Antonyms**: 360 relationships
- **Topics**: 1,915 associations
- **Examples**: 9,840 usage examples
- **Coverage**: A-Z (26 letters)

## Database Schema

### 1. `words` Table (Main Table)
Primary table containing all dictionary words.

| Column | Type | Description |
|--------|------|-------------|
| id | TEXT | Primary key (e.g., "dict_achamin") |
| kln | TEXT | Kalenjin word |
| eng | TEXT | English translation |
| phon | TEXT | Phonetic pronunciation (e.g., "A-cha-min") |
| pos | TEXT | Part of speech (verb, noun, adjective, etc.) |
| lvl | INTEGER | Difficulty level (1-5) |
| root_id | TEXT | Reference to root word ID |
| plural | TEXT | Plural form (if applicable) |
| cult_id | TEXT | Cultural note reference |

**Example Query:**
```sql
SELECT kln, eng, phon FROM words WHERE lvl = 1 LIMIT 10;
```

### 2. `dialects` Table
Stores dialect variations for each word.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| word_id | TEXT | Foreign key to words.id |
| dialect | TEXT | Dialect name (e.g., "General", "Nandi") |

**Example Query:**
```sql
SELECT w.kln, w.eng, d.dialect 
FROM words w 
JOIN dialects d ON w.id = d.word_id 
WHERE w.kln = 'Achamin';
```

### 3. `synonyms` Table
Links words with similar meanings.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| word_id | TEXT | Foreign key to words.id |
| syn_id | TEXT | ID of synonym word |

**Example Query:**
```sql
SELECT w1.kln AS word, w1.eng, w2.kln AS synonym, w2.eng AS syn_meaning
FROM synonyms s
JOIN words w1 ON s.word_id = w1.id
JOIN words w2 ON s.syn_id = w2.id
WHERE w1.kln = 'Abak';
```

### 4. `antonyms` Table
Links words with opposite meanings.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| word_id | TEXT | Foreign key to words.id |
| ant_id | TEXT | ID of antonym word |

**Example Query:**
```sql
SELECT w1.kln AS word, w2.kln AS antonym
FROM antonyms a
JOIN words w1 ON a.word_id = w1.id
JOIN words w2 ON a.ant_id = w2.id;
```

### 5. `topics` Table
Categorizes words by topic.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| word_id | TEXT | Foreign key to words.id |
| topic_id | TEXT | Topic identifier (e.g., "topic_food", "topic_family") |

**Example Query:**
```sql
SELECT w.kln, w.eng, t.topic_id
FROM words w
JOIN topics t ON w.id = t.word_id
WHERE t.topic_id = 'topic_food';
```

### 6. `examples` Table
Usage examples for each word.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| word_id | TEXT | Foreign key to words.id |
| kln | TEXT | Example sentence in Kalenjin |
| eng | TEXT | English translation of example |

**Example Query:**
```sql
SELECT w.kln, w.eng, e.kln AS example_kln, e.eng AS example_eng
FROM words w
JOIN examples e ON w.id = e.word_id
WHERE w.kln = 'Am';
```

### 7. `metadata` Table
Stores module information per letter.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Auto-increment primary key |
| module_id | TEXT | Module identifier |
| version | REAL | Version number |
| total_words | INTEGER | Word count for this letter |
| letter | TEXT | Letter (a-z) |

## Common Use Cases & Queries

### 1. Search for a Word
```sql
SELECT * FROM words WHERE kln LIKE '%search_term%' OR eng LIKE '%search_term%';
```

### 2. Get Word with All Details
```sql
SELECT 
    w.*,
    GROUP_CONCAT(DISTINCT d.dialect) as dialects,
    GROUP_CONCAT(DISTINCT t.topic_id) as topics
FROM words w
LEFT JOIN dialects d ON w.id = d.word_id
LEFT JOIN topics t ON w.id = t.word_id
WHERE w.id = 'dict_achamin'
GROUP BY w.id;
```

### 3. Get Words by Part of Speech
```sql
SELECT kln, eng, phon FROM words WHERE pos = 'verb' LIMIT 20;
```

### 4. Get Words by Difficulty Level
```sql
SELECT kln, eng FROM words WHERE lvl = 1 ORDER BY kln;
```

### 5. Get Words by Topic
```sql
SELECT DISTINCT w.kln, w.eng, w.phon
FROM words w
JOIN topics t ON w.id = t.word_id
WHERE t.topic_id = 'topic_family'
ORDER BY w.kln;
```

### 6. Get Random Word of the Day
```sql
SELECT kln, eng, phon FROM words ORDER BY RANDOM() LIMIT 1;
```

### 7. Full Text Search with Examples
```sql
SELECT w.kln, w.eng, e.kln as example, e.eng as example_eng
FROM words w
LEFT JOIN examples e ON w.id = e.word_id
WHERE w.eng LIKE '%love%' OR e.eng LIKE '%love%';
```

## App Development Requirements

### Technology Stack Options

#### Option 1: Mobile App (React Native / Flutter)
**Requirements:**
- SQLite library (e.g., `react-native-sqlite-storage` or `sqflite`)
- Bundle `kale_dictionary.db` in app assets
- Offline-first capability

#### Option 2: Web App (React / Vue / Angular)
**Requirements:**
- Backend: Node.js + SQLite3 or Python + SQLite3
- Frontend: Modern JS framework
- API endpoints for database queries

#### Option 3: Desktop App (Electron / Tauri)
**Requirements:**
- SQLite library for desktop
- Bundle database with installer
- Cross-platform support

#### Option 4: Android Native (Kotlin/Java)
**Requirements:**
- Android SQLite API
- Place database in `assets` folder
- Copy to app's database directory on first run

#### Option 5: iOS Native (Swift)
**Requirements:**
- SQLite3 framework
- Bundle database in app bundle
- Copy to documents directory

### Essential Features to Implement

1. **Search Functionality**
   - Search by Kalenjin word
   - Search by English translation
   - Fuzzy search support
   - Filter by part of speech, level, topic

2. **Word Details View**
   - Display all word attributes
   - Show examples
   - List synonyms and antonyms
   - Display dialect variations

3. **Browse Features**
   - Alphabetical listing
   - Browse by topic
   - Browse by difficulty level
   - Browse by part of speech

4. **Learning Features**
   - Flashcards
   - Quiz mode
   - Word of the day
   - Favorites/bookmarks
   - Progress tracking

5. **Additional Features**
   - Audio pronunciation (requires separate audio files)
   - Offline support
   - Dark mode
   - Share words
   - Export/import user data

## Sample Code Snippets

### Python (Flask API)
```python
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('kale_dictionary.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/search')
def search():
    query = request.args.get('q', '')
    conn = get_db()
    cursor = conn.cursor()
    
    results = cursor.execute('''
        SELECT id, kln, eng, phon, pos 
        FROM words 
        WHERE kln LIKE ? OR eng LIKE ?
        LIMIT 50
    ''', (f'%{query}%', f'%{query}%')).fetchall()
    
    return jsonify([dict(row) for row in results])

@app.route('/api/word/<word_id>')
def get_word(word_id):
    conn = get_db()
    cursor = conn.cursor()
    
    word = cursor.execute('SELECT * FROM words WHERE id = ?', (word_id,)).fetchone()
    examples = cursor.execute('SELECT kln, eng FROM examples WHERE word_id = ?', (word_id,)).fetchall()
    
    return jsonify({
        'word': dict(word),
        'examples': [dict(ex) for ex in examples]
    })
```

### JavaScript (Node.js)
```javascript
const sqlite3 = require('sqlite3').verbose();
const db = new sqlite3.Database('kale_dictionary.db');

// Search words
function searchWords(query, callback) {
    const sql = `
        SELECT id, kln, eng, phon, pos 
        FROM words 
        WHERE kln LIKE ? OR eng LIKE ?
        LIMIT 50
    `;
    db.all(sql, [`%${query}%`, `%${query}%`], callback);
}

// Get word details
function getWordDetails(wordId, callback) {
    const sql = `
        SELECT w.*, 
               GROUP_CONCAT(DISTINCT e.kln || '|' || e.eng) as examples
        FROM words w
        LEFT JOIN examples e ON w.id = e.word_id
        WHERE w.id = ?
        GROUP BY w.id
    `;
    db.get(sql, [wordId], callback);
}
```

### Kotlin (Android)
```kotlin
class DictionaryDatabase(context: Context) : SQLiteOpenHelper(context, "kale_dictionary.db", null, 1) {
    
    fun searchWords(query: String): List<Word> {
        val words = mutableListOf<Word>()
        val db = readableDatabase
        val cursor = db.rawQuery(
            "SELECT * FROM words WHERE kln LIKE ? OR eng LIKE ? LIMIT 50",
            arrayOf("%$query%", "%$query%")
        )
        
        while (cursor.moveToNext()) {
            words.add(Word(
                id = cursor.getString(0),
                kln = cursor.getString(1),
                eng = cursor.getString(2),
                phon = cursor.getString(3),
                pos = cursor.getString(4)
            ))
        }
        cursor.close()
        return words
    }
}
```

## Performance Tips

1. **Indexing**: Create indexes for frequently searched columns
```sql
CREATE INDEX idx_words_kln ON words(kln);
CREATE INDEX idx_words_eng ON words(eng);
CREATE INDEX idx_topics_topic_id ON topics(topic_id);
```

2. **Full-Text Search**: For better search performance
```sql
CREATE VIRTUAL TABLE words_fts USING fts5(kln, eng, content='words');
```

3. **Caching**: Cache frequently accessed data in memory

4. **Pagination**: Use LIMIT and OFFSET for large result sets

## Testing Queries

Use the included `verify_db.py` script or SQLite browser tools:
- DB Browser for SQLite (GUI)
- SQLite CLI
- Online SQLite viewers

## Resources Needed

1. **Database File**: `kale_dictionary.db` (included)
2. **Audio Files**: Optional pronunciation audio (not included)
3. **Icons/Images**: App icons, topic icons
4. **Cultural Notes**: Additional content for `cult_id` references
5. **Topic Descriptions**: Descriptions for topic IDs

## License & Attribution

Ensure you have proper rights to use this dictionary data in your app. Add appropriate attribution in your app's about section.

## Support & Updates

To update the database:
1. Modify source JSON files (a.json - z.json)
2. Run `python create_kale_dictionary.py`
3. Replace database in your app
4. Increment version number

---

**Created**: March 2026  
**Database Version**: 2.1  
**Total Entries**: 3,437 words
