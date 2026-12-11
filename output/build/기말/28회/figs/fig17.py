# 28회 17번 그림 (J48 변형, parts p5): 최고차항의 계수가 양수인 삼차함수 곡선과 x축·y축으로 둘러싸인 부분(S1),
# 곡선과 x축으로 둘러싸인 두 부분 중 왼쪽 부분(S2)을 회색으로 칠한 모양.
# 모양 확인용(가로·세로 축척은 실제와 다르고, 그림용 영점은 실제 값과 무관). 그림에는 O, x, y, S1, S2만 적는다. 눈금·교점 좌표·식은 적지 않는다.
# 출력: parts/fig_17.svg (+ 회차 폴더 fig_17.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_17.svg')
R1, R2, R3, S = 0.75, 2.25, 3.5, 0.52          # 그림용 영점(간격을 일부러 고르지 않게)과 세로 배율
F = lambda x: S * (x - R1) * (x - R2) * (x - R3)
fig, ax = K.new((-0.5, 4.2), (-3.4, 1.9), size=(2.6, 2.0), dx=0.05, dy=0.06, origin=False)
K.label(ax, -0.06, -0.08, 'O', 'right', 'top')
K.shade(ax, F, 0, R1)
K.shade(ax, F, R1, R2)
K.curve(ax, F, -0.08, 3.95)
K.sub(ax, 0.3, -0.62, 'S', '1', size=9)
K.sub(ax, 1.45, 0.3, 'S', '2', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_17.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
