import json, glob
for f in sorted(glob.glob('data/industries/*.json')):
    it=json.load(open(f,encoding='utf-8'))['items'][0]
    print('#'*25, it['slug'])
    print('summary:', it['summary'])
    print('compare:', it.get('compare'))
    print('facts:', it.get('facts'))
    for s in it['sections']:
        if s['h'] in ('收入与成本结构','政策与监管环境','90 天初步验证计划'):
            print('--',s['h'])
            print('\n'.join(s['body']) if isinstance(s['body'],list) else s['body'])
    print()
