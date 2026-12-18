# 35회 10번 그림 (원문 J15 그림 구도 유지): 정사각형 OABC(한 변 9), 직선 y=ax, 곡선 y=(1/a)x^2 (a>9)
# 모양 확인용(a=10으로 그림). 직선은 선분 BC와, 곡선은 선분 AB와 만난다.
# 그림에는 O, x, y, A, B, C, S1, S2, S3, 두 그래프의 식만 적는다(교점 좌표·넓이 값 없음). S1은 좁아서 이름을 밖에 두고 가는 선으로 잇는다.
# 출력: parts/fig_10.svg (+ 회차 폴더 fig_10.svg 사본)
import os, sys, shutil
os.environ.setdefault('FIGKIT_FONTS', '/home/user/Finale/output/build/기말/fonts/')
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_10.svg')
a = 10.0
L = lambda x: a * x
P = lambda x: x**2 / a
fig, ax = K.new((-2.6, 12.9), (-1.35, 12.0), size=(2.2, 1.95), dx=0.1, dy=0.1)
K.line(ax, [0, 9, 9], [9, 9, 0], lw=K.LW)          # 선분 CB, BA
K.curve(ax, L, 0, 10.4 / a)                         # 직선 y=ax (선분 BC 위로 조금)
K.curve(ax, P, 0, 9.42)                             # 곡선 y=x^2/a (선분 AB 밖으로 조금)
K.label(ax, 9.1, -0.27, 'A', 'left', 'top', size=10)
K.label(ax, 9.0, 9.2, 'B', 'center', 'bottom', size=10)
K.label(ax, -0.25, 9.0, 'C', 'right', 'center', size=10)
K.line(ax, [-0.7, 0.3], [6.6, 7.6], lw=0.45)       # S1 이름을 잇는 선
K.sub(ax, -0.8, 6.3, 'S', '1', 'right', 'center', size=9)
K.sub(ax, 7.3, 2.0, 'S', '2', size=9)
K.sub(ax, 4.4, 5.3, 'S', '3', size=9)
K.label(ax, 1.3, 10.9, 'y=ax', 'left', 'center', size=9)
K.rich(ax, 9.7, 8.3, [('y=', 0), (('1', 'a'), 'f'), ('x', 0), ('2', 1)], 'left', 'center', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_10.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
