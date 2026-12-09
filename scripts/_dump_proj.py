import json, glob
for f in sorted(glob.glob('data/projects/*.json')):
    for it in json.load(open(f,encoding='utf-8'))['items']:
        print('#'*30, it['slug'], it['title'])
        print('capital:', it.get('capital'), '| stage:', it.get('stage'), '| cash:', it.get('cashflow'))
        for s in it['sections']:
            if s['h'] in ('启动资金估算','主要收入来源','成本结构','盈利模型'):
                print('--',s['h'])
                print('\n'.join(s['body']) if isinstance(s['body'],list) else s['body'])
        print('SOURCES:', [x['title'] for x in it.get('sources',[])])
        print()
