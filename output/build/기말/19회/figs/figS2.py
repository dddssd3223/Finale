# 19회 서답형2 그림 (J58 원문 그림을 살려 새로 그림): 곡선 y=f(x)=x^3-3x^2-7x+9, 원점 O와 점 P(3, f(3))을 잇는 선분 OP, 교점 Q
# 영역 A(y축·곡선·선분 OQ, 곡선이 위), B(곡선·선분 PQ, 선분이 위)를 회색으로 칠하고 글자 A, B를 둔다.
# 축척대로 그린다. 그림에는 P의 x좌표 3만 적는다. 함숫값·Q의 좌표(무리수)·넓이는 적지 않는다(모양 확인용, 풀이에 쓰는 값은 본문에).
# 출력: parts/fig_S2.svg (+ 회차 폴더 fig_S2.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_S2.svg')
F = lambda x: x**3 - 3 * x**2 - 7 * x + 9
L = lambda x: -4 * x
Q = 3 ** 0.5
fig, ax = K.new((-0.9, 4.9), (-16.5, 13.5), size=(2.4, 2.7), dx=0.1, dy=0.1, origin=False)
K.label(ax, -0.1, 0.5, 'O', 'right', 'bottom', size=10)
K.shade(ax, F, 0, Q, L)
K.shade(ax, F, Q, 3, L)
K.curve(ax, F, -0.36, 4.4)
K.line(ax, [0, 3], [0, -12], lw=K.LW)
K.dash(ax, [3, 3], [0, -12])
K.label(ax, 3, 0.5, '3', 'center', 'bottom', size=9)
K.label(ax, 3.1, -13.0, 'P', 'left', 'top', size=10, roman=True)
K.label(ax, 1.58, -7.9, 'Q', 'right', 'top', size=10, roman=True)
K.label(ax, 4.25, 6.3, 'y=f(x)', 'center', 'bottom', size=9)
K.rich(ax, 0.42, 2.3, [('A', 0)], 'center', 'center', size=10)
K.rich(ax, 2.47, -11.0, [('B', 0)], 'center', 'center', size=7)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_S2.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
