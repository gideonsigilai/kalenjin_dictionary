import json
import os
import string

def audit_dictionaries():
    base_path = os.path.dirname(os.path.abspath(__file__))
    report_lines = []
    report_lines.append("# Dictionary Audit Report\n")
    
    total_files = 0
    total_indexing_errors = 0
    total_missing_entries = 0
    
    # Iterate from a to z
    for char in string.ascii_lowercase:
        filename = f"{char}.json"
        filepath = os.path.join(base_path, filename)
        
        if not os.path.exists(filepath):
            report_lines.append(f"## {filename}\n")
            report_lines.append("- File not found.\n")
            continue
            
        total_files += 1
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            report_lines.append(f"## {filename}\n")
            report_lines.append(f"- **JSON Error**: {e}\n")
            continue
        except Exception as e:
            report_lines.append(f"## {filename}\n")
            report_lines.append(f"- **Error reading file**: {e}\n")
            continue

        file_errors = []
        
        # Check list_words
        list_words = data.get("list_words", [])
        entries = data.get("entries", [])
        
        # Map entries by kln for easy lookup
        # entries might be missing or None
        if entries is None:
            entries = []
            
        entry_map = {e.get("kln", "").lower().strip(): True for e in entries if isinstance(e, dict)}
        
        # 1. Indexing Mismatch
        for i, item in enumerate(list_words):
            if not isinstance(item, dict):
                continue
            
            stored_index = item.get("index")
            word = item.get("word", "UNKNOWN")
            
            if stored_index != i:
                file_errors.append(f"- **Indexing Mismatch**: Word '{word}' at array position {i} has 'index': {stored_index}")
                total_indexing_errors += 1
                
        # 2. Words without an entry
        for item in list_words:
            if not isinstance(item, dict):
                continue
                
            word = item.get("word", "").strip()
            if not word:
                continue
                
            # Check if this word exists in entries
            # Using case-insensitive match just to be safe, though usually strict matching is preferred.
            # But the user asked for "words without an entry".
            if word.lower() not in entry_map:
                file_errors.append(f"- **Missing Entry**: '{word}' is in list_words but not in entries.")
                total_missing_entries += 1

        if file_errors:
            report_lines.append(f"## {filename}\n")
            for err in file_errors:
                report_lines.append(f"{err}\n")
        else:
            # Optionally note clean files, or just skip
            pass

    summary_section = f"""
## Summary
- **Files Scanned**: {total_files}
- **Indexing Mismatches**: {total_indexing_errors}
- **Missing Entries**: {total_missing_entries}

---
"""
    # Insert summary at the top
    report_lines.insert(1, summary_section)
    
    # Write report
    report_path = os.path.join(base_path, "dictionary_audit_report.md")
    with open(report_path, "w", encoding='utf-8') as f:
        f.writelines(report_lines)
        
    print(f"Audit complete. Report written to {report_path}")

if __name__ == "__main__":
    audit_dictionaries()
