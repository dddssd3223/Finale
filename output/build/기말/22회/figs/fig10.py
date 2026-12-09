# 22회 10번 그림 (J62 v3_추가 1, 재출제판): 곡선 y=x^3/4+x/2와 점 (1, 0)을 지나고 기울기가 음수인 직선 y=m(x-1)이
# 0<x<1의 한 점에서 만나고, y축 쪽(A)에서는 직선이 곡선보다 위, 직선 x=2 쪽(B)에서는 곡선이 직선보다 위인 모양(원문과 같은 배치).
# 모양 확인용. 직선은 기울기 -1.3으로 그린다(A=3이 되는 실제 기울기와 다름).
# 그림에는 O, x, y, 1, 2, 곡선의 식, 직선의 식, A, B만 적는다. 교점·눈금 값은 적지 않는다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
MF = -1.3
F = lambda x: x**3 / 4 + x / 2
L = lambda x: MF * (x - 1)
lo, hi = 0.0, 1.0   # F = L 인 점(그림용, 이분법)
for _ in range(60):
    mid = (lo + hi) / 2
    if F(mid) - L(mid) < 0: lo = mid
    else: hi = mid
X0 = (lo + hi) / 2
fig, ax = K.new((-0.9, 3.5), (-2.3, 4.3), size=(2.6, 2.4), dx=0.1, dy=0.1, origin=False)
K.label(ax, -0.06, -0.12, 'O', 'right', 'top')
K.shade(ax, L, 0, X0, g=F)
K.shade(ax, F, X0, 2, g=L)
K.curve(ax, F, -0.8, 2.25)
K.curve(ax, L, -0.55, 2.55)
K.line(ax, [2, 2], [-2.0, 4.0])
K.label(ax, 0.97, -0.14, '1', 'right', 'top')
K.label(ax, 2.06, -0.14, '2', 'left', 'top')
K.rich(ax, 0.17, 0.62, [('A', 0)], 'center', 'center', size=9)
K.rich(ax, 1.5, 0.35, [('B', 0)], 'center', 'center', size=9)
K.rich(ax, 1.93, 3.9, [('x=2', 0)], 'right', 'center', size=8.5)
K.rich(ax, 2.13, 2.75, [('y=', 0), (('1', '4'), 'f'), ('x', 0), ('3', 1), ('+', 0), (('1', '2'), 'f'), ('x', 0)], 'left', 'center', size=9.5)
K.rich(ax, 2.5, -1.35, [('y=m(x-1)', 0)], 'left', 'center', size=9.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
