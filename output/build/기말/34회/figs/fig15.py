# 34회 15번 그림 (원문 J58 그림 구도 유지, 새로 그림): 곡선 y=f(x), 원점 O와 점 P를 잇는 선분 OP, 교점 Q, 영역 A·B
# 축척대로 그린다. 그림에는 O, x, y, P, Q, A, B, P의 x좌표 4, y=f(x)만 적는다. 함숫값·Q의 좌표·넓이는 적지 않는다(모양 확인용).
# 출력: parts/fig_15.svg (+ 회차 폴더 fig_15.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_15.svg')
F = lambda x: x**3 - 3 * x**2 - x + 3
L = lambda x: 3.75 * x
Q = 0.5
fig, ax = K.new((-2.3, 5.6), (-3.2, 18.6), size=(2.0, 3.0), dx=0.14, dy=0.14, origin=False)
K.label(ax, -0.12, -0.35, 'O', 'right', 'top', size=10)
K.shade(ax, F, 0, Q, L)
K.shade(ax, F, Q, 4, L)
K.curve(ax, F, -1.42, 4.17)
K.line(ax, [0, 4], [0, 15], lw=K.LW)
K.dash(ax, [4, 4], [0, 15]); K.dash(ax, [0, 4], [15, 15])
K.label(ax, 4, -0.4, '4', 'center', 'top', size=9)
K.label(ax, 4.15, 15.2, 'P', 'left', 'center', size=10, roman=True)
K.label(ax, 0.72, 1.35, 'Q', 'left', 'center', size=9, roman=True)
K.rich(ax, 2.45, 4.6, [('B', 0)], 'center', 'center', size=10)
K.rich(ax, -1.25, 5.3, [('A', 0)], 'center', 'center', size=10)
K.line(ax, [-0.95, 0.14], [4.6, 1.75], lw=0.4)
K.label(ax, 3.55, 17.7, 'y=f(x)', 'right', 'center', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_15.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
