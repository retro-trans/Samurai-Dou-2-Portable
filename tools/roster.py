"""Character names and fixed result title records for ULJS00217."""

import json
import struct
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / 'work/translation/en/roster.en.json'
U32 = struct.Struct('<I')


def field(raw, pos, english=None):
    size, = U32.unpack_from(raw, pos)
    assert size % 4 == 0 and pos + 4 + size <= len(raw)
    pos += 4
    value = raw[pos:pos+size].decode('utf-16le').rstrip('\0')
    if english is not None:
        assert english.isascii() and len(english) <= 12
        assert value and english
        value = english
    assert '\0' not in value
    data = value.encode('utf-16le')
    data += bytes(-len(data) % 4)
    return U32.pack(len(data)) + data, pos + size


def pools(raw, en=None):
    assert U32.unpack_from(raw) == (83,)
    out = bytearray(raw[:4])
    pos = 4
    used = set()
    for _ in range(83):
        key = str(U32.unpack_from(raw, pos)[0])
        assert key not in used
        used.add(key)
        out += raw[pos:pos+4]
        pos += 4
        n = 0
        for _ in range(20):
            full = U32.unpack_from(raw, pos)[0] != 0
            text = en[key][n] if full and en is not None else None
            data, pos = field(raw, pos, text)
            n += full
            out += data
        assert en is None or len(en[key]) == n
    assert pos == len(raw) and (en is None or used == set(en))
    return bytes(out)


def cast(raw, en=None):
    assert struct.unpack_from('<HH', raw) == (184, 9)
    assert en is None or len(en) == 184
    out = bytearray(raw[:4])
    pos = 4
    for i in range(184):
        assert U32.unpack_from(raw, pos)[0] == i
        out += raw[pos:pos+56]
        data, pos = field(raw, pos+56, en[i] if en is not None else None)
        out += data
    assert pos == len(raw)
    return bytes(out)


def titles(raw, en=None):
    assert len(raw) == 544 and U32.unpack_from(raw) == (30,)
    assert en is None or len(en) == 30
    out = bytearray(raw[:4])
    for i in range(30):
        name = raw[4+18*i:22+18*i].decode('utf-16le').rstrip('\0')
        if en is not None:
            name = en[i]
            assert name.isascii()
        assert 0 < len(name) <= 8 and '\0' not in name
        out += name.encode('utf-16le').ljust(18, b'\0')
    return bytes(out)


def payloads(c):
    source = json.loads(SOURCE.read_text('utf8'))
    result = {}
    for key, func in [(1262, pools), (1263, cast), (1424, titles)]:
        raw = c.read(next(e for e in c.files if e['id'] == key))
        assert func(raw) == raw
        en = source[func.__name__]
        data = func(raw, en)
        assert func(data) == func(data, en) == data
        result[key] = data
    return result


if __name__ == '__main__':
    from build import cpk, dat
    from font import font
    c = cpk.CPK(dat)
    print({k:len(v) for k,v in payloads(c).items()})
    g = font(c)
    for key, values in json.loads(SOURCE.read_text('utf8')).items():
        if key == 'pools':
            values = sum(values.values(), [])
        print(key, len(values), max((sum(g[ch].shape[1] for ch in s), s) for s in values))
