# Render template illustrations as transparent PNGs (white/black difference matting)
import copy, subprocess, os, json, numpy as np
from pptx import Presentation
from pptx.util import Emu
from pptx.dml.color import RGBColor
from PIL import Image
D = '/tmp/claude-0/s/154945938554/scratchpad/ww/decor/'
SRC = '/tmp/claude-0/s/154945938554/scratchpad/ww/template_ru.pptx'

def collect(p):
    items = []
    S = p.slides
    want = {0: ['Google Shape;2228;p39'], 5: ['Google Shape;2755;p52', 'Google Shape;2764;p52']}
    # fireplace: largest non-placeholder group on slide 4
    g = max([s for s in S[3].shapes if not s.is_placeholder], key=lambda s: s.width * s.height)
    items.append(('fireplace', g._element))
    for si, names in want.items():
        for s in S[si].shapes:
            if s.name in names: items.append((s.name.split(';')[1], s._element))
    for li in (0, 1, 3):
        for s in p.slide_layouts[li].shapes:
            if not s.is_placeholder and (s.width < Emu(914400 * 3) or (li == 0 and s.name.endswith(';9;p2'))):
                items.append((f'L{li}_' + s.name.split(';')[1], s._element))
    return items

def build(bg):
    p = Presentation(SRC)
    items = collect(p)
    blank = [l for l in p.slide_layouts if l.name == 'BLANK'][0]
    names = []
    for n, el in items:
        s = p.slides.add_slide(blank)
        e = copy.deepcopy(el)
        # move to origin + margin
        off = e.find('.//{http://schemas.openxmlformats.org/drawingml/2006/main}off')
        if not n.endswith('_9'):
            off.set('x', str(int(914400 * .1))); off.set('y', str(int(914400 * .1)))
        s.shapes._spTree.append(e)
        s.background.fill.solid(); s.background.fill.fore_color.rgb = RGBColor(*bg)
        names.append(n)
    # drop original slides
    lst = p.slides._sldIdLst
    for sid in list(lst)[:len(lst) - len(items)]:
        p.part.drop_rel(sid.rId); lst.remove(sid)
    return p, names

for tag, bg in (('w', (255, 255, 255)), ('k', (0, 0, 0))):
    p, names = build(bg)
    p.save(D + f'dec_{tag}.pptx')
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', D, D + f'dec_{tag}.pptx'], capture_output=True, timeout=300)
    subprocess.run(['pdftoppm', '-png', '-r', '300', D + f'dec_{tag}.pdf', D + tag], check=True)
json.dump(names, open(D + 'names.json', 'w'))
for i, n in enumerate(names):
    w = np.asarray(Image.open(D + f'w-{i+1:02d}.png').convert('RGB')).astype(float)
    k = np.asarray(Image.open(D + f'k-{i+1:02d}.png').convert('RGB')).astype(float)
    a = 1 - (w - k).mean(axis=2) / 255.0
    a = np.clip(a, 0, 1)
    rgb = np.where(a[..., None] > 1e-3, k / np.maximum(a[..., None], 1e-3), 0)
    rgba = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA'); bb = im.getbbox()
    if bb: im = im.crop(bb)
    im.save(D + f'{n}.png')
    print(n, im.size)
