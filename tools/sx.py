import struct,collections
def parse(b):
    assert b[:4]==b'TH00'
    end=20+struct.unpack_from('<I',b,8)[0]
    j=20
    while j<end:
        a=b[j]
        z=j+1
        if a in (51,83):z+=2
        elif a in (33,35,36,37):z+=4
        elif a in (34,56,57,80):
            n=struct.unpack_from('<h',b,z)[0]
            z+=2+max(0,n)*(2 if a==34 else 1)
        yield j,a,z
        j=z
    assert j==end,(j,end)
def inspect(b):
    ops=list(parse(b))
    idx={j:a for j,a,z in ops}
    for j,a,z in ops:
        if a==35:
            k=z+struct.unpack_from('<I',b,j+1)[0]
            assert k in idx and b[k-1]==0,(j,k,'block')
        if a in (34,56,57,80):
            n=struct.unpack_from('<h',b,j+1)[0]
            if n<0:assert idx.get(j+n) in (34,56,57,80),(j,j+n,'ref')
            elif a==34:b[j+3:z].decode('utf-16le')
            else:b[j+3:z].decode('ascii')
    return ops
if __name__=='__main__':
    from build import cpk,dat
    c=cpk.CPK(dat)
    count=collections.Counter()
    fail=[]
    for e in c.files:
        if e['name'].endswith('.sx'):
            b=c.read(e)
            try:ops=inspect(b)
            except Exception as err:fail.append((e['name'],str(err)));continue
            count.update(a for j,a,z in ops)
    print(len(fail),fail[:5],count)

def rebuild(b,changes):
    ops=inspect(b)
    pos={}
    out=bytearray(b[:20])
    blocks=[]
    for j,a,z in ops:
        pos[j]=len(out)
        if str(j) in changes:
            assert a==34 and z>j+3
            s=changes[str(j)]
            assert s.endswith('\n')==b[j+3:z].decode('utf-16le').endswith('\n')
            t=s.encode('utf-16le')
            out.extend(struct.pack('<Bh',a,len(t)//2)+t)
        elif a in (34,56,57,80) and (d:=struct.unpack_from('<h',b,j+1)[0])<0:
            target=pos[j+d]
            dist=target-len(out)
            if dist>=-32768:out.extend(struct.pack('<Bh',a,dist))
            else:
                n=struct.unpack_from('<h',out,target+1)[0]
                assert n>0
                out.append(a)
                out.extend(out[target+1:target+3+n*(2 if a==34 else 1)])
        else:
            if a==35:blocks.append((j,z+struct.unpack_from('<I',b,j+1)[0]))
            out.extend(b[j:z])
    assert set(changes)<=set(map(str,pos))
    for j,k in blocks:struct.pack_into('<I',out,pos[j]+1,pos[k]-pos[j]-5)
    size=len(out)-20
    struct.pack_into('<II',out,8,size,(size+3)&~3)
    out.extend(bytes(-len(out)%4))
    inspect(out)
    return bytes(out)
