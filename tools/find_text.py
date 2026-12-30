from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
records=json.loads((root/'work/source/records.json').read_text('utf8'))
q=' '.join(sys.argv[1:]).casefold()
for r in records:
    if r['id']==q or q in (r.get('en') or '').casefold() or q in r['jp']:
        print(json.dumps(r,ensure_ascii=False))
