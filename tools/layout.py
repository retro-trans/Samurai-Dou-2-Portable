from font import font
import re
class Layout:
    def __init__(self,c):
        self.w={k:v.shape[1] for k,v in font(c).items()}
    def width(self,t):
        return sum(self.w.get(a,16) for a in t.replace('%s','WWWWWWWWWW'))
    def wrap(self,t,limit):
        lines=[]
        for line in t.split('\n'):
            words=line.split(' ')
            s=words[0]
            for w in words[1:]:
                if s and self.width(s+' '+w)>limit:
                    lines.append(s)
                    s=w
                else:s+=' '+w
            lines.append(s)
        return '\n'.join(lines)
    def script(self,i,en):
        def fmt(s):
            s=s.replace(',','，')
            if 1447<=i<=1538 or i==1655:return self.wrap(s,420)
            return s
        return {k:fmt(s) for k,s in en.items()}
    def task(self,op,t):
        t=t.replace(',','，')
        if op in (16,5):
            for limit in range(240,321,8):
                val=self.wrap(t.replace('\n',' '),limit)
                if val.count('\n')<=2:return val
            return val
        if op==63:return self.wrap(t.replace('\n',' '),360)
        return t
