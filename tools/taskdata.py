import struct,collections,json
from game import ROOT
def ui(b,p):return struct.unpack_from('<I',b,p)[0]
def scan(b):
    p=4
    while p<len(b):
        n=ui(b,p);p+=4
        assert n<5000
        for j in range(n):
            assert ui(b,p)==j,(j,p,ui(b,p))
            op=ui(b,p+4)
            z=p+64
            if op in (5,16,36,45,63,70,88):
                size=ui(b,p+20)
                assert size<4096 and size%4==0,(j,p,op,size)
                yield p+20,size,op
                z+=size
            p=z
    assert p==len(b)
if __name__=='__main__':
    from build import cpk,dat
    c=cpk.CPK(dat);d={e['id']:e for e in c.files}
    fails=collections.Counter();counts=collections.Counter();examples={};texts={}
    for i in range(5690,5865):
        b=c.read(d[i])
        try:
            for p,n,op in scan(b):
                counts[op]+=1
                t=b[p+4:p+4+n].decode('utf-16le','replace').rstrip('\0')
                texts.setdefault(t,[]).append((i,p))
                examples[op]=t[:25]
        except Exception as ex:
            fails[str(ex)]+=1
    print(len(fails),fails.most_common(5),counts,examples,len(texts))


def decode(b):
    end,n=struct.unpack_from('<II',b)
    ring=bytearray(4096)
    w=4078
    out=bytearray()
    p=8
    while len(out)<n:
        bits=b[p];p+=1
        for k in range(8):
            if bits>>k&1:
                v=b[p];p+=1
                ring[w]=v;w=(w+1)&4095;out.append(v)
            else:
                r=b[p]+((b[p+1]&240)<<4)
                length=(b[p+1]&15)+3;p+=2
                for _ in range(length):
                    v=ring[r];r=(r+1)&4095
                    ring[w]=v;w=(w+1)&4095;out.append(v)
            if len(out)>=n:break
    assert len(out)==n and p==end,(p,end,n)
    return bytes(out)
def unpack(b):
    assert struct.unpack_from('<4I',b)==(182,64,768,0)
    p=768
    for size in struct.unpack_from('<182I',b,16):
        yield decode(b[p:p+size])
        p+=(size+63)&~63
    assert p==len(b)
def catalog(c):
    entries={e['id']:e for e in c.files}
    files={str(i):c.read(entries[i]) for i in range(5690,5865)}
    other=list(unpack(c.read(entries[5689])))
    lookup={b:k for k,b in files.items()}
    order=[]
    for j,b in enumerate(other):
        k=lookup.get(b,'packed'+str(j))
        files[k]=b
        order.append(k)
    records={}
    for k,b in files.items():
        for p,n,op in scan(b):
            if not n:continue
            s=b[p+4:p+4+n].decode('utf-16le').rstrip('\0')
            if not s:continue
            assert '\0' not in s,(k,p,s)
            rec=records.setdefault(s,dict(id=len(records),jp=s,refs=[]))
            rec['refs'].append([k,p,op])
    return files,order,list(records.values())

def encode(b):
    out=bytearray(8)
    p=0
    while p<len(b):
        f=len(out)
        out.append(0)
        for bit in range(8):
            if p>=len(b):break
            n=2
            lo=max(p-4096,0)
            end=p
            while n<18 and p+n<len(b):
                j=b.rfind(b[p:p+n+1],lo,end+n)
                if j<0:break
                ref=j
                n+=1
                while n<18 and p+n<len(b) and b[j+n]==b[p+n]:n+=1
                end=j
            if n==2:
                out[f]|=1<<bit
                out.append(b[p])
                p+=1
            else:
                x=(ref+4078)&4095
                out.extend((x&255,(x>>4&240)|(n-3)))
                p+=n
    struct.pack_into('<II',out,0,len(out),len(b))
    assert decode(out)==b
    return out

def pack(seq):
    out=bytearray(768)
    struct.pack_into('<4I',out,0,len(seq),64,768,0)
    for j,b in enumerate(seq):
        data=encode(b)
        struct.pack_into('<I',out,16+4*j,(len(data)+15)&~15)
        out.extend(data)
        out.extend(bytes(-len(data)%64))
    assert list(unpack(out))==seq
    return bytes(out)

def payloads(c):
    from layout import Layout
    l=Layout(c)
    files,order,rs=catalog(c)
    en={}
    for f in (ROOT/'work/translation/en').glob('task_*.en.json'):
        a=json.loads(f.read_text('utf8'))
        assert not en.keys()&a.keys()
        en.update(a)
    assert set(en)=={str(r['id']) for r in rs},len(en)
    use={}
    report=[]
    for r in rs:
        j=str(r['id'])
        t=en[j]
        assert t.strip() and '\0' not in t and t.count('%s')==r['jp'].count('%s'),j
        for k,p,o in r['refs']:
            s=l.task(o,t)
            if o==36:assert s.count('\n')==r['jp'].count('\n'),(j,s)
            assert not set(s.replace('%s',''))-l.w.keys()-{'\n'},(j,s)
            use[k,p]=s
            report.append((j,o,len(s.splitlines()),max(map(l.width,s.split('\n'))),s))
    (ROOT/'work/source/task_layout.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')
    for k,b in files.items():
        out=bytearray()
        cursor=0
        expected=[]
        for p,n,o in scan(b):
            t=use.get((k,p))
            data=b[p+4:p+4+n] if t is None else t.encode('utf-16le')
            data+=bytes(-len(data)%4)
            out.extend(b[cursor:p])
            out.extend(struct.pack('<I',len(data))+data)
            expected.append((o,data))
            cursor=p+4+n
        out.extend(b[cursor:])
        assert [(o,out[p+4:p+4+n]) for p,n,o in scan(out)]==expected
        files[k]=bytes(out)
    result={int(k):v for k,v in files.items() if k.isdigit()}
    result[5689]=pack([files[k] for k in order])
    print('tasks',len(rs),len(use),len(result[5689]))
    return result
