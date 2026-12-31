"""Verified in-place ISO edits. Default mode only reports the proposed changes."""
from game import ROOT,ISO,SHA,BASE,SIZE
import cpk,hashlib,json,sys,struct
from pathlib import Path
src=ROOT/'work/source'
out=ROOT/'work/output'
stem=out/'Samurai2-EN-0.8.0'
dat=src/'S2PSP.DAT'
def digest(x): return hashlib.sha256(x).hexdigest()
def rows(i,b):
    if i==1439:
        assert b[:2]==b'\xff\xfe' and b.endswith(b'\r\0\n\0')
        return {str(j):s for j,s in enumerate(b[2:].decode('utf-16le').split('\r\n')[:-1])}
    assert b.endswith(b'\r\nEND')
    return dict(s.split(',',1) for s in b.decode().split('\r\n')[:-1])
def render(i,r):
    if i==1439:return b'\xff\xfe'+''.join(x+'\r\n' for x in r.values()).encode('utf-16le')
    return (''.join(k+','+s+'\r\n' for k,s in r.items())+'END').encode()
def edits(c):
    entries={e['id']:e for e in c.files}
    toc=bytearray(c.toc.raw)
    def point(i,p,n,full):
        j=c.files.index(entries[i])
        for k,v in [('FileOffset',p-2048),('FileSize',n),('ExtractSize',full)]:
            at,t=c.toc.cellpos[j,k]
            struct.pack_into('>'+cpk.FM[t],toc,at,v)
    changes={}
    expected={}
    en=json.loads((ROOT/'work/translation/en/ui.en.json').read_text('utf8'))
    for i in (1439,5900):
        raw=c.read(entries[i])
        jp=rows(i,raw)
        assert render(i,jp)==raw
        r=en[str(i)]
        assert list(jp)==list(r)
        import re
        for k,s in jp.items():
            if i==1439 and k=='585':s=s.replace('™','⑪')
            pat=r'[①-⑳]|\\n|~N|\\' if i==1439 else r'\\'
            value=r[k].replace('\\n','') if i==1439 and 575<=int(k)<=579 else r[k]
            assert re.findall(pat,s)==re.findall(pat,value),(i,k)
            assert not set('\r\n\0')&set(r[k])
        b=render(i,r)
        expected[i]=b
    # Put the existing Latin page first. Keep the kanji index at page 3.
    b=c.read(entries[5892])
    tabs=b[2:].decode('utf-16le').split('\r\n\r\n')
    assert tabs[0].startswith('あ') and tabs[3].startswith('Ａ')
    tabs[0],tabs[3]=tabs[3],tabs[0]
    expected[5892]=b[:2]+'\r\n\r\n'.join(tabs).encode('utf-16le')
    assert len(expected[5892])==len(b)
    from font import title,texture
    expected[1346]=texture(c)
    from layout import Layout
    layout=Layout(c)
    expected[1427]=title(c,c.read(entries[1427]),True)
    from sx import rebuild
    from sx import inspect

    for path in sorted((ROOT/'work/translation/en').glob('[0-9]*.en.json')):
        i=int(path.name.split('.')[0])
        en=layout.script(i,json.loads(path.read_text('utf8')))
        original_script=c.read(entries[i])
        assert rebuild(original_script,{})==original_script
        script=rebuild(original_script,en)
        before=inspect(original_script)
        after=inspect(script)
        assert len(before)==len(after)
        for (j,a,z),(k,t,u) in zip(before,after):
            assert a==t
            if a==34:
                assert script[k+3:u].decode('utf-16le')==en.get(str(j),original_script[j+3:z].decode('utf-16le'))
        expected[i]=script
    import itemdata,weapondata,roster,tiles,roll,credits,taskdata
    for mod in [itemdata,weapondata,roster,tiles,roll,credits,taskdata]:
        payload=mod.payloads(c)
        assert not payload.keys()&expected.keys()
        expected.update(payload)
    canon={}
    bins=[]
    for i,e in entries.items():
        if i in expected or e['size']<16000:continue
        key=(e['size'],e['full'],digest(c.raw(e)))
        other=canon.setdefault(key,e)
        if other!=e and other['off']!=e['off']:
            assert c.raw(e)==c.raw(other)
            bins.append([e['size'],e['off'],i,other])
    reused=set()
    for i,b in sorted(expected.items(),key=lambda kv:-len(kv[1])):
        e=entries[i]
        if len(b)<=e['size']:p=e['off']
        else:
            block=min((a for a in bins if a[0]>=len(b)),default=None)
            assert block,(i,len(b),max(bins)[0])
            room,p,idx,other=block
            if idx not in reused:
                point(idx,other['off'],other['size'],other['full'])
                reused.add(idx)
            used=(len(b)+2047)&~2047
            block[0]-=used
            block[1]+=used
        assert p%2048==0
        point(i,p,len(b),len(b))
        for j in range(0,len(b),60000):
            changes[BASE+p+j]=b[j:j+60000]
    print('entries',len(expected),'reused',len(reused),'total',sum(map(len,expected.values())))
    new=cpk.decrypt_utf(bytes(toc),True)
    original=cpk.decrypt_utf(bytes(c.toc.raw),True)
    for j,(a,b) in enumerate(zip(original,new)):
        if a!=b:changes[BASE+2064+j]=bytes([b])
    from movies import MOVIES,movie,groups
    for name,(lba,size) in MOVIES.items():
        tr=ROOT/'work/translation/en'
        subtitle=tr/(name+'.en.vtt')
        if not subtitle.exists():
            subtitle.write_bytes(json.loads((tr/'captions.en.json').read_text('utf8'))[name].encode('utf8'))
        video=movie(name)
        original=(src/(name+'.PMF')).read_bytes()
        proof=bytearray(original)
        for frame,head,lengths,parts in groups(original):
            for x,y in [(head+56,head+56+4*len(lengths)),*((x,y) for x,y,_ in parts)]:
                if video[x:y]!=original[x:y]:
                    changes[lba*2048+x]=video[x:y]
                    proof[x:y]=video[x:y]
        assert proof==video
    return changes,expected
def patch(changes):
    return b'IPS32'+b''.join(struct.pack('>IH',p,len(b))+b for p,b in sorted(changes.items()))+b'EEOF'
def apply(data,ips):
    assert digest(data)==SHA and ips.startswith(b'IPS32')
    j=5
    while ips[j:j+4]!=b'EEOF':
        p,n=struct.unpack_from('>IH',ips,j);j+=6
        from movies import MOVIES
        assert n and j+n<=len(ips)
        assert BASE<=p<p+n<=BASE+SIZE or any(k*2048<=p<p+n<=k*2048+m for k,m in MOVIES.values())
        data[p:p+n]=ips[j:j+n];j+=n
    assert j+4==len(ips)
def main():
    src.mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)
    data=bytearray(ISO.stat().st_size)
    with ISO.open("rb") as f:assert f.readinto(data)==len(data)
    assert digest(data)==SHA
    if not dat.exists():dat.write_bytes(data[BASE:BASE+SIZE])
    assert hashlib.file_digest(dat.open("rb"),"sha256").hexdigest()==digest(memoryview(data)[BASE:BASE+SIZE])
    c=cpk.CPK(dat)
    changes,expected=edits(c)
    if '--write' not in sys.argv:return
    ips=Path(str(stem)+'.ips32')
    iso=Path(str(stem)+'.iso')
    ips.write_bytes(patch(changes))
    for p,b in changes.items():data[p:p+len(b)]=b
    target=digest(data)
    del data
    data=bytearray(ISO.stat().st_size)
    with ISO.open("rb") as f:assert f.readinto(data)==len(data)
    apply(data,ips.read_bytes())
    assert digest(data)==target
    iso.write_bytes(data)
    assert hashlib.file_digest(iso.open("rb"),"sha256").hexdigest()==target
    del data
    with iso.open('rb') as f:
        f.seek(BASE)
        check=src/'check.dat'
        check.write_bytes(f.read(SIZE))
    d=cpk.CPK(check)
    assert len(c.files)==len(d.files)==5977
    for e,t in zip(c.files,d.files):
        assert e['name']==t['name'] and e['id']==t['id'] and t['off']+t['size']<=SIZE
        i=e['id']
        if i in expected:
            assert d.read(t)==expected[i] and (i not in (1439,5900) or rows(i,d.read(t))==rows(i,expected[i]))
        else:assert c.raw(e)==d.raw(t)
    d.f.close()
    check.unlink()
    from ui_literals import generate
    (out/'ULJS00217.ini').write_text(generate(),'ascii')
    print('verified',target)
if __name__=='__main__':main()
