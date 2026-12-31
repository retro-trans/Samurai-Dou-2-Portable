"""Verify a local IPS32 against both source and expected output, without writing."""
from game import ROOT,ISO,SHA
from hashlib import sha256
from io import BytesIO
from struct import unpack
output=ROOT/'work/output'
target='2c1182b3f46992e1fb3a3999d57bcf309fd0ec6af5d958c2a67975a586f0ebd8'
def verify():
    from ui_literals import generate
    assert (output/'ULJS00217.ini').read_text('ascii')==generate()
    ips=BytesIO((output/'Samurai2-EN-0.8.0.ips32').read_bytes())
    assert ips.read(5)==b'IPS32'
    h=sha256()
    with ISO.open('rb') as f:
        import hashlib
        assert hashlib.file_digest(f,'sha256').hexdigest()==SHA
        f.seek(0)
        while (key:=ips.read(4))!=b'EEOF':
            offset=int.from_bytes(key,'big')
            assert f.tell()<=offset
            h.update(f.read(offset-f.tell()))
            n=unpack('>H',ips.read(2))[0]
            assert n>0
            h.update(ips.read(n))
            f.seek(n,1)
        h.update(f.read())
    assert not ips.read() and h.hexdigest()==target
    with (output/'Samurai2-EN-0.8.0.iso').open('rb') as iso, ISO.open('rb') as clean:
        assert hashlib.file_digest(iso,'sha256').hexdigest()==target
        from movies import MOVIES,groups
        for name,(lba,n) in MOVIES.items():
            clean.seek(lba*2048)
            iso.seek(lba*2048)
            original=clean.read(n)
            new=iso.read(n)
            assert new[:2048]==original[:2048]
            a,b=groups(original),groups(new)
            assert len(a)==len(b)
            for (i,p,x,spans),(j,q,y,parts) in zip(a,b):
                assert (i,p,len(x),spans)==(j,q,len(y),parts)
            audio=[i for i in range(2048,n,2048) if original[i+17]==189]
            assert all(original[i:i+2048]==new[i:i+2048] for i in audio)
            print(name,sum(len(row[2]) for row in b),'frames',len(audio),'identical audio sectors')
    print('Verified',target)
if __name__=='__main__': verify()


