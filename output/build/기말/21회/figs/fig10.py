# 21회 10번 그림 (J57 후보_순위 4, 새로 그림): 두 곡선 y=x^4-2x^3-3x^2, y=ax(3-x)로 둘러싸인 부분(0<=x<=3)을 x축이 위·아래로 나누는 모양.
# 모양 확인용. 포물선은 임의의 a(=2.6, 정답과 다름)로 그리고, y축 축척은 줄였다.
# 그림에는 O, x, y와 두 곡선의 식만 적는다. 교점의 x좌표(-1, 3)·a·넓이는 적지 않는다(눈금 없음).
# 둘러싸인 부분을 회색으로 칠한다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
A = 2.6
F = lambda x: x**4 - 2 * x**3 - 3 * x**2
G = lambda x: A * x * (3 - x)
fig, ax = K.new((-1.7, 4.0), (-14.5, 9.5), size=(2.6, 2.4), dx=0.1, dy=0.1, origin=False)
K.label(ax, -0.1, 0.5, 'O', 'right', 'bottom')   # 왼쪽 아래는 포물선이 지나므로 O를 왼쪽 위에
K.shade(ax, G, 0, 3, g=F)
K.curve(ax, F, -1.42, 3.24)
K.curve(ax, G, -0.42, 3.42)
K.rich(ax, 3.3, 8.0, [('y=x', 0), ('4', 1), ('-2x', 0), ('3', 1), ('-3x', 0), ('2', 1)], 'left', 'center', size=8.5)
K.rich(ax, 1.5, 7.4, [('y=ax(3-x)', 0)], 'center', 'bottom', size=8.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
