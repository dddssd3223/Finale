# 29회 11번 그림 (M35 변형, DB 그림_버전 '적합'): 곡선 y=f(x)=x^3-9x^2+15x의 개형.
# 모양 확인용(세로 축척은 실제와 다름). 그림에는 O, x, y와 곡선의 식만 적는다. 눈금·극값·교점 좌표는 적지 않는다.
# 출력: parts/fig_11.svg (+ 회차 폴더 fig_11.svg 사본)
import os, sys, shutil
import numpy as np
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_11.svg')
S = 0.08                                  # 세로 축척
C = lambda x: S * (x**3 - 9 * x**2 + 15 * x)
fig, ax = K.new((-1.0, 8.6), (-2.4, 1.6), size=(2.9, 1.9), dx=0.3, dy=0.25, origin=False)
K.label(ax, -0.12, 0.06, 'O', 'right', 'bottom', size=10)
K.curve(ax, C, -0.35, 7.75)
K.label(ax, 7.85, 1.45, 'y=f(x)', 'left', 'center', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_11.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
