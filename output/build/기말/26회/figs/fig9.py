# 26회 9번 그림 (J14 변형, parts 10번): 곡선 y=-x^4+px^3과 직선 y=-x+p 및 y축으로 둘러싸인 부분을 회색으로 칠한 모양.
# 모양 확인용(세로 축척은 실제와 다르고, 그림용 수치는 실제 p와 다름). 그림에는 O, x, y만 적는다. 눈금·교점 좌표·식은 적지 않는다.
# 출력: parts/fig_9.svg (+ 회차 폴더 fig_9.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_9.svg')
P, S = 3.0, 0.25                      # 그림용 수치: 곡선과 직선을 같은 배율로 눌러 교점의 x좌표(1, P)는 그대로 둔다
F = lambda x: S * x**3 * (P - x)       # 곡선
L = lambda x: S * (P - x)              # 직선
fig, ax = K.new((-0.8, 3.6), (-0.9, 2.5), size=(2.6, 2.0), dx=0.05, dy=0.06, origin=False)
K.label(ax, -0.06, -0.08, 'O', 'right', 'top')
K.shade(ax, L, 0, 1, g=F)
K.curve(ax, F, -0.45, 3.22)
K.curve(ax, L, -0.6, 3.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_9.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
