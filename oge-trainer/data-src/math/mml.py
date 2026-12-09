import re, html as H
import lxml.html
WRAP=[False]
def _t(e):
    return (e.text or '')
def lin(e):
    tag = e.tag if isinstance(e.tag, str) else ''
    kids = [c for c in e if isinstance(c.tag, str)]
    if tag in ('mi','mn','mtext','ms'):
        s = ''.join(e.itertext())
        return s.replace('\xa0',' ')
    if tag == 'mo':
        s = ''.join(e.itertext()).strip()
        return {'−':'-','⋅':'*','·':'*','×':'*',':':':','∶':':'}.get(s, s)
    if tag == 'mspace': return ' '
    if tag == 'mfrac':
        a, b = kids[0], kids[1]
        return (f'(({lin(a)})/({lin(b)}))' if WRAP[0] else f'({lin(a)})/({lin(b)})')
    if tag == 'msqrt': return 'sqrt(' + ''.join(lin(c) for c in kids) + ')'
    if tag == 'mroot': return f'root[{lin(kids[1])}]({lin(kids[0])})'
    if tag == 'msup': return f'{wrap(kids[0])}^({lin(kids[1])})'
    if tag == 'msub': return f'{lin(kids[0])}_{lin(kids[1])}'
    if tag == 'msubsup': return f'{lin(kids[0])}_{lin(kids[1])}^({lin(kids[2])})'
    if tag in ('mover','munder','munderover'):
        return ''.join(lin(c) for c in kids)
    if tag == 'mfenced':
        o = e.get('open', '('); c = e.get('close', ')'); sep = e.get('separators', ',')
        return o + sep.join(lin(k) for k in kids) + c
    if tag == 'mtable':
        return '{' + '; '.join(lin(k) for k in kids) + '}'
    if tag in ('mtr','mlabeledtr'): return ' '.join(lin(k) for k in kids)
    if tag == 'annotation' or tag == 'annotation-xml': return ''
    return ''.join(lin(c) for c in kids) if kids else ''.join(e.itertext())
def wrap(e):
    s = lin(e)
    return s if re.fullmatch(r'[\w.]+', s) else '(' + s + ')'
def to_text(fragment):
    f = re.sub(r'<(/?)m:', r'<\1', fragment)
    f = re.sub(r'(?is)<img[^>]*src="([^"]+)"[^>]*>', r'<span>[IMG:\1]</span>', f)
    doc = lxml.html.fragment_fromstring('<div>' + f + '</div>')
    for m in doc.iter('math'):
        t = lin(m)
        t = re.sub(r'\s+', ' ', t).strip()
        tail = m.tail
        new = lxml.html.Element('span'); new.text = '⟨' + t + '⟩'; new.tail = tail
        m.getparent().replace(m, new)
    for br in doc.iter('br'): br.tail = '\n' + (br.tail or '')
    for p in doc.iter('p', 'tr', 'div'): p.tail = '\n' + (p.tail or '')
    for td in doc.iter('td'): td.tail = ' | ' + (td.tail or '')
    s = doc.text_content().replace('\xa0', ' ')
    s = re.sub(r'[ \t]+', ' ', s); s = re.sub(r' *\n[ \n|]*', '\n', s)
    s = re.sub(r'⟩\s*⟨', ' ', s)
    return s.strip()
