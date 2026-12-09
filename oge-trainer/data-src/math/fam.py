import json,sys,re,glob; sys.path.insert(0,'.')
from mml import to_text
from fractions import Fraction as F
import math
d=json.load(open('math.json'));T=d['tasks']
def num(s):
    s=s.replace(' ','').replace(',','.').replace('−','-')
    m=re.fullmatch(r'\(\(?(-?\d+)\)?\)/\(\(?(\d+)\)?\)',s)
    if m: return F(int(m.group(1)),int(m.group(2)))
    return F(s)
def fmt(v):
    if isinstance(v,float):
        if abs(v-round(v,6))>1e-9: return None
        v=F(round(v*10**6),10**6)
    v=F(v)
    if v.denominator==1: return str(v.numerator)
    q=v.denominator
    while q%2==0: q//=2
    while q%5==0: q//=5
    if q!=1: return None
    s=('%.8f'%float(v)).rstrip('0').rstrip('.')
    return s.replace('.',',')
N=r'(-?\d+(?:[.,]\d+)?)'
FAM=[]
def fam(rx):
    def deco(f): FAM.append((re.compile(rx,re.S),f)); return f
    return deco
exec(open('fam_rules.py').read())
done=set()
for f in glob.glob('ans/*.tsv'):
    if f.endswith('fam.tsv'): continue
    for l in open(f):
        if l.strip(): done.add(l.split('\t')[0])
out={}; cnt={}
for t in T:
    if t['id'] in done or t['type']=='Развернутый ответ': continue
    tx=to_text(t['html']).replace('\n',' ')
    for rx,f in FAM:
        m=rx.search(tx)
        if m:
            try: r=f(m,tx,t)
            except Exception as e: r=None; print('ERR',t['id'],f.__name__,e)
            if r is not None:
                out[t['id']]=r; cnt[f.__name__]=cnt.get(f.__name__,0)+1
            else: print('NONE',t['id'],f.__name__)
            break
with open('ans/fam.tsv','w') as fo:
    for k,v in out.items(): fo.write(f'{k}\t{v}\n')
print(len(out),cnt)
