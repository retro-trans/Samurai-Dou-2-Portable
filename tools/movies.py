"""Retain original PMF sectors, audio, private tables and timestamp positions."""
import subprocess as sp,struct,re,bisect,sys,hashlib
from game import ROOT,ISO
MOVIES={'SP1':(269568,15300608),'OPENING':(260480,18583552)}
src=ROOT/'work/source'
def groups(b):
    gs=[]
    frame=0
    for off in range(2048,len(b),2048):
        p=off+14
        if b[p+3]==187:
            n=int.from_bytes(b[off+54:off+56],'big')
            sizes=[int.from_bytes(b[q:q+4],'big')&0x1fffff for q in range(off+56,off+56+n*4,4)]
            spans=[]
            gs.append((frame,off,sizes,spans))
            frame+=n
            p=off+38+int.from_bytes(b[off+36:off+38],'big')
        if b[p+3]==224:
            spans.append((p+9+b[p+8],p+6+int.from_bytes(b[p+4:p+6],'big'),b[p+7]&128))
    for i,p,s,parts in gs:
        assert sum(s)==sum(y-x for x,y,t in parts)
    return gs
def encode(data,qp):
    cmd=['ffmpeg','-loglevel','error','-f','rawvideo','-pix_fmt','yuv420p','-s','480x272','-r','30000/1001','-i','-','-c:v','libx264','-preset','fast','-profile:v','main','-level:v','2.1','-threads','2','-x264-params','bframes=0:ref=2:aud=1:scenecut=0:weightp=0:aq-mode=1','-crf',str(qp),'-f','h264','-']
    b=sp.check_output(cmd,input=data,creationflags=0x08000000)
    sep=bytes.fromhex('0000000109')
    units=[sep+x for x in b.split(sep)[1:]]
    assert b==b''.join(units)
    # Omit encoder version SEI.
    units[0]=re.sub(rb'\x00\x00\x01\x06.*?(?=\x00\x00\x01)',b'',units[0],count=1,flags=re.S)
    return units
def stamp(t):
    h,m,s=t.split(':')
    return 3600*int(h)+60*int(m)+float(s)
def movie(name):
    lba,n=MOVIES[name]
    with ISO.open('rb') as f:
        f.seek(lba*2048)
        b=f.read(n)
    dest=bytearray(b)
    sub='work/translation/en/'+name+'.en.vtt'
    vtt=(ROOT/sub).read_bytes()
    cues=[tuple(map(stamp,line.split(' --> '))) for line in vtt.decode('utf8').splitlines() if ' --> ' in line]
    overlay=''
    if name=='SP1':
        from trailer_ui import filters
        overlay=filters()+','
        cues.extend([(58,61.1),(70,73.1),(91,93.5),(101.75,109)])
    key=hashlib.sha256(vtt+b+(ROOT/"tools/fonts/Lato-Bold.ttf").read_bytes()+open(__file__,'rb').read()+overlay.encode()).hexdigest()[:16]
    cache=src/(name+key)
    cache.mkdir(exist_ok=True)
    path=src/(name+'.PMF')
    if not path.exists():path.write_bytes(b)
    assert path.read_bytes()==b
    style='FontName=Lato,FontSize=20,Bold=1,Outline=1.2,Shadow=0,Alignment=6,MarginV=18'
    cmd=['ffmpeg','-v','error','-i',str(path),'-vf',"subtitles="+sub+":fontsdir=tools/fonts:force_style='"+style+"'",'-an','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-']
    cmd[cmd.index('-vf')+1]=overlay+cmd[cmd.index('-vf')+1]
    proc=sp.Popen(cmd,cwd=ROOT,stdout=sp.PIPE,creationflags=0x08000000)
    try:
        for i,p,sizes,parts in groups(b):
            n=len(sizes)
            data=proc.stdout.read(195840*n)
            assert len(data)==195840*n
            if not any(start<(i+n)*1001/30000 and end>i*1001/30000 for start,end in cues):continue
            pos=[0]
            for size in sizes:pos.append(pos[-1]+size)
            offsets=[];reserve={}
            total=0
            for x,y,t in parts:
                if t:
                    z=bisect.bisect_left(pos,total)
                    offsets.append(z)
                    reserve[z]=pos[z]-total
                total+=y-x
            offsets.append(n)
            cuts=list(zip(offsets,offsets[1:]))
            cp=cache/str(i)
            if cp.exists():
                payload=cp.read_bytes()
                units=payload.split(bytes.fromhex('0000000109'))[1:]
                units=[bytes.fromhex('0000000109')+x for x in units]
            else:
                for qp in (18,21,24,27,30,33,36,39,42,45,48,51):
                    units=encode(data,qp)
                    assert len(units)==n
                    extra=[pos[z]-pos[a]-sum(map(len,units[a:z])) for a,z in cuts]
                    if min(extra)>=6 and all(len(units[z-1])+gap>=reserve.get(z,0)+7 for (a,z),gap in zip(cuts,extra)):break
                else:raise ValueError((name,i,extra,cuts))
                for (a,z),gap in zip(cuts,extra):
                    # Split filler over access units without crossing a PTS boundary.
                    if len(units[z-1])<=reserve.get(z,0):
                        q=max(6,reserve[z]+1-len(units[z-1]))
                        if gap-q<6:q=gap
                        units[z-1]+=bytes.fromhex('000000010c')+bytes([255])*(q-6)+bytes([128])
                        gap-=q
                    for k in range(a,z):
                        q=gap//(z-k)
                        if q<6:continue
                        units[k]+=bytes.fromhex('000000010c')+bytes([255])*(q-6)+bytes([128])
                        gap-=q
                    assert gap==0
                payload=b''.join(units)
                cp.write_bytes(payload)
                print(name,i,qp,max(map(len,units)),flush=True)
            assert len(payload)==sum(sizes) and len(units)==n
            for k,u in enumerate(units):
                q=p+56+4*k
                assert len(u)<131072
                struct.pack_into('>I',dest,q,(struct.unpack_from('>I',b,q)[0]&0xffe00000)|len(u))
            for x,y,_ in parts:
                dest[x:y]=payload[:y-x]
                payload=payload[y-x:]
    finally:
        proc.stdout.close()
        proc.wait()
    assert proc.returncode==0
    assert len(b)==len(dest)
    assert len(groups(dest))==len(groups(b))
    target=src/(name+'.en.PMF')
    target.write_bytes(dest)
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(target),'-f','null','-'],check=True)
    return dest
if __name__=='__main__':
    for name in sys.argv[1:] or MOVIES:movie(name)
