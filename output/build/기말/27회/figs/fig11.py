# 27회 11번 그림 (J17 변형): 두 곡선과 두 세로 직선으로 둘러싸인 두 부분 A, B를 회색으로 칠한 모양.
# 모양 확인용(세로 축척은 실제와 다름). 그림에는 O, x, y, A, B와 두 직선의 식만 적는다. 눈금·교점 좌표·상수는 적지 않는다.
# 출력: parts/fig_11.svg (+ 회차 폴더 fig_11.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_11.svg')
S, KK = 0.125, 19                          # 세로 축척(그림용)
C = lambda x: S * (x**3 + 3 * x**2)        # 삼차곡선
Q = lambda x: S * (-3 * x**2 + KK)         # 이차곡선
fig, ax = K.new((-2.2, 4.5), (-1.6, 7.4), size=(2.8, 2.4), dx=0.05, dy=0.05, origin=False)
K.label(ax, -0.06, -0.12, 'O', 'right', 'top')
K.shade(ax, Q, -1, 1.6129, g=C)
K.shade(ax, C, 1.6129, 3, g=Q)
K.curve(ax, C, -2.15, 3.18)
K.curve(ax, Q, -2.0, 3.06)
K.line(ax, [-1, -1], [-0.9, 7.2]); K.line(ax, [3, 3], [-0.9, 7.2])
K.label(ax, -1, -1.0, 'x=-1', 'center', 'top', size=10)
K.label(ax, 3.12, -0.35, 'x=3', 'left', 'top', size=10)
K.rich(ax, 0.35, 1.45, [('A', 0)], size=11)
K.rich(ax, 2.55, 3.0, [('B', 0)], size=11)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_11.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
