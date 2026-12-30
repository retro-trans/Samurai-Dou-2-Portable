from font import *
from build import dat,cpk,json
c=cpk.CPK(dat)
g=font(c)
t=json.loads((ROOT/'work/translation/en/1443.en.json').read_text('utf8'))
canvas=np.full((272,480),95,np.uint8)
canvas[181:245,100:380]=45
for i,k in enumerate(('8537','8582','8615')):
    a=text(g,t[k].rstrip())
    y=182+18*i
    assert a.shape[1]<=265
    canvas[y:y+18,110:110+a.shape[1]]=45+a.astype(float)*210/255
print('480x272, glyph widths', [text(g,t[k].rstrip()).shape[1] for k in ('8537','8582','8615')])
if '--write' in __import__('sys').argv:
    (ROOT/'work/ui').mkdir(parents=True,exist_ok=True)
    Image.fromarray(canvas).save(ROOT/'work/ui/preview.png')
