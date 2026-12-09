@fam(r'P=I\^\(2\)R.*мощность составляет '+N+r' Вт,? а сила тока равна '+N)
def power(m,tx,t): return fmt(num(m.group(1))/num(m.group(2))**2)
@fam(r'a=ω\^\(2\)R.*угловая скорость равна ⟨'+N+r' с.*ускорение равно ⟨'+N)
def centr(m,tx,t): return fmt(num(m.group(2))/num(m.group(1))**2)
@fam(r'S=\(d_1d_2sinα\)/\(2\).*найдите длину диагонали ⟨d_(\d)⟩, если ⟨d_\d =(\d+)⟩, ⟨sinα=(\(\d+\)/\(\d+\))⟩, a ⟨S='+N)
def quad(m,tx,t): return fmt(2*num(m.group(4))/(num(m.group(2))*num(m.group(3))))
def opts(t): return [(v,to_text(x)) for v,x in t['options']]
def frac(s):
    m=re.search(r'\((\d+)\)/\((\d+)\)',s); return F(int(m.group(1)),int(m.group(2)))
@fam(r'Между какими целыми числами заключено число ⟨(\(\d+\)/\(\d+\))⟩')
def between(m,tx,t):
    v=frac(m.group(1))
    for k,o in opts(t):
        a,b=map(int,re.findall(r'\d+',o)[:2])
        if a<v<b: return k
@fam(r'принадлежит отрезку ⟨\[(\d+); (\d+)\]⟩')
def segm(m,tx,t):
    a,b=int(m.group(1)),int(m.group(2))
    r=[k for k,o in opts(t) if a<=frac(o)<=b]
    return r[0] if len(r)==1 else None
@fam(r'стоимость \(в рублях\) колодца .*⟨C=(\d+)\+(\d+)n⟩.*колодца из (\d+) колец')
def well(m,tx,t): return fmt(int(m.group(1))+int(m.group(2))*int(m.group(3)))
@fam(r'Какое из следующих чисел заключено между числами ⟨(\(\d+\)/\(\d+\))⟩ и ⟨(\(\d+\)/\(\d+\))⟩')
def betw2(m,tx,t):
    a,b=sorted([frac(m.group(1)),frac(m.group(2))])
    r=[k for k,o in opts(t) if a<num(re.sub(r'[⟨⟩]','',o))<b]
    return r[0] if len(r)==1 else None
@fam(r'точки ⟨A⟩, ⟨B⟩, ⟨C⟩ и ⟨D⟩ соответствуют числам ⟨([^⟩]+)⟩; ⟨([^⟩]+)⟩; ⟨([^⟩]+)⟩; ⟨([^⟩]+)⟩\. .*соответствует число ⟨?([-\d, ]+?)⟩?\?')
def rankpt(m,tx,t):
    vals=[num(m.group(i)) for i in range(1,5)]; v=num(m.group(5))
    return str(sorted(vals).index(v)+1)
@fam(r'Между какими числами заключено число ⟨sqrt\((\d+)\)⟩')
def sqbetw(m,tx,t):
    n=int(m.group(1)); r=[]
    for k,o in opts(t):
        a,b=map(int,re.findall(r'\d+',o)[:2])
        if a*a<n<b*b: r.append(k)
    return r[0] if len(r)==1 else None
@fam(r'Какому из данных промежутков принадлежит число ⟨(\(\d+\)/\(\d+\))⟩')
def interv(m,tx,t):
    v=frac(m.group(1)); r=[]
    for k,o in opts(t):
        a,b=[num(x) for x in re.findall(r'\d+,\d+|\d+',o)[:2]]
        if a<=v<=b: r.append(k)
    return r[0] if len(r)==1 else None
@fam(r'Какое из чисел .*принадлежит промежутку ⟨\[(\d+) ; (\d+)\]⟩')
def sqint(m,tx,t):
    a,b=int(m.group(1)),int(m.group(2)); r=[]
    for k,o in opts(t):
        n=int(re.search(r'sqrt\((\d+)\)',o).group(1))
        if a*a<=n<=b*b: r.append(k)
    return r[0] if len(r)==1 else None
ORD={'первом':1,'втором':2,'третьем':3,'четвёртом':4,'четвертом':4,'пятом':5,'шестом':6,'седьмом':7,'восьмом':8,'девятом':9,'десятом':10,'одиннадцатом':11,'двенадцатом':12,'тринадцатом':13,'четырнадцатом':14,'пятнадцатом':15,'шестнадцатом':16,'семнадцатом':17,'восемнадцатом':18,'девятнадцатом':19,'двадцатом':20}
@fam(r'В амфитеатре (\d+) рядов\. В первом ряду (\d+) мест[ао]?, а в каждом следующем на (\d+) мест[ао]? больше, чем в предыдущем\. Сколько (всего мест|мест в (\w+) ряду)')
def amph(m,tx,t):
    n,a,dd=int(m.group(1)),int(m.group(2)),int(m.group(3))
    if m.group(4)=='всего мест': return fmt(n*(2*a+(n-1)*dd)//2)
    k=ORD[m.group(5)]; return fmt(a+(k-1)*dd)
@fam(r'В амфитеатре (\d+) рядов, причём .*?В (\w+) ряду (\d+) мест[ао]?,? а в (\w+) ряду (\d+) мест[ао]?\. Сколько мест в последнем ряду')
def amph2(m,tx,t):
    n=int(m.group(1)); i,ai,j,aj=ORD[m.group(2)],int(m.group(3)),ORD[m.group(4)],int(m.group(5))
    dd=F(aj-ai,j-i); return fmt(ai+(n-i)*dd)
@fam(r'масса уменьшается вдвое каждые (\d+) минут\. В начальный момент масса изотопа составляла (\d+) мг\. Найдите массу изотопа через (\d+) минут')
def isot(m,tx,t): return fmt(F(int(m.group(2)),2**(int(m.group(3))//int(m.group(1)))))
@fam(r'колонию микроорганизмов массой (\d+) мг\. За каждые (\d+) минут масса колонии увеличивается в (\d+) раза?\. Найдите массу колонии микроорганизмов через (\d+) минут')
def colony(m,tx,t): return fmt(int(m.group(1))*int(m.group(3))**(int(m.group(4))//int(m.group(2))))
@fam(r'мячик подпрыгнул на '+N+r' м, а при каждом следующем прыжке он поднимался на высоту в (два|три|четыре) раза меньше предыдущей\. При каком по счёту прыжке мячик в первый раз не достигнет высоты (\d+) см')
def ball(m,tx,t):
    h=num(m.group(1))*100; q={'два':2,'три':3,'четыре':4}[m.group(2)]; lim=int(m.group(3)); k=1
    while h>=lim: h=h/q; k+=1
    return str(k)
@fam(r'За первую секунду состав сдвинулся на '+N+r' м, а за каждую следующую секунду он проходил на '+N+r' м больше, чем за предыдущую\. Сколько метров состав прошёл за первые (\d+) секунд')
def train(m,tx,t):
    a,dd,n=num(m.group(1)),num(m.group(2)),int(m.group(3)); return fmt(n*(2*a+(n-1)*dd)/2)
@fam(r'За секунду после начала торможения автомобиль проехал '+N+r' м, а за каждую следующую секунду он проезжал на '+N+r' м меньше, чем за предыдущую\. Сколько метров автомобиль прошёл (?:за первые (\d+) секунд|до полной остановки)')
def brake(m,tx,t):
    a,dd=num(m.group(1)),num(m.group(2))
    if m.group(3): n=int(m.group(3)); return fmt(n*(2*a-(n-1)*dd)/2)
    s=0; v=a
    while v>0: s+=v; v-=dd
    return fmt(s)
@fam(r'Фаренгейта в шкалу Цельсия позволяет формула ⟨t_C=\(5\)/\(9\)\(t_F-32\)⟩.*соответствует ⟨?([–-]? ?\d+)⟩? градус')
def f2c(m,tx,t): return fmt(F(5,9)*(num(m.group(1).replace('–','-'))-32))
@fam(r'шкалу Фаренгейта, пользуются формулой ⟨t_F=1,8t_C\+32⟩.*соответствует ⟨?([–-]? ?\d+)⟩? градус')
def c2f(m,tx,t): return fmt(F(9,5)*num(m.group(1).replace('–','-'))+32)
@fam(r'Сила Архимеда.*⟨ρ=1000 .*⟨g=9,8 .*объёмом '+N+r' куб')
def arch(m,tx,t): return fmt(1000*F(49,5)*num(m.group(1)))
@fam(r'потенциальная энергия в джоулях вычисляется.*Найдите массу тела, подвешенного на высоте (\d+) м над поверхностью земли, если его потенциальная энергия равна (\d+) джоул')
def potm(m,tx,t): return fmt(F(int(m.group(2)))/(F(49,5)*int(m.group(1))))
@fam(r'автомобиль массой (\d+) кг обладает кинетической энергией (\d+) тысяч')
def kin(m,tx,t):
    v2=F(2*int(m.group(2))*1000,int(m.group(1))); r=math.isqrt(v2.numerator//v2.denominator) if v2.denominator==1 else None
    return str(r) if r is not None and r*r==v2 else None
WN={'один':1,'два':2,'три':3,'четыре':4,'пять':5,'шесть':6,'семь':7,'восемь':8,'девять':9,'десять':10,'одиннадцать':11,'двенадцать':12,'тринадцать':13,'четырнадцать':14,'пятнадцать':15,'шестнадцать':16,'семнадцать':17,'восемнадцать':18,'девятнадцать':19,'двадцать':20}
def pr(v): return fmt(v)
@fam(r'У бабушки (\d+) чаш\w*: (\d+) с (\w+) цветами, остальные с (\w+)\..*чашка с (\w+) цветами')
def cups(m,tx,t):
    n,a=int(m.group(1)),int(m.group(2)); return pr(F(a if m.group(5)==m.group(3) else n-a,n))
@fam(r'В среднем из (\d+) карманных фонариков, поступивших в продажу, (\w+) неисправн\w+\. .*окажется (исправен|неисправен)')
def lamps(m,tx,t):
    n,k=int(m.group(1)),WN[m.group(2)]; return pr(F(n-k,n) if m.group(3)=='исправен' else F(k,n))
@fam(r'свободно (\d+) маш\w*: (\d+) (\w+), (\d+) (\w+) и (\d+) (\w+)\..*приедет (\w+) такси')
def taxi(m,tx,t):
    n=int(m.group(1)); cnt={m.group(3)[:3]:int(m.group(2)),m.group(5)[:3]:int(m.group(4)),m.group(7)[:3]:int(m.group(6))}
    return pr(F(cnt[m.group(8)[:3]],n))
@fam(r'В лыжных гонках участвуют (\d+) спортсмен\w* из (\w+), (\d+) спортсмен\w* из (\w+) и (\d+) спортсмен\w* из (\w+)\..*первым будет стартовать спортсмен из (\w+)')
def ski(m,tx,t):
    c={m.group(2):int(m.group(1)),m.group(4):int(m.group(3)),m.group(6):int(m.group(5))}; return pr(F(c[m.group(7)],sum(c.values())))
@fam(r'Вероятность того, что новая шариковая ручка пишет плохо \(или не пишет\), равна '+N+r'\..*пишет хорошо')
def pen(m,tx,t): return pr(1-num(m.group(1)))
@fam(r'На экзамене (\d+) билет\w*, \w+ не выучил (\d+) из них\. Найдите вероятность того, что ему попадётся (выученный|невыученный) билет')
def exam(m,tx,t):
    n,k=int(m.group(1)),int(m.group(2)); return pr(F(n-k,n) if m.group(3)=='выученный' else F(k,n))
COL={'кра':'r','зел':'g','фио':'p','син':'b','чёр':'k','чер':'k'}
@fam(r'продаётся (\d+) руч\w*:?,?(?: из них)? (\d+) красн\w*, (\d+) зелён\w*, (\d+) фиолетов\w*, остальные синие и чёрные, их поровну\. .*ручка будет (\w+) или (\w+)\.')
def pens(m,tx,t):
    n,r,g,p=[int(m.group(i)) for i in range(1,5)]; b=F(n-r-g-p,2)
    c={'r':r,'g':g,'p':p,'b':b,'k':b}
    return pr(F(c[COL[m.group(5)[:3]]]+c[COL[m.group(6)[:3]]],n))
@fam(r'закупил (\d+) пазл\w* .*из них (\d+) с (\w+) и (\d+) с (\w+ \w+)\..*достанется пазл с (\w+)')
def puzz(m,tx,t):
    n=int(m.group(1)); a,an,b,bn=int(m.group(2)),m.group(3),int(m.group(4)),m.group(5)
    k=a if m.group(6)[:4]==an[:4] else b; return pr(F(k,n))
@fam(r'Монету бросили (\d+) раз\w*\. Известно, что орёл выпал (\d+) раз\w*\. Найдите вероятность того, что при \w+ по счёту броске выпал\w? (орёл|решка)')
def coin(m,tx,t):
    n,h=int(m.group(1)),int(m.group(2)); return pr(F(h,n) if m.group(3)=='орёл' else F(n-h,n))
@fam(r'хранятся (\d+) жёлт\w* и (\d+) зелён\w* карандаш\w*, не глядя достали два карандаша\. Известно, что первый карандаш оказался (\w+)\. Найдите вероятность того, что второй карандаш (?:тоже )?оказался (\w+)')
def penc(m,tx,t):
    y,g=int(m.group(1)),int(m.group(2)); c={'жёл':y,'зел':g}
    f=m.group(3)[:3]; s=m.group(4)[:3]; c[f]-=1; return pr(F(c[s],y+g-1))
@fam(r'лежат (\d+) чёрн\w* и (\d+) син\w* маркер\w* .*окажется (\w+)\.')
def mark(m,tx,t):
    k,b=int(m.group(1)),int(m.group(2)); return pr(F(b if m.group(3).startswith('син') else k,k+b))
@fam(r'продаётся (\d+) руч\w*(?::|, из них) (\d+) красн\w*, (\d+) зел\w*, (\d+) фиолет\w*, остальные синие и чёрные, их поровну\. .*ручка (?:будет|окажется) (\w+) или (\w+)\.')
def pens2(m,tx,t): return pens(m,tx,t)
@fam(r'В лыжных гонках участвуют (\d+) спортсмен\w* из (\w+), (\d+) спортсмен\w* из (\w+) и (\d+) спортсмен\w* из (\w+)\..*первым будет стартовать спортсмен не из (\w+)')
def ski2(m,tx,t):
    c={m.group(2):int(m.group(1)),m.group(4):int(m.group(3)),m.group(6):int(m.group(5))}; s=sum(c.values()); return pr(F(s-c[m.group(7)],s))
