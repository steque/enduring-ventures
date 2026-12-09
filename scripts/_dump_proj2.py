import json, glob
out=[]
for f in sorted(glob.glob('data/projects/*.json')):
    for it in json.load(open(f,encoding='utf-8'))['items']:
        out.append('### '+it['slug']+' | '+it['title'])
        out.append('capital='+str(it.get('capital'))+' | stage='+str(it.get('stage')))
        for s in it['sections']:
            if s['h'] in ('启动资金估算','盈利模型'):
                out.append('-- '+s['h'])
                out.append('\n'.join(s['body']) if isinstance(s['body'],list) else str(s['body']))
        out.append('')
open('scripts/_projects_dump.txt','w',encoding='utf-8').write('\n'.join(out))
print('ok')
