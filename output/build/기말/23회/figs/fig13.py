# 23회 13번 그림 (J45 변형, 새로 그림): 원점에 대하여 대칭인 곡선 y=f(x)와 직선 y=2x가
# 원점과 양쪽 두 점씩에서 만나고, 둘러싸인 부분(네 조각)을 회색으로 칠한 모양.
# 모양 확인용. 축척은 맞추지 않았고(조각 넓이 비율이 실제와 다름) 교점 좌표·눈금은 적지 않는다.
# 그림에는 O, x, y, 곡선 이름 y=f(x), 직선 이름 y=2x만 적는다.
# 출력: parts/fig_13.svg (+ 회차 폴더 fig_13.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_13.svg')
KD = 0.0045                       # 그림용 배율(모양만)
L = lambda x: 2 * x
F = lambda x: 2 * x - KD * x * (x**2 - 25) * (x**2 - 49)
fig, ax = K.new((-8.6, 11.0), (-19.0, 20.5), size=(2.8, 2.5), dx=0.05, dy=0.05, origin=False)
K.label(ax, -0.3, -1.0, 'O', 'right', 'top')
for a_, b_ in ((-7, -5), (-5, 0), (0, 5), (5, 7)):
    K.shade(ax, F, a_, b_, g=L)
K.curve(ax, F, -7.75, 7.75)
K.curve(ax, L, -8.2, 8.4)
K.label(ax, 7.9, 4.6, 'y=f(x)', 'left', 'center', size=8.5)
K.label(ax, 8.6, 17.2, 'y=2x', 'left', 'center', size=8.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_13.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
