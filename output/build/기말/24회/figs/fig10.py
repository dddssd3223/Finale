# 24회 10번 그림 (J65 변형, 새로 그림): x<0 조각과 x>=0 조각이 y축에서 이어진 위로 볼록한 곡선 y=f(x),
# x축과 만나는 두 점 P(왼쪽), Q(오른쪽), 오른쪽의 세로 직선과 x축이 만나는 점 R,
# 곡선과 선분 PQ로 둘러싸인 부분 A, 곡선과 세로 직선 및 선분 QR로 둘러싸인 부분 B를 회색으로 칠한 모양.
# 모양 확인용. 가로·세로 축척을 맞추지 않았다(두 조각의 가로 폭 비율, A와 B의 크기 비율이 실제와 다름).
# 그림에는 O, x, y, P, Q, R, A, B, y=f(x)만 적는다. 교점 좌표·눈금·직선의 식은 적지 않는다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
H, C, V, S = 2.25, 0.25, 1.5, 1.6          # 그림용 오른쪽 조각 꼭대기 높이·폭·꼭짓점 위치, 왼쪽 늘임 배율(모양만)
QD, XR = V + (H / C) ** 0.5, 5.6           # 그림 속 Q, R의 위치(실제 값 아님)
right = lambda x: H - C * (x - V) ** 2
left = lambda x: right(-x / S)
F = lambda x: (x < 0) * left(x) + (x >= 0) * right(x)
PD = -S * QD
fig, ax = K.new((PD - 0.9, XR + 0.9), (-2.5, 3.0), size=(2.9, 2.1), dx=0.05, dy=0.06, origin=False)
K.label(ax, -0.1, -0.12, 'O', 'right', 'top')
K.shade(ax, F, PD, QD)
K.shade(ax, lambda x: 0 * x, QD, XR, g=right)
K.curve(ax, left, PD - 0.45, 0)
K.curve(ax, right, 0, XR + 0.25)
K.line(ax, [XR, XR], [right(XR) - 0.35, 0.9])
K.label(ax, PD - 0.08, 0.12, 'P', 'right', 'bottom')
K.label(ax, QD - 0.3, 0.1, 'Q', 'right', 'bottom')
K.label(ax, XR + 0.1, 0.12, 'R', 'left', 'bottom')
K.label(ax, -1.9, 0.75, 'A', 'center', 'center', size=9)
K.label(ax, (QD + XR) / 2 + 0.05, -0.55, 'B', 'center', 'center', size=9)
K.label(ax, 3.05, 1.95, 'y=f(x)', 'left', 'center', size=8.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
