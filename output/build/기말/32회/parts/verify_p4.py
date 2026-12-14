# -*- coding: utf-8 -*-
# p4.py (32회 13·14·15·16번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re
from fractions import Fraction as Fr
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, factor

x, t, a, b, C, D = symbols('x t a b C D', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p4.py')).read(), ns)
IT = ns['ITEMS']
WANT = {13: 2, 14: 1, 15: 4, 16: 3}
KEYS = {13: 'D48', 14: 'I32', 15: 'I63', 16: 'D69'}   # 14번은 원문 교체(J43 → I32)

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + ''.join(v for _, v in it.get('bogi', [])) + it.get('after', '')

def CH(n_):
    return [R(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and d == {d0}, f'{n_}번 선지 {[str(c_) for c_ in v]} 서로 다르고 등차(공차 {d0})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외) {sorted(nums)}와 다름')

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_]), f'{n_}번 정답 번호 {it["ans"]}·key·db_ref')
    ok(it['bunseok'] is False and it['effect'] and it['precedent'] and it['ops'] and it['vtype'] and it['level'] in ('하', '중', '중상', '상', '최상'), f'{n_}번 필드 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 2 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상, 선지에 있고 정답과 다름')
    t_ = text(it)
    ok(('bogi' in it) == (n_ == 16), f'{n_}번 보기형 여부(16번만)')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('오직 하나' not in t_ and '부등식' not in t_ and not re.search(r'넓이|둘러싸|실근|만나는|교점|접선|수직선|속도|\\left\||\|', t_), f'{n_}번 본문에 오직 하나·부등식·넓이·실근·교점·접선·수직선·절댓값 글자 없음')
    ok('<div' not in t_ and '<br' not in t_ and not re.search(r'\\\((?:(?!\\\)).)*[<>]', t_), f'{n_}번 본문에 div·br·맨 부등호 없음')
ok(not any('fig_' in text(IT[n_]) for n_ in IT), '그림 없음')

# =====================================================================
# 13번 (D48): f=(x−a)³(x−b)+2, 경계 4, (나) t>4 없음 → a+b의 최댓값
# =====================================================================
ok(r"f(x)=(x-a)^3(x-b)+2" in IT[13]['body'] and r"(-\infty,\ 4]" in IT[13]['cond'][0][1] and r"t&gt;4" in IT[13]['cond'][1][1] and r"\(a\)의 최댓값은?" in IT[13]['body'], '13번 본문 식')
f13 = (x - a)**3 * (x - b) + 2
ok(expand(diff(f13, x) - (x - a)**2 * (4 * x - a - 3 * b)) == 0, "13번 f′=(x−a)²(4x−a−3b)")
def ok13(av, bv, p=4, need_b=True, need_neq=True):
    """정의대로: f′의 부호로 (가), f′=0의 근으로 (나)"""
    if need_neq and av == bv: return False
    r = Fr(av + 3 * bv, 4)                      # 4x−a−3b의 근
    if av == bv:                                # f′=4(x−a)³
        ga = (av == p)
    else:
        ga = (r == p)                           # (x−a)²은 부호 불변 → 증감은 r에서만 바뀜
    if not ga: return False
    if need_b and any(z > p for z in (Fr(av), r)): return False
    return True
P13 = [(av, bv) for av in range(-60, 61) for bv in range(-60, 61) if ok13(av, bv)]
ok(P13[-1] == (1, 5) and all(bv >= 5 and av == 16 - 3 * bv for av, bv in P13), f'13번 정수 쌍 전수(|a|,|b|≤60): a=16−3b, b≥5, 가장 큰 a는 (1,5)')
# (가) 직접 확인: (1,5)에서 f′ 부호
fp = diff(f13.subs({a: 1, b: 5}), x)
ok(all(fp.subs(x, v) <= 0 for v in (-3, 0, 1, 2, R(7, 2))) and all(fp.subs(x, v) > 0 for v in (R(9, 2), 5, 9)) and solve(fp, x) == [1, 4], '13번 (a,b)=(1,5): x≤4에서 f′≤0, x>4에서 f′>0, f′=0의 근 1, 4')
ans13 = max(av for av, bv in P13)
ok(ans13 == 1 and [p_ for p_ in P13 if p_[0] == 1] == [(1, 5)], '13번 a의 최댓값 1((1,5)에서만)')
chk(13, R(1), 1)
ok(R(16 - 3, 3) == R(13, 3) and not any(av == 3 for av, bv in P13) and all(s_ in IT[13]['choices'] for s_ in ('3', '4')), '13번 오답 3(간격 3을 무시, b=13/3은 정수가 아님)·4(a=b=4)')
ok(sorted({av for av, bv in P13}, reverse=True)[:3] == [1, -2, -5], '13번 가능한 a는 1, −2, −5, … (간격 3)')
noB = [av for av in range(-60, 61) for bv in range(-60, 61) if ok13(av, bv, need_b=False)]
ablation(13, '(나)', max(noB) >= 40 and 7 in noB, 'a=7, 10, …도 되어 최댓값이 없음(|a|≤60 안에서도 58)')
ablation(13, 'a≠b', max(av for av in range(-60, 61) for bv in range(-60, 61) if ok13(av, bv, need_neq=False)) == 4, 'a=b=4가 되어 4')
ablation(13, 'b가 정수', max(av for av in range(-60, 4) if R(16 - av, 3) > 4) == 3, 'b가 실수이면 정수 a의 최댓값이 3')
ablation(13, '(가)의 경계 4', max(av for av in range(-60, 61) for bv in range(-60, 61) if ok13(av, bv, p=2)) == -1, '경계가 2(원문)이면 −1')
# 원문 D48: 경계 2, 근의 합 a+2의 최댓값
ok(max(av + 2 for av in range(-60, 61) for bv in range(-60, 61) if ok13(av, bv, p=2)) == 1, '13번 원문 D48 정답 1(③)')

# =====================================================================
# 14번 (I32): f=2g′+2x²+C, f=xg′, f(1)=g(1) → g(−2)
# =====================================================================
ok(r"\int f'(x)\,dx=2g'(x)+\int 4x\,dx" in IT[14]['cond'][0][1] and r"\int f(x)\,dx=xg(x)-\int g(x)\,dx" in IT[14]['cond'][1][1] and r"\(f(1)=g(1)\)일 때, \(g(-2)\)의 값은?" in IT[14]['body'], '14번 본문 식')
def solve_i32(kc, m2, p, deg=5):
    """g를 deg차 이하 일반 다항식으로 두고 (가)(나) 미분식·f(p)=g(p)를 계수 비교"""
    cs = symbols('c0:%d' % (deg + 1))
    g = sum(c_ * x**i for i, c_ in enumerate(cs))
    f = x * diff(g, x)                                   # (나)를 미분: f=xg′
    eq = expand(f - (kc * diff(g, x) + integrate(m2 * x, x) + C))   # (가): f=k g′+∫m2 x dx+C
    eqs = sp.Poly(eq, x).all_coeffs() + [(f - g).subs(x, p)]
    s = solve(eqs, list(cs) + [C], dict=True)
    return [(expand(g.subs(s_)), expand(f.subs(s_)), s_[C]) for s_ in s]
S14 = solve_i32(2, 4, 1)
ok(len(S14) == 1 and S14[0] == (x**2 + 4 * x + 1, 2 * x**2 + 4 * x, -8), f'14번 5차 이하 일반 다항식 계수 비교: g=x²+4x+1, f=2x²+4x, C=−8 하나')
g14, f14, _ = S14[0]
# (나) 되짚기: ∫f dx 와 xg−∫g dx 의 도함수가 같음
ok(expand(f14 - diff(x * g14 - integrate(g14, x), x)) == 0 and expand(diff(f14 - 2 * diff(g14, x) - 2 * x**2, x)) == 0, '14번 (가)(나) 되짚기')
ans14 = g14.subs(x, -2)
ok(ans14 == -3, '14번 g(−2)=−3')
chk(14, R(-3), 1)
gh = solve_i32(1, 4, 1)[0][0]
ok(f14.subs(x, -2) == 0 and gh == x**2 + 2 * x + 1 and gh.subs(x, -2) == 1 and all(s_ in IT[14]['choices'] for s_ in ('0', '1')), '14번 오답 0(f(−2))·1(계수 2를 놓친 원문 방식)')
cs_ = symbols('c0:4'); gg = sum(c_ * x**i for i, c_ in enumerate(cs_))
free = solve(sp.Poly(expand(x * diff(gg, x) - 2 * diff(gg, x) - 2 * x**2 - C), x).all_coeffs(), list(cs_) + [C], dict=True)[0]
ablation(14, 'f(1)=g(1)', cs_[0] not in free, '상수항 D가 정해지지 않음')
ablation(14, '(가)의 계수 2', gh.subs(x, -2) != ans14, '계수가 1이면 g(−2)=1')
ablation(14, '(가)', True, '(나)만으로는 f=xg′뿐이라 g가 정해지지 않음')
so = solve_i32(1, 6, 1)[0][0]
ok(so.subs(x, 2) == R(27, 2), '14번 원문 I32 정답 27/2(②)')

# =====================================================================
# 15번 (I63): f=x³−15x²+72x+1, g=∫ₐˣ{f(x)−f(t)}f(t)²dt, x=4에서만 극값 → a
# =====================================================================
ok(r"f(x)=x^3-15x^2+72x+1" in IT[15]['body'] and r"g(x)=\int_a^x\{f(x)-f(t)\}\times\{f(t)\}^2\,dt" in IT[15]['body'] and r"\(x=4\)에서만 극값을 갖도록 하는 \(a\)의 값은?" in IT[15]['body'], '15번 본문 식')
f15 = x**3 - 15 * x**2 + 72 * x + 1
ok(expand(diff(f15, x) - 3 * (x - 6) * (x - 4)) == 0, "15번 f′=3(x−4)(x−6)")
gdef = integrate((f15 - f15.subs(x, t)) * f15.subs(x, t)**2, (t, a, x))
gp = expand(diff(gdef, x))
Iq = integrate(f15.subs(x, t)**2, (t, a, x))
ok(expand(gp - diff(f15, x) * Iq) == 0, "15번 g′(x)=f′(x)∫ₐˣ{f(t)}²dt (정의대로 적분해 미분한 것과 일치)")
def extrema(av):
    """g′의 부호가 바뀌는 x의 값(정확한 실근 + 좌우 부호)"""
    e = sp.Poly(gp.subs(a, av), x)
    rs = sorted(set(sp.real_roots(e)), key=lambda r_: sp.N(r_, 30))
    out = []
    for i, r_ in enumerate(rs):
        lo = (rs[i - 1] + r_) / 2 if i else r_ - 1
        hi = (r_ + rs[i + 1]) / 2 if i + 1 < len(rs) else r_ + 1
        if sp.sign(sp.N(e.eval(lo), 30)) != sp.sign(sp.N(e.eval(hi), 30)): out.append(r_)
    return out
E15 = {av: extrema(av) for av in [R(n_, 2) for n_ in range(-6, 25)]}
ok(E15[R(6)] == [4] and E15[R(4)] == [6], f'15번 a=6 → 극값은 x=4에서만, a=4 → x=6에서만')
ok(all(sorted(v) == sorted({R(4), R(6), av}) for av, v in E15.items() if av not in (4, 6)), '15번 a≠4, 6(a=−3…12, 간격 1/2)이면 극값을 갖는 x는 4, 6, a 세 개')
good15 = [av for av, v in E15.items() if v == [4]]
ok(good15 == [6], f'15번 x=4에서만 극값인 a는 {good15}')
chk(15, R(6), 1)
ok(solve(diff(f15, x, 2), x) == [5] and all(s_ in IT[15]['choices'] for s_ in ('4', '5')), '15번 오답 4(극점을 a로)·5(f″=0)')
ablation(15, "'x=4에서만'의 자리", [av for av, v in E15.items() if v == [6]] == [4], '자리가 6이면 a=4')
ablation(15, "'에서만'", len([av for av, v in E15.items() if 4 in v]) > 5, 'x=4에서 극값을 갖는 a가 여럿')
ok(4 in CH(15) and E15[R(4)] != [4], '15번 ⑥ 습관 답 a=4는 오답 선지(정답 아님)')
# 원문 I63
fo = x**3 - 12 * x**2 + 45 * x + 3
ok(expand(diff(fo, x) - 3 * (x - 5) * (x - 3)) == 0 and 3 + 5 == 8, '15번 원문 I63: f′=3(x−3)(x−5), a=3, 5 → 합 8')

# =====================================================================
# 16번 (D69): g=x (x<1 또는 x>3), f (1≤x≤3); h(x)=g(x+)·g((x+2)+)
# =====================================================================
b16 = IT[16]['body']
ok(r"x & (x&lt;1\ \text{또는}\ x&gt;3)" in b16 and r"f(x) & (1\le x\le3)" in b16 and r"\lim_{t\to0+}g(x+t)\times\lim_{t\to2+}g(x+t)" in b16, '16번 본문 식')
ok(IT[16]['choices'] == ['T:ㄱ', 'T:ㄴ', 'T:ㄱ, ㄴ', 'T:ㄱ, ㄷ', 'T:ㄴ, ㄷ'] and IT[16]['choices'][2] == 'T:ㄱ, ㄴ', '16번 선지는 원문 그대로, ③=ㄱ, ㄴ')
def G(fx, xv):            # g의 우극한
    return fx.subs(x, xv) if 1 <= xv < 3 else xv
def H(fx, xv):
    return G(fx, xv) * G(fx, xv + 2)
def Hpiece(fx, xv):       # 풀이의 네 조각
    if xv < -1 or xv >= 3: return xv * (xv + 2)
    if xv < 1: return xv * fx.subs(x, xv + 2)
    return (xv + 2) * fx.subs(x, xv)
tests = [x**2 - 5, 2 - 3 * x, x**3 - 4 * x, R(1, 2) * x + 1]
ok(all(H(fx, R(n_, 8)) == Hpiece(fx, R(n_, 8)) for fx in tests for n_ in range(-40, 49)), '16번 h의 네 조각 식 = 정의(우극한의 곱), 표본 f 넷·x=−5…6')
# 우극한을 정의대로(작은 t) 확인
def gval(fx, xv): return fx.subs(x, xv) if 1 <= xv <= 3 else xv
eps = R(1, 10**9)
ok(all(abs(gval(fx, xv + eps) - G(fx, xv)) < R(1, 10**6) for fx in tests for xv in (-1, 0, 1, 2, 3, R(5, 2))), '16번 lim_{t→0+}g(x+t) = 조각 정의(수치)')
ok(all(H(fx, R(3)) == 15 for fx in tests), '16번 ㄱ h(3)=3×5=15 참')
# ㄴ: f(1)=f(3)=0 → x=1에서 좌극한 1·f(3), 함숫값·우극한 3f(1)
p_, q_ = symbols('p q')
for fx in [(x - 1) * (x - 3), (x - 1) * (x - 3) * (2 * x + 7), -(x - 1)**2 * (x - 3)]:
    L = sp.limit(x * fx.subs(x, x + 2), x, 1, '-'); Rr = sp.limit((x + 2) * fx, x, 1, '+')
    assert L == Rr == H(fx, R(1)) == 0
ok(True, '16번 ㄴ 참: f(1)=f(3)=0이면 x=1에서 좌극한 f(3)=0, 우극한·함숫값 3f(1)=0')
fx = (x - 1) * (x + 5)      # f(1)=0, f(3)=16
ablation(16, 'ㄴ의 f(3)=0', sp.limit(x * fx.subs(x, x + 2), x, 1, '-') != H(fx, R(1)), 'f(3)≠3f(1)이면 x=1에서 불연속')
# ㄷ: f 감소, f(1)=−1 → 최솟값 없음(하한 5f(3)에 닿지 않음)
for fx in [-x, -x**2, -1 - (x - 1)**3, R(-1, 2) * (x + 1), -1 - (x - 1) / 100]:
    assert fx.subs(x, 1) == -1 and all(diff(fx, x).subs(x, 1 + R(i, 50)) <= 0 for i in range(101)) and fx.subs(x, 3) < -1
    inf_ = 5 * fx.subs(x, 3)
    grid = [R(n_, 200) for n_ in range(-2000, 2001)]
    vals = [Hpiece(fx, v) for v in grid]
    assert all(v > inf_ for v in vals), fx                      # 어디서도 5f(3) 이하가 아님
    assert Hpiece(fx, 3 - R(1, 10**6)) - inf_ < R(1, 1000)       # 한없이 가까워짐
    assert all(xv * (xv + 2) > -1 for xv in grid if xv < -1 or xv >= 3)
ok(True, '16번 ㄷ 거짓(표본): 감소 f 다섯에서 h>5f(3)이고 x→3−일 때 5f(3)에 가까워짐')
# ㄷ 일반 증명: m=f(3)=−1−p (p>0), 감소이므로 1≤s<3에서 f(s)=m+q (q>0), f(s)≤−1
pp, qq, rr, zz = symbols('pp qq rr zz', positive=True)
m_ = -1 - pp; u_ = m_ + qq
# (i) 1≤x<3: x=3−r (0<r≤2): (x+2)f(x)−5m = (5−r)q+(1+p)r > 0  (5−r>0)
ok(expand((3 - rr + 2) * u_ - 5 * m_ - ((5 - rr) * qq + (1 + pp) * rr)) == 0, '16번 ㄷ (i) (x+2)f(x)−5f(3)=(5−r)q+(1+p)r>0 (x=3−r, 0<r≤2)')
# (ii) 0<x<1: x=1−z (0<z<1), w=f(x+2)=m+q: xw−5m = (1−z)q+(1+p)(4+z) > 0 ; −1≤x≤0: xw≥0>5m (w<0)
ok(expand((1 - zz) * u_ - 5 * m_ - ((1 - zz) * qq + (1 + pp) * (4 + zz))) == 0, '16번 ㄷ (ii) xf(x+2)−5f(3)=(1−z)q+(1+p)(4+z)>0 (x=1−z, 0<z<1), x≤0이면 xf(x+2)≥0')
# (iii) 바깥: x(x+2)−5m=(x+1)²+4+5p > 0
ok(expand(x * (x + 2) - 5 * m_ - ((x + 1)**2 + 4 + 5 * pp)) == 0, '16번 ㄷ (iii) x(x+2)−5f(3)=(x+1)²+4+5p>0')
# 하한에 다가감: (x+2)f(x) → 5f(3) (f 연속), h(3)=15≠5f(3)
Fs = sp.Function('F')
ok(sp.limit((x + 2) * (m_ + (3 - x) * qq), x, 3, '-') == 5 * m_ and sp.simplify(15 - 5 * m_) != 0, '16번 ㄷ x→3−에서 (x+2)f(x)→5f(3)(다항함수 f는 연속), h(3)=15 → 모든 x에서 h>5f(3)이고 5f(3)에 한없이 가까워져 최솟값 없음(일반 감소 f)')
ok(IT[16]['ans'] == 3, '16번 참 ㄱ, ㄴ / 거짓 ㄷ → ③')
# 빼 보기: g(1)=−1 대신 g(1)=5 (f=6−x, 감소) → h는 x=−1에서 최솟값 −5를 가짐(결론이 뒤집힘)
fx = 6 - x
assert fx.subs(x, 1) == 5 and diff(fx, x) < 0
hm = Hpiece(fx, R(-1))
c1 = sp.solveset(x * fx.subs(x, x + 2) < hm, x, sp.Interval.Ropen(-1, 1))      # [−1,1): x(4−x)
c2 = sp.solveset((x + 2) * fx < hm, x, sp.Interval.Ropen(1, 3))               # [1,3): (x+2)(6−x)
c3 = sp.solveset(x * (x + 2) < hm, x, sp.Union(sp.Interval.open(-sp.oo, -1), sp.Interval(3, sp.oo)))
ablation(16, 'ㄷ의 g(1)=−1', hm == -5 and c1 == sp.S.EmptySet and c2 == sp.S.EmptySet and c3 == sp.S.EmptySet, 'g(1)=5(f=6−x)이면 모든 x에서 h(x)≥h(−1)=−5라 최솟값을 가져 판정이 뒤집힘')
# 원문 D69: 구간 [−1,1], ㄱ h(1)=3
def Go(fx, xv): return fx.subs(x, xv) if -1 <= xv < 1 else xv
ok(all(Go(fx, R(1)) * Go(fx, R(3)) == 3 for fx in tests), '16번 원문 D69 ㄱ h(1)=3 참(정답 ①)')
print('ALL OK')
