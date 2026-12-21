# 18회 10번 그림 (J64 적중 단서 ②형, 새로 그림): 위로 볼록한 곡선 y=f(x)=-3x^2+7x+1, x축에 평행한 직선 y=c, 직선 x=2
# 영역 A(y축 쪽, 직선이 위), B(곡선이 위), C(x=2 쪽, 직선이 위)를 회색으로 칠하고 글자 A, B, C를 둔다.
# 그리는 데 쓴 c는 정답과 같은 높이지만 그림에는 c의 값·교점 좌표를 적지 않는다(모양 확인용). 눈금은 x=2만.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
F = lambda x: -3 * x**2 + 7 * x + 1
C = 4.0
CL = lambda x: 0 * x + C
r1, r2 = (7 - 13**0.5) / 6, (7 + 13**0.5) / 6
fig, ax = K.new((-0.55, 2.75), (-0.9, 6.0), size=(2.9, 2.0), dx=0.1, dy=0.1, origin=False)
K.label(ax, -0.05, -0.12, 'O', 'right', 'top', size=10)
K.shade(ax, F, 0, r1, CL)
K.shade(ax, F, r1, r2, CL)
K.shade(ax, F, r2, 2, CL)
K.curve(ax, F, -0.06, 2.33)
K.line(ax, [-0.45, 2.6], [C, C])
K.line(ax, [2, 2], [-0.6, 5.4])
K.label(ax, 2.06, -0.12, '2', 'left', 'top', size=9)
K.label(ax, 2.62, C + 0.12, 'y=c', 'right', 'bottom', size=9)
K.label(ax, 0.96, 5.55, 'y=f(x)', 'left', 'center', size=9)
K.rich(ax, 0.17, 3.45, [('A', 0)], 'center', 'center', size=10)
K.rich(ax, 1.17, 4.45, [('B', 0)], 'center', 'center', size=10)
K.rich(ax, 1.935, 3.68, [('C', 0)], 'center', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
