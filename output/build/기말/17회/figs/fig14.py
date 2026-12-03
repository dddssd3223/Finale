# 17회 14번 그림 (D28 원문 그림을 figkit으로 새로 그림): 함수 y=f'(x)의 그래프
# 모양 확인용: x<=-1에서 f'(x)=-x-1, -1<x<2에서 f'(x)=-(x^2-1)/3 (모양만, 본문에 식 없음), x>=2에서 f'(x)=x-3
# 본문 단서와 같은 자리(-1, 1, 2, 3)만 눈금으로 적는다. 함숫값·넓이는 그리지 않는다.
# 출력: parts/fig_14.svg (+ 회차 폴더 fig_14.svg는 같은 파일을 복사)
import os, sys, shutil
_fd = '/tmp/claude-0/-home-user-Finale/12e2698e-3f00-52d2-bb21-f0ec4f5dc473/scratchpad/fonts/'
if 'FIGKIT_FONTS' not in os.environ and not os.path.exists(_fd):
    os.environ['FIGKIT_FONTS'] = '/home/user/Finale/template/fonts/'
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_14.svg')
L = lambda x: -x - 1
M = lambda x: -(x**2 - 1) / 3
R = lambda x: x - 3
fig, ax = K.new((-2.9, 4.9), (-1.55, 1.9), size=(2.6, 1.45), dx=0.1, dy=0.1)
K.curve(ax, L, -2.75, -1)
K.curve(ax, M, -1, 2)
K.curve(ax, R, 2, 4.6)
K.dash(ax, [2, 2], [0, -1])
K.label(ax, -1, 0.12, '-1', 'center', 'bottom', size=9)
K.label(ax, 1, 0.12, '1', 'center', 'bottom', size=9)
K.label(ax, 2, 0.12, '2', 'center', 'bottom', size=9)
K.label(ax, 3, -0.12, '3', 'center', 'top', size=9)
K.label(ax, -0.12, -0.12, 'O', 'right', 'top', size=9, roman=True)
K.label(ax, 4.0, 1.55, "y=f'(x)", 'center', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_14.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
