# 16회 서답형1 그림 (원문 J15 그림을 새로 그림): 정사각형 OABC(한 변 4), 직선 y=ax, 곡선 y=(1/a)x^2 (a>4)
# 모양 확인용: a=5로 그린다(정답 a의 값과 다름). 직선은 선분 BC와, 곡선은 선분 AB와 만난다.
# 교점 좌표·넓이 값은 그림에 두지 않는다(수치는 본문 문장에 있음). 세 부분에 S1, S2, S3 이름만 둔다.
# 출력: parts/fig_S1.svg (+ 회차 폴더 fig_S1.svg는 같은 파일을 복사)
import os, sys, shutil
sys.path.insert(0, '/home/user/Finale/output/build/기말/지침'); import figkit as K
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'parts', 'fig_S1.svg')
a = 5.0
L = lambda x: a * x
P = lambda x: x**2 / a
fig, ax = K.new((-0.7, 5.0), (-0.6, 5.0), size=(1.9, 1.9), dx=0.1, dy=0.1)
K.line(ax, [0, 4, 4], [4, 4, 0], lw=K.LW)          # 선분 AB, BC
K.curve(ax, L, 0, 4.4 / a)                                # 직선 y=ax (BC 위로 조금)
K.curve(ax, P, 0, 4.35)                                   # 곡선 y=x^2/a (AB 밖으로 조금)
K.label(ax, 4.06, -0.12, 'A', 'left', 'top', size=10)
K.label(ax, 4.06, 4.06, 'B', 'left', 'bottom', size=10)
K.label(ax, -0.1, 4.0, 'C', 'right', 'center', size=10)
K.sub(ax, 0.36, 3.3, 'S', '1', size=9)
K.sub(ax, 3.2, 0.95, 'S', '2', size=9)
K.sub(ax, 2.35, 2.6, 'S', '3', size=9)
K.save(fig, out)
if len(sys.argv) <= 1:
    shutil.copyfile(out, os.path.join(HERE, '..', 'fig_S1.svg'))
if len(sys.argv) > 2: fig.savefig(sys.argv[2], dpi=200)
