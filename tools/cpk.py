"""CRI CPK archives: list, extract, CRILAYLA (de)compression.
python tools/cpk.py list <cpk>            python tools/cpk.py extract <cpk> <outdir> [regex]"""
import struct, sys, os, re
SZ = {0:1,1:1,2:2,3:2,4:4,5:4,6:8,7:8,8:4,9:8,0xA:4,0xB:8}
FM = {0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'Q',7:'q',8:'f',9:'d',0xA:'I',0xB:'II'}
class UTF:
    """One @UTF table. rows: list of dicts; cellpos[(row, col)] = byte offset of a stored cell (for in-place patching)."""
    def __init__(s, b):
        s.raw = b = decrypt_utf(b)
        assert b[:4] == b'@UTF', b[:8]
        s.size, s.rowoff, s.stroff, s.datoff, nameoff, ncol, rowlen, nrow = struct.unpack('>IIIIIHHI', b[4:32])
        S = lambda o: b[8+s.stroff+o: b.index(b'\0', 8+s.stroff+o)].decode('cp932', 'replace')
        s.name = S(nameoff); p = 32; cols = []
        for _ in range(ncol):
            fl = b[p]; nm = S(struct.unpack_from('>I', b, p+1)[0]); p += 5; v = None; t = fl & 15; at = None
            if fl & 0xF0 == 0x30: at = p; v = s.val(b, p, t, S); p += SZ[t]
            cols.append((nm, fl >> 4, t, v, at))
        s.cols = cols; s.rows = []; s.cellpos = {}
        for r in range(nrow):
            p = 8 + s.rowoff + r*rowlen; d = {}
            for nm, st, t, v, at in cols:
                if st == 5: s.cellpos[r, nm] = (p, t); d[nm] = s.val(b, p, t, S); p += SZ[t]
                elif st == 3: s.cellpos[r, nm] = (at, t); d[nm] = v
                else: d[nm] = None
            s.rows.append(d)
    def val(s, b, p, t, S):
        if t == 0xB: o, n = struct.unpack_from('>II', b, p); return b[8+s.datoff+o:8+s.datoff+o+n]
        v = struct.unpack_from('>'+FM[t], b, p)[0]
        return S(v) if t == 0xA else v
def decrypt_utf(b, force=False):
    if b[:4] == b'@UTF' and not force: return b
    m = 0x5F; o = bytearray()
    for c in b: o.append(c ^ m); m = m * 0x15 & 0xFF
    return bytes(o)
def chunk(f, off):
    f.seek(off); h = f.read(16); n = struct.unpack_from('<I', h, 8)[0]; return h[:4], f.read(n)
def uncompress(b):
    if b[:8] != b'CRILAYLA': return b
    n, hoff = struct.unpack_from('<II', b, 8); head = b[16+hoff:16+hoff+256]; src = b[16:16+hoff]
    out = bytearray(n); o = n - 1; pos = len(src) - 1; pool = 0; left = 0
    def bits(k):
        nonlocal pos, pool, left
        while left < k: pool = (pool << 8) | src[pos]; pos -= 1; left += 8
        left -= k; v = pool >> left; pool &= (1 << left) - 1; return v
    while o >= 0:
        if bits(1):
            d = bits(13) + 3; l = 3
            for k in (2, 3, 5, 8):
                v = bits(k); l += v
                if v != (1 << k) - 1: break
            else:
                while True:
                    v = bits(8); l += v
                    if v != 255: break
            for _ in range(l): out[o] = out[o+d]; o -= 1
        else: out[o] = bits(8); o -= 1
    return head + bytes(out)
class CPK:
    def __init__(s, path):
        s.f = open(path, 'rb'); _, b = chunk(s.f, 0); s.hdr = UTF(b); h = s.hdr.rows[0]; s.h = h; s.files = []
        c = h.get('ContentOffset') or 0
        if h.get('TocOffset'):
            s.toc = UTF(chunk(s.f, h['TocOffset'])[1]); base = min(h['TocOffset'], c) if c else h['TocOffset']
            for r in s.toc.rows:
                d = r.get('DirName') or ''
                s.files.append(dict(name=(d+'/' if d else '')+r['FileName'], id=r.get('ID'), off=base+r['FileOffset'], size=r['FileSize'], full=r.get('ExtractSize') or r['FileSize']))
        elif h.get('ItocOffset'):
            t = UTF(chunk(s.f, h['ItocOffset'])[1]); r = t.rows[0]; al = h.get('Align') or 2048; L = []
            for k in ('DataL', 'DataH'):
                if r.get(k):
                    for x in UTF(r[k]).rows: L.append((x['ID'], x['FileSize'], x.get('ExtractSize') or x['FileSize']))
            off = c
            for i, n, e in sorted(L): s.files.append(dict(name='%05d' % i, id=i, off=off, size=n, full=e)); off += (n + al - 1) // al * al
    def raw(s, e): s.f.seek(e['off']); return s.f.read(e['size'])
    def read(s, e): return uncompress(s.raw(e))
    def build(s, repl, out):
        """write a copy with {name: (stored bytes, unpacked size)} replaced: in the old slot when it fits, otherwise appended"""
        s.f.seek(0); b = bytearray(s.f.read()); T = s.h['TocOffset']; base = min(T, s.h.get('ContentOffset') or T); raw = bytearray(s.toc.raw)
        n = struct.unpack_from('<I', b, T + 8)[0]; enc = b[T+16:T+20] != b'@UTF'; starts = sorted([e['off'] for e in s.files] + [len(b)] + [s.h[k] for k in ('EtocOffset', 'ItocOffset', 'GtocOffset') if s.h.get(k)]); left = dict(repl)
        for i, e in enumerate(s.files):
            d = left.pop(e['name'], None)
            if d is None: continue
            d, full = d
            room = next(x for x in starts if x > e['off']) - e['off']; off = e['off']
            if len(d) <= room: b[off:off+room] = d + bytes(room - len(d))
            else:
                while len(b) % 2048: b.append(0)
                off = len(b); b += d
            for k, v in (('FileOffset', off - base), ('FileSize', len(d)), ('ExtractSize', full)):
                at, t = s.toc.cellpos[i, k]; assert [c[1] for c in s.toc.cols if c[0] == k] == [5], k
                struct.pack_into('>' + FM[t], raw, at, v)
        assert not left, list(left)[:5]
        while len(b) % 2048: b.append(0)
        b[T+16:T+16+n] = decrypt_utf(bytes(raw), True) if enc else raw
        open(out, 'wb').write(b)
if __name__ == '__main__':
    c = CPK(sys.argv[2])
    if sys.argv[1] == 'list':
        print({k: v for k, v in c.h.items() if v is not None})
        for e in c.files: print(e['id'], e['off'], e['size'], e['full'], e['name'], c.raw(e)[:16])
    else:
        rx = sys.argv[4] if len(sys.argv) > 4 else ''
        for e in c.files:
            if re.search(rx, e['name']):
                q = os.path.join(sys.argv[3], e['name']); os.makedirs(os.path.dirname(q) or '.', exist_ok=True); open(q, 'wb').write(c.read(e))
