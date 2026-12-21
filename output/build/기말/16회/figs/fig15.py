# 16회 15번 그림 (J63 원문에는 그림이 없어 새로 그림): 두 곡선 y=f(x), y=g(x)와 두 직선 x=0, x=t로 둘러싸인 S(t)의 영역(회색)
# 모양 확인용: f(x)=(5/2)x^2-11x+19, g(x)=-(1/2)x^2+x+2 (f-g=3(x-2)^2+5, f(2)=g(2)+5와 맞음)
# 두 곡선 각각의 축은 x=2가 아니게 골라 차함수의 대칭축(풀이의 열쇠)을 그림에서 읽을 수 없게 했다.
# 구간 [-k, k+4]·수치·대칭축은 그리지 않는다(수치는 본문 문장에 있음).
# 출력: parts/fig_15.svg (+ 회차 폴더 fig_15.svg는 같은 파일을 복사)
import os, sys, shutil
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_15.svg')
F = lambda x: 2.5 * x**2 - 11 * x + 19
G = lambda x: -0.5 * x**2 + x + 2
T = 3.0
fig, ax = K.new((-1.2, 5.6), (-4.6, 22.5), size=(2.4, 2.5), dx=0.1, dy=0.1)
K.shade(ax, F, 0, T, G)
K.curve(ax, F, -0.5, 4.6)
K.curve(ax, G, -1.0, 4.4)
K.line(ax, [T, T], [G(T), F(T)])
K.label(ax, T, -0.6, 't', 'center', 'top', size=10)
K.rich(ax, 1.5, 6.0, [('S', 0), ('(t)', 0)], 'center', 'center', size=9)
K.rich(ax, 4.75, 21.5, [('y=f(x)', 0)], 'left', 'center', size=8)
K.rich(ax, 4.45, -4.0, [('y=g(x)', 0)], 'left', 'center', size=8)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_15.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
