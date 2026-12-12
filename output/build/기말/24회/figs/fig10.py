# 24회 10번 그림 (J65 변형, 재출제판): y축에서 이어진 두 조각의 위로 볼록한 곡선 y=f(x)와 원점을 지나는 기울기가 음수인 직선,
# 곡선과 직선이 만나는 두 점 P(왼쪽), Q(오른쪽), 오른쪽의 세로 직선과 그 직선이 만나는 점 R,
# 곡선과 선분 PQ로 둘러싸인 부분 A, 곡선과 세로 직선 및 선분 QR로 둘러싸인 부분 B를 회색으로 칠한 모양.
# 모양 확인용. 가로·세로 축척을 맞추지 않았다(직선의 기울기, 교점의 위치, A와 B의 크기 비율이 실제와 다름).
# 그림에는 O, x, y, P, Q, R, A, B, y=f(x)만 적는다. 교점 좌표·눈금·직선의 식은 적지 않는다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
H, C, V, M = 1.75, 0.2, 1.1, -0.27         # 그림용 수치(모양만): 직선 위로 솟은 높이·폭·꼭짓점 위치, 직선의 기울기
QD, XR = V + (H / C) ** 0.5, 5.8           # 그림 속 Q, R의 가로 위치(실제 값 아님)
L = lambda x: M * x
F = lambda x: L(x) + H - C * (abs(x) - V) ** 2
fig, ax = K.new((-5.6, 6.8), (-4.7, 3.4), size=(2.9, 2.3), dx=0.05, dy=0.06, origin=False)
K.label(ax, -0.1, -0.12, 'O', 'right', 'top')
K.shade(ax, F, -QD, QD, g=L)
K.shade(ax, L, QD, XR, g=F)
K.curve(ax, F, -QD - 0.5, XR + 0.18)
K.line(ax, [-5.3, 6.5], [L(-5.3), L(6.5)])
K.line(ax, [XR, XR], [F(XR) - 0.3, 0.6])
K.label(ax, -QD - 0.05, L(-QD) + 0.2, 'P', 'right', 'bottom')
K.label(ax, QD + 0.12, L(QD) + 0.12, 'Q', 'left', 'bottom')
K.label(ax, XR + 0.12, L(XR) + 0.1, 'R', 'left', 'bottom')
K.label(ax, -1.7, 1.25, 'A', 'center', 'center', size=9)
K.label(ax, XR - 0.5, -2.45, 'B', 'center', 'center', size=9)
K.label(ax, 1.75, 2.0, 'y=f(x)', 'left', 'center', size=8.5)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
