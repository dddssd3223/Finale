# 32회 서답형1 그림 (D28 원문 그림과 같은 모양을 figkit으로 새로 그림): 함수 y=f'(x)의 그래프
# 왼쪽 반직선과 오른쪽 반직선은 본문 단서의 식 그대로, 가운데는 매끄러운 곡선(모양 확인용)
# 눈금: x축 -2, 1, 3, y축 -2(점선). 오른쪽 반직선이 x축과 만나는 곳은 적지 않는다(본문 식으로 정해짐).
# 출력: parts/fig_S1.svg (+ 회차 폴더 fig_S1.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_S1.svg')
fig, ax = K.new((-4.4, 5.9), (-2.9, 3.1), size=(2.7, 1.7), dx=0.1, dy=0.1)
mid = lambda x: (x + 2) * (x - 1) * (7 * x - 31) / 50
K.line(ax, [-4.3, -2], [2.3, 0], lw=K.LW)
K.curve(ax, mid, -2, 3)
K.line(ax, [3, 5.3], [-2, 2.6], lw=K.LW)
K.dash(ax, [3, 3], [0, -2])
K.dash(ax, [0, 3], [-2, -2])
K.label(ax, -2.25, -0.15, '-2', 'center', 'top', size=9)
K.label(ax, 0.95, -0.15, '1', 'right', 'top', size=9)
K.label(ax, 3, 0.15, '3', 'center', 'bottom', size=9)
K.label(ax, -0.15, -2, '-2', 'right', 'center', size=9)
K.label(ax, 4.6, 2.75, "y=f'(x)", 'right', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_S1.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
