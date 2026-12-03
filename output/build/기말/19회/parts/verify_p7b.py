# -*- coding: utf-8 -*-
# 19회 서답형2 (J58 학교식_예상 2, 답만 3단계) 검증 1판 · author='claude'
import sympy as sp, os, sys, re
x, s, c2, c1, c0 = sp.symbols('x s c2 c1 c0', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F


def config(f, p):
    """곡선 y=f(x)와 선분 OP(P(p, f(p)))의 배치를 직접 계산.
    돌려주는 값: None(P가 아닌 교점이 하나가 아니어서 Q가 정해지지 않음) 또는 (q, A, B, 직선 기울기)"""
    m = f.subs(x, p) / p
    g = sp.expand(f - m * x)
    rs = sorted(set(sp.real_roots(sp.Poly(g, x))))
    on = [r for r in rs if 0 <= r < p]
    if len(on) != 1 or on[0] == 0: return None
    q = on[0]
    A = abs(sp.integrate(g, (x, 0, q))); B = abs(sp.integrate(g, (x, q, p)))
    return q, A, B, m


def parse(sv):
    m = re.search(r'\\\((.*?)\\\)', sv).group(1)
    m2 = re.fullmatch(r'(-?)\\d?frac\{(\d+)\}\{?(\d+)\}?', m)
    return (-1 if m2[1] else 1) * R(int(m2[2]), int(m2[3])) if m2 else sp.Integer(m)


# ---- 본문 수치가 파일과 같은지
txt = S2['body'] + ''.join(w for _, w in S2.get('cond', []) or []) + S2.get('after', '') + ''.join(t for t, _ in S2['subs'])
assert '최고차항의 계수가 \\(1\\)인 삼차함수' in S2['body'] and r"f(0)=12,\quad f(4)=0" in S2['body']
assert r"\mathrm{P}(3,\ f(3))" in S2['body'] and r"B-A=\dfrac94" in S2['body'] and 'fig_S2.svg' in S2['body']
assert r"f(3)" in S2['subs'][0][0] and 'Q' in S2['subs'][1][0] and r"\(y\)좌표" in S2['subs'][1][0] and r"\(B\)" in S2['subs'][2][0]
assert os.path.exists(os.path.join(HERE, 'fig_S2.svg')) and os.path.exists(os.path.join(HERE, '..', 'fig_S2.svg'))

# ---- 정석: f=(x-4)(x^2+sx-3) (f(0)=12, f(4)=0, 최고차항 1을 모두 담은 일반형), 미지수 s 전수
P0 = 3; D0 = R(9, 4)
f = sp.expand((x - 4) * (x ** 2 + s * x - 3))
assert f.subs(x, 0) == 12 and f.subs(x, 4) == 0 and sp.LC(sp.Poly(f, x)) == 1
gen = sp.Poly(x ** 3 + c2 * x ** 2 + c1 * x + c0, x)   # 일반형에서 두 조건이 남기는 자유도는 1
sg = sp.solve([gen.as_expr().subs(x, 0) - 12, gen.as_expr().subs(x, 4)], [c0, c1], dict=True)[0]
assert sp.expand(gen.as_expr().subs(sg) - f.subs(s, c2 + 4)) == 0
# f(x)-(f(3)/3)x=(x-3)(x^2+ux-4): 상수항이 음수라 양의 근이 하나뿐이고 f(0)>0이라 배치는 한 가지(곡선이 먼저 위)
m = f.subs(x, P0) / P0
quo, rem = sp.div(sp.Poly(sp.expand(f - m * x), x), sp.Poly(x - P0, x))
assert rem.as_expr() == 0 and quo.as_expr().subs(x, 0) == -4
# 따라서 Q가 있으면 B-A=∫_0^3 (직선-f)dx 이고 s의 일차식
diff = sp.expand(sp.integrate(m * x - f, (x, 0, P0)))
assert sp.expand(diff - (R(9, 2) * s - R(63, 4))) == 0
assert sp.expand(sp.integrate(f, (x, 0, P0)) - (R(27, 4) - 9 * s)) == 0 and sp.expand(f.subs(x, P0) - (-6 - 3 * s)) == 0
sv = sp.solve(sp.Eq(diff, D0), s); assert sv == [4]
f0 = sp.expand(f.subs(s, 4)); assert sp.expand(f0 - (x ** 3 - 19 * x + 12)) == 0
cf = config(f0, P0); assert cf is not None
q, A, B, m0 = cf
assert (q, A, B, m0) == (1, R(23, 4), 8, -6) and B - A == D0
assert sp.factor(f0 + 6 * x) == (x - 3) * (x - 1) * (x + 4)
assert all((f0 + 6 * x).subs(x, R(t, 20)) > 0 for t in range(0, 20)) and all((f0 + 6 * x).subs(x, R(t, 20)) < 0 for t in range(21, 60))
# s를 촘촘히 훑어 직접 넓이를 재도(배치를 가정하지 않고) B-A=9/4인 것은 s=4뿐임을 확인
hits = []
for t in range(-400, 401):
    sv_ = R(t, 20); cfg = config(f.subs(s, sv_), P0)
    if cfg is None: continue
    assert abs(sp.N(cfg[2] - cfg[1] - diff.subs(s, sv_), 30)) < 1e-20   # Q가 있으면 언제나 같은 배치
    if diff.subs(s, sv_) == D0: hits.append(sv_)
assert hits == [4]
A1 = f0.subs(x, P0); A2 = m0 * q; A3 = B
got = [parse(t) for t in S2['ans']]
assert got == [A1, A2, A3] == [-18, -6, 8], (got, A1, A2, A3)
print('S2 답 확인(파일의 ans와 계산값 일치), 함수 하나로 정해짐')
# 풀이 중간식
assert sp.expand(f - (x ** 3 + (s - 4) * x ** 2 - (4 * s + 3) * x + 12)) == 0
assert R(81, 4) + 9 * (s - 4) - R(9, 2) * (4 * s + 3) + 36 == R(27, 4) - 9 * s
assert sp.integrate(x ** 3 - 13 * x + 12, (x, 0, 1)) == R(1, 4) - R(13, 2) + 12 == R(23, 4)
assert sp.integrate(-6 * x - f0, (x, 1, 3)) == 8
# 답이 서로 다르고 본문에 나온 수(1, 0, 12, 4, 3, 9/4)와 다름. 서답형1(p7.py)이 있으면 그 답과도 다름
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not (ANS & {1, 0, 12, 4, 3, R(9, 4)})
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = {sp.Rational(v) for t in _p7['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((.*?)\\\)', t) for v in re.findall(r'-?\d+', mm)}
    assert not (ANS & S1nums), ('서답형1 답과 겹침', ANS & S1nums)
    print('서답형1 답과 겹치지 않음', sorted(S1nums))
else:
    print('서답형1(p7.py) 없음: 답 겹침은 나중에 다시 확인')
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [4, 3, 3] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for t, _ in S2['subs']: assert '합' not in t and '개수' not in t and '모든' not in t
# 본문 점검
assert txt.count('다음') <= 1 and '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div style' not in txt and txt.count('<div') == 1 and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근', '접선'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
for t, _ in S2['subs']: assert not re.search(r'[<>]', t)

# ---- wrong에 적은 값
W = S2['wrong']
s_rev = sp.solve(sp.Eq(-diff, D0), s); assert s_rev == [3] and f.subs({s: 3, x: P0}) == -15          # 차를 거꾸로
s_tri = sp.solve(sp.Eq(-sp.integrate(f, (x, 0, P0)), D0), s); assert s_tri == [1] and f.subs({s: 1, x: P0}) == -9   # 삼각형 빼먹음
assert (-6) * (-4) == 24 and A == R(23, 4) and A - D0 == R(7, 2)
for wv in (r'\(-15\)', r'\(-9\)', r'\(24\)', r'\(1\)', r'\(\dfrac{23}4\)', r'\(\dfrac72\)'): assert wv in W, wv
assert not ({-15, -9} & {A1}) and not ({24, 1} & {A2}) and not ({R(23, 4), R(7, 2)} & {A3})
print('실수 경로 값이 모두 정답과 다름')

# ---- 원문 J58 직접 풀이: 45/4 (⑤)
k = sp.symbols('k', real=True)
fo = (x - 1) * (x - 2) * (x - k)
ko = sp.solve(sp.diff(fo, x).subs(x, 0) + 7, k); assert ko == [-3]
fo = sp.expand(fo.subs(k, -3)); co = config(fo, 3)
assert co[2] - co[1] == R(45, 4) and sp.integrate(4 * x - fo, (x, 0, 3)) == R(45, 4)
assert F.I['J58'][2] == '⑤' and F.I['J58'][1][4] == r'\dfrac{45}4'
print('원문 J58 답 45/4(⑤) 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
# B-A=9/4: 빼면 s가 남음
assert config(f.subs(s, 2), P0) is not None and f.subs({s: 2, x: P0}) != A1
abl('B-A=9/4', '필요(빼면 s가 정해지지 않음. 예: s=2도 Q가 있고 f(3)=-12)')
# 값 9/4를 바꾸면 답이 바뀜
abl('B-A의 값 9/4', f"필요(27/4이면 s={sp.solve(sp.Eq(diff, R(27, 4)), s)[0]})")
# f(4)=0: 빼면 f=x^3+c2x^2+c1x+12에서 B-A가 c2만 정하고(c1은 사라짐) f(3)이 정해지지 않음
fg = x ** 3 + c2 * x ** 2 + c1 * x + 12
dg = sp.expand(sp.integrate(fg.subs(x, 3) / 3 * x - fg, (x, 0, 3)))
assert c1 not in dg.free_symbols and sp.solve(sp.Eq(dg, D0), c2) == [0]
h = fg.subs({c2: 0, c1: -10}); ch = config(h, 3)
assert ch is not None and ch[2] - ch[1] == D0 and h.subs(x, 3) == 9 and h.subs(x, 0) == 12
abl('f(4)=0', '필요(빼면 일차항의 계수가 남음. 예: x^3-10x+12도 f(0)=12, B-A=9/4이고 f(3)=9)')
# f(0)=12: 빼면 f=(x-4)(x^2+ux+v)에서 미지수 둘
u, v = sp.symbols('u v', real=True)
fh = sp.expand((x - 4) * (x ** 2 + u * x + v))
dh = sp.expand(sp.integrate(fh.subs(x, 3) / 3 * x - fh, (x, 0, 3)))
alt = sp.solve(sp.Eq(dh, D0), u)[0].subs(v, -2); h2 = fh.subs({u: alt, v: -2}); c2_ = config(h2, 3)
assert c2_ is not None and c2_[2] - c2_[1] == D0 and h2.subs(x, 3) != A1 and h2.subs(x, 0) == 8
abl('f(0)=12', f'필요(빼면 미지수 둘. 예: f(0)=8인 (x-4)(x^2+{alt}x-2)도 B-A=9/4이고 f(3)={h2.subs(x, 3)})')
# 최고차항의 계수 1: 빼면 f=a(x-4)(x^2+sx-3/a) 꼴로 미지수 둘
a_ = 2; fa = sp.expand((x - 4) * (a_ * x ** 2 + s * x - 3))
da = sp.expand(sp.integrate(fa.subs(x, 3) / 3 * x - fa, (x, 0, 3)))
sa = sp.solve(sp.Eq(da, D0), s)[0]; h3 = fa.subs(s, sa); c3 = config(h3, 3)
assert c3 is not None and c3[2] - c3[1] == D0 and h3.subs(x, 3) != A1
abl('최고차항의 계수 1', f'필요(빼면 최고차항의 계수 2인 함수도 조건을 만족시켜 f(3)={h3.subs(x, 3)})')
abl('P의 x좌표 3', '필요(선분의 끝이 바뀌면 직선·넓이가 모두 바뀜)')
abl("(2)의 'Q의 y좌표'", '필요(x^3-13x+12=0의 근 가운데 선분 위의 것은 x=1 하나)')
print('ALL OK')
