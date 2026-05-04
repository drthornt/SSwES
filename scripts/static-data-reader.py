import json, pathlib
base = pathlib.Path('eve-online-static-data-jsonl')
for name in ['types.jsonl', 'groups.jsonl', 'categories.jsonl', '_sde.jsonl', 'mapSolarSystems.jsonl']:
    path = base / name
    print('---', name)
    with path.open('r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except Exception as e:
                print('PARSE ERROR', e)
                break
            print(json.dumps(obj, indent=2)[:800])
            break