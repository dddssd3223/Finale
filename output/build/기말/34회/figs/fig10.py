# 34회 10번 그림 (원문 J16 그림 구도 유지): 포물선 y=f(x), 직선 y=g(x), y축과의 부분 S1, 두 그래프 사이 S2 (회색)
# 모양 확인용. 그림에는 O, x, y, S1, S2, y=f(x), y=g(x)만 적는다(교점 좌표·k의 값은 적지 않는다).
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
F = lambda x: 3 * (x - 5)**2
G = lambda x: -6 * x + 43
a, b = 4 - 4 / 3**0.5, 4 + 4 / 3**0.5
fig, ax = K.new((-1.3, 9.8), (-12.0, 92.0), size=(2.0, 2.0), dx=0.1, dy=0.1)
K.shade(ax, F, 0, a, G)
K.shade(ax, G, a, b, F)
K.curve(ax, F, -0.2, 9.3)
K.curve(ax, G, -0.9, 8.2)
K.sub(ax, 0.5, 51.0, 'S', '1', size=8)
K.sub(ax, 4.0, 11.5, 'S', '2', size=9)
K.label(ax, 9.0, 58.0, 'y=f(x)', 'center', 'bottom', size=9)
K.label(ax, 7.9, -8.5, 'y=g(x)', 'right', 'top', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
