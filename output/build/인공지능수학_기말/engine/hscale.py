"""글꼴 장평(가로 비율) 바꾼 사본 만들기 — 한글 프로그램의 '장평'을 웹 렌더링에서 흉내 내려고.
원본 글꼴은 건드리지 않고 fonts/ 안에 <이름>_x<비율>.ttf 로 따로 저장(저장소 밖)."""
import os, sys
from fontTools.ttLib import TTFont

def scaled_font(src, sx):
    dst = os.path.splitext(src)[0] + f'_x{int(round(sx * 1000))}.ttf'
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return dst
    f = TTFont(src)
    glyf, hmtx = f['glyf'], f['hmtx']
    for name in f.getGlyphOrder():
        g = glyf[name]
        if g.isComposite():
            for c in g.components:
                c.x = int(round(c.x * sx))
        elif g.numberOfContours > 0:
            co = g.coordinates
            for i in range(len(co)):
                x, y = co[i]; co[i] = (int(round(x * sx)), y)
        if hasattr(g, 'program'):
            from fontTools.ttLib.tables import ttProgram
            g.program = ttProgram.Program(); g.program.fromBytecode(b'')
        adv, lsb = hmtx[name]
        hmtx[name] = (int(round(adv * sx)), int(round(lsb * sx)))
    for t in ('fpgm', 'prep', 'cvt ', 'hdmx', 'LTSH', 'VDMX', 'kern', 'GPOS'):
        if t in f: del f[t]
    f['head'].flags &= ~(1 << 4)
    f['hhea'].advanceWidthMax = int(round(f['hhea'].advanceWidthMax * sx))
    f['OS/2'].xAvgCharWidth = int(round(f['OS/2'].xAvgCharWidth * sx))
    f.save(dst)
    return dst

if __name__ == '__main__':
    print(scaled_font(sys.argv[1], float(sys.argv[2])))
