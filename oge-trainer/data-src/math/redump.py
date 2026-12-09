import json,sys,re,collections,os,glob; sys.path.insert(0,'.')
from mml import to_text
d=json.load(open('math.json'));T=d['tasks']
done=set()
for f in glob.glob('ans/*.tsv'):
    for l in open(f):
        if l.strip(): done.add(l.split('\t')[0])
groups=collections.defaultdict(list)
for t in T:
    if t['type']=='Развернутый ответ' or t['id'] in done: continue
    k=t['kes'][0].split(' ')[0] if t['kes'] else '-'
    if t['hint'].startswith('Задание №'): k='ctx'
    if t['selects']: k='match'
    if t['type'].startswith('Выбор ответов'): k='multi'
    groups[k].append(t)
os.makedirs('dump',exist_ok=True)
for f in glob.glob('dump/*.txt'): os.remove(f)
tot=0
for k,L in groups.items():
    with open(f'dump/{k}.txt','w') as f:
        lastctx=None
        for t in L:
            if k=='ctx' and t['ctx']!=lastctx:
                lastctx=t['ctx']; f.write('==== CTX '+str(t['ctx'])+'\n'+to_text(d['ctxs'][t['ctx']])+'\n')
            f.write(f"## {t['id']} [{t['type'][:5]}] {t['hint'] if k=='ctx' else ''}\n{to_text(t['html'])}\n")
            if t['options']:
                for v,x in t['options']: f.write(f"  {v}) {to_text(x)}\n")
            if k in('multi','match'):
                f.write('  VAR: '+to_text(t['varhtml'])[:1500]+'\n')
    tot+=len(L); print(k,len(L))
print('left',tot,'done',len(done))
