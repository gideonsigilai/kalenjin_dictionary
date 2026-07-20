import sqlite3
import json
import os

# Always resolve paths relative to this script's location
_BASE = os.path.dirname(os.path.abspath(__file__))

# Create database connection
conn = sqlite3.connect(os.path.join(_BASE, 'kale_dictionary.db'))
cursor = conn.cursor()

# Create tables for Kalenjin dictionary structure
cursor.execute('''
CREATE TABLE IF NOT EXISTS words (
    id TEXT PRIMARY KEY,
    kln TEXT NOT NULL,
    eng TEXT NOT NULL,
    phon TEXT,
    pos TEXT,
    lvl INTEGER,
    root_id TEXT,
    plural TEXT,
    cult_id TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS dialects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id TEXT,
    dialect TEXT,
    FOREIGN KEY (word_id) REFERENCES words(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS synonyms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id TEXT,
    syn_id TEXT,
    FOREIGN KEY (word_id) REFERENCES words(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS antonyms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id TEXT,
    ant_id TEXT,
    FOREIGN KEY (word_id) REFERENCES words(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id TEXT,
    topic_id TEXT,
    FOREIGN KEY (word_id) REFERENCES words(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS examples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id TEXT,
    kln TEXT,
    eng TEXT,
    FOREIGN KEY (word_id) REFERENCES words(id)
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module_id TEXT,
    version REAL,
    total_words INTEGER,
    letter TEXT
)
''')

# Process all JSON files from a.json to z.json
for letter in 'abcdefghijklmnopqrstuvwxyz':
    json_file = os.path.join(_BASE, f'{letter}.json')

    if not os.path.exists(json_file):
        print(f"Skipping {os.path.basename(json_file)} - file not found")
        continue

    print(f"Processing {os.path.basename(json_file)}...")

    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Insert metadata
    if 'module_id' in data:
        cursor.execute('INSERT INTO metadata (module_id, version, total_words, letter) VALUES (?, ?, ?, ?)',
                      (data.get('module_id'), data.get('version'), data.get('total_words'), letter))
    
    # Process entries
    entries = data.get('entries', [])
    
    for entry in entries:
        word_id = entry.get('id')
        if not word_id:
            continue
        
        # Insert word
        cursor.execute('''INSERT OR IGNORE INTO words 
                         (id, kln, eng, phon, pos, lvl, root_id, plural, cult_id) 
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (word_id, entry.get('kln'), entry.get('eng'), entry.get('phon'),
                       entry.get('pos'), entry.get('lvl'), entry.get('root_id'),
                       entry.get('plural'), entry.get('cult_id')))
        
        # Insert dialects
        if 'dialects' in entry:
            for dialect in entry['dialects']:
                cursor.execute('INSERT INTO dialects (word_id, dialect) VALUES (?, ?)',
                             (word_id, dialect))
        
        # Insert synonyms
        if 'syn_ids' in entry:
            for syn_id in entry['syn_ids']:
                cursor.execute('INSERT INTO synonyms (word_id, syn_id) VALUES (?, ?)',
                             (word_id, syn_id))
        
        # Insert antonyms
        if 'ant_ids' in entry:
            for ant_id in entry['ant_ids']:
                cursor.execute('INSERT INTO antonyms (word_id, ant_id) VALUES (?, ?)',
                             (word_id, ant_id))
        
        # Insert topics
        if 'topic_ids' in entry:
            for topic_id in entry['topic_ids']:
                cursor.execute('INSERT INTO topics (word_id, topic_id) VALUES (?, ?)',
                             (word_id, topic_id))
        
        # Insert examples
        if 'ex' in entry:
            for example in entry['ex']:
                cursor.execute('INSERT INTO examples (word_id, kln, eng) VALUES (?, ?, ?)',
                             (word_id, example.get('kln'), example.get('eng')))

# Commit and close
conn.commit()

# Print statistics
print("\n=== Database Statistics ===")
print(f"Total words: {cursor.execute('SELECT COUNT(*) FROM words').fetchone()[0]}")
print(f"Total dialects: {cursor.execute('SELECT COUNT(*) FROM dialects').fetchone()[0]}")
print(f"Total synonyms: {cursor.execute('SELECT COUNT(*) FROM synonyms').fetchone()[0]}")
print(f"Total antonyms: {cursor.execute('SELECT COUNT(*) FROM antonyms').fetchone()[0]}")
print(f"Total topics: {cursor.execute('SELECT COUNT(*) FROM topics').fetchone()[0]}")
print(f"Total examples: {cursor.execute('SELECT COUNT(*) FROM examples').fetchone()[0]}")
print(f"Total metadata entries: {cursor.execute('SELECT COUNT(*) FROM metadata').fetchone()[0]}")

conn.close()
print("\nDatabase 'kale_dictionary.db' created successfully!")
