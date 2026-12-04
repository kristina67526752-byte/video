import json, math, numpy as np
from scipy.stats import norm
d=json.load(open('sim.json'))
m1,m2=d['m1'],d['m2']; a,b=2*m1,2*m2; mu=m1+m2
def F(t,a,b):
    p=lambda z:max(z,0)
    return min(max((p(t)**2-p(t-a)**2-p(t-b)**2+p(t-a-b)**2)/(2*a*b),0),1)
tau=1.55*mu
q=[1-F(tau,a,b),1-F(tau,.75*a,b),1-F(tau,a,.75*b)]
print('a,b',a,b,'mu',mu,'tau',tau,'q',q,'d1',q[0]-q[1],'d2',q[0]-q[2], 'rel',[1-x/q[0] for x in q[1:]])
t=mu; lo,hi=max(0,t-b),min(t,a); print('cond',lo,hi,(hi-max(lo,t/2))/(hi-lo))
var=(m1**2+m2**2)/3; s=math.sqrt(var); print('var',var,'sigma',s,'DX',a*a/12,'DY',b*b/12)
n=100; lim=1.04*mu; z=(lim-mu)/(s/10); print('lim',lim,'z',z,'Phi',norm.cdf(z),'sd mean',s/10)
for k in ['100','20','5']:
    M=np.array(d['batches'][k]); nn=int(k); l=1.04*mu
    print(k, M.mean(), M.std(ddof=1), (M<=l).sum(), (M<=l).mean(), norm.cdf((l-mu)/(s/math.sqrt(nn))))
print('pre',[round(x,1) for x in d['pre']])
for r in d['post']: print(round(r['x'],1),round(r['y'],1),round(r['t'],1), r['x']>r['y'])
print('ctrl',d['control']['counts'])
pre=np.array(d['pre']); print('frac<600', (pre<600).sum())
