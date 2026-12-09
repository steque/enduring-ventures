import json
for f in ['data/industries/ai-services.json','data/industries/energy.json']:
    it=json.load(open(f,encoding='utf-8'))['items'][0]
    print('#'*30, f, it['slug'], it['title'])
    for s in it['sections']:
        if s['h'] in ('行业定义与发展背景','收入与成本结构','90 天初步验证计划','行业竞争格局','主要竞争壁垒'):
            print('--',s['h'])
            print('\n'.join(s['body']) if isinstance(s['body'],list) else s['body'])
    print()
