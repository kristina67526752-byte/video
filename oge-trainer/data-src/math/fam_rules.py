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
def fr2(s):  # '(a)/(b)' or number
    s=s.strip(); m=re.fullmatch(r'\((\d+)\)/\((\d+)\)',s)
    return F(int(m.group(1)),int(m.group(2))) if m else num(s)
@fam(r'В треугольнике ⟨ABC⟩ угол ⟨C⟩ равен ⟨90°⟩, ⟨(\w+)=([^⟩]+)⟩, ⟨(\w+)=([^⟩]+)⟩\. Найдите ⟨(\w+)⟩\.')
def rtri(m,tx,t):
    g={m.group(1):fr2(m.group(2)),m.group(3):fr2(m.group(4))}; q=m.group(5)
    import math
    a=g.get('BC'); b=g.get('AC'); c=g.get('AB')
    if 'sinB' in g: c=g['AB']; b=g['sinB']*c
    if 'cosB' in g: c=g['AB']; a=g['cosB']*c
    if 'tgB' in g: a=g['BC']; b=g['tgB']*a
    vals={'sinB':lambda:b/c,'cosB':lambda:a/c,'tgB':lambda:b/a,'sinA':lambda:a/c,'cosA':lambda:b/c,'tgA':lambda:a/b,'AC':lambda:b,'BC':lambda:a,'AB':lambda:c}
    return fmt(vals[q]())
def sq(n):
    r=math.isqrt(n); return r if r*r==n else None
@fam(r'Катеты прямоугольного треугольника равны (\d+) и (\d+)\. Найдите гипотенузу')
def hyp(m,tx,t): r=sq(int(m.group(1))**2+int(m.group(2))**2); return str(r) if r else None
@fam(r'катет и гипотенуза равны (\d+) и (\d+) соответственно\. Найдите другой катет')
def leg(m,tx,t): r=sq(int(m.group(2))**2-int(m.group(1))**2); return str(r) if r else None
@fam(r'известно, что ⟨AB=BC⟩, ⟨∠ABC=(\d+)°⟩\. Найдите угол ⟨BCA⟩')
def isos(m,tx,t): return fmt(F(180-int(m.group(1)),2))
@fam(r'известно, что ⟨∠BAC=(\d+)°⟩, ⟨AD —⟩ биссектриса\. Найдите угол ⟨BAD⟩')
def bis(m,tx,t): return fmt(F(int(m.group(1)),2))
@fam(r'Один из острых углов прямоугольного треугольника равен ⟨(\d+)°⟩\. Найдите его другой острый угол')
def oth(m,tx,t): return str(90-int(m.group(1)))
@fam(r'В треугольнике два угла равны ⟨(\d+)°⟩ и ⟨(\d+)°⟩\. Найдите его третий угол')
def third(m,tx,t): return str(180-int(m.group(1))-int(m.group(2)))
@fam(r'известно, что ⟨AC=(\d+)⟩, ⟨BM —⟩ медиана, ⟨BM=\d+⟩\. Найдите ⟨AM⟩')
def medi(m,tx,t): return fmt(F(int(m.group(1)),2))
@fam(r'являются серединами сторон ⟨AB⟩ и ⟨BC⟩ треугольника ⟨ABC⟩, сторона ⟨AB⟩ равна \d+, сторона ⟨BC⟩ равна \d+, сторона ⟨AC⟩ равна (\d+)\. Найдите ⟨MN⟩')
def midl(m,tx,t): return fmt(F(int(m.group(1)),2))
@fam(r'Острый угол ромба равен ⟨(\d+)°⟩\. Сколько градусов составляет угол между стороной и меньшей диагональю')
def rhsd(m,tx,t): return fmt(F(180-int(m.group(1)),2))
@fam(r'Один из углов ромба равен ⟨(\d+)°⟩\. Сколько градусов составляет угол между высотой и большей диагональю')
def rhhd(m,tx,t):
    x=int(m.group(1)); ac=min(x,180-x); return fmt(90-F(ac,2))
def ksq(s):
    m=re.fullmatch(r'(\d*)sqrt\((\d+)\)',s.strip()); return (int(m.group(1) or 1),int(m.group(2)))
@fam(r'Радиус окружности, вписанной в равносторонний треугольник, равен ⟨(\d*)sqrt\(3\)⟩\. Найдите длину стороны')
def eq1(m,tx,t): return str(6*int(m.group(1) or 1))
@fam(r'Сторона равностороннего треугольника равна ⟨(\d*)sqrt\(3\)⟩\. Найдите радиус окружности, описанной')
def eq2(m,tx,t): return str(int(m.group(1) or 1))
@fam(r'Сторона равностороннего треугольника равна ⟨(\d*)sqrt\(3\)⟩\. Найдите радиус окружности, вписанной')
def eq3(m,tx,t): return fmt(F(int(m.group(1) or 1),2))
@fam(r'Радиус окружности, описанной около равностороннего треугольника, равен ⟨(\d*)sqrt\(3\)⟩\. Найдите длину стороны')
def eq4(m,tx,t): return str(3*int(m.group(1) or 1))
@fam(r'(?:Медиана|Высота|Биссектриса) равностороннего треугольника равна ⟨(\d*)sqrt\(3\)⟩\. Найдите сторону')
def eq5(m,tx,t): return str(2*int(m.group(1) or 1))
@fam(r'Сторона равностороннего треугольника равна ⟨(\d*)sqrt\(3\)⟩\. Найдите (?:медиану|высоту|биссектрису)')
def eq6(m,tx,t): return fmt(F(3*int(m.group(1) or 1),2))
@fam(r'угол ⟨C⟩ равен ⟨(\d+)°⟩\. Найдите внешний угол при вершине ⟨C⟩')
def ext(m,tx,t): return str(180-int(m.group(1)))
@fam(r'В остроугольном треугольнике ⟨ABC⟩ проведена высота ⟨BH⟩, ⟨∠BAC=(\d+)°⟩\. Найдите угол ⟨ABH⟩')
def hgt(m,tx,t): return str(90-int(m.group(1)))
@fam(r'известно, что ⟨AC=(\d+)⟩, ⟨BC=(\d+)⟩, угол ⟨C⟩ равен ⟨90°⟩\. Найдите радиус описанной')
def rR(m,tx,t): r=sq(int(m.group(1))**2+int(m.group(2))**2); return fmt(F(r,2)) if r else None
@fam(r'Перпендикуляр, проведённый из точки пересечения диагоналей ромба к его стороне, образует с одной из его диагоналей угол ⟨(\d+)°⟩\. Сколько градусов составляет острый угол ромба')
def rhp(m,tx,t): x=int(m.group(1)); return str(min(2*x,180-2*x))
@fam(r'угол ⟨C⟩ равен ⟨(120|135|150|30|45|60)°⟩, ⟨AB=(\d*)sqrt\((\d)\)⟩\. Найдите радиус окружности, описанной')
def rsin(m,tx,t):
    ang=int(m.group(1)); k=int(m.group(2) or 1); r=int(m.group(3))
    import sympy
    v=sympy.nsimplify(k*sympy.sqrt(r)/(2*sympy.sin(sympy.pi*ang/180)))
    return str(v) if v.is_Integer else None
@fam(r'В равнобедренной трапеции основания равны (\d+) и (\d+), а один из углов между боковой стороной и основанием равен ⟨45°⟩\. Найдите площадь')
def trap45(m,tx,t):
    a,b=sorted([int(m.group(1)),int(m.group(2))]); h=F(b-a,2); return fmt((a+b)*h/2)
@fam(r'Диагональ ⟨AC⟩ параллелограмма ABCD образует с его сторонами углы, равные ⟨(\d+)°⟩ и ⟨(\d+)°⟩\. Найдите больший угол')
def pard(m,tx,t): s=int(m.group(1))+int(m.group(2)); return str(max(s,180-s))
@fam(r'В равнобедренной трапеции с основаниями ⟨AD⟩ и ⟨BC⟩ угол ⟨D⟩ равен ⟨(\d+)°⟩\. Диагональ ⟨AC⟩ образует со стороной ⟨(AB|CD)⟩ угол ⟨(\d+)°⟩\. Сколько градусов составляет угол между этой диагональю и меньшим основанием')
def trd(m,tx,t):
    x,y=int(m.group(1)),int(m.group(3)); return str(x-y if m.group(2)=='AB' else 180-x-y)
@fam(r'Угол ⟨A⟩ трапеции ⟨ABCD⟩ с основаниями ⟨AD⟩ и ⟨BC⟩, вписанной в окружность, равен ⟨(\d+)°⟩\. Найдите угол ⟨(\w)⟩')
def trin(m,tx,t): x=int(m.group(1)); return str({'B':180-x,'C':180-x,'D':x}[m.group(2)])
@fam(r'Точка ⟨O⟩ является серединой стороны ⟨CD⟩ квадрата ⟨ABCD⟩\. Радиус окружности с центром в точке ⟨O⟩, проходящей через вершину ⟨A⟩, равен (\d+)\. Найдите площадь')
def sqO(m,tx,t): r=int(m.group(1)); return fmt(F(4*r*r,5))
@fam(r'Найдите острый угол параллелограмма ⟨ABCD⟩, если биссектриса угла ⟨A⟩ образует со стороной ⟨BC⟩ угол, равный ⟨(\d+)°⟩')
def parb(m,tx,t): x=int(m.group(1)); a=2*x; return str(min(a,180-a))
@fam(r'Диагональ равнобедренной трапеции образует с её основанием угол ⟨45°⟩\. Найдите высоту трапеции, если её основания равны (\d+) и (\d+)')
def tr45(m,tx,t): return fmt(F(int(m.group(1))+int(m.group(2)),2))
@fam(r'Диагональ равнобедренной трапеции образует с боковыми сторонами углы ⟨(\d+)°⟩ и ⟨(\d+)°⟩\. Сколько градусов составляет угол при большем основании')
def trdl(m,tx,t):
    a,b=int(m.group(1)),int(m.group(2)); return fmt(F(180-abs(a-b),2))
@fam(r'Высота равнобедренной трапеции, проведённая из конца её меньшего основания, делит большее основание на отрезки длиной (\d+) и (\d+)\. Найдите меньшее основание')
def trh(m,tx,t): a,b=sorted([int(m.group(1)),int(m.group(2))]); return str(b-a)
@fam(r'Высота равнобедренной трапеции, проведённая из вершины ⟨C⟩, делит основание ⟨AD⟩ на отрезки длиной (\d+) и (\d+)\. Найдите длину основания ⟨BC⟩')
def trh2(m,tx,t): a,b=sorted([int(m.group(1)),int(m.group(2))]); return str(b-a)
@fam(r'Диагонали ⟨AC⟩ и ⟨BD⟩ параллелограмма ⟨ABCD⟩ пересекаются в точке ⟨O⟩, ⟨AC=(\d+)⟩, ⟨BD=(\d+)⟩, ⟨AB=\d+⟩\. Найдите ⟨(\w+)⟩')
def pdo(m,tx,t): ac,bd=int(m.group(1)),int(m.group(2)); return fmt(F({'DO':bd,'BO':bd,'AO':ac,'CO':ac,'OD':bd,'OB':bd,'OA':ac,'OC':ac}[m.group(3)],2))
@fam(r'Сторона квадрата равна ⟨(\d*)sqrt\(2\)⟩\. Найдите диагональ')
def sqd(m,tx,t): return str(2*int(m.group(1) or 1))
@fam(r'Основания трапеции равны (\d+) и (\d+)\. Найдите больший из отрезков, на которые делит среднюю линию')
def trml(m,tx,t): return fmt(F(max(int(m.group(1)),int(m.group(2))),2))
@fam(r'Сторона ромба равна (\d+), а один из углов этого ромба равен ⟨(150|30)°⟩\. Найдите высоту')
def rhh(m,tx,t): return fmt(F(int(m.group(1)),2))
@fam(r'Основания трапеции равны (\d+) и (\d+), а высота равна (\d+)\. Найдите (среднюю линию|площадь)')
def trap(m,tx,t):
    a,b,h=int(m.group(1)),int(m.group(2)),int(m.group(3)); ml=F(a+b,2)
    return fmt(ml if m.group(4)=='среднюю линию' else ml*h)
@fam(r'Сторона квадрата равна ⟨(\d*)sqrt\(2\)⟩\. Найдите радиус окружности, описанной')
def sqR(m,tx,t): return str(int(m.group(1) or 1))
@fam(r'Радиус окружности, вписанной в (?:равнобедренную |прямоугольную )?трапецию, равен (\d+)\. Найдите высоту')
def trr(m,tx,t): return str(2*int(m.group(1)))
@fam(r'Сторона квадрата равна (\d+)\. Найдите радиус окружности, вписанной')
def sqr(m,tx,t): return fmt(F(int(m.group(1)),2))
@fam(r'Радиус окружности, описанной около квадрата, равен ⟨(\d*)sqrt\(2\)⟩\. Найдите длину стороны')
def sqa(m,tx,t): return str(2*int(m.group(1) or 1))
@fam(r'Периметр ромба равен (\d+), а один из углов равен ⟨(30|150)°⟩\. Найдите площадь')
def rhS(m,tx,t): a=F(int(m.group(1)),4); return fmt(a*a/2)
@fam(r'В ромбе ⟨ABCD⟩ угол ⟨ABC⟩ равен ⟨(\d+)°⟩\. Найдите угол ⟨ACD⟩')
def rhacd(m,tx,t): return fmt(F(180-int(m.group(1)),2))
@fam(r'Диагональ прямоугольника образует угол ⟨(\d+)°⟩ с одной из его сторон\. Найдите острый угол между диагоналями')
def rcd(m,tx,t): x=int(m.group(1)); a=2*x; return str(min(a,180-a))
@fam(r'Радиус вписанной в квадрат окружности равен ⟨(\d*)sqrt\(2\)⟩\. Найдите диагональ')
def sqrd(m,tx,t): return str(4*int(m.group(1) or 1))
@fam(r'Трапеция ⟨ABCD⟩ с основаниями ⟨AD⟩ и ⟨BC⟩ описана около окружности, ⟨AB=(\d+)⟩, ⟨BC=(\d+)⟩, ⟨CD=(\d+)⟩\. Найдите ⟨AD⟩')
def trc(m,tx,t): return str(int(m.group(1))+int(m.group(3))-int(m.group(2)))
@fam(r'Площадь параллелограмма равна (\d+), а две его стороны равны (\d+) и (\d+)\. Найдите его высоты\. В ответе укажите (?:бо.*?ьшую|большую) высоту')
def parh(m,tx,t): S=int(m.group(1)); return fmt(F(S,min(int(m.group(2)),int(m.group(3)))))
@fam(r'Диагонали ⟨AC⟩ и ⟨BD⟩ прямоугольника ⟨ABCD⟩ пересекаются в точке ⟨O⟩, ⟨BO=(\d+)⟩, ⟨AB=\d+⟩\. Найдите ⟨AC⟩')
def rco(m,tx,t): return str(2*int(m.group(1)))
@fam(r'В равнобедренной трапеции ⟨ABCD⟩ угол ⟨D⟩ равен ⟨(\d+)°⟩\. Найдите градусную меру угла ⟨ACD⟩, если луч ⟨AC⟩ является биссектрисой угла ⟨BAD⟩')
def trbis(m,tx,t): x=int(m.group(1)); return fmt(180-x-F(x,2))
@fam(r'Один из углов (прямоугольной трапеции|равнобедренной трапеции|параллелограмма|ромба) равен ⟨(\d+)°⟩\. Найдите (больший|меньший) угол')
def ang4(m,tx,t):
    x=int(m.group(2)); y=180-x
    if m.group(1)=='прямоугольной трапеции':
        vals=[90,x,y]
    else: vals=[x,y]
    return str(max(vals) if m.group(3)=='больший' else min(vals))
@fam(r'Сумма двух углов равнобедренной трапеции равна ⟨(\d+)°⟩\. Найдите (больший|меньший) угол')
def trsum(m,tx,t):
    s=int(m.group(1)); a=F(s,2); b=180-a; return fmt(max(a,b) if m.group(2)=='больший' else min(a,b))
@fam(r'Диагональ ⟨?(AC|BD)⟩? параллелограмма ⟨?ABCD⟩? образует с его сторонами углы, равные ⟨(\d+)°⟩ и ⟨(\d+)°⟩\. Найдите (больший|меньший) угол')
def pard2(m,tx,t):
    s=int(m.group(2))+int(m.group(3)); a,b=s,180-s; return str(max(a,b) if m.group(4)=='больший' else min(a,b))
@fam(r'Диагональ ⟨AC⟩ ромба ⟨ABCD⟩ равна (\d+), а ⟨tgBCA=([\d,]+)⟩\. Найдите площадь')
def rhtg(m,tx,t): d=int(m.group(1)); tg=num(m.group(2)); d2=d*tg; return fmt(F(d)*d2/2)
@fam(r'Четырёхугольник ⟨ABCD⟩ вписан в окружность\. Угол ⟨(ABC|ABD)⟩ равен ⟨(\d+)°⟩, угол ⟨CAD⟩ равен ⟨(\d+)°⟩\. Найдите угол ⟨(ABD|ABC)⟩')
def cq(m,tx,t): x,y=int(m.group(2)),int(m.group(3)); return str(x-y if m.group(1)=='ABC' else x+y)
@fam(r'Центр окружности, описанной около треугольника ⟨ABC⟩, лежит на стороне ⟨AB⟩\. Найдите угол ⟨ABC⟩, если угол ⟨BAC⟩ равен ⟨(\d+)°⟩')
def cab(m,tx,t): return str(90-int(m.group(1)))
@fam(r'Найдите площадь квадрата, описанного около окружности радиуса (\d+)')
def sqc(m,tx,t): r=int(m.group(1)); return str(4*r*r)
@fam(r'Периметр треугольника равен (\d+), одна из сторон равна \d+, а радиус вписанной в него окружности равен (\d+)\. Найдите площадь')
def pr_(m,tx,t): return fmt(F(int(m.group(1)),2)*int(m.group(2)))
@fam(r'отрезки ⟨AC⟩ и ⟨BD —⟩ диаметры\. Угол ⟨AOD⟩ равен ⟨(\d+)°⟩\. Найдите угол ⟨ACB⟩')
def dia1(m,tx,t): return fmt(F(180-int(m.group(1)),2))
@fam(r'Отрезки ⟨AC⟩ и ⟨BD —⟩ диаметры окружности с центром в точке ⟨O⟩\. Угол ⟨ACB⟩ равен ⟨(\d+)°⟩\. Найдите угол ⟨AOD⟩')
def dia2(m,tx,t): return str(180-2*int(m.group(1)))
@fam(r'Угол ⟨A⟩ четырёхугольника ⟨ABCD⟩, вписанного в окружность, равен ⟨(\d+)°⟩\. Найдите угол ⟨C⟩')
def cqa(m,tx,t): return str(180-int(m.group(1)))
@fam(r'по разные стороны от диаметра ⟨AB⟩ взяты точки ⟨M⟩ и ⟨N⟩\. Известно, что ⟨∠NBA=(\d+)°⟩\. Найдите угол ⟨NMB⟩')
def dmn(m,tx,t): return str(90-int(m.group(1)))
@fam(r'Центр окружности, описанной около треугольника ⟨ABC⟩, лежит на стороне ⟨AB⟩\. Радиус окружности равен '+N+r'\. Найдите ⟨(AC|BC)⟩, если ⟨(?:AC|BC)=(\d+)⟩')
def cab2(m,tx,t):
    d=2*num(m.group(1)); v=d*d-int(m.group(3))**2
    r=math.isqrt(int(v)) if v.denominator==1 else None
    return str(r) if r is not None and r*r==v else None
@fam(r'Четырёхугольник ⟨ABCD⟩ описан около окружности, ⟨AB=(\d+)⟩, ⟨BC=(\d+)⟩, ⟨CD=(\d+)⟩\. Найдите ⟨AD⟩')
def tq(m,tx,t): return str(int(m.group(1))+int(m.group(3))-int(m.group(2)))
@fam(r'Точки ⟨O⟩ и ⟨C⟩ лежат в одной полуплоскости относительно прямой ⟨AB⟩\. Найдите угол ⟨ACB⟩, если угол ⟨AOB⟩ равен ⟨(\d+)°⟩')
def ins(m,tx,t): return fmt(F(int(m.group(1)),2))
@fam(r'Синус угла между стороной и диагональю прямоугольника равен 0,8\. Диаметр описанной около него окружности равен (\d+)\. Найдите площадь')
def rcs(m,tx,t): d=int(m.group(1)); return fmt(F(12,25)*d*d)
@fam(r'Касательные в точках ⟨A⟩ и ⟨B⟩ к окружности с центром в точке ⟨O⟩ пересекаются под углом ⟨(\d+)°⟩\. Найдите угол ⟨ABO⟩')
def tang(m,tx,t): return fmt(F(int(m.group(1)),2))
@fam(r'Два катета прямоугольного треугольника равны (\d+) и (\d+)\. Найдите площадь')
def rts(m,tx,t): return fmt(F(int(m.group(1))*int(m.group(2)),2))
@fam(r'известно, что ⟨AB=(\d+)⟩, ⟨BC=(\d+)⟩, ⟨sin∠ABC=\((\d+)\)/\((\d+)\)⟩\. Найдите площадь')
def tsin(m,tx,t): return fmt(F(int(m.group(1))*int(m.group(2))*int(m.group(3)),2*int(m.group(4))))
@fam(r'Сторона треугольника равна (\d+), а высота, проведённая к этой стороне, равна (\d+)\. Найдите площадь')
def tah(m,tx,t): return fmt(F(int(m.group(1))*int(m.group(2)),2))
@fam(r'Точка ⟨O⟩ является серединой стороны ⟨CD⟩ квадрата ⟨ABCD⟩\. Радиус окружности с центром в точке ⟨O⟩, проходящей через вершину ⟨A⟩, равен '+N+r'\. Найдите площадь')
def sqO2(m,tx,t): r=num(m.group(1)); return fmt(F(4,5)*r*r)
@fam(r'Площадь параллелограмма равна (\d+), а две его стороны равны (\d+) и (\d+)\. Найдите его высоты\. В ответе укажите меньшую')
def parh2(m,tx,t): return fmt(F(int(m.group(1)),max(int(m.group(2)),int(m.group(3)))))
@fam(r'Синус угла между стороной и диагональю прямоугольника равен '+N+r'\. Диаметр описанной около него окружности равен (\d+)\. Найдите площадь')
def rcs2(m,tx,t):
    s=num(m.group(1)); c2=1-s*s; import fractions
    c=F(math.isqrt(c2.numerator),math.isqrt(c2.denominator))
    if c*c!=c2: return None
    d=int(m.group(2)); return fmt(d*d*s*c)
@fam(r'угол ⟨C⟩ равен ⟨(150|30)°⟩, ⟨AB=(\d+)⟩\. Найдите радиус окружности, описанной')
def rsin2(m,tx,t): return m.group(2)
@fam(r'В равнобедренной трапеции с основаниями ⟨AD⟩ и ⟨BC⟩ угол ⟨D⟩ равен ⟨(\d+)°⟩\. Диагональ ⟨AC⟩ образует со стороной ⟨(AB|СD|CD)⟩ угол ⟨(\d+)°⟩\. Сколько градусов составляет угол между этой диагональю и меньшим основанием')
def trd2(m,tx,t):
    x,y=int(m.group(1)),int(m.group(3)); return str(x-y if m.group(2)=='AB' else 180-x-y)
@fam(r'Точка ⟨O⟩ является серединой стороны ⟨CD⟩ квадрата ⟨ABCD⟩\. Радиус окружности с центром в точке ⟨O⟩, проходящей через вершину ⟨A⟩, равен ⟨(\d*)sqrt\((\d+)\)⟩\. Найдите площадь')
def sqO3(m,tx,t): k=int(m.group(1) or 1); r2=k*k*int(m.group(2)); return fmt(F(4*r2,5))
