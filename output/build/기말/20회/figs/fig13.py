# 20회 13번 그림 (J1 결합 1, 새로 그림): 곡선 y=f(x)=2x(x-3)(x-9)/3 (x<t)와 점 (t, f(t))에서 기울기 -k로 내려가는 직선 (x>=t)
# 모양 확인용. 축척은 대략이고, t와 기울기는 임의로 잡은 한 경우(t≈1.6, 기울기 -6)다.
# 그림에는 O, t, y=g(x)만 적는다. 근(3, 9)·함숫값·k·넓이는 적지 않는다(풀이에 쓰는 값은 본문에, 눈금 없음).
# 영역(곡선·직선과 x축으로 둘러싸인 부분)을 회색으로 칠한다.
# 출력: parts/fig_13.svg (+ 회차 폴더 fig_13.svg는 같은 파일을 복사)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_13.svg')
F = lambda x: 2 * x * (x - 3) * (x - 9) / 3
T, KS = 1.6, 6.0
FT = F(T)
L = lambda x: -KS * (x - T) + FT
XE = T + FT / KS                       # 직선이 x축과 만나는 점(그림에 적지 않음)
fig, ax = K.new((-0.7, 4.6), (-5.2, 19.2), size=(2.5, 2.3), dx=0.1, dy=0.1)
K.shade(ax, F, 0, T)
K.shade(ax, L, T, XE)
K.curve(ax, F, -0.28, T)
K.curve(ax, L, T, XE + 0.55)
K.dash(ax, [T, T], [0, FT])
K.label(ax, T, -0.7, 't', 'center', 'top', size=10)
K.label(ax, 2.85, 6.0, 'y=g(x)', 'left', 'bottom', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_13.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
