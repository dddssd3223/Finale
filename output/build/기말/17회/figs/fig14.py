# 17회 14번 그림 (D28 원문 그림을 figkit으로 새로 그림, 2판): 함수 y=f'(x)의 그래프
# 본문 단서의 식 그대로: x<=-1에서 -x-1, -1<x<=0에서 2x+2, 0<x<=1에서 -2x+2, 1<x<2에서 -x+1, x>=2에서 x-3 (꺾은선, 연속)
# 눈금: x축 -1, 1, 2, 3, y축 2(꼭짓점 (0, 2)), f'(2)=-1은 점선으로. 함숫값·넓이는 그리지 않는다.
# 출력: parts/fig_14.svg (+ 회차 폴더 fig_14.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_14.svg')
fig, ax = K.new((-2.9, 4.9), (-1.6, 2.9), size=(2.6, 1.6), dx=0.1, dy=0.1)
K.line(ax, [-2.6, -1, 0, 1, 2, 4.6], [1.6, 0, 2, 0, -1, 1.6], lw=K.LW)
K.dash(ax, [2, 2], [0, -1])
K.dash(ax, [0, 2], [-1, -1])
K.label(ax, -1, -0.12, '-1', 'center', 'top', size=9)
K.label(ax, 1, -0.12, '1', 'center', 'top', size=9)
K.label(ax, 2, 0.12, '2', 'center', 'bottom', size=9)
K.label(ax, 3, -0.12, '3', 'center', 'top', size=9)
K.label(ax, -0.12, 2, '2', 'right', 'center', size=9)
K.label(ax, -0.12, -1, '-1', 'right', 'center', size=9)
K.label(ax, -0.12, -0.12, 'O', 'right', 'top', size=9, roman=True)
K.label(ax, 4.3, 2.3, "y=f'(x)", 'right', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_14.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
