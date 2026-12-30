"""ULJS-00217 items and shop messages. Input and output are decoded payloads."""
import json
import struct
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / 'work/translation/en/items.en.json'


def z16(s):
    assert s and '\0' not in s and '\r' not in s
    return (s+'\0').encode('utf-16le')


def read16(buf, pos):
    assert pos % 2 == 0
    end = pos
    while end+2 <= len(buf):
        if buf[end:end+2] == b'\0\0':
            return buf[pos:end].decode('utf-16le'), end+2
        end += 2
    raise ValueError('Missing UTF-16 terminator')


def items(raw, tr=None):
    assert raw[:8] == b'ItIf?\0\x01\0'
    index = (*struct.unpack_from('<63I', raw, 8),len(raw))
    assert index[0] == 260
    if tr is not None:
        assert set(tr) == {str(n) for n in range(63)}
    out = bytearray(raw[:260])
    for n,(start,stop) in enumerate(zip(index,index[1:])):
        assert start % 4 == stop % 4 == 0 and start < stop
        rec = raw[start:stop]
        offsets = struct.unpack_from('<5I', rec,12)
        assert offsets[0] == 32
        fields = []
        for p,q in zip(offsets,offsets[1:]):
            s,end = read16(rec,p)
            assert end == q
            fields.append(s)
        name, desc, alt, msg = fields
        path = rec[offsets[-1]:].split(b'\0',1)[0]
        assert path.lower().endswith(b'.bpm') and path.isascii()
        if tr is not None:
            obj = tr[str(n)]
            name,desc,msg = (obj[k] for k in ('name','desc','msg'))
            if alt.lower().endswith('.bpm'):
                assert alt.encode('ascii')==path
            else:
                alt = obj.get('alt',desc)
        struct.pack_into('<I',out,8+4*n,len(out))
        record = bytearray(rec[:32])
        for i,field in enumerate([name,desc,alt,msg,None]):
            struct.pack_into('<I',record,12+4*i,len(record))
            record += z16(field) if field is not None else path+b'\0\0'
        record += bytes(-len(record)%4)
        out += record
    return bytes(out)


def shops(raw, tr=None):
    assert struct.unpack_from('<II',raw) == (3,13)
    if tr is not None:
        assert len(tr['prompts'])==5 and len(tr['shops'])==13
    out = bytearray(raw[:8])
    p = 8
    for k in range(5):
        s,p = read16(raw,p)
        t = tr['prompts'][k] if tr is not None else s
        assert t.count('④') == s.count('④') and t.count('\n') == s.count('\n')
        out += z16(t)
    for shop in range(13):
        out += raw[p:p+128]
        p += 128
        if tr is not None:
            assert len(tr['shops'][str(shop)])==11
        for j in range(11):
            out += raw[p:p+2]  # preserve original voice ID
            s,p = read16(raw,p+2)
            t = tr['shops'][str(shop)][j] if tr is not None else s
            assert t.count('\n')==s.count('\n')
            out += z16(t)
        assert raw.startswith(b'ui/GameUI/Shop/',p)
        stop = raw.index(0,p)+1
        stop += stop%2
        out += raw[p:stop]
        p = stop
    assert p==len(raw)
    return bytes(out)


def payloads(c):
    tr = json.loads(SOURCE.read_text('utf8'))
    result = {}
    for fid,func,data in [(1349,items,tr['items']),(5890,shops,tr)]:
        original = c.read(next(e for e in c.files if e['id']==fid))
        assert func(original)==original
        changed = func(original,data)
        assert func(changed)==changed and func(changed,data)==changed
        result[fid]=changed
    return result


if __name__=='__main__':
    from build import cpk,dat
    from font import font
    c=cpk.CPK(dat)
    print({k:len(v) for k,v in payloads(c).items()})
    g=font(c)
    tr=json.loads(SOURCE.read_text('utf8'))
    def width(s):
        return max(sum(g[ch].shape[1] for ch in line) for line in s.split('\n'))
    for k in ['name','desc','alt','msg']:
        print(k,max((width(t[k]),i) for i,t in tr['items'].items() if k in t))
    print('prompts', max(map(width,tr['prompts'])))
    print('shops', max(width(t) for v in tr['shops'].values() for t in v))

