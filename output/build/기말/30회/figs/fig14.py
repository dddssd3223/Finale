# 30회 14번 그림 (J62): 곡선 y=-2x^3-x와 직선 y=mx-11이 0<x<2의 한 점에서 만나고,
# y축 쪽(A)에서는 곡선이 직선보다 위, 직선 x=2 쪽(B)에서는 직선이 곡선보다 위인 모양.
# 모양 확인용. 직선은 그림용 기울기로 그린다(실제 기울기와 다름). 만나는 점의 좌표·눈금 값은 적지 않는다.
# 그림에는 O, x, y, 2, 곡선의 식, 직선의 식, A, B만 적는다.
# 출력: parts/fig_14.svg (+ 회차 폴더 fig_14.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_14.svg')
MF = 6.6
F = lambda x: -2 * x**3 - x
L = lambda x: MF * x - 11
lo, hi = 0.0, 2.0   # F = L 인 점(그림용, 이분법)
for _ in range(60):
    mid = (lo + hi) / 2
    if L(mid) - F(mid) < 0: lo = mid
    else: hi = mid
X0 = (lo + hi) / 2
fig, ax = K.new((-0.9, 3.6), (-21.5, 7.0), size=(2.6, 2.6), dx=0.1, dy=0.1, origin=False)
K.label(ax, -0.06, 0.5, 'O', 'right', 'bottom')
K.shade(ax, F, 0, X0, g=L)
K.shade(ax, L, X0, 2, g=F)
K.curve(ax, F, -0.75, 2.07)
K.curve(ax, L, -0.45, 2.62)
K.line(ax, [2, 2], [-20.5, 5.6])
K.label(ax, 2.07, -0.6, '2', 'left', 'top')
K.rich(ax, 0.3, -5.2, [('A', 0)], 'center', 'center', size=9)
K.rich(ax, 1.74, -5.0, [('B', 0)], 'center', 'center', size=9)
K.rich(ax, 2.08, -19.3, [('x=2', 0)], 'left', 'center', size=8.5)
K.rich(ax, 1.55, -15.6, [('y=-2x', 0), ('3', 1), ('-x', 0)], 'right', 'center', size=9.5)
K.rich(ax, 2.55, 3.4, [('y=mx-11', 0)], 'left', 'center', size=9.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_14.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
