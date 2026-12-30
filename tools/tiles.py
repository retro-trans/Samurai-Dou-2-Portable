from font import *
import re
def pages(b):
    for match in re.finditer(b'MIG[.]',b):
        pos=match.start()+48
        pal=None
        while pos+80<=len(b) and b[pos] in (3,4,5):
            if b[pos]==3:pos+=16;pal=None;continue
            n=struct.unpack_from('<I',b,pos+4)[0]
            fmt,sw,w,h=struct.unpack_from('<4H',b,pos+20)
            data=np.frombuffer(b,np.uint8,n-80,pos+80)
            if b[pos]==5:pal=data.reshape(-1,4)
            elif fmt in (3,5):
                m=data
                if sw:m=m.reshape(h//8,-1,8,16).transpose(0,2,1,3)
                yield pos+80,sw,m.reshape((h,w,4) if fmt==3 else (h,w)).copy(),pal
            pos+=n
if __name__=='__main__':
    from build import *
    c=cpk.CPK(dat)
    for e in c.files:
        i=e['id']
        if 1353<=i<=1436 and not 1394<=i<=1422:
            for j,(_,sw,m,pal) in enumerate(pages(c.read(e))):
                Image.fromarray(m if pal is None else pal[m]).save(src/f'g{i}_{j}.png')


def payloads(c):
    import json,roster
    glyph=font(c)
    ids={e['id']:e for e in c.files}
    get=lambda i:c.read(ids[i])
    edits={}
    def put(i,j,x,y,w,h,s,size=20,red=False,vertical=False):
        b=edits.get(i,get(i))
        o,sw,m,p=list(pages(b))[j]
        # Generate the text field from stock bitmap glyphs and a blank strip.
        a=text(glyph,s)
        if vertical:
            a=np.vstack([np.pad(glyph[ch],((0,0),((12-glyph[ch].shape[1])//2,(13-glyph[ch].shape[1])//2))) for ch in s])
        scale=min(size/18,w/a.shape[1],h/a.shape[0])
        a=a[(np.arange(int(scale*a.shape[0]))/scale).astype(int)][:,(np.arange(int(scale*a.shape[1]))/scale).astype(int)]
        q=m[y:y+h,x:x+w]
        if i==1381:q[:]=m[y:y+h,55:66][:,np.arange(w)%11]
        elif i==1375:q[:]=m[y+32:y+h+32,x+40:x+40+w]
        elif i==1376 and y==0:q[:]=p[:,3].argmin()
        elif i==5866:q[:]=p[:,3].argmin()
        elif i==1390:q[:]=m[y:y+h,0:40][:,np.arange(w)%40]
        elif i==1376 and x>300:q[:]=m[y:y+h,402:448][:,np.arange(w)%46]
        elif i==5868 and y==264:q[:]=m[y:y+h,95:139][:,np.arange(w)%44]
        elif i==5868 and y==5:q[:]=m[y:y+h,137:208]
        elif i in (5867,5868) and (i==5867 or y>=344):q[:]=p[:,3].argmin()
        elif i==5895 and y>=276 and y<435:q[:]=m[279,102+2]
        elif i==5895 and y<200:q[:]=m[19:24,24:46][np.arange(h)%5]
        elif i==5895:q[:]=m[y:y+h,108:138][:,np.arange(w)%30]
        elif 5870<=i<=5886 or i==5891:q[:]=m[y:y+h,x-9:x][:,np.arange(w)%9]
        elif 1393<=i<=1422:q[:]=p[:,3].argmin()
        elif i in (1391,1364,1366,1383,1434) and not vertical:q[:]=m[y:y+h,x-6:x][:,np.arange(w)%6]
        elif vertical:q[:]=m[y+1,x-1]
        else:q[:]=m[y-3:y,x:x+w][np.arange(h)%3]
        u=(h-len(a))//2
        v=(w-a.shape[1])//2
        mask=q[u:u+len(a),v:v+a.shape[1]]
        base=p[mask].astype(float)
        ink=[115,45,42,255] if red else [31,24,22,255]
        if i==1381:ink=[248,236,214,255]
        if i==5866:ink=[135,20,2,255] if red else [20,2,1,255]
        if i in (5867,5868):ink=[248,208,146,255] if y!=264 else [35,23,16,255]
        if 5870<=i<=5886 or i==5891:ink=[252,233,205,255] if i!=5870 else [28,17,10,255]
        mix=a[:,:,None]/255.
        if i in (5867,5868) and y!=264:
            rim=np.pad(a,1)
            border=np.maximum.reduce([rim[dy:dy+len(a),dx:dx+a.shape[1]] for dy in range(3) for dx in range(3)])
            base[:,:,3]=np.maximum(base[:,:,3],border)
            base[:,:,:3]=0
        target=base*(1-mix)+np.array(ink)*mix
        for yy,row in enumerate(target):
            cost=((row[:,None]-p.astype(float))**2)
            cost[:,:,3]*=4
            mask[yy]=cost.sum(2).argmin(1)
        data=(m.reshape(len(m)//8,8,-1,16).transpose(0,2,1,3) if sw else m).tobytes()
        edits[i]=b[:o]+data+b[o+len(data):]
        assert np.array_equal(list(pages(edits[i]))[j][2],m)
    put(1352,0,329,181,183,37,'Character',32,True)
    put(1352,1,0,181,99,37,'Setup',32,True)
    put(1355,0,329,181,183,37,'Character',32,True)
    put(1357,0,0,181,99,37,'Setup',32,True)
    for y in (5,43):put(1364,1,52,y,156,28,'Enter Name',26)
    put(1366,1,26,9,148,31,'Options',28)
    for i,y,s in [(1391,5,'Items'),(1391,43,'Status'),(1391,81,'Swords')]:
        put(i,1,147,y,[152,126,98][y//38],28,s,23)
    put(1381,0,67,41,109,38,'Item Box',27)
    put(1383,0,18,171,156,28,'Items',24)
    for j,s in enumerate(['Use','Use','Special','Special','Gear','Gear']):
        put(1383,0,240+j*32,18,22,119,s,19,False,True)
    put(1375,0,72,12,130,32,'Results',27,True)
    put(1376,0,321,0,19,15,'pts',15)
    for y in (99,145):put(1376,0,26,y+8,58,23,'Rank',16)
    for y in (250,295):put(1376,0,30,y,55,23,'Title',16)
    for y in (85,115):
        put(1376,0,345,y,51,21,'Total',16)
        put(1376,0,459,y,30,21,'pts',16)
    put(1390,0,69,88,103,30,'Records',26,True)
    put(1390,0,46,203,86,31,' ',24,True)
    for x,t in [(14,'Vault'),(154,'Vault'),(302,'Equipped')]:put(1434,1,x,480,106,26,t,21)
    titles=json.loads(roster.SOURCE.read_text('utf8'))['titles']
    for k,s in enumerate(titles):
        name=get(1423)[12+k*56:32+k*56].rstrip(bytes(1)).decode().split(chr(92))[-1]
        i=next(i for i in range(1393,1423) if ids[i]['name'].endswith('/'+name))
        put(i,0,0,0,256,32,s,28,True)
    for j,t in enumerate(['Dojo','Home','Amakaze','General Store','Clothier','Smithy','Hairpins','Sundries','Eatery','Medicine','Tavern','Restaurant','Sake Shop','Teahouse','Inn','Produce','Bathhouse']):
        if j==1:put(5871,0,67,12,91,35,t,26)
        else:put(5870+j,0,33,13,158,33,t,25)
    put(5891,0,178,12,161,34,'Amakaze',25)
    for y,t in zip([276,302,328,355,382,409],['Dawn','Early','Morning','Noon','Evening','Night']):
        put(5895,0,103,y,59,24,t,17)
    put(5895,0,24,23,22,65,'Map',20,False,True)
    put(5895,0,48,465,60,30,'Aug',24)
    put(5895,0,153,465,43,30,' ',20)
    for y in (137,333):put(5866,0,107,y,242,18,"A Samurai's Challenge",18,True)
    for idx,t in enumerate(['Level','Normal','Normal','Brutal','Brutal','Hell','Hell','Frenzy','Frenzy'],6):
        _,x,y,w,h=struct.unpack_from('<8s4H',get(5866),16+32*idx)
        put(5866,0,x,y,w,h,t,17,idx>6 and idx%2==0)
    for idx,t in enumerate(['Choose Hero','Kasumi','Kyojiro','Nakamura','Oboro','Other'],8):
        _,x,y,w,h=struct.unpack_from('<8s4H',get(5867),16+32*idx)
        put(5867,1,x,y,w,h,t,17)
    put(5868,0,65,5,71,20,'Sword',17)
    put(5868,0,0,264,95,18,'Select Sword',16)
    for y,labels in [(344,['Attack','Defense','Kills']),(376,['Stance','Dur.','Quality'])]:
        for x,t in zip([0,73,143],labels):put(5868,0,x,y,56,19,t,15)
    return edits

