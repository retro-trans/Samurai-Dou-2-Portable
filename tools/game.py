from pathlib import Path
import struct,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
ISO=next(ROOT.glob("*.iso"))
BASE=22672*2048
SIZE=482510408
SHA="645a3f2c0c95f4ddbcf9b95d572cc430482121a04e00f2dd54ecd583bdbeb762"
def unpack(data):
    n,m=struct.unpack_from("<II",data,8)
    buf=bytearray(n)
    bits=val=0
    pos=16+m
    def get(k):
        nonlocal bits,val,pos
        while bits<k:
            pos-=1
            if pos<16: raise ValueError('short stream')
            val=(val<<8)|data[pos]
            bits+=8
        bits-=k
        v=val>>bits
        val&=(1<<bits)-1
        return v
    i=n
    while i:
        if not get(1):
            i-=1
            buf[i]=get(8)
        else:
            d=get(13)+3
            l=3
            for k in [2,3,5]:
                a=get(k)
                l+=a
                if a!=(1<<k)-1:break
            else:
                while True:
                    a=get(8)
                    l+=a
                    if a<255:break
            if l>i:raise ValueError('long match')
            for _ in range(l):
                i-=1
                buf[i]=buf[i+d]
    return data[m+16:m+272]+buf
def archive():
    with ISO.open("rb") as f:
        f.seek(BASE)
        return f.read(SIZE)
def blocks(b):
    for match in re.finditer(b"CRILAYLA",b):
        p=match.start()
        n,m=struct.unpack_from("<II",b,p+8)
        yield p,b[p:p+m+272]
