import json, glob, re
pat=re.compile(r'(?<=[\u4e00-\u9fff])[ \t]+(?=[\u4e00-\u9fff])')
changed=0
def clean(x):
    global changed
    if isinstance(x,str):
        y=pat.sub('',x)
        y=re.sub(r'[ \t]{2,}',' ',y)
        if y!=x: changed+=1
        return y
    if isinstance(x,list): return [clean(i) for i in x]
    if isinstance(x,dict): return {k:clean(v) for k,v in x.items()}
    return x
for f in glob.glob('data/*/*.json'):
    d=json.load(open(f,encoding='utf-8'))
    n=clean(d)
    open(f,'w',encoding='utf-8',newline='\n').write(json.dumps(n,ensure_ascii=False,indent=2)+'\n')
print('changed strings:',changed)
