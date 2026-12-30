from opening import *
from build import src,rows
import collections
from layout import Layout
layout=Layout(c)
totals=collections.Counter()
manifest=[]
records=[]
targets=json.loads((tr/'ui.en.json').read_text('utf8'))
for e in c.files:
    i=e['id']
    if not(e['name'].endswith('.sx') or i in (1439,5900)):
        manifest.append(e)
        continue
    b=c.read(e)
    if i in (1439,5900):
        r=rows(i,b)
        target=targets[str(i)]
    else:
        assert rebuild(b,{})==b
        r=literals(b)
        f=tr/f'{i}.en.json'
        target=json.loads(f.read_text('utf8')) if f.exists() else {}
        target=layout.script(i,target)
    assert set(target)<=r.keys()
    manifest.append(dict(e,records=len(r),english=len(target),sha256=digest(b)))
    for k,t in r.items():
        v=target.get(k)
        state='english' if v else 'ascii-review' if t.isascii() else 'pending'
        totals[state]+=1
        rec=dict(id=f'{i}:{k}',source=digest(t.encode()),scene=e['name'],jp=t,en=v,status=state)
        if v:
            lines=re.split(r'\\n|~[Nn]|\n' if i!=5900 else r'\\',v)
            rec['missing']=sorted(set(''.join(lines))-g.keys())
            rec['widths']=[sum(g[a].shape[1] if a in g else 14 for a in line) for line in lines]
            if rec['missing']:print(rec['id'],rec['missing'])
            if max(rec['widths'])>440:print('check width',rec['id'],max(rec['widths']))
        records.append(rec)
print(totals,len(manifest))
if '--write' in sys.argv:
    for name,x in [('manifest',manifest),('records',records)]:
        (src/(name+'.json')).write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
    (ROOT/'docs/coverage.json').write_text(json.dumps([dict(id=e['id'],path=e['name'],rows=e['records'],english=e['english']) for e in manifest if 'records' in e],indent=1),'utf8')
    with ISO.open('rb') as f:
        for name,lba,n in [('OPENING',260480,18583552),('SP1',269568,15300608)]:
            f.seek(lba*2048)
            b=f.read(n)
            assert b.startswith(b'PSMF')
            (src/(name+'.PMF')).write_bytes(b)
