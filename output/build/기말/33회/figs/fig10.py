# 33회 10번 그림 (원문 I24 그림 구도 유지): 도함수 y=f'(x)의 그래프(아래로 볼록한 포물선), x축과 만나는 두 점의 x좌표 1, 3
# 모양 확인용. 그림에는 O, x, y, 1, 3, y=f'(x)만 적는다. 꼭짓점의 높이·적분값은 적지 않는다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg 사본)
import os, sys, shutil
import numpy as np
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
FP = lambda x: 1.1 * (x - 1) * (x - 3)
fig, ax = K.new((-0.9, 6.0), (-2.0, 5.6), size=(2.5, 2.3), dx=0.12, dy=0.12)
K.curve(ax, FP, -0.3, 4.3, n=600)
K.label(ax, 0.88, -0.28, '1', 'right', 'top', size=10)
K.label(ax, 3.12, -0.28, '3', 'left', 'top', size=10)
K.label(ax, 4.3, 3.6, "y=f'(x)", 'left', 'center', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
