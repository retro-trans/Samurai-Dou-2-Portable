"""Render the opening choices from the built disc, optionally checking a native PPSSPP capture."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cpk
from build import BASE, ROOT, dat, stem
from font import FACE, atlas, cells, font, latin, text, texture
from sx import inspect


def read_entries(path):
    with path.open('rb') as f:
        header = cpk.UTF(cpk.chunk(f, BASE)[1]).rows[0]
        toc = header['TocOffset']
        base = BASE + min(header['ContentOffset'], toc)
        result = {}
        for row in cpk.UTF(cpk.chunk(f, BASE + toc)[1]).rows:
            if row['ID'] in (1345, 1346, 1443):
                f.seek(base + row['FileOffset'])
                result[row['ID']] = cpk.uncompress(f.read(row['FileSize']))
    return result


def verify_font(c, built):
    original = {e['id']: c.read(e) for e in c.files if e['id'] in (1345, 1346)}
    assert built[1345] == original[1345], 'Font metrics changed'
    assert built[1346] == texture(c), 'ISO font differs from the current rasterizer'
    m, p, o = atlas(built[1346])
    old = original[1346]
    assert old[:o] == built[1346][:o] and old[o+131072:] == built[1346][o+131072:]
    allowed = np.zeros_like(m, bool)
    g = font(c, built[1346])
    for k,(x,y,w) in cells(c).items():
        if latin(k):
            allowed[y:y+18,x:x+w] = True
            a = g[k]
            assert (a.max() > 100) == (k != ' '), repr(k)
            assert a[[0,-1]].max() < 100, ('vertical clipping',repr(k))
            assert not a[:,-1].any(), ('no spacing',repr(k))
    assert not ((m != atlas(old)[0]) & ~allowed).any()
    print(sum(bool(latin(k)) for k in g), 'Latin slots checked. Metrics and other pixels unchanged.')
    return g


def simulate(g, script, capture=None):
    strings = [script[j+3:z].decode('utf-16le').rstrip() for j,a,z in inspect(script) if a == 34]
    # Script offsets change on rebuild. Locate the three choices by translated text.
    import json
    rows = json.loads((ROOT/'work/translation/en/1443.en.json').read_text('utf8'))
    labels = [rows[k].rstrip() for k in ('8537','8582','8615')]
    assert all(s in strings for s in labels)
    canvas = Image.new('RGB',(480,272),'#24282d')
    d = ImageDraw.Draw(canvas)
    d.rectangle((100,173,380,245),fill='#4c4840')
    d.rectangle((106,183,373,200),fill='#37342f')
    frame = None
    if capture:
        frame = Image.open(capture).convert('RGB')
        assert frame.size == canvas.size
    for i,s in enumerate(labels):
        a = text(g,s)
        x,y = 109,183+i*18
        w = a.shape[1]
        assert w <= 265, (s,w)
        canvas.paste('white',(x,y,x+w,y+18),Image.fromarray(a))
        if frame:
            observed = np.array(frame.crop((x,y,x+w,y+18)).convert('L'))
            score = np.corrcoef(a.ravel(), observed.ravel())[0,1]
            print(f'Row {i+1}: {w}/265 px, correlation {score:.4f}')
            assert score >= .97, 'Capture differs from the simulated glyphs'
        else:
            print(f'Row {i+1}: {w}/265 px')
    sheet = Image.new('RGB',(480,352 if frame else 236),'#171b21')
    label = ImageFont.truetype(str(FACE),14)
    draw = ImageDraw.Draw(sheet)
    for i,(name,im) in enumerate([('ISO simulation',canvas),('PPSSPP capture',frame)]):
        if im:
            draw.text((12,i*116+5),name,font=label,fill='#ecbd76')
            sheet.paste(im.crop((0,167,480,253)),(0,i*116+26))
    y = sheet.height-118
    draw.text((12,y+4),'Lato Bold   /   Game atlas at native resolution',font=label,fill='#ecbd76')
    for i,s in enumerate(('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz',
                          '0123456789    !?   ()   + - /   : ;   .  ,   "  '+chr(39),
                          'Il1   O0   rn m   Wavy   jig   Quick brown fox')):
        ink = Image.fromarray(text(g,s.replace(',',chr(0xff0c))))
        sheet.paste('white',(12,y+28+i*22,12+ink.width,y+46+i*22),ink)
    return canvas,sheet


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--capture',type=Path)
    args = parser.parse_args()
    built = read_entries(Path(str(stem)+'.iso'))
    c = cpk.CPK(dat)
    try:
        canvas,sheet = simulate(verify_font(c,built),built[1443],args.capture)
    finally:
        c.f.close()
    if args.write:
        dest = ROOT/'work/ui'
        dest.mkdir(parents=True,exist_ok=True)
        canvas.save(dest/'preview.png')
        sheet.resize((960,sheet.height*2),Image.Resampling.NEAREST).save(dest/'font-check.png')
