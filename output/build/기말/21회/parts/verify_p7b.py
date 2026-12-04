# -*- coding: utf-8 -*-
# 21회 서답형2 (I63 학교식_예상 2, 답만 3단계) 검증 1판 · author='claude'
import sympy as sp, os, sys, re
x, t, a = sp.symbols('x t a', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지
txt = S2['body'] + ''.join(w for _, w in S2.get('cond', [])) + S2.get('after', '') + ''.join(q for q, _ in S2['subs'])
assert r"f(x)=x^3-15x^2+72x" in S2['body'] and r"g(x)=\int_a^x\{f(x)-f(t)\}\times t^2\,dt" in S2['body']
assert r"\(a=0\)일 때, \(g'(2)\)" in S2['subs'][0][0]
assert '극댓값을 갖지 않도록' in S2['subs'][1][0] and '최댓값' in S2['subs'][1][0]
assert '극댓값을 갖지 않도록' in S2['subs'][2][0] and '최대일 때' in S2['subs'][2][0] and '극솟값' in S2['subs'][2][0]

f = x ** 3 - 15 * x ** 2 + 72 * x
W = lambda s: s ** 2                                    # 무게 함수 t^2


def gfun(fx=f, w=W, aa=a):
    return sp.integrate((fx - fx.subs(x, t)) * w(t), (t, aa, x))


def extrema(gp):
    """다항식 g'의 실근 중 부호가 바뀌는 점을 (x, '극대'|'극소')로"""
    P = sp.Poly(sp.expand(gp), x); out = []
    rts = sorted(set(sp.real_roots(P)))
    for r in rts:
        e = R(1, 10 ** 6)
        l, rr = sp.sign(P.eval(r - e)), sp.sign(P.eval(r + e))
        # 근 사이 간격보다 충분히 작은 e인지 확인
        assert all(abs(r - s) > 2 * e for s in rts if s != r)
        if l != rr: out.append((r, '극대' if l > 0 else '극소'))
    return out


g = gfun(); gp = sp.expand(sp.diff(g, x))
# 미분 구조: g'(x) = f'(x) * int_a^x t^2 dt = (1/3) f'(x)(x^3-a^3)
assert sp.simplify(gp - sp.diff(f, x) * (x ** 3 - a ** 3) / 3) == 0
assert sp.expand(sp.diff(f, x) - 3 * (x - 4) * (x - 6)) == 0
assert sp.expand(gp - (x - a) * (x - 4) * (x - 6) * (x ** 2 + a * x + a ** 2)) == 0
A1 = gp.subs({a: 0, x: 2}); assert A1 == 64 and sp.diff(f, x).subs(x, 2) == 24

# (2) 극댓값을 갖지 않는 a 전수 조사: a ∉ {4, 6}이면 x^2+ax+a^2 > 0 (x≠a)라 부호가 (x-4)(x-6)(x-a) → 가운데 값에서 극대
q = x ** 2 + a * x + a ** 2
assert sp.expand(q - ((x + a / 2) ** 2 + R(3, 4) * a ** 2)) == 0
good = []
grid = sorted(set([R(k, 4) for k in range(-40, 57)] + [R(k, 3) for k in range(-30, 40)] + [4, 6, 0, R(9, 2), 5, R(13, 2), -6]))
for av in grid:
    ex = extrema(gp.subs(a, av))
    if not any(k == '극대' for _, k in ex): good.append(av)
assert good == [4, 6], good
# 경우 확인: a=4 → x=6에서만 극소, a=6 → x=4에서만 극소, a≠4,6 → 극대 1개(가운데)
assert extrema(gp.subs(a, 4)) == [(6, '극소')] and extrema(gp.subs(a, 6)) == [(4, '극소')]
for av in (-3, 0, 5, 7, R(9, 2), 10):
    ex = extrema(gp.subs(a, av)); mids = sorted([4, 6, av])[1]
    assert [k for _, k in ex] == ['극소', '극대', '극소'] and ex[1][0] == mids, (av, ex)
A2 = max(good); assert A2 == 6
# (3)
assert sp.expand(gp.subs(a, 6) - (x - 4) * (x - 6) ** 2 * (x ** 2 + 6 * x + 36)) == 0
ex6 = extrema(gp.subs(a, 6)); assert ex6 == [(4, '극소')]
xm = ex6[0][0]; assert xm == 4
A3 = sp.simplify(g.subs(a, 6).subs(x, xm)); assert A3 == R(-352, 3)
assert sp.integrate((f.subs(x, 4) - f.subs(x, t)) * t ** 2, (t, 6, 4)) == A3
assert sp.expand(f - f.subs(x, 4) - (x - 4) ** 2 * (x - 7)) == 0 and f.subs(x, 4) == 112
u = sp.symbols('u'); pu = sp.expand(u ** 2 * (u - 3) * (u + 4) ** 2)
assert pu == u ** 5 + 5 * u ** 4 - 8 * u ** 3 - 48 * u ** 2 and sp.integrate(pu, (u, 0, 2)) == A3
assert R(32, 3) + 32 - 32 - 128 == A3
def parse(s_):
    m = re.search(r'\\\((-?)\\dfrac\{(\d+)\}\{(\d+)\}\\\)', s_)
    if m: return R(int(m.group(2)), int(m.group(3))) * (-1 if m.group(1) else 1)
    return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))
got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [64, 6, R(-352, 3)], got
print('S2 답 확인(파일의 ans와 계산값 일치), (2)의 a는 4, 6 둘뿐 → 최댓값 하나')

# ---- 답이 서로 다르고 본문에 나온 수와 다름. 서답형1(p7.py)이 있으면 그 답과도 다름
BODY = {int(v) for v in re.findall(r'\d+', txt)} | {0}
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not (ANS & BODY) and xm not in BODY, (ANS, BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = {sp.Rational(v) for a_ in _p7['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((.*?)\\\)', a_) for v in re.findall(r'-?\d+', mm)}
    assert not (ANS & S1nums), ('서답형1 답과 겹침', ANS & S1nums)
    print('서답형1 답과 겹치지 않음', sorted(S1nums))
else:
    print('서답형1(p7.py) 없음: 답 겹침은 나중에 다시 확인')
# 7번(p2.py)이 있으면 장치 대조용으로 본문 출력
p2 = os.path.join(HERE, 'p2.py')
if os.path.exists(p2):
    _p2 = {}; exec(open(p2).read(), _p2)
    if 7 in _p2.get('ITEMS', {}): print('7번 본문(장치 대조):', _p2['ITEMS'][7]['body'][:200])
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 4, 3] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for qq, _ in S2['subs']: assert '합' not in qq and '개수' not in qq and '모든' not in qq
# 본문 점검
assert '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div' not in txt and 'fig' not in txt and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근', '접선', '구간'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]: assert '<br>' not in w

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
Wt = S2['wrong']
fp = sp.diff(f, x)
w1a = 0                                                         # {f(x)-f(x)}x^2
w1b = (fp * x ** 2).subs(x, 2); assert w1b == 96                # int 대신 x^2
w1c = (fp * x ** 3).subs(x, 2); assert w1c == 192               # 1/3 누락
w1d = (fp * x ** 3 / 3 + f * x ** 2).subs(x, 2); assert w1d == 432   # -x^2 f(x) 누락
# (2) 습관: int_a^x t^2 >= 0 으로 보면 g' 부호 = f' 부호 → 어떤 a에서도 x=4에서 극대
habit = extrema(sp.expand(fp * (x ** 2 + 1)))
assert habit == [(4, '극대'), (6, '극소')]
w2 = 4                                                          # x=4의 극대만 없애는 a
# (3) x=a에서 극소라 봄 / (2)를 4로 잘못 구한 뒤 이어 풂
w3a = g.subs(a, 6).subs(x, 6); assert w3a == 0                         # x=a에서 극소라 봄
xb = extrema(gp.subs(a, 4))[0][0]; assert xb == 6
w3b = sp.simplify(g.subs(a, 4).subs(x, xb)); assert w3b == R(-256, 3)  # (2)를 4로 틀리고 이어 풂
w3c = sp.integrate((f.subs(x, 4) - f.subs(x, t)) * t ** 2, (t, 4, 6)); assert w3c == R(352, 3)   # 적분 방향 거꾸로
w3d = 4                                                                 # 1판처럼 극소점을 답으로
assert A1 not in (w1a, w1b, w1c, w1d) and A2 != w2 and A3 not in (w3a, w3b, w3c, w3d)
for wv in (r'\(0\)', r'\(96\)', r'\(192\)', r'\(432\)', r'\(4\)', r'\(g(6)=0\)', r'-\dfrac{256}3', r'\(\dfrac{352}3\)'): assert wv in Wt, wv
print('실수 경로 값이 모두 정답과 다름:', [w1a, w1b, w1c, w1d], [w2], [w3a, w3b])

# ---- 원문 I63 직접 풀이: 8
fO = x ** 3 - 12 * x ** 2 + 45 * x + 3
assert sp.expand(sp.diff(fO, x) - 3 * (x - 3) * (x - 5)) == 0
# g' = f'(x) * int_a^x f^4 dt, f^4 >= 0이고 고립된 점에서만 0이라 적분 부호 = x - a의 부호 → 부호는 (x-3)(x-5)(x-a)
assert len(sp.real_roots(sp.Poly(fO, x))) == 1                  # f^4의 영점은 고립된 점 하나
okO = [av for av in range(-5, 12) if len(extrema(sp.expand(sp.diff(fO, x) * (x - av)))) == 1]
assert okO == [3, 5] and sum(okO) == 8 and F.I['I63'][2] == '8'
print('원문 I63 답 8 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
# 무게 t^2 → 1 (무게 없음): (1)이 바뀜
g1 = gfun(w=lambda s: 1); gp1 = sp.expand(sp.diff(g1, x)); v1 = gp1.subs({a: 0, x: 2}); assert v1 != A1
abl('무게 t^2', f'필요(없으면 (1)이 {v1}. 무게를 {{f(t)}}^4로 두면 (1)을 값으로 물을 수 없음)')
# '최댓값' 없이 '극댓값을 갖지 않도록 하는 a의 값' → 4, 6 두 개
abl('(2)의 최댓값', f'필요(빼면 a의 값이 {good} 둘)')
# 함수 f의 일차항 72 → 45 (원문 계수): f'의 근이 3, 5로 바뀌어 세 답이 모두 바뀜
f45 = x ** 3 - 15 * x ** 2 + 45 * x
gq = sp.expand(sp.diff(gfun(fx=f45), x))
rq = sp.solve(sp.diff(f45, x), x)                              # 5±√10
assert sp.expand(gq - sp.diff(f45, x) * (x ** 3 - a ** 3) / 3) == 0   # 같은 논법으로 a는 f'의 두 근
t45 = (gq.subs({a: 0, x: 2}), max(rq, key=lambda v: float(v)))
assert t45[0] != A1 and t45[1] != A2 and not t45[1].is_rational
abl('f의 계수 72', f'필요(45이면 (1)(2)가 {t45})')
# 이차항 계수 -15 → -12
f12 = x ** 3 - 12 * x ** 2 + 72 * x
gq2 = sp.expand(sp.diff(gfun(fx=f12), x))
okq2 = [av for av in grid if not any(k == '극대' for _, k in extrema(gq2.subs(a, av)))]
assert gq2.subs({a: 0, x: 2}) != A1 and okq2 != good
abl('f의 계수 -15', f'필요(-12이면 f\'의 근이 없어 극댓값이 늘 없음: 조건을 만족시키는 a가 {"모든 실수" if len(okq2) == len(grid) else okq2})')
# 위끝 x 안의 f(x) → 상수로 보면(무게만): g' = -f(x)x^2 이 되어 구조가 사라짐
abl('{f(x)-f(t)}의 f(x)', '필요(빼면 g\'(x)=-x^2f(x)가 되어 극값이 a와 무관)')
abl('a=0 (1)', '필요((1)에서 a를 주지 않으면 g\'(2)가 a의 식)')
print('ALL OK')
