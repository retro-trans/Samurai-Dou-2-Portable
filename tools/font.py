import numpy as np
from PIL import Image
from game import ROOT,struct
def atlas(b):
    start=b.index(b'MIG.')
    n=struct.unpack_from('<I',b,start+52)[0]
    pal=np.frombuffer(b,np.uint8,n-80,start+128).reshape(-1,4)
    off=start+48+n+80
    raw=np.frombuffer(b,np.uint8,512*512*(1 if len(pal)==256 else 1)//(2 if len(pal)==16 else 1),off)
    mat=raw.reshape(64,-1,8,16).transpose(0,2,1,3).reshape(512,-1)
    if len(pal)==16:mat=np.stack([mat&15,mat>>4],axis=2).reshape(512,512)
    return mat.copy(),pal,off
from PIL import ImageFont, ImageDraw
from functools import lru_cache

FACE = ROOT/'tools/fonts/Lato-Bold.ttf'

def cells(c):
    data = c.read(next(e for e in c.files if e['id']==1345))
    return {chr(a):(x,y,w) for a,x,y,w,z in struct.iter_unpack('<HHHBB',data[8:]) if not z}

def latin(k):
    if ' ' <= k <= '~':
        return k
    if '！' <= k <= '～':
        return chr(ord(k)-0xfee0)

@lru_cache(None)
def raster(char, width):
    # Supersample at a common baseline. Only condense ink that exceeds its slot.
    face = ImageFont.truetype(str(FACE),64)
    canvas = Image.new('L',(112,88))
    ImageDraw.Draw(canvas).text((16,64),char,font=face,anchor='ls',fill=255)
    mask = Image.new('L',(width,18))
    if char != ' ':
        l,t,r,b = canvas.getbbox()
        assert 8 <= t and b <= 80, (char,t,b)
        ink = canvas.crop((l,8,r,80))
        w = min(width-1, max(2,round(ink.width/4)))
        mask.paste(ink.resize((w,18),Image.Resampling.LANCZOS),((width-w)//2,0))
    return np.asarray(mask)

def texture(c):
    b = c.read(next(e for e in c.files if e['id']==1346))
    m,p,o = atlas(b)
    assert len(p)==16
    # The palette includes a dark opaque entry, unsuitable for white ink.
    diff = p.astype(float)[None,:,:]-np.arange(256)[:,None,None]
    lut = (diff**2).sum(2).argmin(1)
    for k,(x,y,w) in cells(c).items():
        if latin(k):
            m[y:y+18,x:x+w] = lut[raster(latin(k),w)]
    packed = m[:,::2] | (m[:,1::2]<<4)
    data = packed.reshape(64,8,16,16).transpose(0,2,1,3).tobytes()
    return b[:o]+data+b[o+len(data):]

def font(c, data=None):
    page,pal,_=atlas(texture(c) if data is None else data)
    return {k:pal[page[y:y+18,x:x+w],3] for k,(x,y,w) in cells(c).items()}

def text(g,s):return np.hstack([g[k] for k in s])
if __name__=='__main__':
    from build import cpk,dat
    c=cpk.CPK(dat)
    g=font(c)
    b=c.read(next(e for e in c.files if e['id']==1427))
    m,p,o=atlas(b)
    Image.fromarray(p[m]).save(ROOT/'work/source/title.png')
    Image.fromarray(text(g,'New Game  Continue  Start  Dur.')).save(ROOT/'work/source/sample.png')
def title(c,b,save=False):
    from PIL import ImageFilter
    g=font(c)
    m,p,o=atlas(b)
    labels=['Easy','Normal','Hard','One Hit']
    groups=[(5+3*i+j,j,s) for i,s in enumerate(labels) for j in range(3)]
    for i,s in enumerate(['Start','Records','Versus','Options','Challenge','Bonus Movie','Install']):
        groups.extend((19+i+j*7,j,s) for j in range(3))
    for i,s in enumerate(['New Game','Continue']):
        groups.extend((40+i*3+j,j,s) for j in range(3))
    for i,j,s in groups:
        k,x,y,w,h=struct.unpack_from('<8s4H',b,16+32*i)
        a=text(g,s)
        if h==18:a=a[1:-1]
        mat=np.zeros((h,w),np.uint8)
        yy=(h-len(a))//2
        xx=(w-a.shape[1])//2
        mat[yy:yy+len(a),xx:xx+a.shape[1]]=a
        if j==2:
            mat=np.maximum(mat,np.asarray(Image.fromarray(mat).filter(ImageFilter.GaussianBlur(1.5))))
            colors=np.array([[v,v*.94,v*.90,255] for v in range(256)])
        else:
            colors=np.array([[*( [69,53,46] if j==0 else [204,78,56]),v] for v in range(256)])
        cost=((colors[:,None,:]-p.astype(float))**2)
        cost[:,:,3]*=4
        lut=cost.sum(2).argmin(1)
        m[y:y+h,x:x+w]=lut[mat]
    if save:
        Image.fromarray(p[m]).save(ROOT/'work/source/title_en.png')
    return b[:o]+m.reshape(64,8,32,16).transpose(0,2,1,3).tobytes()+b[o+512*512:]
