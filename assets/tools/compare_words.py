import json
import os

_BASE = os.path.dirname(os.path.abspath(__file__))

# Load index.json
with open(os.path.join(_BASE, 'index.json'), 'r', encoding='utf-8') as f:
    index_data = json.load(f)

# Load new_words.json
with open(os.path.join(_BASE, 'new_words.json'), 'r', encoding='utf-8') as f:
    new_words_data = json.load(f)

# Create a set of existing words (normalized to lowercase for comparison)
existing_words = set()
for entry in index_data:
    word = entry.get('word', '').strip().lower()
    if word:
        existing_words.add(word)

print(f"Total words in index.json: {len(existing_words)}")
print(f"Total words in new_words.json: {len(new_words_data)}")

# Find new words that don't exist in index
to_be_added = []
for entry in new_words_data:
    kale_word = entry.get('_kale_word', '').strip()
    kale_word_lower = kale_word.lower()
    
    if kale_word_lower and kale_word_lower not in existing_words:
        to_be_added.append(entry)

print(f"New words to be added: {len(to_be_added)}")

# Write to to_be_added.json
with open(os.path.join(_BASE, 'to_be_added.json'), 'w', encoding='utf-8') as f:
    json.dump(to_be_added, f, ensure_ascii=False, indent=2)

print(f"\nCreated to_be_added.json with {len(to_be_added)} new words")
