# -*- coding: utf-8 -*-
# p2.py (21회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly
x, t, a, b, c, k, m, p, q, n = symbols('x t a b c k m p q n', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 4, 6: 1, 7: 3, 8: 5}                                      # 분담표 정답 목표 그대로
REF = {5: 'D14 결합 1', 6: 'J9 학교식_예상 1 · 원문 자리 3↔6 맞바꿈', 7: 'I45 v3_추가 2', 8: 'D20 후보_순위 3'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n_]['key'] for n_ in (5, 6, 7, 8)] == ['D14', 'J9', 'I45', 'D20']
for n_, it in IT.items():
    assert it['db_ref'] == REF[n_] and it['bunseok'] is False and it['effect'] in ('같음', '쉬워짐', '어려워짐')
    assert it['ops'] and all(o in OPS for o in it['ops'])
    assert COEF & set(it['ops']), n_                                    # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f_]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it and 'cond' not in it   # 그림·보기형·상자 없음
    full = it['body']
    assert '<br' not in full and '<div' not in full and '\n' not in full
    for w in it['wrongs']:
        ww = w.replace(r'\frac', r'\dfrac')
        assert f'{CIRC[it["choices"].index(w)]} \\({ww}\\)' in it['wrong'], (n_, w)
    for bad in ('log', '이러한', '이와 같은', '역함수', '합은?', '중근', '접', '마다', '속한', '오직', '판별', '모든 값'):
        assert bad not in full, (n_, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n_, mm)
# 같은 쪽(5–8) 넓이는 6번 하나, 실근 개수·수직선 운동·접선 없음, 적분함수는 7번
assert [n_ for n_ in IT if '넓이' in IT[n_]['body']] == [6]
assert not any(s in IT[n_]['body'] for n_ in IT for s in ('실근', '수직선', '속도', '접선'))
assert [n_ for n_ in IT if 'int_0^x' in IT[n_]['body']] == [7]
# 문자 장치가 번호마다 다름: 5 부등식 두 범위 맞물림, 6 만나는 점, 7 대칭 구간 적분값, 8 극솟값
assert '\\ge-1' in IT[5]['body'] and '만날 때' in IT[6]['body'] and 'int_{-1}^1' in IT[7]['body'] and '극솟값이' in IT[8]['body']
assert '만나' not in IT[5]['body'] + IT[7]['body'] + IT[8]['body'] and '극' not in IT[5]['body'] + IT[6]['body'] + IT[7]['body']
asc = {5: True, 6: False, 7: True, 8: True}                           # 6번만 내림차순

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []
def chk(no, val, wrongs):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws)
            and chv == sorted(chv, reverse=not asc[no]))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if dd == {1}: D1.append(no)
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', it['body'])}
    assert abs(nsimplify(val)) not in nums, (no, val)

def nroots(poly):
    return sorted(set(sp.real_roots(Poly(poly, x))))

# ===== 원문 풀이 =====
# D14: f=x³+ax²+3x, a²≤9 → f(2)=14+4a, 최대+최소 28
assert (14 + 4*3) + (14 - 4*3) == 28
# J9: 차 3x²(x−2) → 넓이 4
assert integrate(-(3*x**3 - 7*x**2 + x**2), (x, 0, 2)) == 4
# I45: m=6, p=0 → f(2)=12
assert solve(integrate(m*x*(x**2 + p*x + q), (x, -1, 1)), p) == [0] and solve(integrate(m*x*(2*x), (x, -1, 1)) - 8, m) == [6]
# D20: a=−2, 극솟값 3
fD = 2*x**3 - 3*(2*a + 1)*x**2 + 6*a*(a + 1)*x + 8
assert [r_ for r_ in solve(fD.subs(x, a) - 4, a) if r_.is_real] == [-2] and fD.subs(a, -2).subs(x, -1) == 3

# ===== 5번 =====
f5 = x**3 + a*x**2 + b*x + c
# 극한 존재 ⇔ c=0, b=3 (좌우 극한 ±|b−3|)
for bb, cc in ((3, 0), (2, 0), (3, 1)):
    g = (f5 - 3*x).subs({b: bb, c: cc, a: 1})
    L = sp.limit(sp.Abs(g)/x, x, 0, '+'); Lm = sp.limit(sp.Abs(g)/x, x, 0, '-')
    assert (L == Lm and L.is_finite) == ((bb, cc) == (3, 0)), (bb, cc, L, Lm)
F5 = f5.subs({b: 3, c: 0})
inc = sp.solve_univariate_inequality(4*a**2 - 36 <= 0, a, relational=False)   # f′ 판별식 ≤ 0
ineq = sp.solve_univariate_inequality(F5.subs(x, -1) + 1 >= 0, a, relational=False)
both = inc.intersect(ineq); assert both == sp.FiniteSet(3), both
F = F5.subs(a, 3); assert expand(F - ((x + 1)**3 - 1)) == 0 and all(diff(F, x).subs(x, v) >= 0 for v in range(-5, 6))
ans5 = F.subs(x, 1); assert ans5 == 7
w5 = ((x + 1)**3).subs(x, 1); assert w5 == 8                           # 상수 −1 누락
chk(5, ans5, [w5])
print('ABLATION 5 f(-1)≥-1: 필요(빼면 a∈[-3,3], f(1)=4+a가 1~7 → 선지', [v for v in range(4, 9) if 1 <= v <= 7], ')')
print('ABLATION 5 증가: 필요(빼면 a≥3만 남아 f(1)이 정해지지 않음)'); assert not ineq.is_FiniteSet
print('ABLATION 5 극한: 필요(빼면 b, c가 정해지지 않음)')
assert inc == sp.Interval(-3, 3)

# ===== 6번 =====
y1 = 3*x**3 - 10*x**2 + k*x; y2 = 2*x**2
kv = solve(y1.subs(x, 3) - 18, k); assert kv == [9] and y2.subs(x, 3) == 18
h = expand((y1 - y2).subs(k, 9)); assert sp.factor(h) == 3*x*(x - 1)*(x - 3) and nroots(h) == [0, 1, 3]
assert h.subs(x, R(1, 2)) > 0 and h.subs(x, 2) < 0
ans6 = integrate(h, (x, 0, 1)) - integrate(h, (x, 1, 3)); assert ans6 == R(37, 4)
Nn = 3000
approx = sum(abs(float(h.subs(x, R(3*(2*i + 1), 2*Nn)))) for i in range(Nn)) * 3 / Nn
assert abs(approx - 9.25) < 1e-3, approx
w6a = -integrate(h, (x, 1, 3)); assert w6a == 8
w6b = abs(integrate(h, (x, 0, 3))); assert w6b == R(27, 4)
chk(6, ans6, [w6a, w6b])
for pt in ((3, 15), (2, 8)):
    kk = solve(y1.subs(x, pt[0]) - pt[1], k)[0]; hh = expand((y1 - y2).subs(k, kk)); rr = nroots(hh)
    ar = sum(abs(integrate(hh, (x, rr[i], rr[i + 1]))) for i in range(len(rr) - 1)) if len(rr) > 1 else None
    ar = sp.simplify(ar) if ar is not None else None
    print(f'ABLATION 6 점 (3,18): 필요(점 {pt}이면 k={kk}, 넓이 {ar})'); assert ar != R(37, 4)

# ===== 7번 =====
fl = m*x + n; Fi = integrate(fl.subs(x, t), (t, 0, x))
assert solve(expand(Fi.subs(x, -x) - Fi), n) == [0] or set(sp.solve(sp.Poly(expand(Fi.subs(x, -x) - Fi), x).coeffs(), n)) == {0}
g7 = x**2 + p*x + q; f7 = m*x
I1 = integrate(f7*g7, (x, -1, 1)); I2 = integrate(f7*diff(g7, x), (x, -1, 1))
assert sp.simplify(I1 - 2*m*p/3) == 0 and sp.simplify(I2 - 4*m/3) == 0      # q 무관
sol7 = solve([I1 - 2, I2 - 4], [m, p], dict=True); assert sol7 == [{m: 3, p: 1}]
ans7 = f7.subs(sol7[0]).subs(x, diff(g7, x).subs(sol7[0]).subs(x, 1)); assert ans7 == 9
# n을 남기면(대칭 조건 빼기) 정해지지 않음
I1n = integrate((m*x + n)*g7, (x, -1, 1)); assert q in I1n.free_symbols
w7a = 3*(1 + 1); assert w7a == 6                                       # g′(1)=1+p
w7b = 3*(2 + 2); assert w7b == 12                                      # ∫ mp x² = mp/3 → p=2
chk(7, ans7, [w7a, w7b])
print('ABLATION 7 F(-x)=F(x): 필요(빼면 f=mx+n, ∫fg에 q·n이 남아 정해지지 않음)')
for v1 in (0, 4):
    s_ = solve([I1 - v1, I2 - 4], [m, p], dict=True)[0]
    vv = 3*(2 + s_[p])
    print(f'ABLATION 7 ∫fg=2: 필요(값 {v1}이면 p={s_[p]}, 답 {vv})'); assert vv != 9
s_ = solve([I1 - 2, I2 - 8], [m, p], dict=True)[0]; vv = s_[m]*(2 + s_[p])
print(f'ABLATION 7 ∫fg′=4: 필요(값 8이면 m={s_[m]}, p={s_[p]}, 답 {vv})'); assert vv != 9

# ===== 8번 =====
f8 = 2*x**3 - 3*(a + 1)*x**2 + 6*a*x + 5
assert expand(diff(f8, x) - 6*(x - 1)*(x - a)) == 0
# 전수: a>1이면 극소 x=a, a<1이면 극소 x=1
cand = []
for r_ in solve(f8.subs(x, a) - 5, a):
    if r_.is_real and r_ > 1: cand.append(('a>1', r_))
for r_ in solve(f8.subs(x, 1) - 5, a):
    if r_.is_real and r_ < 1: cand.append(('a<1', r_))
print('  8번 후보(단서 없이):', cand)
good8 = [cc for cc in cand if cc[1] > 1]; assert good8 == [('a>1', 3)]
F8 = f8.subs(a, 3); assert nroots(diff(F8, x)) == [1, 3] and diff(F8, x, 2).subs(x, 1) < 0 and diff(F8, x, 2).subs(x, 3) > 0
assert F8.subs(x, 3) == 5
ans8 = F8.subs(x, 1); assert ans8 == 13
w8 = 5 + R(2**3, 2); assert w8 == 9                                     # 최고차 계수 2 누락
assert 5 + 1 not in [num(c_) for c_ in IT[8]['choices']]                # 원문 습관(차 1) 값 6은 선지 밖
chk(8, ans8, [w8])
print('ABLATION 8 a>1: 필요(빼면 a=1/3도 되어 극댓값', f8.subs(a, R(1, 3)).subs(x, R(1, 3)), '도 가능)')
assert len(cand) == 2
for mv in (4, 6):
    rr = [r_ for r_ in solve(f8.subs(x, a) - mv, a) if r_.is_real and r_ > 1]
    print(f'ABLATION 8 극솟값 5: 필요(극솟값 {mv}이면 a 후보 {rr})')
    assert [f8.subs(a, r_).subs(x, 1) for r_ in rr] != [13]

assert [IT[n_]['ans'] for n_ in (5, 6, 7, 8)] == [4, 1, 3, 5]
print('공차 1 문항:', D1)
assert len(D1) >= 1, D1
print('ALL OK')
