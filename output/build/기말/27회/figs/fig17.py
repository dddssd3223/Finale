# 27회 17번 그림 (J46 변형): 곡선 y=f'(x)와 x축 위의 두 점 p, q, 원점 O, 두 부분 S1, S2를 회색으로 칠한 모양.
# 모양 확인용(세로 축척은 실제와 다름). 그림에는 O, p, q, x, y, S1, S2, y=f'(x)만 적는다. 눈금·좌표·식의 계수는 적지 않는다.
# 출력: parts/fig_17.svg (+ 회차 폴더 fig_17.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_17.svg')
PX, QX, S = -1.5, -0.5, 0.42                       # 두 점의 위치(그림용), 세로 축척
D = lambda x: -S * (x - PX) * (x - QX) * 4         # 위로 볼록한 포물선
fig, ax = K.new((-2.15, 0.75), (-1.75, 0.95), size=(2.2, 2.0), dx=0.05, dy=0.05, origin=False)
K.shade(ax, D, PX, QX)
K.shade(ax, D, QX, 0)
K.curve(ax, D, -1.98, 0.14)
K.label(ax, 0.05, -0.07, 'O', 'left', 'top')
K.label(ax, PX - 0.06, 0.06, 'p', 'right', 'bottom')
K.label(ax, QX + 0.03, 0.07, 'q', 'left', 'bottom')
K.rich(ax, -1.0, 0.17, [('S', 0), ('1', -1)], size=10)
K.rich(ax, -0.14, -0.36, [('S', 0), ('2', -1)], size=10)
K.label(ax, 0.2, -1.45, "y=f'(x)", 'left', 'center', size=10)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_17.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
