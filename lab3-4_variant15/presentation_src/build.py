"""Builds the lab 3-4 defence deck on the Welcome Winter (Slidesgo) template."""
import copy, json, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'a')
META = json.load(open(os.path.join(A, 'meta.json')))
NAVY, SLATE, SKY, ICE, RED, BEIGE = '212D35', '567185', '8BB6C5', 'BDD5DC', 'CD5E62', 'D1C4B0'
FONT = 'Montserrat'

prs = Presentation(os.path.join(HERE, 'template_ru.pptx'))
TPL = list(prs.slides)  # original 9 template slides, removed at the end
LAY = {l.name: l for l in prs.slide_layouts}


def rgb(h):
    return RGBColor.from_string(h)


def max_id(slide):
    return max([int(e.get('id')) for e in slide.shapes._spTree.iter(qn('p:cNvPr'))] + [1])


def copy_shape(src_slide_idx, name, dst, dx=0, dy=0, scale=None, x=None, y=None):
    src = [s for s in TPL[src_slide_idx].shapes if s.name == name][0]
    el = copy.deepcopy(src._element)
    nid = max_id(dst) + 1
    for c in el.iter(qn('p:cNvPr')):
        c.set('id', str(nid)); nid += 1
    dst.shapes._spTree.append(el)
    shp = dst.shapes[-1]
    if scale:
        shp.width, shp.height = int(shp.width * scale), int(shp.height * scale)
    if x is not None:
        shp.left, shp.top = Inches(x), Inches(y)
    elif dx or dy:
        shp.left, shp.top = shp.left + Inches(dx), shp.top + Inches(dy)
    return shp


def style_run(r, size=None, bold=None, color=NAVY, italic=None, font=FONT):
    f = r.font
    f.name = font
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    if color: f.color.rgb = rgb(color)


def fill(tf, paras, size=12, bold=False, color=NAVY, align=None, spacing=None, anchor=None):
    """paras: list of paragraphs; each is a str or a list of (text, {opts}) runs."""
    tf.clear()
    if anchor is not None:
        tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if align is not None: p.alignment = align
        if spacing: p.space_after = Pt(spacing)
        runs = [(para, {})] if isinstance(para, str) else para
        for text, o in runs:
            r = p.add_run(); r.text = text
            style_run(r, o.get('size', size), o.get('bold', bold), o.get('color', color), o.get('italic'))
    return tf


def bullets(tf, items, size=12, color=NAVY, gap=6):
    fill(tf, items, size=size, color=color, spacing=gap)
    for p in tf.paragraphs:
        pPr = p._p.get_or_add_pPr()
        pPr.set('marL', '228600'); pPr.set('indent', '-228600')
        for tag in ('a:buNone', 'a:buChar', 'a:buClr', 'a:buFont', 'a:buSzPct'):
            for e in pPr.findall(qn(tag)): pPr.remove(e)
        buClr = etree.SubElement(pPr, qn('a:buClr')); c = etree.SubElement(buClr, qn('a:srgbClr')); c.set('val', RED)
        buSz = etree.SubElement(pPr, qn('a:buSzPct')); buSz.set('val', '100000')
        buFont = etree.SubElement(pPr, qn('a:buFont')); buFont.set('typeface', 'Arial')
        bu = etree.SubElement(pPr, qn('a:buChar')); bu.set('char', '●')
        # buClr/buSzPct/buFont/buChar must precede tabLst/defRPr: move any defRPr to the end
        for e in pPr.findall(qn('a:defRPr')): pPr.remove(e); pPr.append(e)


def tb(slide, x, y, w, h, paras, size=12, bold=False, color=NAVY, align=None, anchor=MSO_ANCHOR.TOP, wrap=True, spacing=None):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame; tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    fill(tf, paras, size, bold, color, align, spacing, anchor)
    return s


def img(slide, key, x, y, w=None, h=None, pt=None):
    m = META[key]
    if pt:  # formula: rendered at 40px (=30pt); scale to `pt`
        w = m['w'] / 96 * pt / 30
    if w and not h: h = w * m['h'] / m['w']
    if h and not w: w = h * m['w'] / m['h']
    slide.shapes.add_picture(os.path.join(A, key + '.png'), Inches(x), Inches(y), Inches(w), Inches(h))
    return w, h


def title(slide, text, size=24, ph_idx=None):
    ph = None
    for s in slide.placeholders:
        t = s.placeholder_format.type
        if (ph_idx is not None and s.placeholder_format.idx == ph_idx) or (ph_idx is None and s.top < Inches(0.8) and s.width > Inches(5)):
            ph = s; break
    fill(ph.text_frame, [text], size=size, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    return ph


def ph(slide, idx):
    return [s for s in slide.placeholders if s.placeholder_format.idx == idx][0]


def drop_empty(slide):
    for s in list(slide.placeholders):
        if not s.text_frame.text.strip():
            s._element.getparent().remove(s._element)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def new(layout):
    return prs.slides.add_slide(LAY[layout])


def bignum(slide, x, y, w, text, size=40, color=RED, align=PP_ALIGN.LEFT):
    return tb(slide, x, y, w, 0.8, [text], size=size, bold=True, color=color, align=align)


def rrect(slide, x, y, w, h, line=RED, fillc=None, lw=1.5, radius=0.5):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = radius
    if fillc: s.fill.solid(); s.fill.fore_color.rgb = rgb(fillc)
    else: s.fill.background()
    if line: s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
    else: s.line.fill.background()
    s.shadow.inherit = False
    return s


# ======================================================================
# 1. Title
s = new('TITLE')
fill(ph(s, 0).text_frame, [[('Две стадии', {'size': 44, 'bold': True})],
                           [('от скрытого времени к прогнозу', {'size': 18, 'bold': False, 'color': SLATE})]], color=NAVY)
_sp = ph(s, 1); _sp._element.getparent().remove(_sp._element)
tb(s, 0.78, 3.72, 4.9, 0.4, ['Лабораторная работа № 3–4 · Теория вероятностей'], size=12, color=NAVY)
tb(s, 0.78, 4.12, 4.9, 0.7, [[('ФБИТ · вариант 15', {'bold': True, 'color': RED})], 'Горбатко Вероника · Серова Марина'], size=12, spacing=3)
copy_shape(0, 'Google Shape;2228;p39', s)
notes(s, 'Здравствуйте! Мы — Вероника Горбатко и Марина Серова, направление ФБИТ, вариант 15. '
         'Лабораторная «Две стадии»: сообщение проходит два приёмника, а мы видим только суммарное время. Расскажем, что из него можно выжать.')

# 2. Contents
s = new('BLANK_1_1_1_1_2')
title(s, 'Содержание', size=28)
rows = [('01', 'Наблюдения', '13 замеров полного времени и датчик B'),
        ('02', 'Модель', 'законы стадий, условная плотность, свёртка'),
        ('03', 'Риск', 'порог τ, ускорение приёмников, контроль'),
        ('04', 'Большие партии', 'ЗБЧ и ЦПТ для партии из 100 проходов')]
for i, (n, t, d) in enumerate(rows):
    y = 1.45 + i * 0.8
    tb(s, 1.59, y, 1.19, 0.55, [n], size=30, bold=True, color=RED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 3.05, y, 2.5, 0.55, [t], size=18, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, 5.63, y, 2.9, 0.55, [d], size=10.5, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
drop_empty(s)
notes(s, 'План: сначала наблюдения и роль датчика B, затем вероятностная модель, условное распределение и свёртка, '
         'потом риск опоздания и выбор приёмника для ускорения, в конце — партии проходов, ЗБЧ и ЦПТ.')

# 3. Story
s = new('CUSTOM_2')
title(s, 'Путь тревожного сообщения')
nodes = [('i_env', 'A · датчик', [('отправляет тревогу', {})]),
         ('i_tw1', 'R1 · приёмник 1', [('X', {'bold': True, 'color': RED}), (' ~ U(0; 753,984) мс', {})]),
         ('i_tw2', 'R2 · приёмник 2', [('Y', {'bold': True, 'color': SLATE}), (' ~ U(0; 448,8) мс', {})]),
         ('i_house', 'C · центр', [('тревога принята', {})])]
xs = [1.55, 3.85, 6.15, 8.45]
for (key, t, sub), cx in zip(nodes, xs):
    img(s, key, cx - 0.6, 1.3, w=1.2)
    tb(s, cx - 1.1, 2.6, 2.2, 0.35, [t], size=13, bold=True, align=PP_ALIGN.CENTER)
    tb(s, cx - 1.1, 2.95, 2.2, 0.35, [sub], size=10.5, align=PP_ALIGN.CENTER)
for a, b in zip(xs, xs[1:]):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(a + 0.72), Inches(1.9), Inches(b - 0.72), Inches(1.9))
    c.line.color.rgb = rgb(SKY); c.line.width = Pt(2.25); c.line.dash_style = 4
    ln = c.line._get_or_add_ln(); te = etree.SubElement(ln, qn('a:tailEnd')); te.set('type', 'triangle'); te.set('w', 'med'); te.set('len', 'med')
p = rrect(s, 1.75, 3.75, 6.5, 0.62, line=RED)
fill(p.text_frame, [[('Центр видит только полное время  ', {}), ('T = X + Y', {'bold': True, 'color': RED, 'size': 16})]], size=13, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 1.75, 4.45, 6.5, 0.35, ['в среднем E T = (P₁ + P₂) / 2 = 601,39 мс'], size=11, color=SLATE, align=PP_ALIGN.CENTER)
notes(s, 'Датчик A отправляет тревогу. На каждом приёмнике сообщение ждёт ближайшего окна передачи: на R1 ожидание X равномерно от 0 до 753,984 мс, '
         'на R2 ожидание Y — от 0 до 448,8 мс. Центр C видит только полное время T = X + Y, в среднем 601,39 мс.')

# 4. Stage 1
s = new('CUSTOM_2')
title(s, 'Этап 1: только полное время', size=24)
img(s, 'ch_stage1', 0.75, 1.3, w=5.3)
tb(s, 0.75, 4.55, 5.3, 0.3, [[('■ ', {'color': RED}), ('быстрее 600 мс     ', {}), ('■ ', {'color': SKY}), ('медленнее', {})]], size=10, align=PP_ALIGN.CENTER)
bignum(s, 6.35, 1.35, 2.9, '6 / 13', size=44)
tb(s, 6.4, 2.25, 2.85, 0.8, ['проходов быстрее 600 мс: выборочная доля 0,46'], size=13, bold=True)
tb(s, 6.4, 3.05, 2.85, 1.3, ['По модели F(600) ≈ 0,50. Тринадцать замеров дают лишь оценку вероятности, расхождение в пределах случайности.'], size=10.5, color=SLATE)
notes(s, 'На первом этапе записали 13 значений полного времени. Шесть меньше 600 мс — доля 0,46; по модели F(600) около 0,50. '
         'Это выборочная доля по 13 замерам, а не вероятность, расхождение случайно.')

# 5. Meme: one does not simply
s = new('ONE_COLUMN_TEXT')
img(s, 'm_odns', 0.35, 1.0, w=4.15)
fill(ph(s, 0).text_frame, ['Одно T — много пар (X, Y)'], size=24, bold=True)
bullets(ph(s, 1).text_frame, ['600 = 500 + 100 = 300 + 300 = 152 + 448 …',
                              'по сумме не видно, какая стадия задержала сообщение',
                              'нужен промежуточный датчик B: он фиксирует момент между R1 и R2'], size=12.5, gap=10)
notes(s, 'Главный вывод первого этапа: по одному T нельзя понять, какая стадия задержала сообщение — одну и ту же сумму дают разные пары (X, Y). '
         'Поэтому нужен датчик B между приёмниками.')

# 6. Sensor B
s = new('CUSTOM_2')
title(s, 'Датчик B разделил T на X и Y')
img(s, 'ch_sensor', 0.7, 1.3, w=5.4)
tb(s, 0.7, 4.6, 5.4, 0.3, [[('■ ', {'color': RED}), ('X — ожидание на R1     ', {}), ('■ ', {'color': SLATE}), ('Y — ожидание на R2', {})]], size=10, align=PP_ALIGN.CENTER)
bignum(s, 6.45, 1.4, 2.8, '9 / 12', size=44)
tb(s, 6.5, 2.3, 2.75, 1.0, ['проходов, в которых X > Y: у R1 период длиннее, он задерживает чаще'], size=12.5, bold=True)
tb(s, 6.5, 3.4, 2.75, 1.0, [[('Запись № 14: ', {}), ('131,57', {'bold': True, 'color': RED}), (' + ', {}), ('371,92', {'bold': True, 'color': SLATE}), (' = 503,49 мс', {})]], size=10.5)
notes(s, 'Подключили датчик B — теперь каждое T раскладывается на X и Y. В 9 проходах из 12 X больше Y: у R1 период длиннее. '
         'Например, запись 14: 131,57 плюс 371,92 даёт 503,49 мс.')

# 7. Model + Drake
s = new('CUSTOM_2')
title(s, 'Две независимые равномерные задержки', size=22)
tb(s, 0.75, 1.25, 5.0, 0.9, ['Сообщение попадает в случайную фазу расписания и ждёт ближайшего окна, поэтому ожидание равномерно. Стенд заново и независимо разыгрывает фазы обоих приёмников перед каждым опытом, поэтому X и Y независимы.'], size=10.5, color=SLATE)
img(s, 'model', 0.8, 2.12, pt=17)
tb(s, 0.8, 2.62, 5.0, 0.3, [[('P₁ = 753,984 мс', {'bold': True, 'color': RED}), ('      ', {}), ('P₂ = 448,8 мс', {'bold': True, 'color': SLATE})]], size=12)
img(s, 'joint', 0.8, 3.1, pt=15)
img(s, 'et', 0.8, 3.85, pt=16)
img(s, 'm_drake', 5.95, 1.05, w=3.25)
notes(s, 'Модель: X равномерна на [0; P1], Y — на [0; P2], они независимы, поэтому совместная плотность постоянна и равна 1/(P1·P2) на прямоугольнике. '
         'Среднее полного времени — (P1 + P2)/2 = 601,39 мс.')

# 8. Conditional
s = new('CUSTOM_2')
title(s, 'Что скрывает известное полное время', size=22)
img(s, 'ch_cond', 0.55, 1.25, w=4.3)
tb(s, 5.0, 1.25, 4.3, 0.3, [[('1. ', {'bold': True, 'color': RED}), ('Замена переменных', {'bold': True})]], size=12)
img(s, 'jac', 5.05, 1.58, pt=12)
tb(s, 5.0, 2.17, 4.3, 0.3, [[('2. ', {'bold': True, 'color': RED}), ('При T = t величина X равномерна', {'bold': True})]], size=12)
img(s, 'cond', 5.05, 2.5, pt=12.5)
tb(s, 5.0, 3.12, 4.3, 0.3, [[('3. ', {'bold': True, 'color': RED}), ('Доля отрезка правее середины', {'bold': True})]], size=12)
img(s, 'p67', 5.05, 3.45, pt=12)
bignum(s, 5.0, 4.0, 1.7, '0,67', size=36)
tb(s, 6.55, 4.07, 2.75, 0.75, ['при T = E T: R1 занял от 152,6 до 601,4 мс, ⅔ отрезка правее середины'], size=9.5, color=SLATE)
notes(s, 'Делаем замену (X, Y) → (X, T), якобиан равен 1. Делим совместную плотность на плотность T: при известном t величина X равномерна '
         'на отрезке от max(0, t − P2) до min(t, P1). На рисунке это отрезок прямой x + y = t внутри прямоугольника. '
         'Для t = 601,39 мс отрезок от 152,6 до 601,4, и вероятность, что первая стадия заняла больше половины времени, равна t/(2·P2) = 0,67.')

# 9. Convolution
s = new('CUSTOM_2')
title(s, 'Плотность суммы — трапеция')
img(s, 'conv', 0.8, 1.35, pt=14)
img(s, 'trap', 0.8, 2.15, pt=12.5)
tb(s, 0.8, 4.35, 4.3, 0.5, ['Пределы интегрирования — пересечение [0; P₁] и [t − P₂; t]'], size=10, color=SLATE)
img(s, 'ch_trap', 4.95, 1.3, w=4.35)
notes(s, 'Плотность суммы находим свёрткой. Пределы интегрирования — пересечение отрезков, поэтому получается трапеция: '
         'линейный рост до P2, плато высотой 1/P1, затем линейное убывание до P1 + P2.')

# 10. Big numbers: threshold and risk
s = new('BLANK_1_1_1_1_1_1_3')
title(s, 'Порог опоздания и риск', ph_idx=4)
fill(ph(s, 0).text_frame, ['τ = 932,16 мс'], size=36, bold=True, color=RED, align=PP_ALIGN.CENTER)
fill(ph(s, 1).text_frame, ['порог: τ = 1,55 · E T'], size=13, align=PP_ALIGN.CENTER)
fill(ph(s, 2).text_frame, ['q₀ = 0,108'], size=36, bold=True, color=RED, align=PP_ALIGN.CENTER)
fill(ph(s, 3).text_frame, ['риск опоздания: примерно каждое девятое сообщение'], size=13, align=PP_ALIGN.CENTER)
notes(s, 'Общий порог опоздания τ = 1,55·E T = 932,16 мс. Вероятность его превысить в исходном режиме q0 = 0,108 — примерно каждое девятое сообщение.')

# 11. Tail + this is fine
s = new('CUSTOM_2')
title(s, 'Риск — площадь хвоста трапеции', size=22)
img(s, 'ch_tail', 0.55, 1.3, w=4.75)
img(s, 'q', 5.4, 1.35, pt=14)
img(s, 'q0', 5.4, 2.05, pt=12)
img(s, 'm_fine', 5.25, 2.75, w=3.95)
tb(s, 0.7, 4.3, 4.5, 0.5, ['хвост — прямоугольный треугольник с катетом P₁ + P₂ − τ = 270,6 мс'], size=10.5, color=SLATE, align=PP_ALIGN.CENTER)
notes(s, 'Вероятность опоздания — площадь хвоста трапеции правее τ. Хвост — треугольник с катетом P1 + P2 − τ = 270,6 мс, '
         'отсюда q = (P1 + P2 − τ)² / (2·P1·P2) = 0,108.')

# 12. Acceleration: progress bars (template slide 9 style)
s = new('BLANK_1_1_1_1_1_1')
title(s, 'Ускоряем один приёмник на 25 %', ph_idx=3, size=24)
data = [(0, 4, 1, '10,8 %', 0.108, 'Исходный режим', 'q₀ = 0,108'),
        (14, 5, 6, '1,3 %', 0.0133, 'R1: период × 0,75', 'q₁ = 0,013 · снижение на 9,49 п.п.'),
        (15, 7, 8, '4,9 %', 0.0494, 'R2: период × 0,75', 'q₂ = 0,049 · снижение на 5,88 п.п.')]
bar_names = [('Google Shape;3494;p71', 'Google Shape;3495;p71'), ('Google Shape;3496;p71', 'Google Shape;3497;p71'), ('Google Shape;3498;p71', 'Google Shape;3499;p71')]
for (pi, ti, si, pct, v, t, sub), (outer, inner) in zip(data, bar_names):
    fill(ph(s, pi).text_frame, [pct], size=26, bold=True, color=RED)
    fill(ph(s, ti).text_frame, [t], size=16, bold=True, align=PP_ALIGN.RIGHT)
    fill(ph(s, si).text_frame, [sub], size=10.5, align=PP_ALIGN.RIGHT)
    copy_shape(8, outer, s)
    ib = copy_shape(8, inner, s)
    ib.width = Inches(max(0.12, 1.98 * v / 0.12))
tb(s, 0.8, 4.3, 8.4, 0.45, [[('Выгоднее ускорять ', {}), ('R1', {'bold': True, 'color': RED}), (': абсолютное снижение риска 9,49 п.п. против 5,88 п.п.', {})]], size=12.5, align=PP_ALIGN.CENTER)
drop_empty(s)
notes(s, 'Можно на 25 % сократить период одного приёмника. При ускорении R1 риск падает до 0,013, то есть на 9,49 процентного пункта; '
         'при ускорении R2 — до 0,049, на 5,88 п.п. Значит, ускорять выгоднее R1.')

# 13. Why R1 + two buttons
s = new('ONE_COLUMN_TEXT')
img(s, 'm_buttons', 0.85, 0.45, h=4.75)
fill(ph(s, 0).text_frame, ['Почему выигрывает R1'], size=24, bold=True)
bullets(ph(s, 1).text_frame, ['риск — площадь треугольного хвоста с катетом P₁ + P₂ − τ = 270,6 мс',
                              'сжатие R1 укорачивает катет на 188,5 мс, R2 — только на 112,2 мс',
                              'площадь падает как квадрат катета: 0,108 → 0,013 у R1 и 0,049 у R2'], size=12.5, gap=10)
notes(s, 'Почему R1: риск — площадь треугольного хвоста. Сжатие R1 на 25 % укорачивает его катет на 188,5 мс, сжатие R2 — на 112,2 мс, '
         'а площадь зависит от катета квадратично.')

# 14. Control table
s = new('CUSTOM_2')
title(s, 'Контрольная серия: 120 одинаковых пар (X, Y)', size=21)
rows = [('Режим', 'Расчёт q', 'Опозданий из 120', 'Частота'),
        ('Исходный', '0,108', '12', '0,100'),
        ('R1 × 0,75', '0,013', '1', '0,008'),
        ('R2 × 0,75', '0,049', '7', '0,058')]
gf = s.shapes.add_table(4, 4, Inches(0.9), Inches(1.4), Inches(8.2), Inches(2.4))
tbl = gf.table
tblPr = tbl._tbl.tblPr
for k in ('firstRow', 'bandRow'): tblPr.set(k, '0')
for e in tblPr.findall(qn('a:tableStyleId')): tblPr.remove(e)
widths = [2.3, 1.9, 2.2, 1.8]
for j, wdt in enumerate(widths): tbl.columns[j].width = Inches(wdt)


def ln(tag, show):
    e = etree.Element(qn(tag)); e.set('w', '19050')
    if show:
        sf = etree.SubElement(e, qn('a:solidFill')); c = etree.SubElement(sf, qn('a:srgbClr')); c.set('val', RED)
    else:
        etree.SubElement(e, qn('a:noFill'))
    return e


for i, row in enumerate(rows):
    tbl.rows[i].height = Inches(0.6)
    for j, val in enumerate(row):
        cell = tbl.cell(i, j)
        fill(cell.text_frame, [val], size=15 if i == 0 else 13, bold=(i == 0 or j == 0), color=NAVY, align=PP_ALIGN.CENTER)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tcPr = cell._tc.get_or_add_tcPr()
        for e in list(tcPr): tcPr.remove(e)
        tcPr.append(ln('a:lnL', j > 0)); tcPr.append(ln('a:lnR', j < 3)); tcPr.append(ln('a:lnT', i > 0)); tcPr.append(ln('a:lnB', i < 3))
        etree.SubElement(tcPr, qn('a:noFill'))
tb(s, 0.9, 4.05, 8.2, 0.6, ['Частоты близки к расчёту, и порядок режимов совпал: ускорять нужно R1.'], size=12.5, bold=True, align=PP_ALIGN.CENTER)
notes(s, 'Проверили расчёт контрольной серией: одни и те же 120 пар (X, Y) прогнали через три режима. Опозданий 12, 1 и 7; '
         'частоты 0,100, 0,008 и 0,058 близки к расчётным 0,108, 0,013 и 0,049.')

# 15. CLT
s = new('CUSTOM_2')
title(s, 'ЦПТ для партии из 100 проходов', size=24)
img(s, 'musig', 0.75, 1.35, pt=13)
img(s, 'clt', 0.75, 2.05, pt=13)
img(s, 'phi', 0.75, 2.7, pt=10.5)
bignum(s, 0.75, 3.35, 1.8, '0,829', size=32)
tb(s, 0.8, 4.0, 1.9, 0.6, ['прогноз ЦПТ до моделирования'], size=10, color=SLATE)
bignum(s, 2.85, 3.35, 1.8, '0,837', size=32, color=SLATE)
tb(s, 2.9, 4.0, 2.0, 0.6, ['стенд: 251 из 300 партий'], size=10, color=SLATE)
img(s, 'ch_clt', 5.1, 1.3, w=4.2)
tb(s, 5.1, 4.0, 4.2, 0.5, [[('■ ', {'color': SLATE}), ('средние ≤ b    ', {}), ('■ ', {'color': SKY}), ('средние > b    ', {}), ('— ', {'color': RED, 'bold': True}), ('N(μ, σ²/100)', {})]], size=9.5, align=PP_ALIGN.CENTER)
notes(s, 'ЦПТ: средняя по партии из 100 проходов примерно нормальна со средним 601,39 и стандартным отклонением σ/10 = 25,33 мс. '
         'Вероятность, что среднее не превысит 1,04μ = 625,45 мс, — Φ(0,9497) = 0,829. На стенде из 300 партий так вышло в 251, то есть 0,837.')

# 16. Pigeon
s = new('ONE_COLUMN_TEXT')
img(s, 'm_pigeon', 0.4, 0.7, w=3.95)
fill(ph(s, 0).text_frame, ['Прогноз 0,829 — стенд 0,837'], size=22, bold=True)
bullets(ph(s, 1).text_frame, ['расхождение 0,8 п.п.: случайный разброс 300 партий и приближённость ЦПТ при конечном n',
                              'сам T — трапеция, а среднее 100 проходов уже почти нормально',
                              'среднее время партии — не время завершения всей параллельной партии'], size=12, gap=10)
notes(s, 'Расхождение 0,8 п.п. объясняется случайным разбросом 300 партий и тем, что ЦПТ — приближение. '
         'Важно: среднее индивидуальное время партии не равно времени завершения всей партии, там работал бы максимум.')

# 17. LLN columns
s = new('CUSTOM_2')
title(s, 'Чем больше партия, тем уже разброс', size=24)
cols = [('ch_n5', 'n = 5', 'σ/√n ≈ 113 мс', 'стенд 0,603 · ЦПТ 0,584'),
        ('ch_n20', 'n = 20', 'σ/√n ≈ 57 мс', 'стенд 0,620 · ЦПТ 0,665'),
        ('ch_n100', 'n = 100', 'σ/√n ≈ 25 мс', 'стенд 0,837 · ЦПТ 0,829')]
for i, (k, t, a, b) in enumerate(cols):
    x = 0.85 + i * 2.85
    img(s, k, x, 1.3, w=2.55)
    tb(s, x, 2.95, 2.55, 0.4, [t], size=17, bold=True, color=RED, align=PP_ALIGN.CENTER)
    tb(s, x, 3.35, 2.55, 0.7, [[(a, {'bold': True})], b], size=10.5, align=PP_ALIGN.CENTER, spacing=2)
tb(s, 0.85, 4.25, 8.3, 0.55, ['ЗБЧ: средние партий стягиваются к μ = 601,4 мс. ЦПТ: их распределение всё ближе к нормальному, хотя сам T — трапеция.'], size=11, color=SLATE, align=PP_ALIGN.CENTER)
notes(s, 'Закон больших чисел: чем больше партия, тем уже разброс средних — 113, 57 и 25 мс для партий из 5, 20 и 100 проходов. '
         'На маленьких партиях нормальное приближение грубее: 0,603 против 0,584 при n = 5 и 0,620 против 0,665 при n = 20.')

# 18. Doge meme
s = new('CUSTOM_11')
img(s, 'm_doge', 1.15, 0.75, w=4.6)
tb(s, 6.05, 1.45, 3.3, 0.9, ['ЗБЧ в одной картинке'], size=22, bold=True)
tb(s, 6.05, 2.45, 3.3, 1.8, [[('Один проход: ', {}), ('σ = 253 мс', {'bold': True, 'color': SLATE})],
                             [('Среднее 100 проходов: ', {}), ('σ/10 = 25 мс', {'bold': True, 'color': RED})],
                             'Разброс среднего падает как 1/√n.'], size=12.5, spacing=10)
notes(s, 'Итог по ЗБЧ одной картинкой: разброс одного прохода 253 мс, а среднего по 100 проходам — в 10 раз меньше, 25 мс.')

# 19. Summary with mugs
s = new('BLANK_1_1_1_1')
title(s, 'Что мы выяснили', ph_idx=8, size=26)
items = [(0, 1, 'Нужен датчик B', 'по одному T стадии не разделить; с B видно: X > Y в 9 из 12'),
         (2, 3, 'X при T = t равномерна', 'при T = E T вероятность X > T/2 равна 0,67'),
         (4, 5, 'Ускорять R1', 'риск 0,108 → 0,013 против 0,049 у R2; контроль: 12, 1 и 7 из 120'),
         (6, 7, 'ЦПТ работает', 'прогноз 0,829, стенд 251 из 300 = 0,837')]
for ti, si, t, d in items:
    fill(ph(s, ti).text_frame, [t], size=15, bold=True, color=RED, align=PP_ALIGN.CENTER); ph(s, ti).text_frame.word_wrap = True
    sp = ph(s, si); tsh = ph(s, ti)
    x = tsh.left / 914400; y = sp.top / 914400 - 0.05
    sp._element.getparent().remove(sp._element)
    tb(s, x, y, 2.82, 0.8, [d], size=10.5, align=PP_ALIGN.CENTER)
copy_shape(5, 'Google Shape;2755;p52', s)
copy_shape(5, 'Google Shape;2764;p52', s)
notes(s, 'Итоги. По одному T вклад стадий не определить, нужен датчик B. При известном T первая задержка равномерна, при T = E T вероятность, '
         'что она больше половины, равна 0,67. Ускорять выгоднее R1. ЦПТ дала 0,829, стенд — 0,837.')

# 20. Thanks
s = new('TITLE')
fill(ph(s, 0).text_frame, [[('Спасибо!', {'size': 54, 'bold': True})],
                           [('С наступающим 2027 годом!', {'size': 18, 'bold': False, 'color': SLATE})]], color=NAVY)
fill(ph(s, 1).text_frame, ['Готовы ответить на вопросы'], size=13, color=RED, bold=True)
img(s, 'm_leo', 5.45, 1.05, w=4.0)
notes(s, 'Спасибо за внимание! С наступающим Новым годом. Готовы ответить на вопросы.')

# ---------------- remove the original template slides ----------------
sldIdLst = prs.slides._sldIdLst
for sldId in list(sldIdLst)[:len(TPL)]:
    prs.part.drop_rel(sldId.rId)
    sldIdLst.remove(sldId)

prs.core_properties.title = 'Две стадии — ЛР 3-4, ФБИТ, вариант 15'
prs.core_properties.author = 'Горбатко Вероника, Серова Марина'
out = os.path.join(HERE, 'deck_ww.pptx')
prs.save(out)
print('saved', out, len(prs.slides))
