# 22회 10번 그림 (J62 v3_추가 1, 새로 그림): 곡선 y=x^3/4+x/2와 점 (1, k)를 지나는 직선이 0<x<2의 한 점에서 만나고,
# y축 쪽(A)에서는 곡선이 직선보다 위, 직선 x=2 쪽(B)에서는 직선이 곡선보다 위인 모양(원문과 위아래가 반대).
# 모양 확인용. 직선은 x=1에서의 높이 1.5(정답 3과 다름), 기울기 3.5로 그리고 y축 축척은 줄였다.
# 그림에는 O, x, y, 2, 곡선의 식, A, B만 적는다. 점 (1, k)·교점·눈금은 적지 않는다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
KF, MF = 1.5, 3.5
F = lambda x: x**3 / 4 + x / 2
L = lambda x: MF * (x - 1) + KF
X0 = 0.6945945   # F = L 인 점(그림용 근삿값, 0과 2 사이의 근)
fig, ax = K.new((-0.9, 3.4), (-3.0, 6.6), size=(2.6, 2.4), dx=0.1, dy=0.1, origin=False)
K.label(ax, -0.06, -0.12, 'O', 'right', 'top')
K.shade(ax, F, 0, X0, g=L)
K.shade(ax, L, X0, 2, g=F)
K.curve(ax, F, -0.75, 2.42)
K.curve(ax, L, -0.08, 2.32)
K.line(ax, [2, 2], [-2.6, 6.4])
K.label(ax, 2.05, -0.12, '2', 'left', 'top')
K.label(ax, 0.2, -0.55, 'A', 'center', 'center', size=9)
K.label(ax, 1.6, 2.6, 'B', 'center', 'center', size=9)
K.rich(ax, 1.95, 6.2, [('x=2', 0)], 'right', 'center', size=8.5)
K.rich(ax, 2.15, 1.0, [('y=', 0), (('1', '4'), 'f'), ('x', 0), ('3', 1), ('+', 0), (('1', '2'), 'f'), ('x', 0)], 'left', 'center', size=9.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
