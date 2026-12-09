import json,sys,re,glob; sys.path.insert(0,'.')
import mml; mml.WRAP[0]=True
from mml import to_text
from sympy import Symbol, solve, Eq, nsimplify, sqrt, S, Rational
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
def prep(s):
    s = s.strip().rstrip('.')
    s = re.sub(r'(\d),(\d)', r'\1.\2', s)
    s = re.sub(r'(\d+)\(\((\d+)\)/\((\d+)\)\)', r'(\1+\2/\3)', s)
    s = s.replace(':', '/').replace('−','-').replace('–','-')
    return s
x=Symbol('x')
def P(s): return parse_expr(prep(s), transformations=TR, local_dict={'x':x,'sqrt':sqrt})
def fmt(v):
    v=nsimplify(v)
    if not v.is_Rational: return None
    if v.q==1: return str(v.p)
    q=v.q
    while q%2==0: q//=2
    while q%5==0: q//=5
    if q!=1: return None
    return ('%.8f'%float(v)).rstrip('0').rstrip('.').replace('.',',')
d=json.load(open('math.json'));T=d['tasks']
done=set()
for f in glob.glob('ans/*.tsv'):
    if f.endswith('eq.tsv'): continue
    for l in open(f): done.add(l.split('\t')[0])
out={}
for t in T:
    if t['id'] in done or t['type']!='Краткий ответ': continue
    tx=to_text(t['html']).replace('\n',' ')
    m=re.match(r'(?:Решите уравнение|Найдите корень уравнения) ⟨([^⟩]+)⟩\.?(.*)$',tx)
    if not m or '=' not in m.group(1): continue
    l,r=m.group(1).split('=',1)
    try:
        sols=[s for s in solve(Eq(P(l),P(r)),x) if s.is_real]
    except Exception as e:
        print('ERR',t['id'],m.group(1),e); continue
    rest=m.group(2)
    if not sols: print('NOSOL',t['id'],m.group(1)); continue
    if len(sols)>1:
        if 'меньший' in rest: v=min(sols)
        elif 'больший' in rest: v=max(sols)
        else: print('MULTI',t['id'],tx); continue
    else: v=sols[0]
    r=fmt(v)
    if r is None: print('FMT',t['id'],tx,sols); continue
    out[t['id']]=r
with open('ans/eq.tsv','w') as f:
    for k,v in out.items(): f.write(f'{k}\t{v}\n')
print(len(out))
