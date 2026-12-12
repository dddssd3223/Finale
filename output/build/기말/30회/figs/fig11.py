# 30회 11번 그림 (원문 J21 그림을 새로 그림): 두 삼차곡선 y=x^3-6x^2+11x-2, y=x^3-9x^2+29x-17 로 둘러싸인 부분(회색)과 직선 x=k(점선)
# 모양 확인용: 두 곡선이 두 점에서 만나 한 부분을 둘러쌈. 교점 좌표·k의 값은 그림에 두지 않는다.
# 출력: parts/fig_11.svg (+ 회차 폴더 fig_11.svg는 같은 파일을 복사)
import os, sys, shutil
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_11.svg')
F = lambda x: x**3 - 6 * x**2 + 11 * x - 2
G = lambda x: x**3 - 9 * x**2 + 29 * x - 17
fig, ax = K.new((-1.2, 7.6), (-9.0, 44.0), size=(2.6, 2.3), dx=0.1, dy=0.1)
K.shade(ax, F, 1, 5, G)
K.curve(ax, F, -0.3, 5.62)
K.curve(ax, G, 0.38, 5.75)
K.dash(ax, [3, 3], [0.0, 30.0])
K.rich(ax, 3.0, -1.2, [('x=k', 0)], 'center', 'top', size=9)
K.rich(ax, 5.55, 41.5, [('y=x', 0), ('3', 1), ('-6x', 0), ('2', 1), ('+11x-2', 0)], 'right', 'bottom', size=8)
K.rich(ax, 3.55, 12.5, [('y=x', 0), ('3', 1), ('-9x', 0), ('2', 1), ('+29x-17', 0)], 'left', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_11.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
