"""StaffRoll.stf: preserve all row positions, column placement and the logo command."""
import json
import struct
from game import ROOT

SOURCE = ROOT / 'work/translation/en/credits.en.json'
ROW = struct.Struct('<I52s52s52s')


def render(raw, tr=None):
    count, flags = struct.unpack_from('<II', raw)
    assert (count, flags) == (205, 0)
    assert len(raw) == 8 + ROW.size * count
    if tr is not None:
        assert set(tr) == {str(i) for i in range(count)}
    output = bytearray(raw[:8])
    for i, (y, *fields) in enumerate(ROW.iter_unpack(raw[8:])):
        original = [s.rstrip(b'\0').decode('cp932') for s in fields]
        target = original if tr is None else tr[str(i)]
        assert list(map(bool, original)) == list(map(bool, target)), i
        if original[1].startswith('LOGO_'):
            assert original == target
        encoded = []
        for t in target:
            data = t.encode('cp932')
            assert len(data) < 52 and b'\0' not in data, (i, t)
            encoded.append(data)
        output.extend(ROW.pack(y, *encoded))
    assert len(raw) == len(output)
    return bytes(output)


def payloads(c):
    tr = json.loads(SOURCE.read_text('utf8'))
    raw = c.read(next(e for e in c.files if e['id'] == 5591))
    assert render(raw) == raw
    edited = render(raw, tr)
    assert render(edited) == edited == render(edited, tr)
    return {5591: edited}


if __name__ == '__main__':
    from build import cpk, dat
    from font import font
    c = cpk.CPK(dat)
    g = font(c)
    edited = payloads(c)[5591]
    widths = [0, 0, 0]
    for i, (y, *fields) in enumerate(ROW.iter_unpack(edited[8:])):
        for col, data in enumerate(fields):
            s = data.rstrip(b'\0').decode('cp932')
            if s.startswith('LOGO_'):
                continue
            width = sum(g[ch].shape[1] for ch in s)
            assert width <= (440 if col == 1 else 210), (i, s, width)
            widths[col] = max(widths[col], width)
    print('bytes', len(edited), 'column maxima', widths)
