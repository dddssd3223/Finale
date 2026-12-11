# 28회 11번 그림 (J57 변형): 두 곡선 y=-x^4+x, y=x^4-x^2와 그 사이를 나누는 곡선 y=ax(1-x).
# 모양 확인용(세로 축척은 실제와 다름). 그림에는 O, x, y와 세 곡선의 식만 적는다. 눈금·교점 좌표·상수 a의 값은 적지 않는다.
# 출력: parts/fig_11.svg (+ 회차 폴더 fig_11.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_11.svg')
S, A = 1.8, 0.62                       # 세로 축척, 그림용 가운데 곡선 계수(모양만)
U = lambda x: S * (-x**4 + x)
L = lambda x: S * (x**4 - x**2)
H = lambda x: S * A * x * (1 - x)
fig, ax = K.new((-0.32, 1.62), (-0.78, 1.05), size=(2.9, 2.1), dx=0.05, dy=0.05, origin=False)
K.label(ax, -0.025, 0.03, 'O', 'right', 'bottom', size=10)
K.curve(ax, U, -0.2, 1.13)
K.curve(ax, L, -0.25, 1.13)
K.curve(ax, H, -0.12, 1.12)
K.rich(ax, 1.12, -0.66, [('y=-x', 0), ('4', 1), ('+x', 0)], ha='left', size=9)
K.rich(ax, 1.15, 0.52, [('y=x', 0), ('4', 1), ('-x', 0), ('2', 1)], ha='left', size=9)
K.label(ax, 1.14, -0.3, 'y=ax(1-x)', 'left', 'center', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_11.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
