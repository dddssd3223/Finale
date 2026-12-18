# 36회 10번 그림 (원문 J14 그림 구도 유지): 곡선 y=-x^4+4x^3, 직선 y=k(x-4) (-64<k<0), y축
# 모양 확인용(k=-5로 그림). y축 쪽 부분 A는 어둡게, 곡선과 직선 사이 부분 B는 빗금.
# 그림에는 O, x, y, 4, A, B, 두 그래프의 식만 적는다(교점 좌표·k의 값·넓이 값 없음).
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
k = -5.0
C = lambda x: -x**4 + 4 * x**3
L = lambda x: k * (x - 4)
t = (-k) ** (1 / 3)
fig, ax = K.new((-0.9, 6.5), (-7.5, 33.0), size=(2.45, 1.95), dx=0.1, dy=0.1)
K.shade(ax, L, 0, t, C)
K.hatch(fig, ax, C, t, 4, L)
K.curve(ax, C, -0.62, 4.13)
K.curve(ax, L, -0.75, 4.95)
K.label(ax, 3.85, -1.2, '4', 'right', 'top', size=9)
K.label(ax, 0.62, 10.5, 'A', size=9)
K.label(ax, 2.95, 15.5, 'B', size=9, bg=True)
K.rich(ax, 3.55, 30.0, [('y=-x', 0), ('4', 1), ('+4x', 0), ('3', 1)], 'left', 'center', size=9)
K.label(ax, 4.45, -6.2, 'y=k(x-4)', 'left', 'center', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
