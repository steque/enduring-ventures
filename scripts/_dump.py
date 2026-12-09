import json, glob
for f in sorted(glob.glob('data/industries/*.json')):
    it=json.load(open(f,encoding='utf-8'))['items'][0]
    print('#'*20, it['slug'], it['title'])
    for i,s in enumerate(it['sections'],1):
        print(i, s['h'])
    print('---FACTS---')
    print(it.get('facts'))
    print('---SOURCES---')
    for s in it.get('sources',[]): print(s)
    print()
