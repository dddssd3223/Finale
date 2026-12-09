# -*- coding: utf-8 -*-
# p2.py (22회 5·6·7·8번, 재출제) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly
x, t, a, b, k, C = symbols('x t a b k C', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 1, 6: 2, 7: 4, 8: 5}          # 분담표 ⑤②④① — 5번과 8번을 맞바꿈(오답 근거 값이 오름차순 선지 안에 들게)
REF = {5: 'J20 결합 1', 6: 'D54 예상밖 1', 7: 'J30 후보_순위 3', 8: 'I13 후보_순위 3'}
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
# 소재: 넓이는 5번 하나, 수직선 운동은 7번 하나, 적분함수(∫_1^x)는 8번 하나
assert [n_ for n_ in IT if '넓이' in IT[n_]['body']] == [5]
assert [n_ for n_ in IT if '수직선' in IT[n_]['body']] == [7]
assert [n_ for n_ in IT if 'int_1^x' in IT[n_]['body']] == [8]
assert not any(s in IT[6]['body'] for s in ('넓이', '수직선', '속도', '적분'))
# 이전 판(parts_opus)과 본문·선지가 다름
po = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'parts_opus', 'p2.py')).read(), po)
for n_ in IT:
    assert IT[n_]['body'] != po['ITEMS'][n_]['body'] and IT[n_]['choices'] != po['ITEMS'][n_]['choices'], n_

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

def chk(no, val, wrongs):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws)
            and chv == sorted(chv))                                      # 네 문항 모두 오름차순
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', it['body'])}
    assert abs(nsimplify(val)) not in nums, (no, val, nums)                # 정답이 본문 수와 같지 않음

# ===== 원문 풀이 =====
assert [r_ for r_ in solve(integrate(x**2*(x - 2)*(x - k), (x, 0, k)), k) if r_ != 0] == [R(10, 3)]          # J20
assert sp.solve_univariate_inequality(a**2 - 3*a <= 0, a, relational=False) == sp.Interval(0, 3)             # D54
vJ = t**3/3 - a*t**2 + 3*a
assert integrate(vJ, (t, 0, 2)).subs(a, R(3, 2)) == R(19, 3) and sp.factor(vJ.subs(t, 2*a)) == -a*(2*a - 3)*(2*a + 3)/3   # J30
sI = solve([a + b + 1, 4*a + 2*b], [a, b]); assert sI == {a: 1, b: -2}                                       # I13
fI = sp.cancel((4*x**3 - 4*x)/(x - 1)); assert expand(fI - (4*x**2 + 4*x)) == 0 and fI.subs(x, R(-1, 2)) == -1

# ===== 5번 =====
y5 = x**4 - (k + 9)*x**3 + 9*k*x**2
assert expand(y5 - x**2*(x - 9)*(x - k)) == 0
def halves(kv):
    """곡선 x²(x−9)(x−kv)와 x축으로 둘러싸인 부분을 직선 x=9로 나눈 왼쪽·오른쪽 넓이(전수: 근 사이 구간마다 |∫|)"""
    Y = y5.subs(k, kv); rs = sorted({sp.Integer(0), sp.Integer(9), sp.nsimplify(kv)})
    L = Rt = sp.Integer(0)
    for p_, q_ in zip(rs, rs[1:]):
        A = abs(integrate(Y, (x, p_, q_)))
        if q_ <= 9: L += A
        else: Rt += A
    return L, Rt
cand5 = [kv for kv in [R(i, 2) for i in range(-40, 81)] if (lambda LR: LR[0] == LR[1] and LR[0] > 0)(halves(kv))]
print('  5번 이등분되는 k(−20…40, 0.5 간격 전수):', cand5); assert cand5 == [15]
I5 = sp.factor(integrate(y5, (x, 0, k))); print('  5번 ∫₀ᵏ =', I5)
assert sp.simplify(I5 - k**4*(15 - k)/20) == 0 and [r_ for r_ in solve(I5, k) if r_ > 9] == [15]
# k>9에서 (왼쪽)−(오른쪽) = ∫₀ᵏ y dx 는 k에 대해 부호가 한 번만 바뀜 → 유일
assert all(sp.sign(I5.subs(k, kv)) == sp.sign(15 - kv) for kv in (10, 12, 14, 16, 20, 30))
Y = y5.subs(k, 15); assert integrate(Y, (x, 0, 9)) == -integrate(Y, (x, 9, 15)) > 0 and Y.subs(x, 3) > 0 and Y.subs(x, 12) < 0
ans5 = 15
w5 = 2*9; assert w5 == 18                                              # 중점 습관(9가 0과 k의 가운데)
assert halves(18)[0] != halves(18)[1]
chk(5, ans5, [w5])
print('ABLATION 5 이등분: 필요(빼면 k가 정해지지 않음)')
print('ABLATION 5 직선 x=9: 필요(다른 직선 x=c(c≠9)이면 k=15에서 이등분 아님, 근 9를 6으로 바꾸면 k =', [r_ for r_ in solve(integrate(x**2*(x - 6)*(x - k), (x, 0, k)), k) if r_ != 0], ')')
print('ABLATION 5 단서(k>9) 없음: k≤9인 k는 전수에서 모두 탈락(직선 x=9가 둘러싸인 부분의 끝) → 단서 없이 유일, 원문 단서는 지움')

# ===== 6번 =====
f6 = x**3/3 - x**2 + a*x
fp6 = diff(f6, x); assert expand(fp6 - ((x - 1)**2 + a - 1)) == 0
def mono(av, lo=0, hi=4, g0=fp6):
    """[lo,hi]에서 f가 증가 또는 감소인지(f′의 부호가 바뀌지 않음, 0이 되는 점은 유한 개)"""
    g = g0.subs(a, av)
    pts = [sp.Integer(lo), sp.Integer(hi)] + [r_ for r_ in sp.real_roots(Poly(diff(g, x), x)) if lo < r_ < hi]
    vals = [g.subs(x, v) for v in pts]
    return min(vals) >= 0 or max(vals) <= 0
no6 = [av for av in range(-30, 31) if not mono(av)]
print('  6번 역함수가 존재하지 않는 정수 a:', no6); assert no6 == list(range(-7, 1))
for av in (-8, 1, R(-81, 10), R(11, 10)): assert mono(av)
for av in (R(-79, 10), R(9, 10)): assert not mono(av)
# 직접 확인: 일대일이 아닌 경우 함숫값이 같은 두 점이 있음 (a=0: f(0)=f(3)=0)
assert f6.subs({a: 0, x: 0}) == f6.subs({a: 0, x: 3})
ans6 = len(no6)
w6 = len(range(-8, 2)); assert w6 == 10                                # 경계 포함
chk(6, ans6, [w6])
whole = [av for av in range(-30, 31) if 1 - av > 0]
print('ABLATION 6 정의역 [0,4]: 필요(빼면 실수 전체 → a<1인 정수가 끝없이 많음, −30…30에서만', len(whole), '개)'); assert len(whole) != 8
n3 = [av for av in range(-30, 31) if not mono(av, 0, 3)]
print('ABLATION 6 구간 끝 4: 필요(끝이 3이면', len(n3), '개)'); assert len(n3) != 8
n1 = [av for av in range(-30, 31) if not mono(av, 1, 4)]
print('ABLATION 6 구간 끝 0: 군더더기 아님 확인 — 왼쪽 끝이 1이어도', len(n1), '개(최솟값이 꼭짓점 x=1, 최댓값이 x=4라 왼쪽 끝 0은 꼭짓점을 구간 안에 두는 역할), 왼쪽 끝이 2이면', len([av for av in range(-30, 31) if not mono(av, 2, 4)]), '개')
assert len([av for av in range(-30, 31) if not mono(av, 2, 4)]) != 8

# ===== 7번 =====
v7 = 2*a*t**3 - 6*t**2 + 2
assert expand(diff(v7, t) - 6*t*(a*t - 2)) == 0 and v7.subs(t, 0) == 2
vm = sp.simplify(v7.subs(t, 2/a)); print('  7번 극솟값 v(2/a) =', vm); assert sp.simplify(vm - (2 - 8/a**2)) == 0
def nochange(av):
    V = v7.subs(a, av)
    if sp.degree(V, t) < 3: rr = [r_ for r_ in sp.real_roots(Poly(V, t)) if r_ > 0]
    else: rr = [r_ for r_ in sp.real_roots(Poly(V, t)) if r_ > 0]
    return not any(V.subs(t, r_ - R(1, 10**6)) * V.subs(t, r_ + R(1, 10**6)) < 0 for r_ in set(rr))
grid = [R(i, 4) for i in range(-12, 41)]
ok7 = [av for av in grid if nochange(av)]
print('  7번 방향을 바꾸지 않는 a(−3…10, 0.25 간격 전수): 최솟값', min(ok7)); assert ok7 == [av for av in grid if av >= 2]
x2 = integrate(v7, (t, 0, 2)); assert expand(x2 - (8*a - 12)) == 0
ans7 = x2.subs(a, 2); assert ans7 == 4 and diff(x2, a) > 0
assert sp.factor(v7.subs(a, 2)) == 2*(t - 1)**2*(2*t + 1)
w7 = 2                                                                 # a의 최솟값을 그대로
chk(7, ans7, [w7])
print('ABLATION 7 방향을 바꾸지 않도록: 필요(빼면 a>0 전체, x(2)=8a−12의 최솟값 없음)')
print('ABLATION 7 시각 t=2: 필요(t=1이면', integrate(v7, (t, 0, 1)).subs(a, 2), ')'); assert integrate(v7, (t, 0, 1)).subs(a, 2) != 4
print('ABLATION 7 (a>0): 원문 표현 그대로 — a≤0은 전수에서 모두 방향을 바꾸므로 답은 같음(풀이의 경우를 덜어 주는 원문 단서)')

# ===== 8번 =====
P8 = x**4 + a*x**2 + b*x
s8 = solve([P8.subs(x, 1), diff(P8, x).subs(x, 1)], [a, b]); assert s8 == {a: -3, b: 2}
num8 = diff(P8, x).subs(s8)
assert sp.rem(Poly(num8, x), Poly(1 - x, x)).is_zero
f8 = sp.cancel(num8/(1 - x)); assert expand(f8 - (-4*x**2 - 4*x + 2)) == 0
assert expand(integrate(((1 - t)*f8.subs(x, t)), (t, 1, x)) - P8.subs(s8)) == 0      # 등식 검증
# 유일성: 다항함수 f가 존재하려면 P(1)=0, P′(1)=0 둘 다 필요(아니면 (1−x)로 나누어떨어지지 않음)
ans8 = sp.maximum(f8, x, sp.S.Reals); assert ans8 == 3 and f8.subs(x, R(-1, 2)) == 3
w8 = sp.minimum(-f8, x, sp.S.Reals); assert w8 == -3                    # 인수 부호를 놓친 f=4x²+4x−2의 꼭짓점 값
chk(8, ans8, [w8])
ss = solve([1 + a + b + 1, 4 + 2*a + b], [a, b]); g = sp.cancel((4*x**3 + 2*a*x + b).subs(ss)/(1 - x))
print('ABLATION 8 우변(상수항 없음): 필요(상수항이 1이면 최댓값', sp.maximum(g, x, sp.S.Reals), ')'); assert sp.maximum(g, x, sp.S.Reals) != 3
print('ABLATION 8 아래끝 1: 필요(아래끝이 0이면 x=0 대입식이 0=0이라 a, b가 정해지지 않음)')
print('ABLATION 8 인수 (1−t): 필요(인수가 (t−1)이면 f=4x²+4x−2라 최댓값이 없음)')
print('ALL OK')
