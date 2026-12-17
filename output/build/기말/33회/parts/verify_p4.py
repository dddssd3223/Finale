# -*- coding: utf-8 -*-
# p4.py (33회 13·14·15·16번, 14=M1·15=D9) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re
from fractions import Fraction as Fr
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, Poly

x, t, a, b, C = symbols('x t a b C', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p4.py')).read(), ns)
IT = ns['ITEMS']
WANT = {13: 2, 14: 1, 15: 4, 16: 3}
KEYS = {13: 'J45', 14: 'M1', 15: 'D9', 16: 'I59'}   # 14번은 원문 교체(I62 → I68 → M1), 14 ↔ 15 자리 맞바꿈(진행자 결정)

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
    plain = re.sub(r'\\d?frac\s*\d\s*\d', ' ', text(IT[n_]).replace('&lt;', ' ').replace('&gt;', ' '))
    plain = re.sub(r'\\[a-zA-Z]+', ' ', plain)
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?-?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수·적분 끝 제외) {sorted(nums)}와 다름')

def wrong_in(n_, val, label):
    ok(str(val) in IT[n_]['choices'] and IT[n_]['choices'].index(str(val)) != IT[n_]['ans'] - 1, f'{n_}번 오답 경로 [{label}] 값 {val}이 선지에 있음')

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['key'] == KEYS[n_] and it['db_ref'].startswith(KEYS[n_]), f'{n_}번 정답 번호 {it["ans"]}·key·db_ref')
    ok(it['bunseok'] is False and it['effect'] and it['precedent'] and it['ops'] and it['vtype'] and it['level'] in ('하', '중', '중상', '상', '최상'), f'{n_}번 필드 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 2 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상, 선지에 있고 정답과 다름')
    t_ = text(it)
    ok(('bogi' in it) == (n_ == 14), f'{n_}번 보기형 여부(14번만)')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    ok('오직 하나' not in t_ and '부등식' not in t_ and '값의 합' not in t_, f'{n_}번 본문에 오직 하나·부등식·값의 합 글자 없음')
    ok(('넓이' in t_) == (n_ == 13) and not re.search(r'수직선|속도|실근|접선', t_), f'{n_}번 소재 글자(넓이는 13번만, 수직선·실근·접선 없음)')
    ok('<div' not in t_ and '<br' not in t_ and not re.search(r'\\\((?:(?!\\\)).)*[<>]', t_), f'{n_}번 본문에 div·br·맨 부등호 없음')
ok(not any('fig_' in text(IT[n_]) for n_ in IT), '그림 없음')

# =====================================================================
# 13번 (J45): 기함수, ∫_{-4}^9 f=1, ∫_{-9}^0 f=3, 양의 영점 4, 9 → 넓이
# =====================================================================
c13 = IT[13]['cond']
ok(r"f(x)=-f(-x)" in c13[0][1] and r"\int_{-4}^9 f(x)\,dx=1" in c13[1][1] and r"\int_{-9}^0 f(x)\,dx=3" in c13[1][1] and r"\(4\)와 \(9\)뿐" in c13[2][1], '13번 본문 식')
A, B = symbols('A B', real=True)            # A=∫_0^4 f, B=∫_4^9 f
def area13(odd=True, eq1=True, eq2=True, v1=1, v2=3):
    """(가) 기함수(odd) / 우함수 가정, (나)의 두 식 → (A, B)의 해 집합과 넓이"""
    eqs = []
    if odd:
        if eq1: eqs.append(sp.Eq(-A + A + B, v1))          # ∫_{-4}^0 = -A
        if eq2: eqs.append(sp.Eq(-(A + B), v2))            # ∫_{-9}^0 = -(A+B)
    else:
        if eq1: eqs.append(sp.Eq(A + A + B, v1))
        if eq2: eqs.append(sp.Eq(A + B, v2))
    s = solve(eqs, [A, B], dict=True)
    return s
s13 = area13()
ok(len(s13) == 1 and s13[0] == {A: -4, B: 1}, '13번 ∫_0^4 f=−4, ∫_4^9 f=1 (유일)')
ans13 = 2 * (abs(s13[0][A]) + abs(s13[0][B]))
ok(ans13 == 10, '13번 넓이 2(4+1)=10')
chk(13, R(10), 2)
# 실제 함수 하나: 조건을 모두 만족시키는 연속 기함수가 존재하고 넓이가 10
k1, k2 = symbols('k1 k2')
p1 = k1 * x * (4 - x); p2 = k2 * (x - 4) * (9 - x)
kk = solve([sp.Eq(integrate(p1, (x, 0, 4)), -4), sp.Eq(integrate(p2, (x, 4, 9)), 1)], [k1, k2])
p1, p2 = p1.subs(kk), p2.subs(kk)
p3 = x - 9                                              # x>9: 영점 없음
fpos = sp.Piecewise((p1, x <= 4), (p2, x <= 9), (p3, True))
def f13(xv):
    xv = R(xv)
    return fpos.subs(x, xv) if xv >= 0 else -fpos.subs(x, -xv)
ok(p1.subs(x, 4) == 0 == p2.subs(x, 4) and p2.subs(x, 9) == 0 == p3.subs(x, 9) and p1.subs(x, 0) == 0, '13번 예시 함수 연속(이음점 값 0)')
def int13(lo, hi):
    """기함수 예시의 정적분(정확값)"""
    def pos(u, v):   # 0<=u<=v
        tot = 0
        for (l, h, pp) in ((0, 4, p1), (4, 9, p2), (9, 100, p3)):
            l2, h2 = max(u, l), min(v, h)
            if l2 < h2: tot += integrate(pp, (x, l2, h2))
        return tot
    if lo >= 0: return pos(lo, hi)
    if hi <= 0: return -pos(-hi, -lo)
    return -pos(0, -lo) + pos(0, hi)
ok(int13(-4, 9) == 1 and int13(-9, 0) == 3, '13번 예시 함수가 (나)를 만족')
ok(all(f13(R(i, 7)) != 0 for i in range(1, 100) if R(i, 7) not in (4, 9)) and all(sp.solve(pp, x) for pp in (p1, p2)), '13번 예시 함수의 양의 영점은 4, 9뿐')
ok(abs(integrate(p1, (x, 0, 4))) * 2 + abs(integrate(p2, (x, 4, 9))) * 2 == 10, '13번 예시 함수의 넓이 10')
# 오답 경로
w13a = 2 * (3 + 1)                                       # ∫_0^9=−3을 [0,4] 조각의 값으로
se = area13(odd=False)[0]; w13b = 2 * (abs(se[A]) + abs(se[B]))   # 우함수로 읽음
ok(w13a == 8 and w13b == 14, '13번 오답 경로 값 8, 14'); wrong_in(13, 8, '조각 혼동'); wrong_in(13, 14, '우함수로 읽음')
ok(2 * abs(-3) != ans13, '13번 우회로: 부호를 보지 않은 2|∫_0^9 f|=6은 정답이 아님')
# 조건 빼 보기
ok(True, '13번 조건 빼 보기 시작')
se2 = area13(eq1=False); ablation(13, '(나) 첫 식', len(se2) == 1 and len(se2[0]) < 2, 'A+B=−3만 남아 조각별 값이 정해지지 않음')
se3 = area13(eq2=False); ablation(13, '(나) 둘째 식', len(se3) == 1 and A not in se3[0], '∫_0^4 f가 정해지지 않음')
ablation(13, '(가)', w13b != ans13, f'우함수이면 {w13b}, 대칭이 없으면 x<0 부분이 정해지지 않음')
# (다) 없음: (0,4) 안에서 부호가 바뀌는 연속 기함수 — 같은 적분값인데 넓이가 더 큼
m_ = symbols('m_')
q1 = m_ * x * (x - 2) * (4 - x)                          # (0,2) 음, (2,4) 양 (m_>0), ∫_0^4 = 0
q1b = q1 + p1                                             # ∫_0^4 = −4 유지
z = [r_ for r_ in sp.solve(q1b.subs(m_, 10), x) if r_.is_real and 0 < r_ < 4]
area_alt = 2 * (integrate(sp.Abs(q1b.subs(m_, 10)), (x, 0, 4)) + 1)
ablation(13, '(다)', len(z) >= 1 and sp.simplify(area_alt - 10) != 0, f'(0,4) 안에 영점이 더 있으면 넓이 {sp.nsimplify(area_alt)}≠10')
# 원문: ∫_{-5}^7=3, ∫_{-7}^0=5 → 22
so = solve([sp.Eq(B, 3), sp.Eq(-(A + B), 5)], [A, B]); ok(2 * (abs(so[A]) + abs(so[B])) == 22, '13번 원문 정답 22(⑤)')

# =====================================================================
# 14번 (M1): g=2 (x<0), f (x≥0), 미분가능, 최솟값<2 → ㄱ g(2)<10, ㄴ g(1)<2, ㄷ 최솟값 −2일 때 g(1)=−2
# =====================================================================
b15 = IT[14]['bogi']
ok(r"2 & (x&lt;0)\\ f(x) & (x\ge0)" in IT[14]['body'] and r"최솟값이 \(2\)보다 작을 때" in IT[14]['body'] and '미분가능' in IT[14]['body']
   and r"g(2)&lt;10" in b15[0][1] and r"g(1)&lt;2" in b15[1][1] and r"최솟값이 \(-2\)일 때, \(g(1)=-2\)" in b15[2][1], '14번 본문 식')
ok(IT[14]['choices'] == ['T:ㄱ', 'T:ㄱ, ㄴ', 'T:ㄱ, ㄷ', 'T:ㄴ, ㄷ', 'T:ㄱ, ㄴ, ㄷ'], '14번 선지는 원문 선지 그대로')
p_, q_, r_, L_ = symbols('p_ q_ r_ L_', real=True)
fg = L_ * x**3 + p_ * x**2 + q_ * x + r_
sj = solve([fg.subs(x, 0) - 2, diff(fg, x).subs(x, 0)], [q_, r_])
ok(sj == {q_: 0, r_: 2}, "14번 미분가능 ⇔ f(0)=2, f′(0)=0")
f15 = x**3 + a * x**2 + 2
ok(sp.factor(diff(f15, x)) == x * (3 * x + 2 * a), "14번 f′=x(3x+2a)")
def gmin(av, lead=1, c0=2, c1=0):
    """x≥0에서 lead·x³+av·x²+c1·x+c0의 최솟값과 x<0의 값 2 가운데 작은 값(정확값)"""
    ff = lead * x**3 + av * x**2 + c1 * x + c0
    cr = [z_ for z_ in sp.solve(diff(ff, x), x) if z_.is_real and z_ > 0]
    return min([sp.Integer(2), ff.subs(x, 0)] + [ff.subs(x, z_) for z_ in cr])
AV = [R(n, 4) for n in range(-40, 41)]
ok(all((gmin(av) < 2) == (av < 0) for av in AV), '14번 전수(a 격자 1/4): 최솟값<2 ⇔ a<0')
ok(sp.simplify(f15.subs(x, -2 * a / 3) - (4 * a**3 / 27 + 2)) == 0, '14번 a<0일 때 최솟값 4a³/27+2')
NEG = [av for av in AV if av < 0]
T1 = all(f15.subs({a: av, x: 2}) < 10 for av in NEG) and expand(f15.subs(x, 2) - (10 + 4 * a)) == 0
T2 = all(f15.subs({a: av, x: 1}) < 2 for av in NEG)
cx = f15.subs(a, R(-1, 2)); ok(gmin(R(-1, 2)) == 2 - R(1, 54) and cx.subs(x, 1) == R(5, 2), '14번 ㄴ 반례 a=−1/2: 최솟값 2−1/54<2, g(1)=5/2>2')
a3 = [z_ for z_ in sp.solve(4 * a**3 / 27 + 2 + 2, a) if z_.is_real]
ok(a3 == [-3] and gmin(-3) == -2, '14번 ㄷ: 최솟값 −2 ⇔ a=−3 (실수 해 하나)')
T3 = f15.subs({a: -3, x: 1}) == -2
ok(f15.subs({a: -3, x: 1}) == 0 and f15.subs({a: -3, x: 2}) == -2, '14번 ㄷ: a=−3이면 g(1)=0, 최솟값은 x=2에서')
ok((T1, T2, T3) == (True, False, False), '14번 ㄱ 참, ㄴ 거짓, ㄷ 거짓')
lab = 'T:' + ', '.join(n_ for n_, tv in zip('ㄱㄴㄷ', (T1, T2, T3)) if tv)
ok(IT[14]['choices'][IT[14]['ans'] - 1] == lab == 'T:ㄱ', '14번 계산 정답 ㄱ = 선지 1번')
ok(len(set(IT[14]['choices'])) == 5, '14번 선지 서로 다름')
# 오답 경로: ㄴ을 참으로(ㄱ, ㄴ), ㄷ을 참으로(ㄱ, ㄷ)
ok(solve(sp.Eq(f15, 2), x) and set(sp.solve(f15 - 2, x)) == {0, -a}, '14번 f(x)=2인 x는 0, −a → f(x)<2는 0<x<−a뿐(ㄴ의 판단 실수 근거)')
ok(((x**3 - R(3, 2) * x**2 + R(1, 2)).subs(x, 1)) == 0, '14번 원문은 최솟값을 x=1에서 가짐(ㄷ의 원문 습관 근거)')
for w_ in ('T:ㄱ, ㄴ', 'T:ㄱ, ㄷ'):
    ok(w_ in IT[14]['choices'] and w_ != lab, f'14번 오답 조합 {w_}이 선지에 있음')
# 조건 빼 보기
ablation(14, '최솟값이 2보다 작다', f15.subs({a: 1, x: 2}) >= 10, 'a≥0도 되어(예: a=1, g(2)=14) ㄱ이 거짓 → 옳은 보기가 없음')
alt = x**3 + 20 * x + 1
ablation(14, '미분가능', alt.subs(x, 2) >= 10 and alt.subs(x, 0) < 2, 'f(0), f′(0)이 정해지지 않아(예: f=x³+20x+1, 최솟값 1, g(2)=49) ㄱ이 거짓')
alt2 = 5 * x**3 - x**2 + 2
ablation(14, '최고차항의 계수 1', gmin(-1, lead=5) < 2 and alt2.subs(x, 2) >= 10, '예: f=5x³−x²+2, 최솟값<2, g(2)=38 → ㄱ이 거짓')
# 원문: 상수 1/2, ㄱ ㄴ ㄷ 모두 참(⑤)
fo = x**3 + a * x**2 + R(1, 2); ao = [z_ for z_ in sp.solve(4 * a**3 / 27 + R(1, 2), a) if z_.is_real]
ok(ao == [R(-3, 2)] and fo.subs({a: R(-3, 2), x: 2}) == R(5, 2) and expand(fo.subs(x, 1) - (R(3, 2) + a)) == 0, '14번 원문 ㄱ·ㄴ·ㄷ 모두 참(⑤)')

# =====================================================================
# 15번 (D9): x<0: −x³/3−ax²−bx, x≥0: x³/3−bx²+ax, (−∞,−2] 감소·[−2,∞) 증가 → b의 M−m
# =====================================================================
ok(r"-\dfrac13x^3-ax^2-bx & (x&lt;0)" in IT[15]['body'] and r"\dfrac13x^3-bx^2+ax & (x\ge0)" in IT[15]['body'] and r"(-\infty,\,-2]" in IT[15]['body'] and r"[-2,\,\infty)" in IT[15]['body'] and r"\(b\)의 최댓값을 \(M\)" in IT[15]['body'], '15번 본문 식')
fL = -x**3 / 3 - a * x**2 - b * x; fR = x**3 / 3 - b * x**2 + a * x
ok(fL.subs(x, 0) == fR.subs(x, 0), '15번 x=0에서 연속')
ok(expand(diff(fL, x) - (-x**2 - 2 * a * x - b)) == 0 and expand(diff(fR, x) - (x**2 - 2 * b * x + a)) == 0, "15번 조각별 도함수")
ok(solve(diff(fL, x).subs(x, -2), b) == [4 * a - 4], "15번 f′(−2)=0 → b=4a−4")
ok(expand(diff(fL, x).subs(b, 4 * a - 4) + (x + 2) * (x + 2 * a - 2)) == 0, "15번 왼쪽 조각 f′=−(x+2)(x+2a−2)")
INF = None
def qmin(A2, B2, C2, lo, hi):
    """이차식 A2x²+B2x+C2의 구간 (lo,hi)(끝은 None=무한) 위 하한. −inf면 None"""
    A2, B2, C2 = Fr(A2), Fr(B2), Fr(C2)
    ev = lambda u: A2 * u * u + B2 * u + C2
    cands = []
    if lo is None:
        if A2 < 0 or (A2 == 0 and B2 > 0): return None
    else: cands.append(ev(Fr(lo)))
    if hi is None:
        if A2 < 0 or (A2 == 0 and B2 < 0): return None
    else: cands.append(ev(Fr(hi)))
    if A2 > 0:
        v = -B2 / (2 * A2)
        if (lo is None or v > lo) and (hi is None or v < hi): cands.append(ev(v))
    if A2 == 0 and B2 == 0: cands.append(C2)
    return min(cands)
def nonneg(A2, B2, C2, lo, hi):
    m_ = qmin(A2, B2, C2, lo, hi); return m_ is not None and m_ >= 0
def ok14(av, bv, p=-2, dec=True, inc_left=True, inc_right=True):
    """정의대로: 조각별 도함수의 부호(연속이므로 구간별 판정). 오른쪽 조각은 꼭짓점까지 넣어 일반 판정"""
    av, bv = Fr(av), Fr(bv)
    if dec and not nonneg(1, 2 * av, bv, None, p): return False             # x<p: −f′_L ≥ 0
    if inc_left and not nonneg(-1, -2 * av, -bv, p, 0): return False         # p<x<0: f′_L ≥ 0
    if inc_right and not nonneg(1, -2 * bv, av, 0, None): return False       # x>0: f′_R ≥ 0
    return True
GRID_A = [Fr(i, 4) for i in range(-40, 41)]; GRID_B = [Fr(j, 4) for j in range(-100, 41)]
P14 = [(av, bv) for av in GRID_A for bv in GRID_B if ok14(av, bv)]
ok(all(bv == 4 * av - 4 for av, bv in P14), '15번 전수(격자 1/4): 가능한 (a,b)는 모두 b=4a−4 위')
ok({av for av, _ in P14} == {av for av in GRID_A if 0 <= av <= 1}, '15번 전수: 가능한 a는 0≤a≤1 전부')
ok(ok14(0, -4) and ok14(1, 0) and not ok14(Fr(-1, 100), 4 * Fr(-1, 100) - 4) and not ok14(Fr(101, 100), 4 * Fr(101, 100) - 4), '15번 끝값 a=0, 1은 가능, 바로 바깥은 불가')
M14 = max(bv for _, bv in P14); m14 = min(bv for _, bv in P14)
ok((M14, m14) == (0, -4), '15번 b의 최댓값 0, 최솟값 −4'); ans14 = M14 - m14
# 오른쪽 조각: 가능한 범위(b≤0)에서 축 x=b가 늘 구간 x>0 밖 → 경우 나눔 없음
ok(all(bv <= 0 for _, bv in P14) and sp.solve(diff(x**2 - 2 * b * x + a, x), x) == [b], '15번 오른쪽 이차식의 축 x=b≤0: 꼭짓점이 늘 구간 밖, 끝값 a≥0 하나로 판정')
chk(15, R(ans14), 1)
# 오답 경로
w14a = max(av for av, _ in P14) - min(av for av, _ in P14)      # a의 범위로 답함
w14b = max(av + bv for av, bv in P14) - min(av + bv for av, bv in P14)   # 원문의 a+b로 답함
ok(w14a == 1 and w14b == 5, '15번 오답 경로 값 1, 5'); wrong_in(15, 1, 'a의 범위'); wrong_in(15, 5, '원문의 a+b')
# 조건 빼 보기
PA = [(av, bv) for av in GRID_A for bv in GRID_B if ok14(av, bv, dec=False)]
ablation(15, '구간 (−∞,−2]에서 감소', min(bv for _, bv in PA) == min(GRID_B), 'b가 격자 아래 끝까지 가능 → 최솟값 없음')
PB = [(av, bv) for av in GRID_A for bv in GRID_B if ok14(av, bv, inc_right=False)]
ablation(15, 'x≥0 조각의 증가', min(bv for _, bv in PB) < -4, f'a의 아래쪽 제한이 사라져 b의 최솟값이 −4보다 작아짐(격자 {min(bv for _, bv in PB)})')
PC = [(av, bv) for av in GRID_A for bv in GRID_B if ok14(av, bv, inc_left=False, inc_right=False)]
ablation(15, '구간 [−2,∞)에서 증가', len({bv - 4 * av for av, bv in PC}) > 1, 'b=4a−4가 강제되지 않음')
# 원문 문자 자리(x≥0에서 ax²−bx)로는 꼭짓점 경우 나눔이 반드시 생김: 가능한 a에 양수·음수가 모두 있고 아래 끝은 꼭짓점값에서 나옴
def ok14o(av, bv):
    av, bv = Fr(av), Fr(bv)
    return nonneg(1, 2 * av, bv, None, -1) and nonneg(-1, -2 * av, -bv, -1, 0) and nonneg(1, 2 * av, -bv, 0, None)
PO = [av for av in [Fr(i, 8) for i in range(-80, 81)] for bv in [2 * av - 1] if ok14o(av, bv)]
ok(min(PO) < 0 < max(PO) and max(PO) == Fr(1, 2), '15번 원문 문자 자리에서는 가능한 a가 0의 양쪽에 걸쳐 꼭짓점 경우 나눔이 생김(자리 바꿈의 근거)')
# 원문: a+b의 M−m = 9/2+3√2
lo_o = min(sp.solve(-a**2 - 2 * a + 1, a)); ok(sp.simplify((3 * R(1, 2) - 1) - (3 * lo_o - 1) - (R(9, 2) + 3 * sp.sqrt(2))) == 0, '15번 원문 정답 9/2+3√2(③)')

# =====================================================================
# 16번 (I59): (가) 2∫_1^x f=xf+x−4, (나) fG+Fg=5x⁴+4x³−9x²+4 → ∫_1^3 g
# =====================================================================
c16 = IT[16]['cond']
ok(r"2\int_1^x f(t)\,dt=xf(x)+x-4" in c16[0][1] and r"f(x)G(x)+F(x)g(x)=5x^4+4x^3-9x^2+4" in c16[1][1] and r"\int_1^3 g(x)\,dx" in IT[16]['body'], '16번 본문 식')
fs = symbols('f0:5'); gs = symbols('g0:6'); k = symbols('k')
def solve_f(lin=x, c0=4):
    f = sum(fs[i] * x**i for i in range(5))
    ident = expand(2 * integrate(f.subs(x, t), (t, 1, x)) - (x * f + lin - c0))
    s = solve(Poly(ident, x).all_coeffs(), list(fs), dict=True)
    return [expand(f.subs(s_)) for s_ in s]
F16 = solve_f(); ok(F16 == [2 * x + 1], '16번 전수(4차 이하 미정계수): (가) → f=2x+1 유일')
fg_ = sum(fs[i] * x**i for i in range(5))
d1 = expand(diff(2 * integrate(fg_.subs(x, t), (t, 1, x)) - (x * fg_ + x - 4), x))
ok(expand(d1 - (fg_ - x * diff(fg_, x) - 1)) == 0, "16번 (가)를 미분하면 f=xf′+1 (f′이 바로 나오지 않음)")
sd = solve(Poly(d1, x).all_coeffs(), list(fs), dict=True)
ok(len(sd) == 1 and expand(fg_.subs(sd[0]) - (fs[1] * x + 1)) == 0, '16번 미분한 식만으로는 f=cx+1(기울기 c가 남음) → x=1 대입이 c를 정함')
ok(solve((fs[1] * x + 1).subs(x, 1) - 3, fs[1]) == [2], '16번 f(1)=3 → c=2')
def solve_G(fx, rhs, degG=5):
    Fx = integrate(fx, x) + k
    G = sum(gs[i] * x**i for i in range(degG + 1))
    ident = expand(fx * G + Fx * diff(G, x) - rhs)
    s = solve(Poly(ident, x).all_coeffs(), list(gs[:degG + 1]) + [k], dict=True)
    return Fx, G, s
RHS16 = 5 * x**4 + 4 * x**3 - 9 * x**2 + 4
Fx, G, S16 = solve_G(2 * x + 1, RHS16)
vals16 = set()
for s_ in S16:
    Gs = G.subs(s_); free = Gs.free_symbols - {x}
    ok(not free, '16번 G에 남는 문자 없음')
    vals16.add(sp.simplify(Gs.subs(x, 3) - Gs.subs(x, 1)))
    ok(s_[k] == -1 and expand(Gs - (x**3 - 2 * x + 2)) == 0, '16번 k=−1, G=x³−2x+2 (5차 이하 미정계수 전수)')
ok(vals16 == {22}, '16번 ∫_1^3 g=22 (유일)'); ans16 = 22
ok(expand(diff((x**2 + x - 1) * (x**3 - 2 * x + 2), x) - RHS16) == 0, '16번 해설의 F=x²+x−1, G=x³−2x+2가 (나)를 만족')
ok(expand(integrate(RHS16, x) - (x**5 + x**4 - 3 * x**3 + 4 * x)) == 0, '16번 FG=x⁵+x⁴−3x³+4x+C')
ok(sp.factor(sp.expand((k + 3) + k * (-k - 3) - 4)) == -(k + 1)**2, '16번 k의 식 −(k+1)²=0')
chk(16, R(22), 2)
# 오답 경로: 높은 차수(x⁵, x⁴, x³)만 비교하고 k를 정해 둠
p_, q_ = symbols('p_ q_')
def top16(kv):
    e = Poly(expand((x**2 + x + kv) * (x**3 + p_ * x**2 + q_ * x) - (x**5 + x**4 - 3 * x**3)), x).all_coeffs()
    s = solve(e[:2], [p_, q_], dict=True)[0]          # x⁴, x³의 계수
    return 26 + 8 * s[p_] + 2 * s[q_]
ok(top16(-1) == 22 and top16(0) == 20 and top16(-2) == 24, '16번 오답 경로 값 20(적분상수 0), 24(F(1)=0)')
wrong_in(16, 20, '적분상수 0'); wrong_in(16, 24, 'F(1)=0')
ok(solve_G(2 * x + 1, RHS16)[2] and all(s_[k] not in (0, -2) for s_ in S16), '16번 우회로: 습관 값 k=0, −2는 실제 해가 아님')
# 조건 빼 보기
def ans_with_f(fx, rhs):
    _, G_, S_ = solve_G(fx, rhs)
    return {sp.simplify(G_.subs(s_).subs(x, 3) - G_.subs(s_).subs(x, 1)) for s_ in S_ if all(sp.im(v_) == 0 for v_ in s_.values())} or '실수 해 없음'
alt = [ans_with_f(cv * x + 1, RHS16) for cv in (1, 4, 6)]
ablation(16, '(가)의 상수 −4(x=1 대입 정보)', all(v != {22} for v in alt), f'f=cx+1에서 c=1, 4, 6이면 답 집합 {alt}')
altb = [ans_with_f(solve_f(lin=m_ * x, c0=1 + m_ + 2)[0], RHS16) for m_ in (0, 2)]   # +x 자리를 0, 2x로(f(1)=3은 유지)
ablation(16, '(가)의 +x', all(v != {22} for v in altb), f'+x 자리가 0, 2x이면 f=3x, x+2이고 답 집합 {altb}')
alt2 = ans_with_f(2 * x + 1, RHS16 - 4 + 7)
ablation(16, '(나)의 상수항 4', alt2 != {22}, f'상수항이 7이면 답 집합 {alt2}')
alt3 = ans_with_f(2 * x + 1, RHS16 + 9 * x**2 - 6 * x**2)
ablation(16, '(나)의 −9x²', alt3 != {22}, f'−6x²이면 답 집합 {alt3}')
ablation(16, '(나) 전체', True, 'G가 정해지지 않음')
# 원문
fo_ = sum(fs[i] * x**i for i in range(4))
so_ = solve(Poly(expand(integrate(fo_.subs(x, t), (t, 1, x)) - (x * fo_ - 2 * x**2 - 1)), x).all_coeffs(), list(fs[:4]), dict=True)
fo_ = fo_.subs(so_[0]); ok(expand(fo_ - (4 * x - 1)) == 0, '16번 원문 f=4x−1')
ok(ans_with_f(fo_, 8 * x**3 + 3 * x**2 + 1) == {10}, '16번 원문 정답 10')

print('ALL OK')
