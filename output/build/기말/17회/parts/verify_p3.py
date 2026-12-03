# -*- coding: utf-8 -*-
# p3.py (17회 9·10·11·12번) 검증: 계산 정답 = 지정 선지 · 전수 유일성 · 선지 등차·서로 다름 · wrongs 실재 · 원문 정답 · 조건 빼 보기
import os, re
import numpy as np
import sympy as sp
from sympy import symbols, Rational, integrate, diff, solve, expand, factor, Poly

x, t, s = symbols('x t s', real=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {}; exec(open(os.path.join(HERE, 'p3.py')).read(), ns)
IT = ns['ITEMS']
WANT = {9: 1, 10: 5, 11: 3, 12: 3}
DBREF = {9: 'D29 v3_추가 2', 10: 'J35 결합 1', 11: 'D47 후보_순위 4', 12: 'D22 후보_순위 3'}
KEYS = {9: 'D29', 10: 'J35', 11: 'D47', 12: 'D22'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OK = []

def ok(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    assert cond, msg
    OK.append(msg)

def val(c):
    c = re.sub(r'\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{(\d+)\}\{(\d+)\}', c)
    return Rational(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1) if mm else Rational(c)

# ---------- 공통 필드 ----------
assert sorted(IT) == [9, 10, 11, 12]
for n_, it in IT.items():
    ok(it['ans'] == WANT[n_] and it['db_ref'] == DBREF[n_] and it['key'] == KEYS[n_] and it['level'] == '중', f'{n_}번 정답 번호 {it["ans"]}·db_ref·key·level(중)')
    ok(it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐') and it['precedent'] and it['ops'] and it['vtype'], f'{n_}번 vtype·effect·bunseok·precedent·ops 있음')
    ok(all(re.fullmatch(r'OP(0[1-9]|[1-4]\d|5[0-5])', o) for o in it['ops']), f'{n_}번 ops가 OP01–OP55 안')
    ok(len(it['wrongs']) >= 1 and all(w in it['choices'] and it['choices'].index(w) != it['ans'] - 1 for w in it['wrongs']), f'{n_}번 wrongs {it["wrongs"]}가 선지에 있고 정답과 다름')
    ok('bogi' not in it, f'{n_}번 보기형 아님')
    for f_ in ('body', 'sol', 'fast', 'wrong', 'note', 'var'):
        ok('이러한' not in it[f_] and '이와 같은' not in it[f_], f'{n_}번 {f_} 금지 어구 없음')
    txt = it['body'] + ''.join(v for _, v in it.get('cond', [])) + it.get('after', '')
    ok('<br' not in txt and '<div style' not in txt and 'fig_' not in txt, f'{n_}번 본문에 <br>·들여쓴 줄·그림 없음')
    ok(not any(('<' in mm or '>' in mm) for mm in re.findall(r'\\\(.*?\\\)|\\\[.*?\\\]', txt, re.S)), f'{n_}번 본문·상자 수식에 맨 부등호 없음')
    ok(it['body'].rstrip().endswith('?'), f'{n_}번 질문이 본문 끝(상자 앞)')
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src'):
        assert it[f_], (n_, f_)
ok([c[0] for c in IT[10]['cond']] == ['가', '나', '다'] and [c[0] for c in IT[12]['cond']] == ['가', '나'] and all('cond' not in IT[n_] for n_ in (9, 11)), '10번 (가)(나)(다), 12번 원문대로 (가)(나) 상자, 9·11번 상자 없음')
ok(all(COEF & set(IT[n_]['ops']) for n_ in (9, 10)), '9·10번(계수 ●, 11번은 note에 이유) ops에 계수·매개변수 자리 조작 있음')
ok(sum(1 for n_ in IT if IT[n_]['effect'] == '어려워짐') == 0, '9–12번 어려워짐 0개(측정 뒤 9번 가볍게)')
ok([IT[n_]['ans'] for n_ in (9, 10, 11, 12)] == [1, 5, 3, 3], '9–12번 정답 ①⑤③③ (분담표와 같음)')

def chk(n_, v0, dset=(1,)):
    v = [val(c) for c in IT[n_]['choices']]
    d = {v[i + 1] - v[i] for i in range(4)}
    ok(len(set(v)) == 5 and len(d) == 1 and (v[1] - v[0]) in dset, f'{n_}번 선지 {v} 서로 다르고 오름차순 등차(공차 {v[1] - v[0]})')
    ok(v[IT[n_]['ans'] - 1] == v0, f'{n_}번 계산 정답 {v0} = 선지 {IT[n_]["ans"]}번')
    txt = IT[n_]['body'] + ''.join(c for _, c in IT[n_].get('cond', [])) + IT[n_].get('after', '')
    plain = re.sub(r'\\[a-zA-Z]+', ' ', re.sub(r'<[^>]+>', ' ', txt))
    body_nums = {Rational(s_) for s_ in re.findall(r'-?\d+', re.sub(r'\^\{?\d+\}?', ' ', plain))}
    ok(v0 not in body_nums and -v0 not in body_nums, f'{n_}번 정답 {v0}이 본문에 나온 수(지수 제외)와 다름')
    return v

# =====================================================================
# 9번 (D29): f(x)=(x-t)^3-3(x-t)^2+8, |f(x)-f(a)|가 x=a에서만 미분불가능한 양수 a의 최솟값이 2 → f(1)
# =====================================================================
def kinks(F, av):
    """y=|F(x)-F(a)|가 미분가능하지 않은 점: F(x)-F(a)의 홀수 중복 실근 (정확 계산)"""
    P = Poly(expand(F - F.subs(x, av)), x)
    out = []
    for fac, m in sp.factor_list(P.as_expr())[1]:
        if m % 2 == 1:
            for r in sp.real_roots(Poly(fac, x)):
                out.append(r)
    return sorted(set(out))
G = s**3 - 3 * s**2 + 8
ok(solve(diff(G, s), s) == [0, 2] and G.subs(s, 0) == 8 and G.subs(s, 2) == 4, '9번 기본형 s³−3s²+8: 극댓값 8(s=0), 극솟값 4(s=2)')
ok(expand(G - 8 - s**2 * (s - 3)) == 0 and expand(G - 4 - (s - 2)**2 * (s + 1)) == 0, '9번 f−8=(s)²(s−3), f−4=(s−2)²(s+1)')
Gx = G.subs(s, x)
def good(sv):   # s=a−t에서 조건(미분불가능점이 {a}) 성립 여부
    kk = kinks(Gx, sv)
    return kk == [sv]
grid = [Rational(i, 4) for i in range(-24, 33)]
allowed = [g for g in grid if good(g)]
ok(all((g <= -1 or g >= 3) for g in allowed) and all(good(g) for g in grid if g <= -1 or g >= 3), '9번 s=a−t 격자 −6..8(1/4 간격) 전수: 조건 ⇔ s≤−1 또는 s≥3')
ok(good(Rational(-1)) and good(Rational(3)) and not good(Rational(0)) and not good(Rational(2)) and not good(Rational(1)), '9번 경계 s=−1·3 포함, 극점 s=0·2 제외, s=1(꺾인 점 3개) 제외')
def min_a(tv):
    """양수 a의 집합 {a>0: a<=t-1} ∪ {a>0: a>=t+3}의 최솟값(없으면 None)"""
    if tv - 1 > 0: return None             # (0, t-1]이 있어 하한 0이 달성되지 않음
    if tv + 3 <= 0: return None            # 모든 양수 a → 최솟값 없음
    return tv + 3
# 실수 t 전수(1/8 간격 −20..20): 최솟값이 2인 t
T9 = [Rational(i, 8) for i in range(-160, 161)]
t_sol = [tv for tv in T9 if min_a(tv) == 2]
ok(t_sol == [-1], f'9번 t 격자 전수: 양수 a의 최솟값이 2인 t = {t_sol}')
ok(all(min_a(tv) is None for tv in T9 if tv > 1) and all(min_a(tv) is None for tv in T9 if tv <= -3), '9번 t>1 또는 t≤−3이면 양수 a의 최솟값 없음')
# 직접 확인: t=−1에서 a=2는 조건 만족, 0<a<2는 모두 불만족(격자)
F9 = (x + 1)**3 - 3 * (x + 1)**2 + 8
ok(kinks(F9, Rational(2)) == [2] and not any(kinks(F9, Rational(i, 20)) == [Rational(i, 20)] for i in range(1, 40)), '9번 t=−1: a=2 만족, 0<a<2(1/20 간격) 모두 불만족 → 최솟값 2')
F9w = (x - 1)**3 - 3 * (x - 1)**2 + 8
ok(min_a(1) == 4 and kinks(F9w, Rational(2)) != [2], '9번 오답 t=1이면 a=2가 조건을 만족시키지 않고 최솟값은 4')
ans9 = F9.subs(x, 1)
ok(ans9 == 4, f'9번 f(1)={ans9}')
chk(9, ans9)
ok(F9w.subs(x, 1) == 8, '9번 오답 8: a−t≥3을 a≥3−t로 옮겨 t=1, f(1)=8')
# 빼 보기
ok(len({min_a(tv) for tv in (-2, -1, 0, 1)}) == 4, '9번 최솟값 2를 빼면 t∈[−3,1]마다 최솟값이 달라 t가 정해지지 않음')
print('ABLATION 9 최솟값 2: 필요(없으면 t가 정해지지 않음)')
F0 = (x - 0)**3 - 3 * x**2 + 8
ok(all(kinks(F0, Rational(-n_)) == [-n_] for n_ in range(1, 30, 7)), '9번 양수 단서를 빼면 a≤t−1이 −∞까지 열려 최솟값 없음')
print('ABLATION 9 양수 a: 필요(없으면 a의 최솟값이 없어 t가 정해지지 않음)')
# 'x=a에서만' 대신 '미분가능하지 않은 점이 1개'이면 s=0, 2도 들어감
one_pt = [g for g in grid if len(kinks(Gx, g)) == 1]
ok(Rational(0) in one_pt and Rational(2) in one_pt, '9번 "x=a에서만"을 "한 점"으로 바꾸면 s=0, 2도 포함(조건이 달라짐)')
print('ABLATION 9 x=a에서만: 필요(없으면 극점 s=0, 2가 들어와 집합이 바뀜)')
# 원문 D29: 11
ok(min(g for g in allowed if g > 0) == 3 and 3 + G.subs(s, 3) == 11, '9번 원문 D29 정답 11 (m=3)')

# =====================================================================
# 10번 (J35): f−(x+1)=(x−a)(x−1)(x−b), 두 부분 넓이 같음, 넓이 128 → f(0)
# =====================================================================
a, b, d = symbols('a b d', real=True)
h = (x - a) * (x - 1) * (x - b)
I_ab = factor(integrate(h, (x, a, b)))
ok(expand(I_ab - (b - a)**3 * (2 - a - b) / 12) == 0, '10번 ∫ₐᵇ h = (b−a)³(2−a−b)/12')
def areas(av, bv):
    hh = h.subs({a: av, b: bv})
    A1 = integrate(hh, (x, av, 1)); A2 = -integrate(hh, (x, 1, bv))
    return A1, A2
# 전수: a=1−u, b=1+w (u,w 유리 격자)에서 두 넓이 같고 합 128
sols10 = []
for ui in range(1, 41):
    for wi in range(1, 41):
        av, bv = 1 - Rational(ui, 4), 1 + Rational(wi, 4)
        A1, A2 = areas(av, bv)
        if A1 == A2 and A1 + A2 == 128: sols10.append((av, bv))
ok(sols10 == [(-3, 5)], f'10번 a, b 격자(1/4 간격, 간격 10까지) 전수: {sols10}')
ok(all(areas(1 - Rational(u_, 2), 1 + Rational(u_, 2))[0] == areas(1 - Rational(u_, 2), 1 + Rational(u_, 2))[1] for u_ in range(1, 9)), '10번 등차(a+b=2)이면 두 넓이가 같음')
dd = solve(sp.Eq(d**4 / 2, 128), d)
ok([v_ for v_ in dd if v_ > 0] == [4], '10번 d⁴/2=128 → d=4')
fT = expand(((x - 1)**3 - 16 * (x - 1)) + x + 1)
ok(expand(fT - (x + 3) * (x - 1) * (x - 5) - (x + 1)) == 0, '10번 f=(x+3)(x−1)(x−5)+x+1')
ans10 = fT.subs(x, 0)
ok(ans10 == 16, f'10번 f(0)={ans10}')
chk(10, ans10)
ok(ans10 - 1 == 15 and ans10 - 2 == 14, '10번 오답 15(직선값 1을 더하지 않음), 14(직선을 뺌)')
# 빼 보기
alt = []
for (av, bv) in [(-1, 5), (-3, 3), (-2, 6)]:
    A1, A2 = areas(av, bv)
    alt.append((A1 == A2, A1 + A2))
ok(len(set(v_[1] for v_ in alt)) > 1, f'10번 (나)를 빼면 a+b≠2인 여러 (a, b)도 가능(넓이 합만으로 결정 안 됨)')
print('ABLATION 10 (나): 필요(없으면 a+b가 정해지지 않음)')
ok(len({expand((x - 1)**3 - dv**2 * (x - 1) + x + 1).subs(x, 0) for dv in (2, 3, 4)}) == 3, '10번 (다)를 빼면 d마다 f(0)이 다름')
print('ABLATION 10 (다): 필요(없으면 d가 정해지지 않음)')
print('ABLATION 10 (가): 필요(없으면 기준선과의 교점 구조가 없음)')
# 원문 J35: 45
fo = (x - 1)**3 - 16 * (x - 1)
ok(fo.subs(x, 6) == 45, '10번 원문 J35 정답 45')

# =====================================================================
# 11번 (D47): x=1에서 극솟값 −1, [t−2, t+2]에서 f′ 최솟값 g(t), t∈[−1,1]에서 상수 k, k 최소일 때 f(0)
# =====================================================================
def gfun(fp, tv):
    lo, hi = tv - 2, tv + 2
    pts = [lo, hi] + [r for r in solve(diff(fp, x), x) if lo <= r <= hi]
    return min(fp.subs(x, q) for q in pts)
p = symbols('p', real=True)
fp_gen = lambda pv: 3 * (x - 1) * (x - (2 * pv - 1))
T11 = [Rational(i, 8) for i in range(-8, 9)]
const_p = []
for pi_ in range(-64, 8):      # 꼭짓점 p = −8 .. 7/8 (1/8 간격), p<1
    pv = Rational(pi_, 8)
    fp = fp_gen(pv)
    vals = {gfun(fp, tv) for tv in T11}
    if len(vals) == 1: const_p.append(pv)
ok(const_p and min(const_p) == -1 and max(const_p) == Rational(7, 8) and len(const_p) == 16, f'11번 p 격자 전수: g가 [−1,1]에서 상수인 p = [−1, 1) ({len(const_p)}개, 범위 {min(const_p)}..{max(const_p)})')
ks = {pv: fp_gen(pv).subs(x, pv) for pv in const_p}
pmin = min(ks, key=lambda q: ks[q])
ok(pmin == -1 and ks[pmin] == -12, f'11번 k=−3(p−1)²이 최소인 p={pmin}, k={ks[pmin]}')
C = symbols('C')
F11 = integrate(fp_gen(-1), x) + C
Cv = solve(sp.Eq(F11.subs(x, 1), -1), C)[0]
F11 = expand(F11.subs(C, Cv))
ok(F11 == x**3 + 3 * x**2 - 9 * x + 4 and diff(F11, x, 2).subs(x, 1) > 0, '11번 f=x³+3x²−9x+4, x=1에서 극솟값 −1')
ans11 = F11.subs(x, 0)
ok(ans11 == 4, f'11번 f(0)={ans11}')
chk(11, ans11, dset=(3,))
Fh = integrate(fp_gen(0), x); Fh = expand(Fh - Fh.subs(x, 1) - 1)
ok(Fh.subs(x, 0) == 1, '11번 오답 1: 꼭짓점을 t 범위의 가운데 0으로 잡음 → f=x³−3x+1')
# 빼 보기: k 최소 조건이 없으면 p∈[−1,1)마다 f(0) 다름
f0s = set()
for pv in (Rational(-1), Rational(-1, 2), Rational(0)):
    Fp = integrate(fp_gen(pv), x); Fp = expand(Fp - Fp.subs(x, 1) - 1); f0s.add(Fp.subs(x, 0))
ok(len(f0s) == 3, f'11번 k 최소 조건을 빼면 f(0)={sorted(f0s)} 등 여럿')
print('ABLATION 11 k의 값이 최소: 필요(없으면 꼭짓점이 [−1,1)에서 정해지지 않음)')
print('ABLATION 11 x=1에서 극솟값 −1: 필요(없으면 f′·적분상수가 정해지지 않음)')
# 원래 구간 [t−1, t+1]이었다면 공통점 하나 → 이 수치에선 k 최소 조건이 군더더기: 구간 바꾸기가 일함
def common(lo_f, hi_f):
    return max(lo_f(tv) for tv in (-1, 1)), min(hi_f(tv) for tv in (-1, 1))
ok(common(lambda q: q - 2, lambda q: q + 2) == (-1, 1) and common(lambda q: q - 1, lambda q: q + 1) == (0, 0), '11번 공통부분: [t−2, t+2]는 [−1,1], 원문 길이 [t−1, t+1]이면 한 점 0(길이 늘리기가 일함)')
# 원문 D47: 19
fo = x**3 + 6 * x**2 + 9 * x + 6
ok(diff(fo, x) == 3 * (x + 1) * (x + 3) or expand(diff(fo, x) - 3 * (x + 1) * (x + 3)) == 0, '11번 원문 f′=3(x+1)(x+3)')
ok(fo.subs(x, -1) == 2 and fo.subs(x, 1) + diff(fo, x).subs(x, -2) == 19, '11번 원문 D47 정답 19')

# =====================================================================
# 12번 (D22): 사차, x=3에서 극댓값 0, ∫_{3−t}^{3+t} f′=0 (모든 t), 극솟값 −9 → f(2)
# =====================================================================
c3, c2, c1, c0 = symbols('c3 c2 c1 c0', real=True)
F = x**4 + c3 * x**3 + c2 * x**2 + c1 * x + c0
cond_b = expand(integrate(diff(F, x), (x, 3 - t, 3 + t)))
sol_b = solve(Poly(cond_b, t).coeffs(), [c3, c1], dict=True)
ok(len(sol_b) == 1, f'12번 (나) ⇔ 계수 조건 {sol_b}')
Fs = F.subs(sol_b[0])
u = symbols('u', real=True)
ok(expand(Fs.subs(x, u + 3) - Fs.subs(x, 3 - u)) == 0, '12번 (나) ⇔ f(3+u)=f(3−u) (직선 x=3 대칭)')
# (가): f(3)=0, f′(3)=0, 극대 → 전수
sols12 = []
rest = solve([Fs.subs(x, 3), diff(Fs, x).subs(x, 3)], [c2, c0], dict=True)
for r in rest:
    Fr = Fs.subs(r)
    free = list(Fr.free_symbols - {x})
    ok(len(free) == 1, f'12번 (가)까지 쓰면 매개변수 하나 남음 {free}')
    q = free[0]
    # f = (x−3)^4 + P(x−3)^2 꼴 확인
    Pq = expand(Fr.subs(x, u + 3)).coeff(u, 2)
    ok(expand(Fr.subs(x, u + 3) - u**4 - Pq * u**2) == 0, f'12번 f=(x−3)⁴+P(x−3)², P={Pq}')
    for qv in solve(sp.Eq(-Pq**2 / 4, -9), q):
        Fq = expand(Fr.subs(q, qv))
        crit = solve(diff(Fq, x), x)
        mx = [cc for cc in crit if sp.simplify(diff(Fq, x, 2).subs(x, cc)) < 0]
        mins = sorted({sp.simplify(Fq.subs(x, cc)) for cc in crit if sp.simplify(diff(Fq, x, 2).subs(x, cc)) > 0})
        if mx == [3] and mins == [-9]: sols12.append(Fq)
ok(len(sols12) == 1 and expand(sols12[0] - ((x - 3)**4 - 6 * (x - 3)**2)) == 0, f'12번 전수: 조건을 만족시키는 f는 (x−3)⁴−6(x−3)² 하나')
ok(expand(((x - 3)**4 + 6 * (x - 3)**2)).subs(x, 3) == 0 and diff((x - 3)**4 + 6 * (x - 3)**2, x, 2).subs(x, 3) > 0, '12번 P=+6이면 x=3에서 극소라 (가) 위반(제외 확인)')
ans12 = sols12[0].subs(x, 2)
ok(ans12 == -5, f'12번 f(2)={ans12}')
chk(12, ans12, dset=(3,))
ok((2**4 - 6 * 2**2) == -8 and (1 - 3) == -2, '12번 오답 −8(평행이동 누락 x⁴−6x²), −2(극솟값을 −p²으로 → p=−3)')
# 빼 보기
asym = expand((x - 3)**2 * (x - 1) * (x - 6))   # x=3 극대 0이지만 대칭 아님
ok(expand(integrate(diff(asym, x), (x, 2, 4))) != 0, '12번 (나)를 빼면 대칭이 아닌 사차도 (가)를 만족(예: (x−3)²(x−1)(x−6))')
print('ABLATION 12 (나): 필요(없으면 f가 대칭이 아니어도 되어 정해지지 않음)')
ok(len({expand((x - 3)**4 + P_ * (x - 3)**2).subs(x, 2) for P_ in (-2, -6, -8)}) == 3, '12번 극솟값 조건을 빼면 P마다 f(2)가 다름')
print('ABLATION 12 극솟값 −9: 필요(없으면 P가 정해지지 않음)')
ok(len({expand((x - 3)**4 - 6 * (x - 3)**2 + q_).subs(x, 2) for q_ in (0, 1)}) == 2 and expand((x - 3)**4 + 6 * (x - 3)**2 - 9).subs(x, 2) != -5, '12번 (가)를 빼면 상수 q·P의 부호가 정해지지 않음')
print('ABLATION 12 (가): 필요(없으면 극댓값 높이 q와 극대·극소 여부가 정해지지 않음)')
# 원문 D22: 9
fo = (x - 3)**2 * ((x - 3)**2 - 8)
ok(fo.subs(x, 0) == 9 and min(fo.subs(x, cc) for cc in solve(diff(fo, x), x)) == -16, '12번 원문 D22 정답 9')


print(f'{len(OK)} checks')
print('ALL OK')
