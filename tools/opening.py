from build import *
from sx import inspect,rebuild
from font import font
import re
c=cpk.CPK(dat)
g=font(c)
tr=ROOT/'work/translation/en'
def literals(b):
    return {str(j):b[j+3:z].decode('utf-16le') for j,a,z in inspect(b) if a==34 and z>j+3}
def width(t):
    return max(sum(g[ch].shape[1] for ch in line) for line in t.split('\n'))
def export():
    for i,name in [(1443,'opening'),(1444,'chiyo'),(1445,'danpachi'),(1446,'danpachi_alt')]:
        b=c.read(next(e for e in c.files if e['id']==i))
        r=literals(b)
        d=dict(s.split(' ',1) for s in (tr/(name+'.txt')).read_text('utf8').splitlines())
        by_text={r[k]:v.replace('\\n','\n') for k,v in d.items()}
        en={k:d[k].replace('\\n','\n') if k in d else by_text[t] for k,t in r.items() if t in by_text}
        assert all(r[k].isascii() for k in set(r)-set(en))
        print(i,len(en),len(rebuild(b,en)),list(en.items())[:2])
        for k,t in en.items():
            if width(t)>420:print('wide',k,width(t),t)
        if '--write' in sys.argv:(tr/f'{i}.en.json').write_text(json.dumps(en,indent=2),'utf8')
if __name__=='__main__':export()

