# 32회 10번 그림 (원문 J22 그림 구도를 새로 그림, 역함수는 범위 밖이라 뺌): 곡선 y=f(x), 직선 y=x, 직선 y=-2x-7, 세 선으로 둘러싸인 부분(회색)
# 모양 확인용. 그림에는 O, x, y와 세 선의 식만 적는다. 교점 좌표·넓이는 적지 않는다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
F = lambda x: x**3 + 2 * x**2 + 2 * x - 4
L1 = lambda x: x
L2 = lambda x: -2 * x - 7
fig, ax = K.new((-5.4, 4.2), (-7.4, 3.9), size=(2.5, 2.6), dx=0.12, dy=0.12)
import numpy as np
K.shade(ax, L1, -7 / 3, 1, lambda x: np.maximum(L2(x), F(x)))
K.curve(ax, F, -1.62, 1.26)
K.curve(ax, L1, -4.6, 3.0)
K.curve(ax, L2, -5.1, -0.15)
K.rich(ax, -1.8, -6.55, [('y=f(x)', 0)], 'right', 'center', size=8)
K.rich(ax, 3.1, 3.15, [('y=x', 0)], 'left', 'center', size=8)
K.rich(ax, -4.95, 3.55, [('y=-2x-7', 0)], 'left', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
