import json,sys
from game import ROOT
D=ROOT/'work/translation/en'
def draft():
    menu={}
    for line in (D/'menu.txt').read_text('utf8').splitlines():
        start,values=line.split(' ',1)
        for i,v in enumerate(values.split('|'),int(start)):
            assert i not in menu
            menu[i]=v
    for i in [*range(291,321),*range(332,362)]:menu[i]='Unused'
    assert sorted(menu)==list(range(615))
    net={'-1':'Internal error.','460':'Could not join the lobby.',
         '1000':'Ad hoc connection failed.',
         '1001':'Lobby setup failed (host).','1002':'Lobby setup failed (guest).',
         '1100':'Match failed to start (host).','1101':'Connection lost in match (host).',
         '1110':'Match failed to start (guest).','1111':'Connection lost in match (guest).'}
    for k in list(net)[2:]:net[k]='Communication error.\\'+net[k]+'\\The game will now close.'
    net['2000']='The WLAN switch is off.\\Please turn it on.'
    return {'1439':dict(sorted(menu.items())),'5900':net}
if __name__=='__main__':
    out=draft()
    print(len(out['1439']),out['1439'][181],out['5900']['1002'])
    if '--write' in sys.argv:
        (D/'ui.en.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')

