import re, sys, json, html as H, hashlib, base64, os
src = open(sys.argv[1], encoding='utf-8').read()
out = sys.argv[2]; mediadir = sys.argv[3]; os.makedirs(mediadir, exist_ok=True)
media = {}
def store(m):
    mime, b64 = m.group(1), m.group(2)
    data = base64.b64decode(b64)
    ext = {'image/png':'png','image/gif':'gif','image/jpeg':'jpg','image/svg+xml':'svg'}.get(mime,'bin')
    h = hashlib.sha1(data).hexdigest()[:16] + '.' + ext
    if h not in media:
        open(os.path.join(mediadir, h), 'wb').write(data); media[h] = len(data)
    return 'src="media/' + h + '"'
src = re.sub(r'src="data:([\w/+.-]+);base64,([^"]+)"', store, src)
def text_of(f):
    f = re.sub(r'(?is)<(br|/p|/tr|/div|/li|/h\d)[^>]*>', '\n', f)
    f = re.sub(r'(?is)</td>', ' ', f)
    f = re.sub(r'(?is)<img[^>]*src="([^"]+)"[^>]*>', r' [IMG:\1] ', f)
    f = re.sub(r'(?s)<[^>]+>', '', f)
    f = H.unescape(f).replace('\xa0', ' ')
    f = re.sub(r'[ \t\r]+', ' ', f); f = re.sub(r' *\n *', '\n', f); f = re.sub(r'\n{2,}', '\n', f)
    return f.strip()
def mml_text(f):
    # math → linear text for my reading
    def conv(m):
        t = m.group(0)
        t = re.sub(r'<m:msup>\s*(.*?)\s*</m:msup>', lambda x: x.group(1), t, flags=re.S)
        return t
    return f
tasks = []; ctxs = {}
pages = re.split(r'<section data-page="(\d+)">', src)
seen = set()
for k in range(1, len(pages), 2):
    page = int(pages[k]); body = pages[k+1]
    ctx = None
    for m in re.finditer(r'<div class="qblock( hide-form)?"( id="q([0-9A-F]+)")?>(.*?)(?=<div class="qblock|$)', body, re.S):
        if not m.group(2):
            ctx = f'p{page}c{m.start()}'; ctxs[ctx] = m.group(4); continue
        tid = m.group(3); full = m.group(4)
        if tid in seen: continue
        seen.add(tid)
        qb, _, info = full.partition(f'<div id="i{tid}">')
        g = re.search(r'name="guid" value="([0-9A-Fa-f]+)"', qb)
        hint = re.search(r'class="hint"[^>]*>(.*?)</div>', qb, re.S)
        typ = re.search(r'Тип ответа:</td><td>(.*?)</td>', info)
        kes = re.findall(r'<div>([\d.]+ [^<]*)', info.split('Тип ответа')[0])
        form, _, variants = qb.partition('class="submit-outblock"')
        cell = re.search(r'class="cell_0">(.*?)</td></tr>\s*<tr bgcolor', form, re.S)
        rad = [(v, t) for v, t in re.findall(r'<input type="(?:radio|checkbox)"[^>]*value="([^"]*)"[^>]*>.*?<td width="100%" align="left">(.*?)</td></tr>', variants, re.S)]
        sel = re.findall(r'<select[^>]*name="(ans\d+)"[^>]*>(.*?)</select>', variants, re.S)
        tasks.append(dict(id=tid, guid=g.group(1) if g else '', page=page, ctx=ctx,
            hint=text_of(hint.group(1)) if hint else '', type=typ.group(1).strip() if typ else '', kes=kes,
            html=cell.group(1).strip() if cell else '', options=rad, selects=[(n, re.findall(r'<option[^>]*value="([^"]*)"[^>]*>(.*?)</option>', o, re.S)) for n, o in sel],
            has_text='type="text" name="answer"' in variants, varhtml=variants.split('class="submit-block"')[0]))
json.dump(dict(tasks=tasks, ctxs=ctxs), open(out, 'w', encoding='utf-8'), ensure_ascii=False)
from collections import Counter
print(len(tasks), len(ctxs), len(media), sum(media.values())//1024, 'KB')
print(Counter(t['type'] for t in tasks))
print(Counter((t['hint'][:40], bool(t['options']), bool(t['selects']), t['has_text']) for t in tasks).most_common(20))
print(Counter(t['kes'][0].split(' ')[0] if t['kes'] else '-' for t in tasks).most_common(40))
print(sum(1 for t in tasks if not t['html']))
