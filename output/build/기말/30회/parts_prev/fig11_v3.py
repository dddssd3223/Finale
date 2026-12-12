# 30회 11번 그림 (원문 J21 그림을 새로 그림): 두 삼차곡선 y=x^3-3x^2+2x+1, y=x^3-5x^2+8x+1 로 둘러싸인 부분(회색)
# 모양 확인용: 두 곡선이 한 부분을 둘러쌈. 좌표·눈금은 그림에 두지 않는다.
# 출력: parts/fig_11.svg (+ 회차 폴더 fig_11.svg는 같은 파일을 복사)
import os, sys, shutil
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_11.svg')
F = lambda x: x**3 - 3 * x**2 + 2 * x + 1
G = lambda x: x**3 - 5 * x**2 + 8 * x + 1
fig, ax = K.new((-1.1, 6.9), (-2.6, 12.6), size=(2.6, 2.3), dx=0.1, dy=0.1)
K.shade(ax, F, 0, 3, G)
K.curve(ax, F, -0.36, 3.14)
K.curve(ax, G, -0.17, 3.63)
K.rich(ax, 2.75, 2.3, [('y=x', 0), ('3', 1), ('-3x', 0), ('2', 1), ('+2x+1', 0)], 'left', 'center', size=8)
K.rich(ax, 3.78, 11.3, [('y=x', 0), ('3', 1), ('-5x', 0), ('2', 1), ('+8x+1', 0)], 'left', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_11.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
