import json
import os
import string

_BASE = os.path.dirname(os.path.abspath(__file__))

# Initialize the result list
all_words = []

# Process each letter file from a to z
for letter in string.ascii_lowercase:
    filename = os.path.join(_BASE, f"{letter}.json")
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)

            # Extract list_words from each file
            if 'list_words' in data:
                for word_entry in data['list_words']:
                    # Create the output format
                    output_entry = {
                        "word": word_entry.get("word", ""),
                        "eng": word_entry.get("eng", ""),
                        "is_loan": word_entry.get("is_loan", False)
                    }

                    all_words.append(output_entry)

        print(f"Processed {os.path.basename(filename)}: {len(data.get('list_words', []))} words")
    except FileNotFoundError:
        print(f"Warning: {os.path.basename(filename)} not found")
    except Exception as e:
        print(f"Error processing {os.path.basename(filename)}: {e}")

# Write to index.json
with open(os.path.join(_BASE, 'index.json'), 'w', encoding='utf-8') as f:
    json.dump(all_words, f, ensure_ascii=False, indent=2)

print(f"\nTotal words in index.json: {len(all_words)}")
