# 37회 12번 그림 (원문 J64 그림 구도 유지 — 영역 셋 A, B, C): 위로 볼록한 곡선 y=f(x)=-2x^2+13x-12, x축에 평행한 직선 y=3, 직선 x=k
# 영역 A(y축 쪽), B(곡선과 직선 사이), C(직선 x=k 쪽)를 회색으로 칠하고 글자 A, B, C를 둔다.
# 모양 확인용: 그림에는 O, x, y, k, A, B, C, y=3, y=f(x)만 적는다(교점 좌표·k의 값 없음). 직선 x=k는 실제 답과 다른 자리에 그렸다.
# 출력: parts/fig_12.svg (+ 회차 폴더 fig_12.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_12.svg')
F = lambda x: -2 * x**2 + 13 * x - 12
C = 3.0
CL = lambda x: 0 * x + C
r1, r2, kk = 1.5, 5.0, 5.75
fig, ax = K.new((-0.9, 7.4), (-14.5, 11.5), size=(2.6, 2.5), dx=0.1, dy=0.1)
K.shade(ax, F, 0, r1, CL)
K.shade(ax, F, r1, r2, CL)
K.shade(ax, F, r2, kk, CL)
K.curve(ax, F, -0.08, 6.42, n=600)
K.line(ax, [-0.7, 7.0], [C, C])
K.line(ax, [kk, kk], [-7.0, 6.5])
K.label(ax, kk + 0.1, -0.5, 'k', 'left', 'top', size=10)
K.label(ax, 7.05, C + 0.5, 'y=3', 'right', 'bottom', size=9)
K.label(ax, 4.3, 10.2, 'y=f(x)', 'left', 'center', size=9)
K.rich(ax, 0.5, -2.6, [('A', 0)], 'center', 'center', size=10)
K.rich(ax, 3.25, 6.0, [('B', 0)], 'center', 'center', size=10)
K.rich(ax, 5.5, 1.3, [('C', 0)], 'center', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_12.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
