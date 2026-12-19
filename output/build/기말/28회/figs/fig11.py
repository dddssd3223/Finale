# 28회 11번 그림 (J57 변형): 곡선 y=-x^2+7x와 직선 y=ax로 둘러싸인 부분.
# 모양 확인용(세로 축척은 실제와 다름). 그림에는 O, x, y와 곡선·직선의 식만 적는다. 눈금·교점 좌표·상수 a의 값은 적지 않는다.
# 출력: parts/fig_11.svg (+ 회차 폴더 fig_11.svg 사본)
import os, sys, shutil
import numpy as np
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_11.svg')
S, A = 0.2, 2.6                        # 세로 축척, 그림용 직선 기울기(모양만)
C = lambda x: S * (-x**2 + 7 * x)
Ln = lambda x: S * A * x
fig, ax = K.new((-1.0, 9.6), (-1.0, 3.3), size=(2.9, 1.9), dx=0.3, dy=0.25, origin=False)
K.label(ax, -0.12, 0.08, 'O', 'right', 'bottom', size=10)
xs = np.linspace(0, 7 - A, 200)
ax.fill_between(xs, Ln(xs), C(xs), color='0.85', lw=0)
K.curve(ax, C, -0.4, 7.35)
K.curve(ax, Ln, -0.4, 5.6)
K.rich(ax, 6.75, 1.0, [('y=-x', 0), ('2', 1), ('+7x', 0)], ha='left', size=9)
K.label(ax, 5.7, 3.0, 'y=ax', 'left', 'center', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_11.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
