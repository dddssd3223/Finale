# 28회 17번 그림 (J48 변형, parts p5): 최고차항의 계수가 양수인 삼차함수 곡선과 x축·y축으로 둘러싸인 부분(S1),
# 곡선과 x축으로 둘러싸인 두 부분(왼쪽 S2, 오른쪽 S3)을 회색으로 칠한 모양.
# 모양 확인용(가로·세로 축척은 실제와 다르다). 그림용 영점 간격은 실제 비율과 '간격이 모두 같다'는 비율의 중간에 둔다(중립).
# 그림에는 O, x, y, S1, S2, S3만 적는다. 눈금·교점 좌표·식은 적지 않는다.
# 출력: parts/fig_17.svg (+ 회차 폴더 fig_17.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_17.svg')
D, RR, S = 1.3, 0.55, 0.55            # 그림용 반폭, (y축 조각 폭)/(반폭) 비, 세로 배율
M = D * (1 + RR)                       # 그림용 가운데 근
F = lambda x: S * ((x - M)**3 - D**2 * (x - M))
fig, ax = K.new((-0.45, 3.9), (-3.0, 1.05), size=(2.6, 2.0), dx=0.05, dy=0.06, origin=False)
K.label(ax, -0.06, -0.08, 'O', 'right', 'top')
K.shade(ax, F, 0, M - D)
K.shade(ax, F, M - D, M)
K.shade(ax, F, M, M + D)
K.curve(ax, F, -0.07, 3.72)
K.sub(ax, 0.22, -0.5, 'S', '1', size=9)
K.sub(ax, M - D * 0.55, 0.22, 'S', '2', size=9)
K.sub(ax, M + D * 0.55, -0.22, 'S', '3', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_17.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
