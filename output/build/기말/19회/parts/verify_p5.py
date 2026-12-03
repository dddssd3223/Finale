# -*- coding: utf-8 -*-
# 17번 후보 A17 (J37 1판: f(x)=x^3-6x^2+12x-a-6, f(a)=0, g(x)=f(4-x),
#  g가 'f와 x축, y축으로 둘러싸인 부분'을 나눌 때 큰 부분 넓이의 4배) 검증 · author='claude'
import sympy as sp, os
x, a = sp.symbols('x a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]

f = x**3 - 6*x**2 + 12*x - a - 6
g = f.subs(x, 4 - x)
assert sp.expand(f - ((x - 2)**3 + 2 - a)) == 0
assert sp.expand(g - (-(x - 2)**3 + 2 - a)) == 0
assert sp.expand(f - g - 2*(x - 2)**3) == 0                 # 두 곡선은 x=2에서만 만난다
cands = sorted(sp.solve(f.subs(x, a), a)); print('a 후보:', cands)
assert cands == [1, 2, 3]
assert sp.expand(f.subs(x, a) - (a - 1)*(a - 2)*(a - 3)) == 0

def info(av):
    """부분 D: 0<=x<=av, f<=y<=0. g가 D를 나누는지와 조각 넓이."""
    fa, ga = f.subs(a, av), g.subs(a, av)
    assert fa.subs(x, 0) < 0 and fa.subs(x, av) == 0 and sp.diff(fa, x).subs(x, 2) == 0
    total = sp.integrate(-fa, (x, 0, av))
    # D 안쪽(f<y<0)을 지나는 g의 x 구간: f<g<0
    inside = sp.solve_univariate_inequality(ga < 0, x, relational=False).intersect(
        sp.solve_univariate_inequality(ga > fa, x, relational=False)).intersect(sp.Interval.open(0, av))
    cut = inside.measure > 0
    upper = None
    if cut:
        # g보다 위쪽 조각: 각 x에서 max(f,g)<=y<=0
        gz = [r for r in sp.solve(ga, x) if r.is_real][0]
        upper = sp.integrate(-ga, (x, gz, 2)) + sp.integrate(-fa, (x, 2, av))
    return total, cut, upper, inside

res = {}
for av in cands:
    total, cut, upper, inside = info(av)
    res[av] = (total, cut, upper)
    print(f'a={av}: 만나는 점 (2, {2 - av}), 전체 넓이 {total}, 나눔 {cut}, 안쪽 구간 {inside}, 위쪽 조각 {upper}')
assert [res[v][1] for v in cands] == [False, False, True]      # a=3만 나눈다
total, _, upper = res[3]
assert total == R(27, 4) and upper == R(3, 2)
assert upper == 2*sp.integrate(1 - (x - 2)**3, (x, 2, 3))      # 직선 x=2 대칭
lower = total - upper; assert lower == R(21, 4) and lower > upper
ANS = 4*lower; assert ANS == 21

# 수치 확인(격자 넓이): a=3에서 D를 g 위/아래로 나눈 넓이
import math
def num(av):
    F = sp.lambdify(x, f.subs(a, av)); G = sp.lambdify(x, g.subs(a, av))
    n = 200000; up = lo = 0.0; h = av/n
    for i in range(n):
        xv = (i + .5)*h; fv = F(xv); gv = G(xv)
        if fv >= 0: continue
        top = 0.0; mid = min(max(gv, fv), 0.0)      # g가 D 안에 있으면 mid=g
        up += (top - mid)*h; lo += (mid - fv)*h
    return up, lo
u3, l3 = num(3); assert abs(u3 - 1.5) < 1e-4 and abs(l3 - 5.25) < 1e-4
u1, l1 = num(1); assert abs(u1) < 1e-9 and abs(l1 - 2.75) < 1e-4      # a=1: g가 D 밖(위쪽)
u2, l2 = num(2); assert abs(u2) < 1e-9 and abs(l2 - 4) < 1e-4          # a=2: 스치기만 함

ch = [sp.Integer(c) for c in IT['choices']]
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 3
assert len(set(ch)) == 5 and {ch[i+1] - ch[i] for i in range(4)} == {5}     # 오름차순 공차 5
assert all(w in IT['choices'] for w in IT['wrongs'])
# 탈락 갈래의 값(부분 전체 넓이의 4배)이 선지에 있음
assert 4*res[2][0] == 16 and 4*res[1][0] == 11
assert {'11', '16'} <= set(IT['choices'])
# 정답이 본문의 수·정해지는 a와 다름
assert ANS not in {6, 12, 4, 3, 0}

# 원문 J37: f=(x-2)^3-4, S-int_0^4 g = -int_0^4 f = 16
fo = x**3 - 6*x**2 + 12*x - 12
assert sp.expand(fo - ((x - 2)**3 - 4)) == 0 and fo.subs(x, 4) == 4 and fo.subs(x, 0) == -12
assert -sp.integrate(fo, (x, 0, 4)) == 16
c = 2 + sp.cbrt(4); assert sp.simplify(fo.subs(x, c)) == 0
# S = (g의 x절편 -12부터 0까지 g 아래) + (0부터 c까지 x축 아래 f와 g 사이) ... 대칭으로 S - int_0^4 g = -int_0^c f - int_c^4 f
lhs = -sp.integrate(fo, (x, 0, c)) - sp.integrate(fo, (x, c, 4)); assert sp.simplify(lhs - 16) == 0
print('원문 답 16 확인')

# 조건 빼 보기
print("ABLATION 17 '점 (a, 0)을 지난다': 필요(a가 정해지지 않음)")
vals = sorted({4*res[v][0] if not res[v][1] else 4*lower for v in cands}); assert vals == [11, 16, 21]
print("ABLATION 17 '곡선 y=g(x)에 의하여 나누어진': 필요(a=1, 2도 남아 값 11, 16, 21)")
# 대칭축을 x=1로 바꾸면(g=f(2-x)) 나누는 후보가 달라짐
g1 = f.subs(x, 2 - x); cut1 = []
for av in cands:
    fa, ga = f.subs(a, av), g1.subs(a, av)
    ins = sp.solve_univariate_inequality(ga < 0, x, relational=False).intersect(sp.solve_univariate_inequality(ga > fa, x, relational=False)).intersect(sp.Interval.open(0, av))
    cut1.append(ins.measure > 0)
assert cut1 == [False, True, True]
print('ABLATION 17 g(x)=f(4-x): 필요(대칭축이 x=1이면 a=2, 3이 모두 나눠 답이 정해지지 않음)')
assert sp.expand(sp.integrate(-(x**3 - 6*x**2 + 12*x - 12 - 6), (x, 0, 1))) != R(27, 4)
print("ABLATION 17 상수항의 a: 필요(상수항이 수이면 후보가 생기지 않음)")
print('ALL OK')
