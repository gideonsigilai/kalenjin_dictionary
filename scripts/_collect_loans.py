import json, glob, os
from collections import Counter

loans = []
for f in sorted(glob.glob('assets/jsons/?.json')):
    data = json.load(open(f, encoding='utf-8'))
    letter = os.path.splitext(os.path.basename(f))[0]
    for e in data['entries']:
        if e.get('is_loan'):
            loans.append({
                'id': e['id'],
                'kln': e['kln'],
                'eng': e.get('eng', ''),
                'dialects': e.get('dialects', []),
                'letter': letter,
                'phon': e.get('phon', ''),
                'pos': e.get('pos', ''),
            })

print(f'Total loanwords: {len(loans)}')
c = Counter(e['letter'] for e in loans)
for letter, count in sorted(c.items()):
    print(f'  {letter.upper()}: {count}')

json.dump(loans, open('scripts/_all_loans_current.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('Saved to scripts/_all_loans_current.json')
