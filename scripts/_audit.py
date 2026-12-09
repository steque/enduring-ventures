import json, glob, re, os
for f in sorted(glob.glob('data/*/*.json')):
    items=json.load(open(f,encoding='utf-8'))['items']
    print('='*10, f)
    for it in items:
        raw=''.join((s.get('body') if isinstance(s.get('body'),str) else '\n'.join(s.get('body',[]))) for s in it.get('sections',[]))
        n=len(re.findall(r'[\u4e00-\u9fff]', raw))
        print(f"{it['slug']:32s} sec={len(it.get('sections',[])):2d} chars={n:5d} src={len(it.get('sources',[]))}")
