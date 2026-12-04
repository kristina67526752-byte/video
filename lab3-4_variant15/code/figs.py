import json, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, Polygon
from scipy.stats import norm
OUT='/home/user/video/lab3-4_variant15/fig/'
d=json.load(open('sim.json')); m1,m2=d['m1'],d['m2']; P1,P2=2*m1,2*m2; mu=m1+m2; tau=1.55*mu
RED='#b3122e'; GREEN='#1d6b45'; GOLD='#c8961a'; ICE='#2f6fa3'; INK='#1f2a37'; MUTED='#7b8794'; SNOW='#fbfaf7'
plt.rcParams.update({'axes.formatter.use_locale':False,'mathtext.fontset':'dejavusans','font.family':'Inter','font.size':10.5,'axes.edgecolor':'#c9ccd1','axes.labelcolor':INK,'xtick.color':'#4b5563','ytick.color':'#4b5563',
 'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.facecolor':'white','axes.grid':True,'grid.color':'#eceef1','grid.linewidth':.8,
 'axes.titleweight':'semibold','axes.titlesize':11.5,'legend.frameon':False,'savefig.dpi':220})
def snow(ax,n=14,seed=1):
    rng=np.random.default_rng(seed)
    for _ in range(n):
        ax.text(rng.uniform(.02,.98),rng.uniform(.05,.97),'❄',transform=ax.transAxes,fontsize=rng.uniform(6,13),color='#cfe0ee',
                ha='center',va='center',zorder=0,fontfamily='DejaVu Sans',alpha=.9)
def save(fig,name): fig.savefig(OUT+name,bbox_inches='tight'); plt.close(fig)

# 1. Garland of traces
pre=d['pre']; post=d['post']
fig,ax=plt.subplots(figsize=(8.6,4.6))
rows=len(pre)+len(post)
for i,t in enumerate(pre):
    yy=rows-i
    ax.plot([0,t],[yy,yy],color='#b8bec6',lw=4.2,solid_capstyle='round')
    ax.plot([t],[yy],'o',ms=5,color=MUTED)
for j,r in enumerate(post):
    yy=len(post)-j
    ax.plot([0,r['x']],[yy,yy],color=RED,lw=4.2,solid_capstyle='round')
    ax.plot([r['x'],r['t']],[yy,yy],color=GREEN,lw=4.2,solid_capstyle='round')
    ax.plot([r['x']],[yy],marker='*',ms=11,color=GOLD,mec='white',mew=.6,zorder=5)
    ax.plot([r['t']],[yy],'o',ms=5,color=GREEN)
ax.axhline(len(post)+.5,color=GOLD,lw=1.2,ls=(0,(4,3)))
ax.text(1150,len(post)+1.0,'подключили датчик B',color=GOLD,fontsize=9.5,ha='right',va='bottom',fontweight='semibold')
ax.set_yticks([rows-i for i in range(len(pre))]+[len(post)-j for j in range(len(post))])
ax.set_yticklabels([f'№{i+1}' for i in range(len(pre))]+[f'№{len(pre)+j+1}' for j in range(len(post))],fontsize=7.5)
ax.set_xlabel('время от события A, мс'); ax.set_xlim(0,1210); ax.grid(axis='y',visible=False)
ax.plot([],[],color='#b8bec6',lw=4,label='до B: видно только T'); ax.plot([],[],color=RED,lw=4,label='X: ожидание окна R1')
ax.plot([],[],color=GREEN,lw=4,label='Y: ожидание окна R2'); ax.plot([],[],'*',color=GOLD,ms=10,label='метка B')
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),fontsize=8.8,ncol=4)
save(fig,'f1_traces.png')

# 2. Joint density support + points + conditional segment
pairs=np.array(d['control']['pairs']); pp=np.array([[r['x'],r['y']] for r in post])
fig,ax=plt.subplots(figsize=(6.6,4.4))
ax.add_patch(Rectangle((0,0),P1,P2,fc='#eaf3ec',ec=GREEN,lw=1.6,zorder=1))
ax.scatter(pairs[:,0],pairs[:,1],s=14,color=ICE,alpha=.55,lw=0,label='120 контрольных пар',zorder=3)
ax.scatter(pp[:,0],pp[:,1],s=70,marker='*',color=GOLD,ec=RED,lw=.5,label='12 пар этапа 2',zorder=4)
t=mu; xs=np.array([t-P2,t])
ax.plot(xs,t-xs,color=RED,lw=2.6,zorder=5,label=f'линия T = t = {t:.1f} мс')
ax.plot([t/2],[t/2],'o',color='white',mec=RED,mew=2,ms=7,zorder=6)
ax.annotate('x = t/2',(t/2,t/2),(t/2-150,t/2+60),fontsize=9,color=RED,bbox=dict(fc='white',ec='none',alpha=.85,pad=1),arrowprops=dict(arrowstyle='-',color=RED,lw=.8))
xx=np.linspace(0,P1,50); ax.fill_between(xx,np.clip(tau-xx,0,P2),P2,where=(tau-xx)<P2,color=RED,alpha=.13,lw=0,zorder=2)
ax.text(P1-8,P2-12,'T > τ',color=RED,fontsize=9.5,ha='right',va='top',fontweight='semibold')
ax.text(560,40,'$f_{X,Y}=1/(P_1P_2)$',color=GREEN,fontsize=10,ha='center',fontweight='semibold',bbox=dict(fc='white',ec='none',alpha=.85,pad=2))
ax.set_xlim(-10,P1*1.04); ax.set_ylim(-10,P2*1.32); ax.set_aspect('equal')
ax.set_xlabel('X, мс'); ax.set_ylabel('Y, мс'); ax.legend(loc='upper left',fontsize=8.3,ncol=2)
save(fig,'f2_joint.png')

# 3. f_T and F_T with regimes
def fT(t,a,b):
    lo,hi=min(a,b),max(a,b)
    return np.where(t<0,0,np.where(t<lo,t/(a*b),np.where(t<hi,1/hi,np.where(t<a+b,(a+b-t)/(a*b),0))))
def FT(t,a,b):
    p=lambda z:np.maximum(z,0)
    return np.clip((p(t)**2-p(t-a)**2-p(t-b)**2+p(t-a-b)**2)/(2*a*b),0,1)
tt=np.linspace(-20,1260,1500)
fig,axs=plt.subplots(1,2,figsize=(9.6,3.6))
ax=axs[0]
for (a,b,c,lab) in [(P1,P2,INK,'исходный'),(.75*P1,P2,RED,'R1: P₁→0,75P₁'),(P1,.75*P2,GREEN,'R2: P₂→0,75P₂')]:
    y=fT(tt,a,b)*1000; ax.plot(tt,y,color=c,lw=2.2 if c==INK else 1.8,label=lab)
    m=tt>tau; ax.fill_between(tt[m],y[m],color=c,alpha=.16,lw=0)
ax.axvline(tau,color=GOLD,lw=1.6,ls='--'); ax.text(tau+8,1.6,f'τ = {tau:.1f}'.replace('.',','),color=GOLD,fontsize=9,fontweight='semibold')
ax.set_xlabel('t, мс'); ax.set_ylabel('$f_T(t)$, $10^{-3}$ мс$^{-1}$'); ax.set_title('Плотность суммы — «трапеция-ёлка»'); ax.legend(fontsize=8.3,loc='upper left')
ax.set_ylim(0,2.6)
ax=axs[1]
ax.plot(tt,FT(tt,P1,P2),color=INK,lw=2.2,label='$F_T(t)$ (теория)')
E=np.sort(d['pre']+[r['t'] for r in post]+list(pairs.sum(1)))
ax.step(E,np.arange(1,len(E)+1)/len(E),where='post',color=ICE,lw=1.2,alpha=.85,label=f'эмпирическая, n = {len(E)}')
for v,l in [(P2,'P₂'),(P1,'P₁'),(P1+P2,'P₁+P₂')]:
    ax.axvline(v,color='#d5d9de',lw=1,ls=':'); ax.text(v,1.03,l,ha='center',fontsize=8.5,color=MUTED)
ax.axvline(tau,color=GOLD,lw=1.6,ls='--')
ax.set_xlabel('t, мс'); ax.set_title('Функция распределения $F_T$'); ax.legend(fontsize=8.3,loc='lower right'); ax.set_ylim(0,1.09)
fig.tight_layout(); save(fig,'f3_sum.png')

# 4. Risks theory vs control
q=[1-FT(tau,P1,P2),1-FT(tau,.75*P1,P2),1-FT(tau,P1,.75*P2)]; cnt=d['control']['counts']
fig,ax=plt.subplots(figsize=(6.4,3.4))
lab=['исходный\nрежим','ускорить R1\n(P₁·0,75)','ускорить R2\n(P₂·0,75)']; x=np.arange(3); w=.36
b1=ax.bar(x-w/2,q,w,color=[INK,RED,GREEN],label='расчёт q')
b2=ax.bar(x+w/2,[c/120 for c in cnt],w,color=[INK,RED,GREEN],alpha=.38,hatch='///',edgecolor='white',label='частота в 120 проходах')
for i in range(3):
    ax.text(x[i]-w/2,q[i]+.003,f'{q[i]:.4f}'.replace('.',','),ha='center',fontsize=8.8,fontweight='semibold')
    ax.text(x[i]+w/2,cnt[i]/120+.003,f'{cnt[i]}/120',ha='center',fontsize=8.8,color=MUTED)
ax.set_xticks(x,lab,fontsize=9); ax.set_ylabel('P(T > τ)'); ax.set_ylim(0,.13); ax.legend(fontsize=8.5,loc='upper right')
ax.grid(axis='x',visible=False)
save(fig,'f4_risk.png')

# 5. Batch means histograms
s=math.sqrt((m1**2+m2**2)/3)
fig,axs=plt.subplots(1,3,figsize=(10,3.2),sharey=False)
for ax,n,c in zip(axs,[5,20,100],[MUTED,ICE,RED]):
    M=np.array(d['batches'][str(n)]); sd=s/math.sqrt(n)
    bins=np.linspace(mu-4*sd,mu+4*sd,26)
    ax.hist(M,bins=bins,density=True,color=c,alpha=.55,edgecolor='white')
    g=np.linspace(mu-4*sd,mu+4*sd,300); ax.plot(g,norm.pdf(g,mu,sd),color=INK,lw=1.8)
    ax.axvline(1.04*mu,color=GOLD,lw=1.6,ls='--')
    ax.set_title(f'n = {n}'+('  (обязательно)' if n==100 else '')); ax.set_xlabel('среднее партии, мс'); ax.set_yticks([])
    ax.set_xlim(mu-4*s/math.sqrt(5),mu+4*s/math.sqrt(5))
fig.tight_layout(); save(fig,'f5_batches.png')

# 6. conditional density
fig,ax=plt.subplots(figsize=(5.6,2.6))
lo,hi=t-P2,t; ax.fill_between([lo,hi],[1/P2*1000]*2,color='#eaf3ec'); ax.plot([lo,lo,hi,hi],[0,1000/P2,1000/P2,0],color=GREEN,lw=2)
ax.fill_between([t/2,hi],[1000/P2]*2,color=RED,alpha=.22,lw=0)
ax.axvline(t/2,color=RED,lw=1.4,ls='--'); ax.text((t/2+hi)/2,1000/P2*.5,'0,67',ha='center',fontsize=15,color=RED,fontweight='bold')
ax.text((lo+t/2)/2,1000/P2*.5,'0,33',ha='center',fontsize=12,color=GREEN,fontweight='semibold')
ax.set_xlim(0,P1); ax.set_ylim(0,3.0); ax.set_xlabel('x, мс'); ax.set_ylabel('$f_{X|T}(x\\,|\\,t)$, $10^{-3}$')
ax.set_xticks([0,lo,t/2,hi,P1],['0',f'{lo:.1f}',f'{t/2:.1f}',f'{hi:.1f}',f'{P1:.0f}'],fontsize=8.5)
save(fig,'f6_cond.png')
print('ok',q)
