# -*- coding: utf-8 -*-
# 17번 후보 A17 (I37 2판: 계수 ±1, f(0)=0, (가) ∫_0^{2a}|f| = |∫_0^{2a} f| = 14/3, (나) ∫_0^{3a} f = 27/2, f(2a)) 검증 · author='claude'
import sympy as sp, os
x, r, a = sp.symbols('x r a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
V, W = R(14, 3), R(27, 2)


def solve_all(v=V, w=W, need_sign=True):
    """조건을 만족시키는 (p, r, a, f(2a)) 전부. need_sign=False이면 (가)의 첫 등식을 뺌.
    9F(2a)-4F(3a) = -12·p·a^3 이므로 p·a^3 = (4w - 9·s2·v)/12 (s2 = ±1: (가)의 절댓값 두 경우)"""
    out = []
    for s2 in (1, -1):
        q = (4*w - 9*s2*v)/12
        if q == 0:
            continue
        p = 1 if q > 0 else -1
        av = sp.real_root(sp.Abs(q), 3)
        rv = sp.simplify((9*av**3 - w/p)/(R(9, 2)*av**2))
        f = p*x*(x - rv)
        assert sp.simplify(sp.integrate(f, (x, 0, 3*av)) - w) == 0
        assert sp.simplify(sp.Abs(sp.integrate(f, (x, 0, 2*av))) - v) == 0
        if need_sign and (0 < rv) and (rv < 2*av):        # (0, 2a)에서 부호가 바뀜
            continue
        out.append((p, rv, av, sp.simplify(f.subs(x, 2*av))))
    return sorted(set(out), key=lambda z: (z[0], float(z[2])))


S = solve_all()
assert S == [(1, -1, 1, 6)], S
ANS = S[0][3]
f = x*(x + 1)
assert sp.integrate(f, (x, 0, 2)) == V and sp.integrate(sp.Abs(f), (x, 0, 2)) == V and sp.integrate(f, (x, 0, 3)) == W
print('조건을 만족시키는 것은 f = x(x+1), a = 1뿐 → f(2a) =', ANS)

# 소거 식: 9·F(2a) - 4·F(3a) = -12 p a^3
p_ = sp.Symbol('p')
F = lambda t: p_*(t**3/3 - r*t**2/2)
assert sp.expand(9*F(2*a) - 4*F(3*a) + 12*p_*a**3) == 0
assert sorted({(4*W - 9*s*V)/12 for s in (1, -1)}) == [1, 8]
# (나) ⇔ 2a·f(2a) = 8W/9
assert sp.expand(2*a*(p_*2*a*(2*a - r)) - R(8, 9)*F(3*a)) == 0
print('p·a^3 = 1 또는 8 (p = 1), 2a·f(2a) = 12')

# ---------- 선지
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 5
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print('정답 = 선지 ⑤, 선지 오름차순 등차', vs[1] - vs[0])

# ---------- 오답 경로
S0 = solve_all(need_sign=False)
assert S0 == [(1, -1, 1, 6), (1, R(13, 4), 2, 3)], S0                       # ④: a=2를 버리지 않음
g = x*(x - R(13, 4))
assert sp.Abs(sp.integrate(g, (x, 0, 4))) == V and sp.integrate(sp.Abs(g), (x, 0, 4)) > V
Sm = solve_all(w=-W, need_sign=False)
assert sorted(z[3] for z in Sm) == [-6, -3] and all(z[0] == -1 for z in Sm)  # ①②: 위로 볼록, (나) 부호 놓침
assert set(IT['wrongs']) == {'-6', '-3', '3'} and all(wv in ch for wv in IT['wrongs'])
print('오답 근거 OK: 3(a=2 갈래), -6·-3(위로 볼록으로 두고 (나)의 부호를 놓침)')
assert ANS not in {1, -1, 0, 2, V, 3, W}
print('정답은 본문의 수와 다름')

# ---------- 조건 빼 보기
assert sorted(z[3] for z in S0) == [3, 6]
print('ABLATION 17 (가) 첫 등식: 필요(빼면 f(2a) = 6, 3 둘)')
alts = {str(v): [z[3] for z in solve_all(v=v)] for v in (R(10, 3), R(8, 3), R(13, 3), 5, 6)}
assert all(ANS not in vals for vals in alts.values())
print('ABLATION 17 (가)의 값 14/3: 필요(값을 바꾸면 답이 바뀌거나 없어짐. 값 → f(2a):', alts, ')')
# (나) 빼기: (가)만으로는 한 매개변수 족
fam = [(1, rv, av) for rv, av in ((-1, 1), (0, sp.root(R(7, 4), 3)))]
assert sp.simplify(sp.integrate(x*x, (x, 0, 2*fam[1][2])) - V) == 0
print('ABLATION 17 (나): 필요(빼면 f = x^2 등도 (가)를 만족시켜 정해지지 않음)')
neg = solve_all(w=-W)
assert [z[3] for z in neg] == [-6]
print('ABLATION 17 (나)의 부호: 필요(바꾸면 f(2a) = -6)')

# ---------- 원문 I37
fo = -4*x*(x - 1)
Io = sp.integrate(fo, (x, 0, a)); assert sp.factor(Io) == -2*a**2*(2*a - 3)/3
assert sp.simplify(sp.integrate(fo, (x, 1 - a, 1)) - Io) == 0 and fo.subs(x, R(3, 2)) == -3
print('원문 I37: a <= 3/2, f(a)의 최솟값 -3 (원문 정답 ②)')
print('ALL OK')
