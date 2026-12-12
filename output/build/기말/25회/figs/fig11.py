# 25회 11번 그림 (J20 변형): 원점에서 x축에 접하고 양수 쪽 두 점에서 x축과 만나는 사차함수 곡선,
# x축 위쪽 부분과 아래쪽 부분을 회색으로 칠한 모양. 모양 확인용(세로 축척은 실제와 다름).
# 그림에는 O, x, y만 적는다. 교점 좌표·눈금·식은 적지 않는다.
# 출력: parts/fig_11.svg (+ 회차 폴더 fig_11.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_11.svg')
P, Q, S = 3.0, 5.0, 0.11                    # 그림용 수치(모양만, 두 부분 넓이가 같게 보이도록)
F = lambda x: S * x**2 * (x - P) * (x - Q)
fig, ax = K.new((-1.5, 6.0), (-2.2, 1.7), size=(2.6, 2.0), dx=0.05, dy=0.06, origin=False)
K.label(ax, -0.08, -0.1, 'O', 'right', 'top')
K.shade(ax, F, 0, P)
K.shade(ax, F, P, Q)
K.curve(ax, F, -0.9, 5.32)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_11.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
