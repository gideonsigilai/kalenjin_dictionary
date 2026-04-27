import json
import os

_BASE = os.path.dirname(os.path.abspath(__file__))

# Load new_words.json
with open(os.path.join(_BASE, 'new_words.json'), 'r', encoding='utf-8') as f:
    new_words_data = json.load(f)

# Load index.json
with open(os.path.join(_BASE, 'index.json'), 'r', encoding='utf-8') as f:
    index_data = json.load(f)

print("First 10 words from new_words.json:")
for i, entry in enumerate(new_words_data[:10]):
    print(f"{i+1}. {entry.get('_kale_word', '')} - {entry.get('_en_word', '')}")

print("\n" + "="*50)
print("First 10 words from index.json:")
for i, entry in enumerate(index_data[:10]):
    print(f"{i+1}. {entry.get('word', '')} - {entry.get('eng', '')}")

# Check if some sample words from new_words exist in index
print("\n" + "="*50)
print("Checking if sample words from new_words exist in index:")
index_words_lower = {entry.get('word', '').strip().lower() for entry in index_data}

for entry in new_words_data[:5]:
    kale_word = entry.get('_kale_word', '').strip()
    exists = kale_word.lower() in index_words_lower
    print(f"{kale_word}: {'EXISTS' if exists else 'NEW'}")
