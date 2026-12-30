from tiles import *
def frames(b):
    pos=b.index(b'MIG.')+48
    while b[pos]==5:
        p=np.frombuffer(b,np.uint8,64,pos+80).reshape(16,4)
        pos+=144
        n=struct.unpack_from('<I',b,pos+4)[0]
        fmt,sw,w,h=struct.unpack_from('<4H',b,pos+20)
        assert (fmt,sw)==(4,1)
        a=np.frombuffer(b,np.uint8,n-80,pos+80).reshape(h//8,-1,8,16).transpose(0,2,1,3).reshape(h,-1)
        yield pos+80,np.stack([a&15,a>>4],axis=2).reshape(h,-1),p
        pos+=n
        if b[pos]==3:pos+=16
if __name__=='__main__':
    from build import *
    c=cpk.CPK(dat)
    for e in c.files:
        i=e['id']
        if 1264<=i<=1282 or 1303<=i<=1314:
            for j,(o,m,p) in enumerate(frames(c.read(e))):
                Image.fromarray(p[m][:,:,3]).save(src/f'g{i}_{j}.png')


def payloads(c):
    from layout import Layout
    import json
    tr=json.loads((ROOT/'work/translation/en/roll.en.json').read_text('utf8'))
    layout=Layout(c)
    g=font(c)
    out={}
    for key,s in tr.items():
        i=int(key)
        b=c.read(next(e for e in c.files if e['id']==i))
        pos=b.index(b'MIG.')
        n=struct.unpack_from('<I',b,4)[0]
        assert pos==16+32*n
        height=256
        width=512
        mat=np.zeros((height,width),np.uint8)
        head=bytearray(b[:48]+b[pos:pos+272])
        struct.pack_into('<I',head,4,1)
        palette=np.frombuffer(b,np.uint8,64,pos+128).reshape(16,4)
        alpha=palette[:,3].astype(int)
        mat.fill(alpha.argmin())
        lut=abs(np.arange(256)[:,None]-alpha).argmin(1)
        s=s.replace(',','，')
        assert set(s)<=g.keys(),(i,set(s)-g.keys())
        lines=layout.wrap(s,380).splitlines()
        assert len(lines)<=13,(i,lines)
        for row,line in enumerate(lines):
            a=text(g,line)
            xx=(384-a.shape[1])//2
            yy=(256-len(lines)*19)//2+row*19
            mat[yy:yy+18,xx:xx+a.shape[1]]=lut[a]
        struct.pack_into('<10H',head,24,0,0,384,256,0,0,384,256,0,0)
        pos=48
        raw=(mat[:,::2]|(mat[:,1::2]<<4)).reshape(height//8,8,-1,16).transpose(0,2,1,3).tobytes()
        tail=b[b.rindex(bytes.fromhex('ff000000')):]
        assert len(tail)==struct.unpack_from('<I',tail,4)[0]
        total=len(head)+len(raw)+len(tail)-pos
        for off,v in [(20,total-16),(36,240+len(raw)),(196,80+len(raw)),(200,80+len(raw)),(240,64+len(raw))]:
            struct.pack_into('<I',head,pos+off,v)
        struct.pack_into('<HH',head,pos+216,width,height)
        out[i]=bytes(head)+raw+tail
        assert np.array_equal(next(frames(out[i]))[1],mat)
    for i in range(1315,1345):
        b=c.read(next(e for e in c.files if e['id']==i))
        mode,hold,fade,gap,n=struct.unpack_from('<5H',b)
        voices=[v for _,v in struct.iter_unpack('<HH',b[112:]) if v!=65535]
        assert len(voices)<=1
        duration=hold if mode else hold+sum(t for t,v in struct.iter_unpack('<HH',b[112:]))-70
        out[i]=struct.pack('<5H',1,duration,fade,gap,1)+b[10:112]+struct.pack('<HH',70,voices[0] if voices else 65535)
    return out

