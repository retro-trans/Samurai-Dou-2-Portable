"""English text literals in ULJS-00217 v1.03. Never change player buffers."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def records():
    for a,x,y in zip([0x885eb90,0x885eb94,0x885eb9c,0x885eba4,0x885ebac],'名も無き侍','Ronin'):
        yield a,x.encode('utf-16le'),y.encode('utf-16le')
    for a,x,y in [
        (0x8b30034,'ゲームを続ける','Resume'),(0x8b30044,'メニューに戻る','Menu'),
        (0x8b21598,'：',':'),(0x8b2159c,'名前','ID'),(0x8b215a2,'日時','D'),
        (0x8b215a8,'日目　',' @ '),(0x8b215b0,'未明','AM'),(0x8b215b6,'朝','AM'),
        (0x8b215bc,'昼','12'),(0x8b215c2,'夕刻','PM'),(0x8b215c8,'夜','PM'),
        (0x8b215ce,'難易度','Lv'),(0x8b215d6,'やさしい','Easy'),(0x8b215e2,'ふつう','Norm'),
        (0x8b215ee,'むずかしい','Hard'),(0x8b215fa,'一撃死','1Hit'),(0x8b21606,'はじめから','Start')]:
        yield a,x.encode('utf-16le'),(y+'\0').encode('utf-16le')
    for a,x,y in [
        (0x8b21538,'侍道２ポータブル','Samurai 2 Portable'),(0x8b21568,'プレイデータ','Game Data'),
        (0x8b21578,'新しいデータ','New Data'),(0x8b21820,'難易度：','Level: '),
        (0x8b2182c,'普通','Normal'),(0x8b21834,'悪夢','Brutal'),(0x8b2183c,'地獄','Hell'),
        (0x8b21844,'狂戦士','Frenzy'),(0x8b2187c,'通路%d','Path %d'),(0x8b21884,'広間%d','Rm %d')]:
        yield a,x.encode('cp932'),(y+'\0').encode()
def generate():
    lines=['_S ULJS-00217','_G Way of the Samurai 2 Portable','_C1 English UI 0.8.0 (1.03 only)']
    rows=list(records())
    for a,x,y in rows:
        assert a%2==0
        if len(y)%2:y+=b'\0'
        assert all(not a<b<a+len(y) for b,_,_ in rows)
        off=a-0x8800000
        lines.append(f'_L 0xE0{len(y)//2:02X}{int.from_bytes(x[:2],"little"):04X} 0x{off:08X}')
        for i in reversed(range(0,len(y),2)):
            lines.append(f'_L 0x{0x10000000+off+i:08X} 0x{int.from_bytes(y[i:i+2],"little"):08X}')
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    (ROOT/'work/output/ULJS00217.ini').write_text(generate(),'ascii')
