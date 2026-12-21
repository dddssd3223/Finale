# -*- coding: utf-8 -*-
# 17번 후보 A17 (J37 3판: f(x)=x^3-9x^2+27x+k, g(x)=f(2-x), 두 곡선의 x절편 사이 거리 6,
#  g가 'f와 x축, y축으로 둘러싸인 부분'을 두 부분으로 나눌 때 작은 넓이의 4배) 검증 · author='claude'
import sympy as sp, os
x, k, p = sp.symbols('x k p', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]

f = x**3 - 9*x**2 + 27*x + k
g = f.subs(x, 2 - x)
assert sp.expand(f - ((x - 3)**3 + k + 27)) == 0
assert sp.expand(g - (-(x + 1)**3 + k + 27)) == 0
assert sp.expand(f - g - 2*(x - 1)*(x**2 - 2*x + 13)) == 0 and sp.discriminant(x**2 - 2*x + 13, x) < 0   # x=1에서만 만남
# f의 영점 p → g의 영점 2-p, 거리 |2p-2|=6
ps = sorted(sp.solve(sp.Eq(sp.Abs(2*p - 2), 6), p)); assert ps == [-2, 4]
kv = {pv: sp.solve(f.subs(x, pv), k)[0] for pv in ps}; print('영점 → k:', kv)
assert kv == {-2: 98, 4: -28}
for pv in ps: assert g.subs({k: kv[pv], x: 2 - pv}) == 0

# (i) 영점 -2, k=98: 부분은 -2<=x<=0, 0<=y<=f. g는 그 밖(위쪽)
fm, gm = f.subs(k, 98), g.subs(k, 98)
assert fm.subs(x, 0) == 98 and fm.subs(x, -2) == 0 and gm.subs(x, 0) == 124 and gm.subs(x, -2) == 126
assert sp.solve_univariate_inequality(gm < fm, x, relational=False).intersect(sp.Interval(-2, 0)) == sp.EmptySet
Tm = sp.integrate(fm, (x, -2, 0)); print('영점 -2: 부분 넓이', Tm, '(나누어지지 않음)')

# (ii) 영점 4, k=-28
f4, g4 = f.subs(k, -28), g.subs(k, -28)
assert sp.expand(f4 - ((x - 3)**3 - 1)) == 0 and sp.expand(g4 + (x + 1)**3 + 1) == 0
assert f4.subs(x, 0) == -28 and f4.subs(x, 4) == 0 and g4.subs(x, 0) == -2 and g4.subs(x, 1) == f4.subs(x, 1) == -9
inside = sp.solve_univariate_inequality(g4 < 0, x, relational=False).intersect(
    sp.solve_univariate_inequality(g4 > f4, x, relational=False)).intersect(sp.Interval.open(0, 4))
assert inside == sp.Interval.open(0, 1)                            # g는 0<x<1에서 부분 안쪽 (y축에서 들어옴)
T = sp.integrate(-f4, (x, 0, 4)); assert T == 24
U = sp.integrate(-g4, (x, 0, 1)) + sp.integrate(-f4, (x, 1, 4))    # x축과 만나는 조각
L = sp.integrate(g4 - f4, (x, 0, 1))                               # 나머지
assert sp.integrate(-g4, (x, 0, 1)) == R(19, 4) and sp.integrate(-f4, (x, 1, 4)) == R(27, 4)
assert U == R(23, 2) and L == R(25, 2) and U + L == T and U < L
ANS = 4*U; assert ANS == 46
assert sp.simplify(sp.integrate(g - f, (x, 0, 1)) - R(25, 2)) == 0     # 아래쪽 조각은 k와 무관

# 수치 확인(격자)
F = sp.lambdify(x, f4); G = sp.lambdify(x, g4)
n = 200000; up = lo = 0.0; h = 4/n
for i in range(n):
    xv = (i + .5)*h; fv = F(xv); gv = G(xv); mid = min(max(gv, fv), 0.0)
    up += (0.0 - mid)*h; lo += (mid - fv)*h
assert abs(up - 11.5) < 1e-3 and abs(lo - 12.5) < 1e-3

# 오답 경로
D = 2*sp.integrate(-f4, (x, 1, 4)); assert D == R(27, 2) and T - D == R(21, 2)   # 대칭 두 배(y축에서 잘림을 놓침)
ch = [sp.Integer(v) for v in IT['choices']]
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 3
assert len(set(ch)) == 5 and {ch[i+1] - ch[i] for i in range(4)} == {4}           # 오름차순 공차 4
assert all(w in IT['choices'] for w in IT['wrongs'])
assert 4*L == ch[3] and 4*(T - D) == ch[1] and 4*D == ch[4]                        # ④ 큰 값, ② ⑤ 대칭 두 배
assert ANS not in {9, 27, 2, 6, 28, 98, 24}

# 원문 J37: f=(x-2)^3-4, S-int_0^4 g = -int_0^4 f = 16
fo = x**3 - 6*x**2 + 12*x - 12
assert sp.expand(fo - ((x - 2)**3 - 4)) == 0 and -sp.integrate(fo, (x, 0, 4)) == 16
print('원문 답 16 확인')

# 조건 빼 보기
print("ABLATION 17 '두 점 사이의 거리는 6': 필요(k가 정해지지 않음)")
assert Tm > 0
print("ABLATION 17 '두 부분으로 나눌 때': 필요(영점 -2인 경우에도 부분의 넓이가 정해져 답이 하나가 아님)")
g6 = f4.subs(x, 6 - x)
U6 = sp.integrate(-g6, (x, 2, 3)) + sp.integrate(-f4, (x, 3, 4)); assert g6.subs(x, 2) == 0 and U6 == 2*sp.integrate(-f4, (x, 3, 4))
print('ABLATION 17 g(x)=f(2-x): 필요(f(6-x)이면 조각이 직선 x=3에 대칭이라 y축에서 잘리는 판단이 사라짐)')
assert sp.diff(sp.integrate(g - f, (x, 0, 1)), k) == 0 and sp.diff(sp.integrate(-g, (x, 0, 1)) + sp.integrate(-f, (x, 1, 4)), k) != 0
print("ABLATION 17 '작은 값': 필요(큰 값은 상수항과 무관해 k 없이 나옴)")
print('ALL OK')
