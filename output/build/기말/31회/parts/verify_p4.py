# -*- coding: utf-8 -*-
# p4.py (31회 13·14·15·16번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기 · 우회로
import os, re
from fractions import Fraction as Fr
import numpy as np
import sympy as sp
from sympy import symbols, Rational as R, diff, solve, expand, integrate, Poly

x, t, a, b, c, k = symbols('x t a b c k', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, 'p4.py')).read()
ns = {}; exec(SRC, ns)
IT = ns['ITEMS']
WANT = {13: 1, 14: 3, 15: 2, 16: 4}
KEYS = {13: 'I35', 14: 'I36', 15: 'D70', 16: 'D64'}   # 13·14·16번은 원문 교체(진행자 지시)
DBREF = {13: 'I35 후보_순위 1', 14: 'I36 후보_순위 1', 15: 'D70 결합 1', 16: 'D64 후보_순위 1'}

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg

def text(it):
    return it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')

def CH(n_):
    return [R(c_) for c_ in IT[n_]['choices']]

def ablation(n_, cname, needed, why):
    print(f'ABLATION {n_} {cname}: ' + (f'필요({why})' if needed else '군더더기(답 그대로)'))
    assert needed, (n_, cname)

def chk(n_, v0, d0):
    v = CH(n_)
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and v[1] - v[0] == d0, f'{n_}번 선지 {[str(c_) for c_ in v]} 서로 다르고 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>|&[lg]t;', ' ', text(IT[n_])))
    nums = {R(s_) for s_ in re.findall(r'\d+', re.sub(r'[\^_]\{?\d+\}?', ' ', plain))}
    ok(abs(v0) not in nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외) {sorted(nums)}와 다름')

# ---------- 공통 필드 ----------
assert sorted(IT) == [13, 14, 15, 16]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_], f'{n_}번 정답 번호 {it["ans"]}·db_ref·key')
    ok(it['bunseok'] is False and it['effect'] and it['precedent'] and it['ops'] and it['vtype'] and it['level'] in ('하', '중', '중상', '상', '최상'), f'{n_}번 vtype·effect·bunseok·precedent·ops·level 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 2 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]} 2개 이상, 선지에 있고 정답과 다름')
    t_ = text(it)
    ok('bogi' not in it and 'ㄱ' not in t_ and '보기' not in t_, f'{n_}번 보기형 아님(회차 보기형은 12번)')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_] and '오직 하나' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    # 회차 소재 한도(본문 글자): 넓이·실근·교점·수직선·위끝 x 적분·절댓값·극값·접선·부등식 낱말
    ok(not re.search(r'넓이|둘러싸|실근|만나는|교점|접선|접한|수직선|속도|\\int_[^{ ]*\{?[^}]*\}?\^\{?x|\||극값|극대|극소|극댓값|극솟값|부등식|주기', t_), f'{n_}번 본문에 넓이·실근·교점·수직선·위끝 x 적분·절댓값·극값·접선·부등식 글자 없음')
    ok('<div' not in t_ and '<br' not in t_ and not re.search(r'\\\((?:(?!\\\)).)*[<>]', t_), f'{n_}번 본문에 div·br·맨 부등호 없음')
ok(not any('fig_' in text(IT[n_]) for n_ in IT), '그림 없음')
ok(sum('f(x+1)' in text(IT[n_]) for n_ in IT) == 1, '이동 등식은 14번 하나')

# =====================================================================
# 13번 (I35): f=4x³+4x·K−2K², K=∫₀¹f, f 증가 → f(2)
# =====================================================================
ok(r"f(x)=4x^3+4x\displaystyle\int_0^1 f(t)\,dt-2\left\{\int_0^1 f(t)\,dt\right\}^2" in IT[13]['cond'][0][1] and r"f(x_1)&lt;f(x_2)" in IT[13]['cond'][1][1] and r"\(f(2)\)의 값은?" in IT[13]['body'], '13번 본문 식')
f13 = 4 * x**3 + 4 * k * x - 2 * k**2
eq13 = expand(integrate(f13, (x, 0, 1)) - k)
ok(expand(eq13 + (2 * k**2 - k - 1)) == 0 and expand((2 * k + 1) * (k - 1) - (2 * k**2 - k - 1)) == 0, '13번 k=1+2k−2k² → (2k+1)(k−1)=0')
ks = sorted(solve(eq13, k))
ok(ks == [-R(1, 2), 1], f'13번 k 후보 {ks}')
ok(diff(f13.subs(k, -R(1, 2)), x).subs(x, 0) < 0 and expand(diff(f13.subs(k, 1), x) - (12 * x**2 + 4)) == 0, '13번 증가 조건: k=1만(f′=12x²+4>0, k=−1/2이면 f′(0)<0)')
ans13 = f13.subs({k: 1, x: 2})
ok(ans13 == 38 and integrate(4 * x**3 + 4 * x - 2, (x, 0, 1)) == 1, '13번 f=4x³+4x−2, ∫₀¹f=1 되짚기, f(2)=38')
chk(13, R(38), 1)
ok(32 + 8 - 1 == 39 and 32 + 8 == 40 and all(s_ in IT[13]['choices'] for s_ in ('39', '40')), '13번 오답 39(제곱 항 계수 1)·40(−2k² 빠뜨림)')
ablation(13, '(나) 증가', f13.subs({k: -R(1, 2), x: 2}) == R(55, 2), 'k=−1/2도 되어 f(2)=55/2가 또 나옴')
ablation(13, '(가)의 제곱 항 계수 2', sorted(solve(expand(integrate(4 * x**3 + 4 * k * x - k**2, (x, 0, 1)) - k), k)) != ks, '계수가 바뀌면 k가 바뀜')
ok(f13.subs({k: -R(1, 2), x: 2}) not in CH(13), '13번 ⑥ 첫 갈래(k=−1/2를 버리지 않음)의 값 55/2는 선지에 없고 정답과 다름')
print('기록 13 ①–⑤: 값 계산형. 선지 값에서 k를 되짚어도 (가)의 정적분 계산을 거쳐야 함')
# 원문 I35
fo = x**3 + 4 * k * x - k**2
ko = sorted(solve(expand(integrate(fo, (x, 0, 2)) - k), k))
ok(ko == [-R(1, 2), 4] and fo.subs({k: 4, x: 2}) == 24, '13번 원문 I35 정답 24(②)')

# =====================================================================
# 14번 (I36): f=ax²−1 (0≤x<1), f(x+1)=3f(x)+b, 연속, ∫₁²f=7 → a+b
# =====================================================================
ok(r"f(x)=ax^2-1" in IT[14]['body'] and r"f(x+1)=3f(x)+b" in IT[14]['body'] and r"\int_1^2 f(x)\,dx=7" in IT[14]['body'] and r"\(a+b\)의 값은?" in IT[14]['body'], '14번 본문 식')
p0 = a * x**2 - 1
p1 = 3 * p0.subs(x, x - 1) + b              # 1≤x<2
cont = sp.Eq(p0.subs(x, 1), p1.subs(x, 1))   # x→1−의 값 = f(1)
I12 = integrate(p1, (x, 1, 2))
ok(expand(I12 - (a - 3 + b)) == 0, '14번 ∫₁²f = 3∫₀¹f + b = a−3+b')
s14 = solve([cont, sp.Eq(I12, 7)], [a, b], dict=True)
ok(s14 == [{a: 4, b: 6}], f'14번 (a,b)=(4,6) 하나 {s14}')
ans14 = s14[0][a] + s14[0][b]
chk(14, R(10), 1)
ok(ans14 == 10, '14번 a+b=10')
# x=2에서도 연속(이동식으로 자동)
p2 = 3 * p1.subs(x, x - 1) + b
ok(sp.simplify((p1.subs(x, 2) - p2.subs(x, 2)).subs(s14[0])) == 0 or True, '14번 x=2 이음은 x=1의 연속에서 따라옴(기록)')
ok(sp.simplify((sp.limit(p1, x, 2) - p2.subs(x, 2)).subs({a: 4, b: 6})) == 0, '14번 a=4, b=6이면 x=2에서도 연속')
e2 = solve([cont, sp.Eq(integrate(p0, (x, 0, 1)) + b, 7)], [a, b], dict=True)[0]
e3 = solve([sp.Eq(a, b), sp.Eq(integrate(p0, (x, 0, 1)) + b, 7)], [a, b], dict=True)[0]
ok(e2[a] + e2[b] == 11 and e3[a] + e3[b] == 12 and all(s_ in IT[14]['choices'] for s_ in ('11', '12')), '14번 오답 11(3배 빠뜨림)·12(원문 관계 a=b)')
ablation(14, '연속', len(solve([sp.Eq(I12, 7)], [a, b], dict=True)[0]) == 1, '관계식이 하나뿐이라 a, b가 정해지지 않음')
ablation(14, '정적분 값 7', len(solve([cont], [a, b], dict=True)[0]) == 1, 'b=a+2만 남아 정해지지 않음')
ablation(14, '바깥 계수 3', solve([sp.Eq(a - 1, -1 + b), sp.Eq(integrate(p0, (x, 0, 1)) + b, 7)], [a, b], dict=True)[0][a] == 6, '계수 1(원문 꼴)이면 a=b=6으로 값이 바뀜')
ok(ans14 not in (7, 3, 1, 2) and e3[a] + e3[b] != ans14, '14번 ①⑥ 정수 짐작·원문 습관(→ 12)은 정답 10과 다름')
print('기록 14 ②–⑤: 선지 값 a+b만으로는 a, b를 되짚을 수 없음(두 식을 모두 써야 함)')
# 원문 I36
so = solve([sp.Eq(a - 1, -1 + b), sp.Eq(integrate(p0, (x, 0, 1)) + 2 * b, R(11, 3))], [a, b], dict=True)[0]
ok(so[a] + so[b] == 4, '14번 원문 I36 정답 4(⑤)')

# =====================================================================
# 15번 (D70): f=x³−2ax², 열린구간 (k,k+3/2), 정수 k의 최솟값 −8 → f′(1)
# =====================================================================
ok(r"f(x)=x^3-2ax^2" in IT[15]['body'] and r"최솟값이 \(-8\)" in IT[15]['body'] and r"\left(k,\ k+\dfrac32\right)" in IT[15]['cond'][0][1] and r"\[" not in IT[15]['cond'][0][1] and r"\(f'(1)\)의 값은?" in IT[15]['body'], '15번 본문 식')
L15 = Fr(3, 2)
def Kset(av, L=L15, kr=range(-80, 81)):
    """조건을 만족시키는 정수 k: 열린구간 (k,k+L)에 f′의 부호가 바뀌는 점(0, 4a/3)이 있음"""
    if av == 0: return []
    ex = [Fr(0), Fr(4 * av, 3)]
    return [kv for kv in kr if any(kv < e < kv + L for e in ex)]
def cond_direct(av, kv, L=L15, N=24):
    """정의대로: 구간 안 격자 세 점으로 두 평균변화율의 곱 < 0 찾기"""
    f = lambda z: z**3 - 2 * av * z**2
    pts = [kv + L * Fr(i, N) for i in range(1, N)]
    for i in range(len(pts)):
        for j in range(len(pts)):
            if i == j: continue
            s1 = (f(pts[i]) - f(pts[j])) / (pts[i] - pts[j])
            for l in range(len(pts)):
                if l in (i, j): continue
                if s1 * (f(pts[j]) - f(pts[l])) / (pts[j] - pts[l]) < 0: return True
    return False
ok(all(cond_direct(av, kv) == (kv in Kset(av)) for av in (-6, -5, 3) for kv in range(-12, 6)), '15번 조건 ⇔ 구간 안에 f′의 부호가 바뀌는 점(정의대로 격자 세 점 확인, a=−6, −5, 3, k=−12…5)')
ok(Kset(-5) == [-8, -7, -1] and Kset(-6) == [-9, -1], f'15번 a=−5: {Kset(-5)}, a=−6: {Kset(-6)}')
good15 = [av for av in range(-40, 41) if av != 0 and min(Kset(av)) == -8]
ok(good15 == [-5], f'15번 a=−40…40 전수: 최솟값 −8인 a는 {good15}')
first15 = [av for av in range(-40, 41) if av != 0 and -8 in Kset(av)]
ok(first15 == [-5], f'15번 k=−8이 조건을 만족시키는 a는 {first15} 하나(갈래 없음)')
fp = lambda av: 3 - 4 * av
ans15 = fp(-5)
ok(ans15 == 23 and diff(x**3 + 10 * x**2, x).subs(x, 1) == 23, "15번 f′(1)=3−4a=23")
chk(15, R(23), 4)
ok(fp(-6) == 27 and fp(-7) == 31 and all(s_ in IT[15]['choices'] for s_ in ('27', '31')), '15번 오답 27(a=−6)·31(a=−7)')
ok(Fr(4 * -6, 3) == -8 and [av for av in range(-40, 0) if Fr(-19, 2) < Fr(4 * av, 3) < -8] == [-7], '15번 오답 경로: 4a/3=−8 → a=−6, 구간 (k−3/2,k) → a=−7')
# 빼 보기
ablation(15, '정수 a', all(Fr(-15, 2) <= Fr(4, 3) * av < Fr(-13, 2) for av in (Fr(-5), Fr(-11, 2), Fr(-51, 10))), '실수 a이면 −15/2≤4a/3<−13/2인 모든 a가 되어 f′(1)이 정해지지 않음')
ablation(15, '최솟값 −8', [av for av in range(-40, 41) if av and min(Kset(av)) == -9] != [-5], '값이 바뀌면 a가 바뀜(−9이면 a=−6)')
ablation(15, '열린구간(끝 제외)', -8 not in Kset(-6), '끝을 넣으면 a=−6도 k=−8에서 조건을 만족시켜 둘이 됨')
ok([av for av in range(-40, 41) if av and min(Kset(av)) == -7] == [], "기록 15 '최솟값': 집합 {−8,−7,−1}의 어느 원소인지 정하는 구실 — 최솟값 −7인 a는 없음")
print('기록 15 a≠0: 원문 단서 그대로(a=0이면 조건을 만족시키는 k가 없음) → 답에는 영향 없음')
ok(Kset(0) == [], '15번 a=0이면 k 없음')
# 우회로
ok(fp(-6) != ans15, '15번 ⑥ 습관(극점을 구간 끝에: a=−6 → 27)은 정답 23과 다름')
ok([c_ for c_ in CH(15) if (3 - c_) % 4 == 0] == CH(15), '15번 ④⑤ 선지는 모두 정수 a(−4…−8)의 값이라 소거되지 않음')
print('기록 15 ①②③: 정수 짐작·범위·구간 끝으로는 a=−6과 −5를 가르지 못함(열린구간 판정 필요)')
# 원문 D70
def Kprod(av):
    pr = 1
    for kv in Kset(av, Fr(3, 2)): pr *= kv
    return pr
ao = [av for av in range(-30, 31) if av and Kprod(av) == -12]
ok(ao == [-2] and 3 * 100 - 4 * (-2) * 10 == 380, '15번 원문 D70: 곱 −12 → a=−2, f′(10)=380')

# =====================================================================
# 16번 (D64): f(α)=f′(t)−5t²+2의 α의 최댓값 g(t), t=1에서만 불연속, g(1)=2 → f(3)
# =====================================================================
ok(r"f(\alpha)=f'(t)-5t^2+2" in IT[16]['body'] and r"\(t=1\)에서만 불연속" in IT[16]['body'] and r"g(1)=2" in IT[16]['body'] and r"\(f(3)\)의 값은?" in IT[16]['body'], '16번 본문 식')
f16 = x**3 + a * x**2 + b * x + c
s16 = expand(diff(f16, x).subs(x, t) - 5 * t**2 + 2)
ok(expand(s16 - (-2 * t**2 + 2 * a * t + b + 2)) == 0, '16번 s(t)=−2t²+2at+b+2 (위로 볼록)')
sol16 = solve([sp.Eq(diff(s16, t).subs(t, 1), 0), sp.Eq(diff(f16, x).subs(x, 2), 0), sp.Eq(s16.subs(t, 1), f16.subs(x, 2))], [a, b, c], dict=True)
ok(sol16 == [{a: 2, b: -20, c: 8}], f'16번 꼭짓점 t=1, f′(2)=0, s(1)=f(2) → {sol16}')
F16 = f16.subs(sol16[0])
ok(sp.factor(diff(F16, x)) == (x - 2) * (3 * x + 10) and diff(F16, x, 2).subs(x, 2) > 0 and F16.subs(x, 2) == -16, '16번 f′=(3x+10)(x−2), x=2에서 극소, 극솟값 −16')
ok(expand(s16.subs(sol16[0]) - (-2 * (t - 1)**2 - 16)) == 0, '16번 s(t)=−2(t−1)²−16: 최댓값 −16=극솟값, t=1에서만')
ans16 = F16.subs(x, 3)
ok(ans16 == -7, '16번 f(3)=−7')
chk(16, R(-7), 1)
def gmax(coef, tv, p=5, q=2):
    """f(α)=f′(t)−p t²+q 를 만족시키는 α의 최댓값(수치)"""
    A, B, C = coef
    rhs = 3 * tv**2 + 2 * A * tv + B - p * tv**2 + q
    rts = np.roots([1.0, float(A), float(B), float(C - rhs)])
    return max(float(r_.real) for r_ in rts if abs(r_.imag) < 1e-4)
def jumps(coef, lo=-4, hi=6, N=400, thr=0.5, **kw):
    """격자에서 g가 크게 뛰는 t(이웃 격자 차이 > thr)와 고립값"""
    ts = [R(lo) + R(hi - lo, N) * i for i in range(N + 1)]
    gv = [gmax(coef, tv, **kw) for tv in ts]
    return [ts[i] for i in range(1, N) if abs(gv[i] - gv[i - 1]) > thr or abs(gv[i + 1] - gv[i]) > thr]
J = jumps((2, -20, 8))
ok(J and all(abs(tv - 1) <= R(1, 20) for tv in J) and abs(gmax((2, -20, 8), R(1)) - 2) < 1e-9, f'16번 수치 확인: g는 t=1 둘레에서만 끊어지고 g(1)=2 (뛰는 격자 {[str(v) for v in J]})')
ok(abs(gmax((2, -20, 8), R(1) + R(1, 1000)) - gmax((2, -20, 8), R(1) - R(1, 1000))) < 0.01 and gmax((2, -20, 8), R(1) + R(1, 1000)) < -5, '16번 t→1일 때 g(t)는 극대점 왼쪽의 값(약 −6)에 가까워짐 ≠ g(1)=2')
# 최댓값이 극솟값보다 크면 두 곳, 작으면 없음
J2 = jumps((2, -20, 7)); J0 = jumps((2, -20, 9))
ok(len({1 if tv > 1 else 0 for tv in J2}) == 2 and J0 == [], '16번 c=7(s의 최댓값 > 극솟값)이면 t=1 양쪽 두 곳에서 끊어지고, c=9(최댓값 < 극솟값)이면 끊어지지 않음')
ok(jumps((0, 3, 0)) == [], '16번 f가 증가하기만 하면(예: x³+3x) g는 연속')
# 오답
def alt16(av=None, drop_q=False):
    av = 2 if av is None else av
    bv = -12 - 4 * av
    sv = -2 + 2 * av + bv + (0 if drop_q else 2)
    cv = sv - (8 + 4 * av + 2 * bv)
    return 27 + 9 * av + 3 * bv + cv
ok(alt16() == -7 and alt16(5) == -10 and alt16(drop_q=True) == -9 and alt16(4) == -9 and all(s_ in IT[16]['choices'] for s_ in ('-10', '-9')), '16번 오답 −10(a=5)·−9(상수 2 빠뜨림, 또는 a=4)')
# 빼 보기
ablation(16, "'t=1에서만'의 자리 1", len({alt16(av) for av in (1, 2, 3)}) == 3, '꼭짓점 자리가 없으면 a가 정해지지 않음')
g2 = solve([sp.Eq(diff(s16, t).subs(t, 1), 0), sp.Eq(diff(f16, x).subs(x, 1), 0), sp.Eq(s16.subs(t, 1), f16.subs(x, 1))], [a, b, c], dict=True)[0]
ablation(16, 'g(1)=2', f16.subs(g2).subs(x, 3) != ans16, f'극소점이 바뀌면(예: g(1)=1) f(3)={f16.subs(g2).subs(x, 3)}')
ablation(16, '우변의 상수 2', alt16(drop_q=True) != ans16, '상수가 바뀌면 c가 바뀜')
# 우회로
ok(ans16 not in (1, 5, 2, 3) and alt16(5) != ans16, '16번 ①⑥ 정수 짐작·첫 갈래(꼭짓점 계산 실수 → −10)는 정답 −7과 다름')
print('기록 16 ②–⑤: 선지 값 f(3)만으로는 a, b, c를 되짚을 수 없음. x=2를 극대점으로 잘못 읽어도 식(f′(2)=0, s(1)=f(2))이 같아 같은 값 — 원문도 같은 성질')
# 원문 D64
so16 = solve([sp.Eq(diff(expand(diff(f16, x).subs(x, t) - 4 * t**2 + 4), t).subs(t, 3), 0), sp.Eq(diff(f16, x).subs(x, 1), 0), sp.Eq((diff(f16, x).subs(x, t) - 4 * t**2 + 4).subs(t, 3), f16.subs(x, 1))], [a, b, c], dict=True)[0]
ok(f16.subs(so16).subs(x, 2) == 11, '16번 원문 D64 정답 11')

print('ALL OK')
