# 23회 13번 그림 (J45 변형, 재출제판): y축에 대하여 대칭인 곡선 y=f(x)가 x축과 양쪽 두 점씩에서 만나고,
# 곡선과 x축으로 둘러싸인 부분(세 조각)을 회색으로 칠한 모양.
# 모양 확인용. 가운데 조각과 양옆 조각의 넓이 비율은 조건 값(1:9)에 가깝게(1:5.4) 맞췄다(2026-12-10 측정 지적). 교점 좌표·눈금은 적지 않는다.
# 그림에는 O, x, y, 곡선 이름 y=f(x)만 적는다.
# 출력: parts/fig_13.svg (+ 회차 폴더 fig_13.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_13.svg')
KD = 2.1e-4                       # 그림용 배율: 가운데 넓이 : 한쪽 넓이 ≈ 1 : 5.4 (조건은 1 : 9, 가운데가 보이게 완화)
F = lambda x: KD * (9 - x**2) * (25 - x**2) * (x**4 + x**2 + 4)
fig, ax = K.new((-7.0, 7.6), (-5.8, 5.4), size=(2.8, 2.2), dx=0.05, dy=0.05, origin=False)
K.label(ax, -0.3, -0.35, 'O', 'right', 'top')
for a_, b_ in ((-5, -3), (-3, 3), (3, 5)):
    K.shade(ax, F, a_, b_)
K.curve(ax, F, -5.15, 5.15)
K.label(ax, 5.3, 4.2, 'y=f(x)', 'left', 'center', size=8.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_13.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
