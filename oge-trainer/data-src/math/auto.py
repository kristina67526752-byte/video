import json,sys,re; sys.path.insert(0,'.')
import mml; from mml import to_text
mml.WRAP[0]=True
from sympy import nsimplify, Rational, sqrt, N, simplify, Symbol
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
def prep(s):
    s = s.strip().rstrip('.')
    s = re.sub(r'(\d),(\d)', r'\1.\2', s)
    s = re.sub(r'(\d+)\(\((\d+)\)/\((\d+)\)\)', r'(\1+\2/\3)', s)
    s = s.replace(':', '/').replace('·','*').replace('−','-').replace('–','-')
    s = re.sub(r'root\[(\d+)\]\(', r'root_(\1,', s)
    s = s.replace('√','sqrt')
    return s
def ev(s, subs):
    from sympy import root as sroot
    loc = {'sqrt': sqrt, 'root_': lambda n, x: sroot(x, n)}
    for k in 'abcxyzmnpqtkuv': loc[k] = Symbol(k)
    e = parse_expr(prep(s), transformations=TR, local_dict=loc)
    e = e.subs(subs)
    v = nsimplify(simplify(e))
    return v
def fmt(v):
    if v.is_Rational:
        if v.q == 1: return str(v.p)
        f = float(v)
        q = v.q
        while q % 2 == 0: q//=2
        while q % 5 == 0: q//=5
        if q == 1:
            s = ('%.10f' % f).rstrip('0').rstrip('.')
            return s.replace('.', ',')
    return None
d=json.load(open('math.json'));T=d['tasks']
out={}
for t in T:
    if t['type']!='Краткий ответ': continue
    tx=to_text(t['html'])
    m=re.fullmatch(r'Найдите значение выражения ⟨([^⟩]+)⟩(?: при ⟨(.+)⟩)?\.?\s*(?:\[IMG:[^\]]+\])?',tx.replace('\n',' ').strip())
    if not m: continue
    subs={}
    if m.group(2):
        for a in re.split(r'⟩?,? и ⟨|⟩, ⟨|, ',m.group(2)):
            k,_,v=a.partition('=')
            if not v: continue
            try: subs[Symbol(k.strip())]=ev(v,{})
            except Exception as e: pass
    try:
        v=ev(m.group(1),subs); r=fmt(v)
        if r is not None: out[t['id']]=(r, tx.replace('\n',' '))
    except Exception as e:
        pass
print(len(out))
with open('auto_expr.tsv','w') as f:
    for k,(r,tx) in out.items(): f.write(f'{k}\t{r}\t{tx}\n')
