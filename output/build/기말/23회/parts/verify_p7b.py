# -*- coding: utf-8 -*-
# 23회 서답형2 (I71 후보_순위 3, 답만 3단계) 검증 1판 · author='claude'
import sympy as sp, os, sys, re
x, t, c = sp.symbols('x t c', real=True)
R = sp.Rational
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p7b.py')).read(), ns)
S2 = ns['SITEMS']['S2']
assert set(ns['SITEMS']) == {'S2'}
sys.path.insert(0, '/home/user/Finale/output/build/부교재_기말')
import items_final as F

# ---- 본문 수치가 파일과 같은지
txt = S2['body'] + S2.get('after', '') + ''.join(q for q, _ in S2['subs'])
assert r"f(0)=f(1)=0" in S2['body'] and r"최고차항의 계수가 \(1\)" in S2['body']
assert r"g(t)=\int_t^{t+1}f(x)\,dx-\int_0^1|f(x)|\,dx" in S2['body']
assert r"\(f(-1)=-8\)일 때" in S2['subs'][0][0] and r"\(g(-1)\)의 값" in S2['subs'][0][0]
assert r"\(f(2)=3\)일 때" in S2['subs'][1][0] and r"\(g(1)\)의 값" in S2['subs'][1][0]
assert r"\(g(-1)\ge2\)일 때" in S2['subs'][2][0] and r"\(f(2)\)의 최솟값" in S2['subs'][2][0]


def fx(cv): return sp.expand(x * (x - 1) * (x - cv))


def int_abs(f, lo, hi):
    """정확한 ∫|f|: 구간 안 실근에서 나눔"""
    rts = sorted({r for r in sp.real_roots(sp.Poly(f, x)) if lo < r < hi})
    pts = [lo] + rts + [hi]
    return sp.nsimplify(sum(sp.Abs(sp.integrate(f, (x, pts[i], pts[i + 1]))) for i in range(len(pts) - 1)))


def g(cv, tv):
    f = fx(cv)
    return sp.simplify(sp.integrate(f, (x, tv, tv + 1)) - int_abs(f, 0, 1))


# 일반식 확인
fc = fx(c)
assert sp.integrate(fc, (x, 0, 1)) == (2 * c - 1) / 12
assert sp.expand(sp.integrate(fc, (x, -1, 0)) + (10 * c + 7) / 12) == 0
for cv in [R(-7), R(-4), R(-1), R(0), R(1), R(3), R(9, 2)]:
    if cv >= 1: assert g(cv, -1) == -(2 * cv + 1) / 2 and g(cv, 0) == 0
    if cv <= 0: assert g(cv, -1) == -2 * (cv + 1) / 3 and g(cv, 0) == (2 * cv - 1) / 6

# (1) f(-1)=-8 → c=3 하나
cs1 = sp.solve(sp.Eq(fc.subs(x, -1), -8), c); assert cs1 == [3]
A1 = g(3, -1); assert A1 == R(-7, 2)
assert sp.integrate(fx(3), (x, -1, 0)) == R(-37, 12) and sp.integrate(fx(3), (x, 0, 1)) == R(5, 12)
assert all(fx(3).subs(x, R(i, 20)) >= 0 for i in range(21))

# (2) f(2)=3 → c=1/2, 구간 안 부호 변화
cs2 = sp.solve(sp.Eq(fc.subs(x, 2), 3), c); assert cs2 == [R(1, 2)]
f2 = fx(R(1, 2))
assert sp.integrate(f2, (x, 0, 1)) == 0 and sp.integrate(f2, (x, 0, R(1, 2))) == R(1, 64)
assert int_abs(f2, 0, 1) == R(1, 32) and sp.integrate(f2, (x, 1, 2)) == 1
assert sp.expand(sp.integrate(fc, (x, 1, 2)) - (17 - 10 * c) / 12) == 0
A2 = g(R(1, 2), 1); assert A2 == R(31, 32)
# sol·rubric (3) 등식(기호식): g(-1)=∫_{-1}^0 f - ∫_0^1|f| (c>=0 전 범위, |f|를 부호 구간별로)
for cv in [R(0), R(1, 3), R(1, 2), R(1), R(3)]:
    assert sp.simplify(g(cv, -1) - (sp.integrate(fx(cv), (x, -1, 0)) - int_abs(fx(cv), 0, 1))) == 0
# 1판의 틀린 등식 g(-1)=∫_{-1}^0 f + {∫_0^1 f - ∫_0^1|f|}는 ∫_0^1 f=(2c-1)/12만큼 어긋남(항등 아님)
Iabs = sp.Symbol('Iabs', nonnegative=True)                                 # ∫_0^1|f|
right_g = sp.integrate(fc, (x, -1, 0)) - Iabs
wrong_g = sp.integrate(fc, (x, -1, 0)) + (sp.integrate(fc, (x, 0, 1)) - Iabs)
assert sp.expand(wrong_g - right_g - (2 * c - 1) / 12) == 0 and sp.expand(wrong_g - right_g) != 0
# c>=0이면 ∫_{-1}^0 f<0 (기호식: -(10c+7)/12)
assert sp.solve_univariate_inequality(sp.integrate(fc, (x, -1, 0)) >= 0, c, relational=False).sup <= R(-7, 10)
for fld in S2['sol'][2:] + S2['rubric'][2:3]:
    assert r'\int_0^1f(x)\,dx\le' not in fld and r'+\left\{' not in fld


# (3) g(-1)>=2 ⇔ c<=-4 (전수: 1/4 간격 + 0<c<1 촘촘히)
grid = sorted(set([R(i, 4) for i in range(-60, 41)] + [R(i, 40) for i in range(1, 40)]))
ok3 = [cv for cv in grid if g(cv, -1) >= 2]
assert ok3 == [cv for cv in grid if cv <= -4], ok3[-3:]
# c>=0이면 g(-1)<0 (모든 격자)
assert all(g(cv, -1) < 0 for cv in grid if cv >= 0)
# 0<c<1에서 g(-1)의 기호식도 음수(최댓값 확인)
gm = sp.integrate(fc, (x, -1, 0)) - (2 * sp.integrate(fc, (x, 0, c)) - sp.integrate(fc, (x, 0, 1)))
gm = sp.expand(gm)
assert all(gm.subs(c, R(i, 200)) < 0 for i in range(1, 200))
assert sp.expand(gm.subs(c, R(1, 2)) - g(R(1, 2), -1)) == 0
f2c = fc.subs(x, 2); assert sp.expand(f2c - (4 - 2 * c)) == 0
A3 = min(f2c.subs(c, cv) for cv in ok3); assert A3 == 12 and f2c.subs(c, -4) == 12
assert g(-4, -1) == 2                                            # 경계에서 등호 성립 → 최솟값 존재


def parse(s_):
    m = re.search(r'\\\((-?)\\dfrac\{?(\d+)\}?\{?(\d+)\}?\\\)', s_)
    if m: return R(int(m[2]), int(m[3])) * (-1 if m[1] else 1)
    return sp.Integer(re.search(r'\\\((-?\d+)\\\)', s_).group(1))


got = [parse(s_) for s_ in S2['ans']]
assert got == [A1, A2, A3] == [R(-7, 2), R(31, 32), 12], got
print('S2 답 확인(파일의 ans와 계산값 일치): (1) c=3, (2) c=1/2, (3) c<=-4')

# ---- 답이 서로 다르고 본문에 나온 수와 다름. 서답형1(p7.py)이 있으면 그 답과도 다름
BODY = {sp.Integer(v) for v in re.findall(r'-?\d+', txt)} | {0}
ANS = {A1, A2, A3}
assert len(ANS) == 3 and not (ANS & BODY), (ANS, BODY)
p7 = os.path.join(HERE, 'p7.py')
if os.path.exists(p7):
    _p7 = {}; exec(open(p7).read(), _p7)
    S1nums = {sp.Rational(v) for a_ in _p7['SITEMS']['S1']['ans'] for mm in re.findall(r'\\\((.*?)\\\)', a_) for v in re.findall(r'-?\d+', mm)}
    assert not (ANS & S1nums), ('서답형1 답과 겹침', ANS & S1nums)
    print('서답형1 답과 겹치지 않음', sorted(S1nums))
else:
    print('서답형1(p7.py) 없음: 답 겹침은 나중에 다시 확인')
for fn, n in (('p4.py', 15), ('p5.py', 17), ('p6.py', 18)):
    pp = os.path.join(HERE, fn)
    if os.path.exists(pp):
        _p = {}; exec(open(pp).read(), _p)
        if n in _p.get('ITEMS', {}): print(f'{n}번 본문(장치 대조):', _p['ITEMS'][n]['body'][:200])
    else:
        print(f'{fn} 없음: {n}번 장치 대조는 나중에')
pts = [int(re.match(r'(\d+)점', w).group(1)) for _, w in S2['subs']]
assert sum(pts) == 10 and pts == [3, 3, 4] and all('답만' in w for _, w in S2['subs']) and len(S2['subs']) == 3
for qq, _ in S2['subs']: assert '합' not in qq and '모든' not in qq and '곱' not in qq and '개수' not in qq
# 본문 점검
assert '이러한' not in txt and '이와 같은' not in txt and '오직' not in txt
assert '<br>' not in txt and '<div' not in txt and 'fig' not in txt and not re.search(r'\n[ \t]', txt)
for w in ('속한다', '생각하자', '마다', '중근', '접선', '극값', '실근', '대칭', '역함수'): assert w not in txt, w
for fld in ('body', 'fast', 'wrong', 'note', 'var'): assert not re.search(r'\\[\(\[](?:(?!\\[\)\]]).)*?[<>]', S2[fld], re.S), fld
for fld in ('rubric', 'sol'):
    for w in S2[fld]:
        assert not re.search(r'\\\((?:(?!\\\)).)*?[<>]', w), fld
        assert '<br>' not in w
# 머리 주석에 풀이 없음
head = [l_ for l_ in open(os.path.join(HERE, 'p7b.py')).read().splitlines() if l_.startswith('#')]
assert not any(re.search(r'c\s*=|c\\le|12|32|7/2|부호', l_) for l_ in head), head

# ---- wrong에 적은 값(실수 경로)이 모두 정답과 다름
Wt = S2['wrong']
w1 = [(-2 * (c + 1) / 3).subs(c, 3), sp.integrate(fx(3), (x, -1, 0))]          # -8/3, -37/12
assert w1 == [R(-8, 3), R(-37, 12)]
w2 = [sp.integrate(f2, (x, 1, 2)) - sp.integrate(f2, (x, 0, 1)),             # |f|=f → 1
      sp.integrate(f2, (x, 1, 2)) - sp.integrate(f2, (x, 0, R(1, 2))),        # 한쪽만 → 63/64
      g(R(1, 2), 0)]                                                          # g(0)으로 봄 → -1/32
assert w2 == [1, R(63, 64), R(-1, 32)]
cw = sp.solve(sp.Eq(-(2 * c + 1) / 2, 2), c)[0]; assert cw == R(-5, 2)      # 절댓값 무시 식
w3 = [f2c.subs(c, cw), -4]
assert w3 == [9, -4]
# 절댓값을 무시한 g(-1)이 바로 (1)의 경우 식과 같음(습관 경로)
assert sp.expand(sp.integrate(fc, (x, -1, 0)) - sp.integrate(fc, (x, 0, 1)) + (2 * c + 1) / 2) == 0
assert A1 not in w1 and A2 not in w2 and A3 not in w3
for wv in (r'-\dfrac83', r'-\dfrac{37}{12}', r'g(1)=1\)', r'\dfrac{63}{64}', r'-\dfrac1{32}', r'f(2)=9', r'\(-4\)'): assert wv in Wt, wv
print('실수 경로 값이 모두 정답과 다름:', w1, w2, w3)

# ---- 우회로 점검(답만 3단계라 선지 소거·역대입은 해당 없음)
# ① 정수 짐작: (3)에서 c의 첫 정수 -4는 묻는 값이 아님, f(2)로 한 번 더 계산
assert -4 not in ANS
# ② 범위 논법: g(-1)>0만으로 c<0, 그때 f(2)>4라 범위로는 답이 정해지지 않음
assert f2c.subs(c, 0) == 4 and A3 != 4
# ③ 구간 끝 일치: 묻는 점 x=2는 적분 구간 [-1,1] 밖
# ⑥ 첫 갈래: (1)에서 쓴 경우 식을 (3)에 그대로 쓰면 9(오답)
assert w3[0] != A3
print('우회로: 정수 짐작(-4)·범위 논법(>4)·첫 갈래(9) 모두 답에 닿지 않음')

# ---- 원문 I71 직접 풀이: ㄱ ㄴ ㄷ 모두 참 → ⑤
assert F.I['I71'][2] == '⑤'
# ㄱ: g(0)=0 ⇔ c>=1 → g(-1)<0
assert all(g(cv, -1) < 0 for cv in [R(1), R(2), R(7, 2), R(10)])
assert [cv for cv in grid if g(cv, 0) == 0] == [cv for cv in grid if cv >= 1]
# ㄴ: g(-1)>0 ⇒ c<-1 (근 c<-1 존재)
assert all(cv < -1 for cv in grid if g(cv, -1) > 0)
# ㄷ: g(-1)>1 ⇒ g(0)<-1
assert all(g(cv, 0) < -1 for cv in grid if g(cv, -1) > 1)
print('원문 I71 답 ⑤ 확인')


# ---- 조건 빼 보기
def abl(name, msg): print(f'ABLATION S2 {name}: {msg}')
# f(1)=0 빼면 f=x(x^2+px+q)로 미지수 둘: (1)의 g(-1)이 정해지지 않음
p_, q_ = sp.symbols('p q', real=True)
fpq = x * (x ** 2 + p_ * x + q_)
s1 = sp.solve(sp.Eq(fpq.subs(x, -1), -8), q_)
assert s1 and sp.expand(s1[0]).has(p_)
abl('f(1)=0', '필요(빼면 f(-1)=-8로 계수 둘이 정해지지 않음)')
# |f| 대신 f이면 (2) g(0)=0, (3) 답 9
abl('절댓값 |f|', f'필요(f로 바꾸면 (2) {w2[0]}, (3) {w3[0]})')
# (3)의 부등호 ≥ → >: 최솟값 없음
assert all(f2c.subs(c, cv) > 12 for cv in grid if g(cv, -1) > 2)
abl('(3)의 등호', '필요(>2이면 c<-4, f(2)>12로 최솟값 없음)')
# (3)의 g(-1)>=2 빼면 f(2)의 최솟값 없음
assert sp.limit(f2c, c, sp.oo) == -sp.oo
abl('(3)의 g(-1)>=2', '필요(빼면 f(2)=4-2c의 최솟값 없음)')
# (1)·(2)의 f값 조건 빼면 c의 식
assert sp.simplify(sp.integrate(fc, (x, -1, 0)) - sp.integrate(fc, (x, 0, 1))).has(c)
abl('(1)의 f(-1)=-8 · (2)의 f(2)=3', '필요(빼면 g(-1), g(1)이 c에 따라 바뀜)')
print('ALL OK')
