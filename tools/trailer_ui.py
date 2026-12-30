"""Additional English labels for the gameplay clips embedded in SP1."""
# First and last frame are inclusive, based on the source's 30000/1001 fps.
def filters():
    result=[]
    def label(a,b,x,y,w,h,txt,size=12,bg='241c22',fg='fff7e5'):
        when=f"enable='between(n,{a},{b})'"
        result.append(f'drawbox=x={x}:y={y}:w={w}:h={h}:color=0x{bg}:t=fill:{when}')
        result.append(rf"drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='{txt}':fontsize={size}:fontcolor=0x{fg}:x={x}+({w}-tw)/2:y={y}+({h}-th)/2:{when}")
    for a,b,name in [(1744,1829,'Wakashima'),(1830,1901,'Punk'),(2104,2186,'Kawaji'),(2734,2799,'Inozo')]:
        label(a,b,30,10,64,14,name,11,'412a39')
    label(1801,1802,354,92,106,32,'Heh. Lovely...',12)
    label(1803,1804,354,60,108,32,'Heh. Lovely...',12)
    label(1805,1805,354,40,108,30,'Heh. Lovely...',12)
    label(1806,1816,356,30,112,18,'Heh. Lovely...',12)
    label(1817,1820,308,30,106,18,'Heh. Lovely...',12)
    label(1821,1821,270,30,100,18,'Heh. Lovely...',12)
    label(1822,1824,220,30,102,18,'Heh. Lovely...',12)
    label(2167,2168,336,92,136,32,'I fear nothing...',14)
    label(2169,2186,336,74,136,40,'I fear nothing...',14)
    label(2176,2186,316,212,138,26,'Level up!',13)
    label(2734,2799,30,160,56,14,'Osei',11,'434825')
    label(2734,2799,74,218,60,14,'Mid Blade',10)
    for start,end,y in [(2734,2735,110),(2736,2738,132),(2739,2740,154),(2741,2743,172),(2744,2753,186)]:
        label(start,end,280,y,192,32,'Who said you could fight here?',12)
    label(2734,2735,414,202,60,32,'What?',12)
    label(2736,2751,414,224,60,30,'What?',12)
    label(2756,2799,354,222,122,32,'Told you so!',12)
    label(3051,3237,124,184,232,36,'Coming soon!',27,'ffffff','271821')
    return ','.join(result)
