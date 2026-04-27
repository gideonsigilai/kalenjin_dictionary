import sqlite3
import os

_BASE = os.path.dirname(os.path.abspath(__file__))
conn = sqlite3.connect(os.path.join(_BASE, 'kale_dictionary.db'))
cursor = conn.cursor()

# Show table structure
print("=== Database Tables ===")
tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
for table in tables:
    print(f"\n{table[0]}:")
    columns = cursor.execute(f"PRAGMA table_info({table[0]})").fetchall()
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")

# Sample data
print("\n\n=== Sample Words ===")
words = cursor.execute("SELECT id, kln, eng, phon, pos FROM words LIMIT 5").fetchall()
for word in words:
    print(f"{word[0]}: {word[1]} = {word[2]} [{word[3]}] ({word[4]})")

print("\n\n=== Sample Examples ===")
examples = cursor.execute("""
    SELECT w.kln, w.eng, e.kln, e.eng 
    FROM examples e 
    JOIN words w ON e.word_id = w.id 
    LIMIT 3
""").fetchall()
for ex in examples:
    print(f"Word: {ex[0]} ({ex[1]})")
    print(f"  Example: {ex[2]} = {ex[3]}\n")

conn.close()
