# 32회 10번 그림 (원문 J22 그림 구도를 새로 그림, 역함수는 범위 밖이라 뺌): 곡선 y=f(x), 직선 y=x, 직선 y=-2x-2, 세 선으로 둘러싸인 부분(회색)
# 모양 확인용. 그림에는 O, x, y와 세 선의 식만 적는다. 교점 좌표·넓이는 적지 않는다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg 사본)
import os, sys, shutil
import numpy as np
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
F = lambda x: x**3 - 2 * x**2 + 2 * x - 2
L1 = lambda x: x
L2 = lambda x: -2 * x - 2
fig, ax = K.new((-3.6, 4.4), (-4.9, 4.0), size=(2.5, 2.6), dx=0.1, dy=0.1)
K.shade(ax, L1, -2 / 3, 2, lambda x: np.maximum(L2(x), F(x)))
K.curve(ax, F, -0.62, 2.42)
K.curve(ax, L1, -3.1, 3.3)
K.curve(ax, L2, -2.75, 1.25)
K.rich(ax, 2.55, 3.75, [('y=f(x)', 0)], 'left', 'center', size=8)
K.rich(ax, 3.4, 3.0, [('y=x', 0)], 'left', 'center', size=8)
K.rich(ax, -3.5, 3.8, [('y=-2x-2', 0)], 'left', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
