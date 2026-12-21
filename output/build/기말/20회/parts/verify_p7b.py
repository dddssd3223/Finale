# -*- coding: utf-8 -*-
# 20회 서답형2 (I67 학교식_예상 1, 답만 3단계) 검증 1판 · author='claude'
import sympy as sp, os, sys, re
x, t, k = sp.symbols('x t k', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지 (본문의 상수 a를 이 스크립트에서는 기호 k로 둔다)
cond = dict(S2['cond'])
txt = S2['body'] + ''.join(w for _, w in S2['cond']) + S2.get('after', '') + ''.join(q for q, _ in S2['subs'])
assert r"\int_1^x tf(t)\,dt+3\int_{-1}^x tg(t)\,dt=5x^4+8x^3+6x^2+a" in cond['가'] and cond['나'] == r"\(f(x)=xg'(x)\)"
assert '상수 \\(a\\)' in S2['body'] and '두 다항함수' in S2['body']
assert r"g(1)" in S2['subs'][0][0] and r"\int_0^3 f(x)\,dx" in S2['subs'][1][0] and r"\(a\)" in S2['subs'][2][0]
C, LO1, LO2, UP = 3, 1, -1, 3
P = 5 * x ** 4 + 8 * x ** 3 + 6 * x ** 2


def solve_all(c=C, lo1=LO1, lo2=LO2, Pp=P, rel=lambda g: x * sp.diff(g, x), deg=6):
    """g를 deg차 이하 일반 다항식으로 두고 (가)(나)를 항등식으로 전수 풀이. (해 목록, g 일반형, 계수 기호)"""
    cs = sp.symbols(f'c0:{deg + 1}', real=True)
    g = sum(cs[i] * x ** i for i in range(deg + 1)); f = sp.expand(rel(g))
    lhs = sp.integrate(t * f.subs(x, t), (t, lo1, x)) + c * sp.integrate(t * g.subs(x, t), (t, lo2, x))
    eqs = sp.Poly(sp.expand(lhs - Pp - k), x).all_coeffs()
    return sp.solve(eqs, list(cs) + [k], dict=True), g, cs


sol, g, cs = solve_all()
assert len(sol) == 1 and set(sol[0]) == set(cs) | {k}          # 6차 이하에서 g와 k가 하나로 정해짐(자유 계수 없음)
g0 = sp.expand(g.subs(sol[0])); f0 = sp.expand(x * sp.diff(g0, x)); k0 = sol[0][k]
assert g0 == 4 * x ** 2 + 6 * x + 4 and f0 == 8 * x ** 2 + 6 * x and k0 == -7
# 차수에 무관: x^n의 계수는 (n+3)배가 되므로 xg'+3g=20x^2+24x+12의 다항식 해는 하나
n = sp.symbols('n', nonnegative=True, integer=True)
assert sp.simplify((x * sp.diff(x ** n, x) + C * x ** n) / x ** n) == n + 3
lhs0 = sp.integrate(t * f0.subs(x, t), (t, LO1, x)) + C * sp.integrate(t * g0.subs(x, t), (t, LO2, x))
assert sp.expand(lhs0 - P - k0) == 0
A1 = g0.subs(x, 1); A2 = sp.integrate(f0, (x, 0, UP)); A3 = k0
got = [sp.Integer(re.search(r'\\\((-?\d+)\\\)', a).group(1)) for a in S2['ans']]
assert got == [A1, A2, A3] == [14, 99, -7], (got, A1, A2, A3)
print('S2 답 확인(파일의 ans와 계산값 일치), g·k 하나로 정해짐')
# 풀이 중간식
assert sp.expand(sp.diff(P, x) - (20 * x ** 3 + 24 * x ** 2 + 12 * x)) == 0
a, b, c = sp.symbols('a b c')
gq = a * x ** 2 + b * x + c
assert sp.expand(x * sp.diff(gq, x) + 3 * gq - (5 * a * x ** 2 + 4 * b * x + 3 * c)) == 0
assert sp.expand(sp.diff(x ** 3 * g0, x) - x ** 2 * (20 * x ** 2 + 24 * x + 12)) == 0      # fast의 {x^3 g}'
assert sp.integrate(8 * x ** 2, (x, 0, 3)) == 72 and sp.integrate(6 * x, (x, 0, 3)) == 27
i1 = sp.integrate(t * g0.subs(x, t), (t, -1, 1)); assert i1 == 4 and 3 * i1 == 12 and P.subs(x, 1) == 19 and 12 - 19 == k0
i2 = sp.integrate(t * f0.subs(x, t), (t, 1, -1)); assert i2 == -4 and P.subs(x, -1) == 3 and i2 - 3 == k0
# 답이 서로 다르고 본문에 나온 수와 다름. 서답형1(p7.py)이 있으면 그 답과도 다름
BODY = {1, -1, 3, 5, 8, 6, 4, 2, 0}
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not (ANS & BODY) and not ({abs(v) for v in ANS} & BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = {sp.Rational(v) for a_ in _p7['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((.*?)\\\)', a_) for v in re.findall(r'-?\d+', mm)}
    assert not (ANS & S1nums), ('서답형1 답과 겹침', ANS & S1nums)
    print('서답형1 답과 겹치지 않음', sorted(S1nums))
else:
    print('서답형1(p7.py) 없음: 답 겹침은 나중에 다시 확인')
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [4, 3, 3] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for q, _ in S2['subs']: assert '합' not in q and '개수' not in q and '모든' not in q
# 본문 점검
assert txt.count('다음') == 1 and '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div' not in txt and 'fig' not in txt and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근', '접선'): assert w not in txt, w
for fld in ('body', 'after', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
for q, _ in S2['subs']: assert not re.search(r'[<>]', q)

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
W = S2['wrong']
w1a = sp.expand(sp.integrate(sp.diff(P, x) / x, x) / x).subs(x, 1); assert w1a == R(92, 3)          # 계수 3을 놓쳐 (xg)'=f+g
w1b = (5 * x ** 2 + 8 * x + 6).subs(x, 1); assert w1b == 19                                        # 우변 계수를 그대로
w1c = (sp.expand(sp.diff(P, x) / x) / 3).subs(x, 1); assert w1c == R(56, 3)                         # 3g만 봄
w2a = sp.integrate(g0, (x, 0, UP)); assert w2a == 75                                               # 원문이 묻던 값
w2b = sp.integrate(sp.diff(g0, x), (x, 0, UP)); assert w2b == 54                                   # f=g'
w3a = -P.subs(x, 1); assert w3a == -19                                                             # 두 정적분 모두 0
w3b = i1 - P.subs(x, 1); assert w3b == -15                                                         # 계수 3 누락
w3c = -i2 - P.subs(x, -1); assert w3c == 1                                                         # 부호
# 원문 습관(계수 3을 끝까지 놓침)으로 (2)(3)까지 간 값도 정답과 다름
gh = sp.expand(sp.integrate(sp.diff(P, x) / x, x) / x); fh = sp.expand(x * sp.diff(gh, x))
h2 = sp.integrate(fh, (x, 0, UP)); h3 = sp.integrate(t * gh.subs(x, t), (t, -1, 1)) - P.subs(x, 1)
assert h2 != A2 and h3 != A3
assert A1 not in (w1a, w1b, w1c) and A2 not in (w2a, w2b, h2) and A3 not in (w3a, w3b, w3c, 0, h3)
for wv in (r'\(\dfrac{92}3\)', r'\(19\)', r'\(\dfrac{56}3\)', r'\(75\)', r'\(54\)', r'\(-19\)', r'\(-15\)', r'\(1\)', r'\(0\)'): assert wv in W, wv
print('실수 경로 값이 모두 정답과 다름:', [w1a, w1b, w1c], [w2a, w2b, h2], [w3a, w3b, w3c, h3])

# ---- 원문 I67 직접 풀이: 72 (①)
so, go, co = solve_all(c=1, Pp=3 * x ** 4 + 8 * x ** 3 - 3 * x ** 2)
assert len(so) == 1 and so[0][k] == 0                      # 원문은 상수항 0이 아래끝 1, -1과 맞음
gO = sp.expand(go.subs(so[0])); assert gO == 4 * x ** 2 + 12 * x - 6 and sp.integrate(gO, (x, 0, 3)) == 72
assert F.I['I67'][2] == '①' and F.I['I67'][1][0] == '72'
assert sp.integrate(sp.expand(x * sp.diff(gO, x)), (x, 0, 3)) == 126        # DB 학교식_예상 1 스케치 값(이 문항 답과 다름)
assert A2 not in (72, 126)
print('원문 I67 답 72(①) 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
def three(sl, gg):
    g_ = sp.expand(gg.subs(sl)); f_ = sp.expand(x * sp.diff(g_, x))
    return g_.subs(x, 1), sp.integrate(f_, (x, 0, UP)), sl[k]
s1, g1, _ = solve_all(c=1); assert len(s1) == 1 and three(s1[0], g1)[0] != A1
abl('둘째 정적분 앞의 계수 3', f'필요(1이면 (1)(2)(3)이 {three(s1[0], g1)})')
# (나)를 빼면: g를 아무 이차식으로 잡고 f=(P\'/x)-3g로 두어도 (가)가 성립(k만 맞추면 됨)
gA = x ** 2; fA = sp.expand(sp.diff(P, x) / x - 3 * gA)
lA = sp.expand(sp.integrate(t * fA.subs(x, t), (t, LO1, x)) + C * sp.integrate(t * gA.subs(x, t), (t, LO2, x)) - P)
assert lA.free_symbols == set() and gA.subs(x, 1) != A1
abl('(나)', f'필요(빼면 g가 정해지지 않음. 예: g=x^2, f=17x^2+24x+12, k={lA}도 (가)를 만족시키고 g(1)=1)')
s2, g2, _ = solve_all(lo1=0); t2 = three(s2[0], g2); assert t2[:2] == (A1, A2) and t2[2] != A3
abl('첫째 정적분의 아래끝 1', f'필요((1)(2)는 그대로지만 0이면 k={t2[2]})')
s3, g3, _ = solve_all(lo2=0); t3 = three(s3[0], g3); assert t3[:2] == (A1, A2) and t3[2] != A3
abl('둘째 정적분의 아래끝 -1', f'필요((1)(2)는 그대로지만 0이면 k={t3[2]})')
s4, g4, _ = solve_all(Pp=5 * x ** 4 + 8 * x ** 3 + 3 * x ** 2); t4 = three(s4[0], g4); assert t4[0] != A1 and t4[2] != A3
abl('우변의 이차항 6x^2', f'필요(3x^2이면 (1)(2)(3)이 {t4})')
abl('모든 실수 x에 대하여', '필요(항등식이 아니면 미분·계수 비교를 할 수 없음)')
print('ALL OK')
