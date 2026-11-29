# 15회 11번 그림 (원문 J22 그림을 새로 그림, 역함수는 범위 밖이라 뺌): 곡선 y=f(x)=x^3-3x^2+4x-2, 직선 y=x, 직선 y=-x-2, 세 선으로 둘러싸인 부분(회색)
# 모양 확인용: 곡선은 y=x와 (2, 2), 직선 y=-x-2와 (0, -2)에서 만나고, 두 직선은 (-1, -1)에서 만난다.
# 교점 좌표·넓이는 그림에 두지 않는다(수치는 본문 문장에 있음).
# 출력: parts/fig_11.svg (+ 회차 폴더 fig_11.svg는 같은 파일을 복사)
import os, sys, shutil
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_11.svg')
F = lambda x: x**3 - 3 * x**2 + 4 * x - 2
L1 = lambda x: x
L2 = lambda x: -x - 2
fig, ax = K.new((-3.2, 3.4), (-4.6, 3.6), size=(2.4, 2.5), dx=0.1, dy=0.1)
K.shade(ax, L1, -1, 0, L2)
K.shade(ax, L1, 0, 2, F)
K.curve(ax, F, -0.42, 2.62)
K.curve(ax, L1, -3.0, 3.2)
K.curve(ax, L2, -2.9, 2.5)
K.rich(ax, 2.12, 3.35, [('y=f(x)', 0)], 'right', 'center', size=8)
K.rich(ax, 3.2, 2.55, [('y=x', 0)], 'left', 'center', size=8)
K.rich(ax, -3.15, 1.35, [('y=-x-2', 0)], 'left', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_11.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
