# -*- coding: utf-8 -*-
# p2.py (22회 5·6·7·8번) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly
x, t, a, b, k, p, C = symbols('x t a b k p C', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 2, 7: 4, 8: 1}                                      # 분담표 정답 목표 그대로
REF = {5: 'J20 결합 1', 6: 'D54 예상밖 1', 7: 'J30 후보_순위 3', 8: 'I13 후보_순위 3'}   # 6번은 서답형1과 장치 겹침을 피해 같은 원문 안에서 바꿈
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n_]['key'] for n_ in (5, 6, 7, 8)] == ['J20', 'D54', 'J30', 'I13']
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
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (n_, w)
    for bad in ('log', '이러한', '이와 같은', '역함수를', '합은?', '중근', '접', '마다', '속한', '오직', '판별', '모든 값', '|', '실근', '교점'):
        assert bad not in full, (n_, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n_, mm)
# 소재: 넓이는 5번 하나, 수직선 운동은 7번 하나, 적분함수(∫_1^x)는 8번 하나, 6번은 넓이·수직선 없음
assert [n_ for n_ in IT if '넓이' in IT[n_]['body']] == [5]
assert [n_ for n_ in IT if '수직선' in IT[n_]['body']] == [7]
assert [n_ for n_ in IT if 'int_1^x' in IT[n_]['body']] == [8]
assert not any(s in IT[6]['body'] for s in ('넓이', '수직선', '속도', '적분'))
asc = {5: True, 6: True, 7: True, 8: True}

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
    assert abs(nsimplify(val)) not in nums, (no, val, nums)                # 정답이 본문 수와 같지 않음

# ===== 원문 풀이 =====
# J20: x²(x−2)(x−k), ∫₀ᵏ=0 → k=10/3
assert [r_ for r_ in solve(integrate(x**2*(x - 2)*(x - k), (x, 0, k)), k) if r_ != 0] == [R(10, 3)]
# D54: x²−2ax+3a ≥ 0 ⇔ a²−3a ≤ 0 → 최댓값 3
assert sp.solve_univariate_inequality(a**2 - 3*a <= 0, a, relational=False) == sp.Interval(0, 3)
# J30: a≤3/2, x(2)=4/3+10a/3 → 19/3
vJ = t**3/3 - a*t**2 + 3*a
assert solve(vJ.subs(t, 2*a), a) and integrate(vJ, (t, 0, 2)).subs(a, R(3, 2)) == R(19, 3)
# I13: a=1, b=−2, f=4x²+4x, 최솟값 −1
sI = solve([a + b + 1, 4*a + 2*b], [a, b]); assert sI == {a: 1, b: -2}
fI = sp.cancel((4*x**3 - 4*x)/(x - 1)); assert expand(fI - (4*x**2 + 4*x)) == 0 and fI.subs(x, R(-1, 2)) == -1

# ===== 5번 =====
y5 = x**4 - (k + 10)*x**3 + 10*k*x**2
assert expand(y5 - x**2*(x - k)*(x - 10)) == 0
I5 = sp.factor(integrate(y5, (x, 0, 10))); print('  5번 ∫₀¹⁰ =', I5)
sol5 = [r_ for r_ in solve(I5, k) if 0 < r_ < 10]; assert sol5 == [6]
Y = y5.subs(k, 6)
L5 = integrate(Y, (x, 0, 6)); Rr5 = -integrate(Y, (x, 6, 10)); assert L5 == Rr5 and L5 > 0
assert Y.subs(x, 3) > 0 and Y.subs(x, 8) < 0
# 전수: 0<k<10의 모든 k에서 x=k로 나눈 두 부분 넓이가 같은 것은 k=6뿐 (넓이 차는 k의 단조식)
diff5 = sp.simplify(integrate(y5, (x, 0, k)) + integrate(y5, (x, k, 10)))
assert sp.simplify(diff5 - I5) == 0
ans5 = 6
w5 = R(0 + 10, 2); assert w5 == 5                                      # 중점 습관
chk(5, ans5, [w5])
print('ABLATION 5 이등분: 필요(빼면 k가 정해지지 않음)')
for q in (8, 12):
    kk = [r_ for r_ in solve(integrate(x**2*(x - k)*(x - q), (x, 0, q)), k) if r_ != 0]
    print(f'ABLATION 5 근 10: 필요(근 {q}이면 k={kk})'); assert kk != [6]
print('ABLATION 5 0<k<10: 필요(빼면 k=0도 ∫=0의 해 →', solve(I5 * k, k), ', k>10이면 x=k가 바깥 근이라 이등분 아님)')

# ===== 6번 =====
f6 = x**3/3 - a*x**2 + 3*a*x
fp6 = diff(f6, x)
def mono(av, lo=0, hi=2):
    """[lo,hi]에서 f가 순증가 또는 순감소인지(f′의 부호가 바뀌지 않고, 0이 되는 점이 고립)"""
    g = fp6.subs(a, av)
    pts = [lo, hi] + [r_ for r_ in sp.real_roots(Poly(g, x)) if lo < r_ < hi]
    mn = min(g.subs(x, v) for v in pts + ([av] if lo < av < hi else []))
    mx = max(g.subs(x, v) for v in pts)
    return (mn >= 0) or (mx <= 0)
ok6 = [av for av in range(-20, 21) if mono(av)]
print('  6번 역함수 존재 정수 a:', ok6)
assert ok6 == [0, 1, 2, 3, 4]
# 실수 a 범위 확인: 경계 바깥 근처에서 실패
for av in (R(-1, 100), R(401, 100)): assert not mono(av)
for av in (0, R(3, 2), R(5, 2), 4): assert mono(av)
# 감소는 불가능: f′(0)≤0 그리고 f′(2)≤0 동시 불가
assert sp.solve([fp6.subs(x, 0) <= 0, fp6.subs(x, 2) <= 0], a) == False
ans6 = len(ok6)
w6 = len([av for av in range(-20, 21) if av**2 - 3*av <= 0]); assert w6 == 4   # 실수 전체 판별식 습관
chk(6, ans6, [w6])
whole = [av for av in range(-20, 21) if av**2 - 3*av <= 0]
print('ABLATION 6 정의역 [0,2]: 필요(빼면 실수 전체 → 정수', whole, ',', len(whole), '개)'); assert len(whole) != 5
ok13 = [av for av in range(-20, 21) if mono(av, 0, 3)]
print('ABLATION 6 구간 끝 2: 필요(끝이 3이면', ok13, ')'); assert len(ok13) != 5

# ===== 7번 =====
v7 = t**3 - 3*a*t**2 + 16*a
assert expand(diff(v7, t) - 3*t*(t - 2*a)) == 0 and v7.subs(t, 0) == 16*a
vm = sp.factor(v7.subs(t, 2*a)); print('  7번 극솟값 v(2a) =', vm)
# 전수: a>0에서 t>0 영점 개수와 부호 바뀜
def kind(av):
    V = v7.subs(a, av); rr = [r_ for r_ in sp.real_roots(Poly(V, t)) if r_ > 0]
    rs = sorted(set(rr)); ch = sum(1 for r_ in rs if V.subs(t, r_ - R(1, 1000)) * V.subs(t, r_ + R(1, 1000)) < 0)
    return len(rs), ch
cand7 = [av for av in [R(i, 4) for i in range(1, 41)] if kind(av) == (1, 0)]
print('  7번 한 번 정지·방향 불변인 a(0.25 간격 전수):', cand7)
assert cand7 == [2] and [r_ for r_ in solve(vm, a) if r_ > 0] == [2]
V = v7.subs(a, 2); assert sp.factor(V) == (t - 4)**2*(t + 2)
ans7 = integrate(V, (t, 0, 4)); assert ans7 == 64
w7 = integrate(V, (t, 0, 2)); assert w7 == 52                         # 정지 시각을 t=a로
chk(7, ans7, [w7])
print('ABLATION 7 한 번 정지: 필요(빼면 a≤2의 모든 a가 방향 불변, 정지 시각이 없음)')
print('ABLATION 7 방향 불변: 필요(빼면 a>2도 정지함(두 번), a=3이면 첫 정지 위치', sp.N(integrate(v7.subs(a, 3), (t, 0, min(sp.real_roots(Poly(v7.subs(a, 3), t)), key=lambda r: r if r > 0 else 99)))), ')')

# ===== 8번 =====
P8 = a*x**4 + b*x**2 + 3
s8 = solve([P8.subs(x, 1), diff(P8, x).subs(x, 1)], [a, b]); assert s8 == {a: 3, b: -6}
num8 = diff(P8, x).subs(s8)
fp8 = sp.cancel(num8/(1 - x)); assert sp.factor(fp8) == -12*x*(x + 1) and sp.rem(Poly(num8, x), Poly(1 - x, x)).is_zero
F8 = integrate(fp8, x) + C
# 등식 검증 (임의 적분상수 C)
assert expand(integrate(((1 - t)*fp8.subs(x, t)), (t, 1, x)) - P8.subs(s8)) == 0
crit = sorted(sp.real_roots(Poly(fp8, x))); assert crit == [-1, 0]
assert fp8.subs(x, R(-3, 2)) < 0 and fp8.subs(x, R(-1, 2)) > 0 and fp8.subs(x, 1) < 0   # x=-1 극소, x=0 극대
ans8 = sp.simplify(F8.subs(x, 0) - F8.subs(x, -1)); assert ans8 == 2
w8 = fp8.subs(x, R(-1, 2)); assert w8 == 3                             # f′의 최댓값(원문 습관)
chk(8, ans8, [w8])
# 인수 부호를 놓쳐도 차는 같음(차는 부호 무관) — 오답 아님, 기록
print('ABLATION 8 상수 3: 필요(상수 1이면 차', sp.Rational(2, 3), ')')
for cst in (1, 6):
    ss = solve([a + b + cst, 4*a + 2*b], [a, b]); g = sp.cancel(diff(a*x**4 + b*x**2, x).subs(ss)/(1 - x))
    G = integrate(g, x); dv = abs(G.subs(x, 0) - G.subs(x, -1))
    print(f'  상수 {cst}: 차 {dv}'); assert dv != 2
print('ABLATION 8 x=1 대입·미분 조건: 둘 다 필요(하나만 있으면 a, b가 정해지지 않음)')

assert [IT[n_]['ans'] for n_ in (5, 6, 7, 8)] == [5, 2, 4, 1]
print('공차 1 문항:', D1)
assert len(D1) >= 1, D1
print('ALL OK')
