# -*- coding: utf-8 -*-
# 17번 후보 A17 (J37 2판: f(x)=x^3-9x^2+27x+k, f(0)f(1)f(4)=0, g(x)=f(2-x),
#  g가 'f와 x축, y축으로 둘러싸인 부분'을 두 부분으로 나눌 때 작은 넓이의 4배) 검증 · author='claude'
import sympy as sp, os
x, a = sp.symbols('x a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]

f = x**3 - 9*x**2 + 27*x + a          # 아래의 a는 본문의 상수 k
K = 2                                   # g(x)=f(K-x), 대칭축 x=K/2
g = f.subs(x, K - x)
c = a + 27
assert sp.expand(f - ((x - 3)**3 + c)) == 0
assert sp.expand(g - (-(x + 1)**3 + c)) == 0
assert sp.expand(f - g - 2*(x - 1)*(x**2 - 2*x + 13)) == 0 and sp.discriminant(x**2 - 2*x + 13, x) < 0   # x=1에서만 만남
cands = sorted(sp.solve(f.subs(x, 0)*f.subs(x, 1)*f.subs(x, 4), a), reverse=True); print('k 후보:', cands)
assert cands == [0, -19, -28]
assert [sp.solve(f.subs(a, kv), x)[0] if kv == 0 else [r for r in sp.solve(f.subs(a, kv), x) if r.is_real][0] for kv in cands] == [0, 1, 4]

def info(av, gg=None):
    """둘러싸인 부분 D와, g가 D를 나누는지. (종류, 전체 넓이, 안쪽 구간)"""
    fa = f.subs(a, av); ga = (g if gg is None else gg).subs(a, av)
    z = [r for r in sp.solve(fa, x) if r.is_real][0]        # f는 증가, 실근 하나
    if z == 0:
        return 'none', None, None
    assert z > 0 and fa.subs(x, 0) < 0                       # 부분: 0<=x<=z, f<=y<=0
    total = sp.integrate(-fa, (x, 0, z))
    inside = sp.solve_univariate_inequality(ga < 0, x, relational=False).intersect(
        sp.solve_univariate_inequality(ga > fa, x, relational=False)).intersect(sp.Interval.open(0, z))
    return ('cut' if inside.measure > 0 else 'nocut'), total, inside

res = {av: info(av) for av in cands}
for av in cands: print(f'a={av}:', res[av])
assert [res[v][0] for v in cands] == ['none', 'nocut', 'cut']      # 0: 부분 없음, 1: 닿기만 함, 4: 나눔
# 영점 1(k=-19): g는 부분과 점 (1,0)에서만 만남
g1 = g.subs(a, -19); assert g1.subs(x, 1) == 0 and g1.subs(x, 0) == 7 and sp.diff(g1, x).subs(x, R(1, 2)) < 0
# a=4
f4, g4 = f.subs(a, -28), g.subs(a, -28)
assert sp.expand(f4 - ((x - 3)**3 - 1)) == 0 and sp.expand(g4 + (x + 1)**3 + 1) == 0
assert f4.subs(x, 0) == -28 and f4.subs(x, 4) == 0 and g4.subs(x, 0) == -2 and g4.subs(x, 1) == f4.subs(x, 1) == -9
assert res[-28][2] == sp.Interval.open(0, 1)                         # g는 0<x<1에서 부분 안쪽 (y축에서 들어옴)
T = res[-28][1]; assert T == 24
U = sp.integrate(-g4, (x, 0, 1)) + sp.integrate(-f4, (x, 1, 4))    # x축과 만나는 조각
L = sp.integrate(g4 - f4, (x, 0, 1))                               # 나머지
assert sp.integrate(-g4, (x, 0, 1)) == R(19, 4) and sp.integrate(-f4, (x, 1, 4)) == R(27, 4)
assert U == R(23, 2) and L == R(25, 2) and U + L == T and U < L
ANS = 4*U; assert ANS == 46
# 아래쪽 조각은 상수항과 무관(큰 값을 물으면 a 없이 답이 나옴) → 작은 값을 물음
assert sp.simplify(sp.integrate(g - f, (x, 0, 1)) - R(25, 2)) == 0

# 수치 확인(격자)
def num(av):
    F = sp.lambdify(x, f.subs(a, av)); G = sp.lambdify(x, g.subs(a, av))
    z = float([r for r in sp.solve(f.subs(a, av), x) if r.is_real][0])
    n = 200000; up = lo = 0.0; h = z/n
    for i in range(n):
        xv = (i + .5)*h; fv = F(xv); gv = G(xv)
        mid = min(max(gv, fv), 0.0)
        up += (0.0 - mid)*h; lo += (mid - fv)*h
    return up, lo
u4, l4 = num(-28); assert abs(u4 - 11.5) < 1e-3 and abs(l4 - 12.5) < 1e-3
u1, l1 = num(-19); assert abs(u1) < 1e-9 and abs(l1 - 8.25) < 1e-3   # a=1: 나누어지지 않음

# 오답 경로
D = 2*sp.integrate(-f4, (x, 1, 4)); assert D == R(27, 2) and T - D == R(21, 2)   # 대칭 두 배(y축에서 잘림을 놓침)
ch = [sp.Integer(v) for v in IT['choices']]
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 3
assert len(set(ch)) == 5 and {ch[i+1] - ch[i] for i in range(4)} == {4}           # 오름차순 공차 4
assert all(w in IT['choices'] for w in IT['wrongs'])
assert 4*L == ch[3] and 4*(T - D) == ch[1] and 4*D == ch[4]                        # ④ 큰 값, ② ⑤ 대칭 두 배
assert ANS not in {4, 0, 1, 2, 9, 27, 19, 28, 24}

# 원문 J37: f=(x-2)^3-4, S-int_0^4 g = -int_0^4 f = 16
fo = x**3 - 6*x**2 + 12*x - 12
assert sp.expand(fo - ((x - 2)**3 - 4)) == 0 and -sp.integrate(fo, (x, 0, 4)) == 16
print('원문 답 16 확인')

# 조건 빼 보기
print("ABLATION 17 f(0)f(1)f(4)=0: 필요(k가 정해지지 않음)")
assert res[-19][0] == 'nocut' and res[-19][1] == R(33, 4)
print("ABLATION 17 '나누어지는 두 부분이 존재할 때': 필요(영점 1에서도 부분의 넓이 33/4가 정해져 답이 하나가 아님)")
# 대칭축을 변곡점(x=3)으로: g=f(6-x) → 조각이 대칭, a=4에서 대칭 두 배가 맞게 됨
g6 = f.subs(x, 6 - x); k6 = info(-28, g6); assert k6[0] == 'cut' and k6[2] == sp.Interval.open(2, 3)
U6 = sp.integrate(-g6.subs(a, -28), (x, 2, 3)) + sp.integrate(-f4, (x, 3, 4)); assert U6 == 2*sp.integrate(-f4, (x, 3, 4))
print('ABLATION 17 g(x)=f(2-x): 필요(f(6-x)이면 조각이 직선 x=3에 대칭이라 y축에서 잘리는 판단이 사라짐)')
assert sp.diff(sp.integrate(g - f, (x, 0, 1)), a) == 0 and sp.diff(sp.integrate(-g, (x, 0, 1)) + sp.integrate(-f, (x, 1, 4)), a) != 0
print("ABLATION 17 '작은 값': 필요(큰 값은 상수항과 무관해 k 없이 나옴)")
print('ALL OK')
