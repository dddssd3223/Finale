# -*- coding: utf-8 -*-
# p2.py (23회 5·6·7·8번, 재출제) 검증: 원문 풀이 · 계산 정답 = 지정 선지 · 유일성(전수) · 선지 등차·서로 다름 · wrongs가 선지에 있음 · 조건 빼 보기
import os, re, itertools
import sympy as sp
from sympy import symbols, Rational as R, diff, integrate, solve, expand, nsimplify, Poly, sqrt
x, t, s, a, b, c, k, al, be = symbols('x t s a b c k alpha beta', real=True)
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p2.py')).read(), ns)
IT = ns['ITEMS']
WANT = {5: 5, 6: 2, 7: 1, 8: 3}                                       # 분담표 정답 목표
REF = {5: 'J11 후보_순위 5', 6: 'J26 학교식_예상 2', 7: 'D38 결합 2', 8: 'D30 v3_추가 1'}
COEF = {'OP11', 'OP12', 'OP28', 'OP38', 'OP51'}
OPS = {f'OP{i:02d}' for i in range(1, 56)}
CIRC = '①②③④⑤'
assert sorted(IT) == [5, 6, 7, 8]
assert [IT[n_]['key'] for n_ in (5, 6, 7, 8)] == ['J11', 'J26', 'D38', 'D30']
for n_, it in IT.items():
    assert it['db_ref'] == REF[n_] and it['bunseok'] is False and it['effect'] == '같음'
    assert it['ops'] and all(o in OPS for o in it['ops'])
    assert COEF & set(it['ops']), n_                                     # 계수 ● 자리
    assert '함정 추가' not in it['vtype'] and it['level'] == '중'
    assert len(it['wrongs']) >= 1 and all(w in it['choices'] for w in it['wrongs'])
    for f_ in ('var', 'sol', 'fast', 'wrong', 'note', 'src', 'body', 'precedent'):
        assert it[f_]
    assert 'class="fig"' not in it['body'] and 'bogi' not in it          # 그림·보기형 없음
    full = it['body'] + ''.join(v for _, v in it.get('cond', []))
    assert '<br' not in full and '<div' not in full and '\n' not in full
    for w in it['wrongs']:
        assert f'{CIRC[it["choices"].index(w)]} \\({w}\\)' in it['wrong'], (n_, w)
    for bad in ('log', '이러한', '이와 같은', '합은?', '중근', '접', '마다', '속한', '오직', '판별', '모든 값', '동전', '보기', '\\sqrt'):
        assert bad not in full, (n_, bad)
    for mm in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', full, re.S):
        assert '<' not in ''.join(mm) and '>' not in ''.join(mm), (n_, mm)
assert [n_ for n_ in IT if 'cond' in IT[n_]] == [8]                    # 상자는 원문이 상자인 8번만
# 소재: 넓이 5번 하나, 수직선 운동 6번 하나, |g| 미분가능 8번 하나, 극댓값 7번 하나
txt = lambda n_: IT[n_]['body'] + ''.join(v for _, v in IT[n_].get('cond', []))
assert [n_ for n_ in IT if '넓이' in txt(n_)] == [5]
assert [n_ for n_ in IT if '수직선' in txt(n_)] == [6]
assert [n_ for n_ in IT if '미분가능' in txt(n_)] == [8]
assert [n_ for n_ in IT if '극댓값' in txt(n_) or '극솟값' in txt(n_)] == [7]

def num(s_):
    s_ = re.sub(r'\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', r'(\1)/(\2)', s_)
    return nsimplify(sp.sympify(s_))

D1 = []
def chk(no, val, wrongs):
    it = IT[no]; chv = [num(c_) for c_ in it['choices']]; ws = [num(w) for w in it['wrongs']]
    dd = {chv[i + 1] - chv[i] for i in range(4)}
    good = (it['ans'] == WANT[no] and nsimplify(val) == chv[it['ans'] - 1] and len(set(chv)) == 5 and len(dd) == 1 and 0 not in dd
            and sorted(ws) == sorted(nsimplify(w) for w in wrongs) and all(w != nsimplify(val) for w in ws)
            and chv == sorted(chv))
    print(f'{no}번: 계산 {val}, 선지 {chv[it["ans"] - 1]} (위치 {it["ans"]}), 공차 {chv[1] - chv[0]}, 오답 {ws} {"OK" if good else "FAIL"}')
    assert good
    if dd == {1}: D1.append(no)
    nums = {nsimplify(v) for v in re.findall(r'(?<![\w^{])\d+', txt(no))}
    assert abs(nsimplify(val)) not in nums, (no, val, nums)                # 정답이 본문 수와 같지 않음

# ===== 원문 풀이 =====
cJ = -x**3 + 2*x**2 + 3*x
tJ = diff(cJ, x).subs(x, 1)*(x - 1) + 4
assert expand(tJ - 4*x) == 0 and sp.factor(cJ - tJ) == -x*(x - 1)**2
assert integrate(tJ - cJ, (x, 0, 1)) == R(1, 12)                         # J11: 1/12
assert solve(integrate(t**4 - 50*t + a, (t, 0, 5)) - 15, a) == [3]       # J26: a=3
best = 0
for a1, a2 in itertools.product(range(3), repeat=2):                     # D38: 32/27 → 59
    F = (x - a1)*(x - a2)*(x - 2)
    for c_ in set(sp.real_roots(Poly(diff(F, x), x))):
        if diff(F, x, 2).subs(x, c_) < 0: best = max(best, F.subs(x, c_))
assert best == R(32, 27) and 27 + 32 == 59
fD = (x - 1)**3 - k*x
assert solve(fD.subs(x, 2) + diff(fD, x).subs(x, 2), k) == [R(4, 3)]     # D30: k=4/3

# ===== 5번 =====
f5 = a*x**2 + b*x + c
# 점 (3,6)에서만 만남 ⇔ f(3)=6이고 f(x)−2x=0의 판별식 0
sol5 = [s_ for s_ in solve([f5.subs(x, 3) - 6, sp.discriminant(f5 - 2*x, x)], [b, c], dict=True)]; assert len(sol5) == 1; sol5 = sol5[0]
g5 = sp.factor(f5.subs(sol5) - 2*x); assert sp.simplify(g5 - a*(x - 3)**2) == 0
area5 = integrate(a*(x - 3)**2, (x, 0, 3)); assert area5 == 9*a          # a>0: 곡선이 직선 위, 영역 0≤x≤3
a5 = [v for v in solve(sp.Abs(9*a) - 18, a)]; assert sorted(a5) == [-2, 2]
F5 = f5.subs(sol5).subs(a, 2); assert expand(F5 - (2*(x - 3)**2 + 2*x)) == 0
assert F5.subs(x, 3) == 6 and diff(F5, x).subs(x, 3) == 2
assert sp.N(sp.Integral(sp.Abs(F5 - 2*x), (x, 0, 3))) - 18 < 1e-9
assert set(sp.real_roots(Poly(F5 - 2*x, x))) == {3}                     # 교점은 x=3 하나 → y축이 있어야 닫힘
ans5 = F5.subs(x, 1); assert ans5 == 10
w5 = (2*(x - 3)**2).subs(x, 1); assert w5 == 8                           # 2x를 더하지 않음
chk(5, ans5, [w5])
Fm = f5.subs(sol5).subs(a, -2)
assert sp.N(sp.Integral(sp.Abs(Fm - 2*x), (x, 0, 3))) - 18 < 1e-9 and Fm.subs(x, 1) == -6
print('ABLATION 5 최고차항의 계수가 양수: 필요(빼면 a=-2도 넓이 18, f(1)=', Fm.subs(x, 1), ')')
print('ABLATION 5 점 (3,6): 필요(빼면 만나는 점의 위치가 정해지지 않음) · 한 점에서만: 필요(빼면 f−2x가 완전제곱이 아니고 f가 정해지지 않음)')
print('ABLATION 5 넓이 18: 필요(빼면 a가 정해지지 않음, f(1)=4a+2) · y축: 필요(교점이 하나라 곡선과 직선만으로는 닫힌 영역이 없음)')

# ===== 6번 =====
v6 = a*t - 4*t**3
x6 = integrate(v6.subs(t, s), (s, 0, t))
a6 = solve(x6.subs(t, 2), a); assert a6 == [8]
V = v6.subs(a, 8); X = x6.subs(a, 8)
assert expand(V - 4*t*(2 - t**2)) == 0 and expand(X - (4*t**2 - t**4)) == 0
tp = [r_ for r_ in solve(V, t) if r_ > 0]; assert tp == [sqrt(2)] and 1 < sqrt(2) < 2
assert V.subs(t, 1) > 0 and V.subs(t, R(3, 2)) < 0                       # √2에서 부호 +→−
ans6 = (X.subs(t, sqrt(2)) - X.subs(t, 1)) + (X.subs(t, sqrt(2)) - X.subs(t, 2)); assert ans6 == 5
assert abs(sp.N(sp.Integral(sp.Abs(V), (t, 1, 2))) - 5) < 1e-9
w6 = abs(X.subs(t, 2) - X.subs(t, 1)); assert w6 == 3                    # 위치의 변화량
chk(6, ans6, [w6])
print('ABLATION 6 t=2에서 위치 0: 필요(빼면 a가 정해지지 않음)')
d02 = sp.N(sp.Integral(sp.Abs(V), (t, 0, 2))); assert abs(d02 - 8) < 1e-9
print('ABLATION 6 구간 시작 1: 필요(t=0부터면 거리', d02, ')')

# ===== 7번 =====
f7 = (x - al)*(x - be)**2
assert sp.factor(diff(f7, x)) == (x - be)*(3*x - 2*al - be) or expand(diff(f7, x) - (x - be)*(3*x - 2*al - be)) == 0
M7 = sp.factor(f7.subs(x, (2*al + be)/3)); assert sp.simplify(M7 - R(4, 27)*(be - al)**3) == 0
def locmax(A, B):
    F = f7.subs({al: A, be: B}); out = []
    for c_ in set(sp.real_roots(Poly(diff(F, x), x))):
        if diff(F, x, 2).subs(x, c_) < 0: out.append(F.subs(x, c_))
    return out
hit = []; mx = 0
grid = [R(i, 10) for i in range(-10, 21)]
for A in grid:
    for B in grid:
        if A > B: continue
        for vv in locmax(A, B):
            assert vv == R(4, 27)*(B - A)**3
            mx = max(mx, vv)
            if vv == 4: hit.append((A, B))
print('  7번 극댓값 4인 (α, β):', hit, ' 격자 최댓값', mx)
assert hit == [(-1, 2)] and mx == 4
assert locmax(1, 1) == []                                               # α=β이면 극값 없음
F7 = f7.subs({al: -1, be: 2}); assert expand(diff(F7, x) - 3*x*(x - 2)) == 0 and F7.subs(x, 0) == 4
ans7 = diff(F7, x).subs(x, 1); assert ans7 == -3
assert (al + 2*be).subs({al: -1, be: 2})/3 == 1; w7a = 0                # 반대쪽 삼등분점 x=1을 극대점으로
w7b = ((x - 2)**2 + (x + 1)*(x - 2)).subs(x, 1); assert w7b == -1       # (x−2)²의 도함수를 (x−2)로
chk(7, ans7, [w7a, w7b])
print('ABLATION 7 상한 2: 필요(상한이 3이면 (α,β)=(-1,2), (0,3) 등 여럿, f\'(1)=', [diff(f7.subs({al: A, be: A + 3}), x).subs(x, 1) for A in (-1, 0)], ')')
print('ABLATION 7 하한 -1: 필요(하한이 -2이면 (α,β)=(-2,1)도 됨, f\'(1)=', diff(f7.subs({al: -2, be: 1}), x).subs(x, 1), ')')
print('ABLATION 7 극댓값 4: 필요(빼면 α, β가 정해지지 않음)')

# ===== 8번 =====
fa = (x - al)**3 - k*x
d8 = diff(fa, x); assert expand(d8 - (3*(x - al)**2 - k)) == 0           # 최솟값 −k (x=α)
sol8 = [{al: 3, k: 1}]
F8 = fa.subs(sol8[0]); assert sp.factor(F8 + x) == (x - 3)**3
q = Poly(diff(F8, x), x); vx = -q.all_coeffs()[1]/(2*q.all_coeffs()[0]); assert vx == 3 and diff(F8, x).subs(x, 3) == -1
ans8 = F8.subs(x, 1); assert ans8 == -9
# 유일성: (나)만 쓰면 f=(x−3)³−x+C, (가)에서 f+kx=(x−3)³+(k−1)x+C가 세제곱 꼴 ⇔ k=1, C=0
C = symbols('C', real=True)
G = (x - 3)**3 - x + C + k*x
eqs = Poly(expand(G - (x - be)**3), x).all_coeffs()
assert solve(eqs, [be, k, C], dict=True) == [{be: 3, k: 1, C: 0}]
for Gb in ((x - 1)**2*(x - 3), (x - 1)*(x**2 + 1), (x - 1)*(x - 2)*(x - 4)):   # 부호가 바뀌는 근에서 g′≠0이면 꺾임
    assert [c_ for c_ in sp.real_roots(Poly(Gb, x)) if diff(Gb, x).subs(x, c_) != 0], Gb
w8a = ((x - 3)**3).subs(x, 1); assert w8a == -8                           # 삼중근을 f의 것으로
w8b = ((x - 3)**3 + x).subs(x, 1); assert w8b == -7                       # k 부호
chk(8, ans8, [w8a, w8b])
print('ABLATION 8 (가): 필요(빼면 f=(x−3)³−x+C, f(1)=-9+C 정해지지 않음)')
print('ABLATION 8 (나): 필요(빼면 f=(x−α)³−kx에서 α, k가 정해지지 않음)')

assert [IT[n_]['ans'] for n_ in (5, 6, 7, 8)] == [5, 2, 1, 3]
print('공차 1 문항:', D1)
assert len(D1) >= 1, D1
print('ALL OK')
