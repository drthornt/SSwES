import json
import pathlib

base = pathlib.Path(__file__).resolve().parent.parent / 'eve-online-static-data-jsonl'
for fname in ['typeLists.jsonl', 'typeMaterials.jsonl', 'dogmaAttributes.jsonl']:
    print('---', fname)
    with (base / fname).open('r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if not line.strip():
                continue
            obj = json.loads(line)
            print(obj)
            if i >= 4:
                break
