# 19회 서답형2 그림 (J58 원문 그림을 살려 새로 그림): 곡선 y=f(x)=x^3-3x^2-22x+24, 원점 O와 점 P(4, f(4))를 잇는 선분 OP, 교점 Q
# 영역 A(y축·곡선·선분 OQ, 곡선이 위), B(곡선·선분 PQ, 선분이 위)를 회색으로 칠하고 글자 A, B를 둔다.
# 그림에는 P의 x좌표 4만 적는다. 함숫값·Q의 좌표·넓이는 적지 않는다(모양 확인용, 풀이에 쓰는 값은 본문에).
# 출력: parts/fig_S2.svg (+ 회차 폴더 fig_S2.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_S2.svg')
F = lambda x: x**3 - 3 * x**2 - 22 * x + 24
L = lambda x: -12 * x
fig, ax = K.new((-1.0, 5.7), (-58, 36), size=(2.3, 2.9), dx=0.1, dy=0.1, origin=False)
K.label(ax, -0.1, 1.6, 'O', 'right', 'bottom', size=10)
K.shade(ax, F, 0, 2, L)
K.shade(ax, F, 2, 4, L)
K.curve(ax, F, -0.36, 5.12)
K.line(ax, [0, 4], [0, -48], lw=K.LW)
K.dash(ax, [4, 4], [0, -48])
K.label(ax, 4, 1.6, '4', 'center', 'bottom', size=9)
K.label(ax, 4.12, -51.5, 'P', 'left', 'top', size=10, roman=True)
K.label(ax, 1.86, -27.5, 'Q', 'right', 'top', size=10, roman=True)
K.label(ax, 5.15, -27, 'y=f(x)', 'center', 'bottom', size=9)
K.rich(ax, 0.62, 3.2, [('A', 0)], 'center', 'center', size=10)
K.rich(ax, 3.02, -39.6, [('B', 0)], 'center', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_S2.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
