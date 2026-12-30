"""ULJS-00217 weapon resources. Inputs retain every section, tail and control ID."""
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / 'work/translation/en/weapons.en.json'
SHEETS = range(5904, 5977)
SMITH, TOTAL = 5977, 5978


def u16(data, offset):
    return struct.unpack_from('<H', data, offset)[0]


def u32(data, offset):
    return struct.unpack_from('<I', data, offset)[0]


def skills(data, convert):
    version = u16(data, 0)
    assert 1 <= version <= 3
    p = 2
    out = bytearray(data[:p])
    if version != 3:
        # Legacy fixed-width command alphabet, then five counted UI messages.
        n = 21 if version == 1 else 22
        old = data[p:p+2*n].decode('utf-16le')
        assert len(old) == n
        fixed = convert('commands', old)
        assert len(fixed) == n
        out.extend(fixed.encode('utf-16le'))
        p += 2*n
        for _ in range(5):
            n = u16(data, p)
            old = data[p+2:p+2+n*2].decode('utf-16le')
            new = convert('legacy', old).encode('utf-16le')
            out.extend(struct.pack('<H', len(new)//2))
            out.extend(new)
            p += 2+2*n
    count = u16(data, p)
    out.extend(data[p:p+2])
    p += 2
    for _ in range(count):
        out.extend(data[p:p+18])
        n = u16(data, p+18)
        p += 20
        assert p+2*n <= len(data)
        old = data[p:p+n*2].decode('utf-16le')
        new = convert('skills', old).encode('utf-16le') if n else b''
        out.extend(struct.pack('<H', len(new)//2))
        out.extend(new)
        p += n*2
    # The combo links use move indices. Carry them over without reordering.
    assert p < len(data)
    out.extend(data[p:])
    return bytes(out)


def smith(data, convert):
    pos = 0
    out = bytearray()
    for section, expected in [('titles', 42), ('blades', 18)]:
        end = pos + 4 + u32(data, pos)
        pos += 4
        assert end <= len(data)
        count = u32(data, pos)
        assert count == expected
        body = bytearray(data[pos:pos+4])
        pos += 4
        if section == 'titles':
            body.extend(data[pos:pos+4])
            pos += 4
        for _ in range(count):
            if section == 'blades':
                body.extend(data[pos:pos+4])
                pos += 4
            n = u32(data, pos)
            pos += 4
            assert n and pos+2*n <= end and not u16(data, pos+2*n-2)
            old = data[pos:pos+2*n-2].decode('utf-16le')
            new = convert(section, old).encode('utf-16le') + bytes(2)
            body.extend(struct.pack('<I', len(new)//2))
            body.extend(new)
            pos += 2*n
            if section == 'titles':
                body.extend(data[pos:pos+24])
                pos += 24
        assert pos == end
        out.extend(struct.pack('<I', len(body)))
        out.extend(body)
    assert pos == len(data)
    return bytes(out)


def total(data, convert):
    assert u32(data, 0) == 2
    out = bytearray(data)
    pos = 4
    for section in range(7):
        end = pos + 4 + u32(data, pos)
        assert end <= len(data)
        if section == 4:
            count = u32(data, pos+8)
            assert count == 71 and pos+12+128*count == end
            for i in range(count):
                p = pos+12+128*i
                old = data[p:p+64].decode('utf-16le').split(chr(0))[0]
                assert data[p:p+64] == old.encode('utf-16le').ljust(64,b'\0')
                new = convert('blades', old).encode('utf-16le')
                assert len(new) <= 62
                out[p:p+64] = new.ljust(64, b'\0')
        pos = end
    assert pos == len(data)
    return bytes(out)


def source(c):
    files = sorted((e for e in c.files if e['name'].startswith('JP/weapon/')), key=lambda e:e['id'])
    assert [e['id'] for e in files] == list(range(5904,5979))
    return {e['id']:c.read(e) for e in files}


def collect(files):
    words = {}
    def add(group, old):
        d = words.setdefault(group, {})
        d.setdefault(old, len(d))
        return old
    for i, data in files.items():
        assert parser(i)(data, add) == data
    return words


def parser(i):
    return total if i == TOTAL else smith if i == SMITH else skills


def payloads(c):
    files = source(c)
    words = collect(files)
    table = json.loads(TABLE.read_text('utf8'))
    assert table['source'] == hashlib.sha256(b''.join(files.values())).hexdigest()
    for key, group in words.items():
        assert len(group) == len(table[key])
        assert all(s and '\0' not in s for s in table[key])
    result = {}
    for i, data in files.items():
        reverse = []
        def encode(group, old):
            new = table[group][words[group][old]]
            reverse.append((group,new,old))
            return new
        result[i] = parser(i)(data, encode)
        items = iter(reverse)
        def restore(group, new):
            k, check, old = next(items)
            assert group == k and new == check
            return old
        assert parser(i)(result[i], restore) == data and next(items,None) is None
    return result


if __name__ == '__main__':
    from build import cpk, dat
    from font import font
    c = cpk.CPK(dat)
    glyphs = font(c)
    for group, words in json.loads(TABLE.read_text('utf8')).items():
        if group == 'source':
            continue
        widths = [sum(glyphs[ch].shape[1] for ch in word) for word in words]
        print(group, len(words), max(widths), words[widths.index(max(widths))])
    out = payloads(c)
    print('verified',len(out),'files',sum(map(len,out.values())),'bytes')
