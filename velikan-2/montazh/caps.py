import json,re
w=[dict(t=x['text'],a=x['start'],b=x['end']) for x in json.load(open('golos/ref_stt.json'))['words'] if x['type']=='word']
o=[]
for x in w:
    t=re.sub(r'[«»„“".,!?:;—–…]','',x['t']).strip()
    if t=='50': t='пятьдесят'
    if t=='100': t='сто'
    if t.lower()=='тоже' and 42<x['a']<44: t='кто же'
    if not t: continue
    o.append([t,x['a'],x['b']])
g=[];i=0
while i<len(o):
    t,a,b=o[i]
    while i+1<len(o) and len(t.split()[-1])<=2 and len(t)<=5 and o[i+1][1]-o[i][1]<.6 and len(t)+len(o[i+1][0])<=13: i+=1; t+=' '+o[i][0]; b=o[i][2]
    g.append([t.upper(),a,b]); i+=1
for i,x in enumerate(g): x[2]=min(g[i+1][1] if i+1<len(g) else x[2]+.5,x[2]+.35)
json.dump(g,open('caps.json','w'),ensure_ascii=False); print(len(g),[x[0] for x in g][:60],max(len(x[0]) for x in g))
