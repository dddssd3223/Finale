# -*- coding: utf-8 -*-
# 17번 후보 A17 (M33 1판: f=3x^4+ax^3+b, g=f (x<c), 8-f (x>=c) 미분가능, (가) |g-k| 미분가능한 k 없음, (나) g(1)=5) 검증 · author='claude'
import sympy as sp, os
x, a, b, c = sp.symbols('x a b c', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
M, G1, ASK = 8, 5, -1
f = 3*x**4 + a*x**3 + b


def S_set(av, bv, cv):
    """|g-k|가 실수 전체에서 미분가능한 k 전부(g가 미분가능·전사일 때): g=k인 모든 점에서 g'=0"""
    ff = f.subs({a: av, b: bv}); d = sp.diff(ff, x)
    assert ff.subs(x, cv) == sp.Integer(M)/2 and d.subs(x, cv) == 0          # g 미분가능
    gval = lambda t: ff.subs(x, t) if t < cv else M - ff.subs(x, t)
    out = []
    for z in set(sp.solve(d, x)):                                            # g'=0인 점
        kv = gval(z)
        roots = [r for r in sp.real_roots(sp.Poly(ff - kv, x)) if r < cv] + \
                [r for r in sp.real_roots(sp.Poly(M - ff - kv, x)) if r >= cv]
        if all(d.subs(x, r) == 0 for r in set(roots)):
            out.append(kv)
    return sorted(set(out))


# ---------- 1) 미분가능 → f(c)=4, f'(c)=0 → c=0 또는 c=-a/4
assert sp.factor(sp.diff(f, x)) == 3*x**2*(a + 4*x)
print("g 미분가능 ⇔ f(c)=4, f'(c)=0 ⇔ c=0 또는 c=-a/4")

# ---------- 2) c=-a/4≠0 꼴: 감소함수, S={4, ...}≠∅ → (가) 위배
fam = lambda cv: (-4*cv, 4 + cv**4)                     # a=-4c, b=4+c^4
for cv in (R(-3), R(-1), R(-1, 2), R(1, 2), R(1), R(2), R(7, 5)):
    av, bv = fam(cv)
    assert f.subs({a: av, b: bv, x: cv}) == 4
    assert 4 in S_set(av, bv, cv)
assert S_set(0, 4, 0) == [4]                            # c=0, a=0
print('c=-a/4(≠0)와 c=0, a=0: k=4에서 미분가능 → (가) 위배')

# ---------- 3) c=0, a≠0: S=∅
for av in (R(-8), R(-4), R(-2), R(-1, 2), R(1), R(3), R(4), R(10)):
    assert S_set(av, 4, 0) == []
print('c=0, a≠0: 미분가능하게 하는 k 없음 → (가) 성립')

# ---------- 4) (나)
g1 = M - f.subs({b: 4, x: 1})                           # c=0이므로 x=1은 오른쪽 조각
asol = sp.solve(sp.Eq(g1, G1), a); assert asol == [-4]
FF = f.subs({a: -4, b: 4}); ANS = FF.subs(x, ASK); assert ANS == 11
assert S_set(-4, 4, 0) == []
print('(나): g(1)=1-a=5 → a=-4, f(x)=3x^4-4x^3+4, f(-1) =', ANS)

# ---------- 5) 먼저 잡는 경우(c=-a/4)만 푼 값은 정답이 아님
cc = sp.Symbol('cc', real=True)
fc = f.subs({a: -4*cc, b: 4 + cc**4})
e1 = sp.Poly(sp.expand(fc.subs(x, 1) - G1), cc)                 # c>1: g(1)=f(1)
e2 = sp.Poly(sp.expand(M - fc.subs(x, 1) - G1), cc)             # c<=1: g(1)=8-f(1)
r1 = [r for r in sp.real_roots(e1) if r > 1]; r2 = [r for r in sp.real_roots(e2) if r <= 1 and r != 0]
assert len(r1) == 1 and not r2 and not r1[0].is_rational
v_nat = fc.subs(x, ASK).subs(cc, r1[0])
assert abs(float(v_nat) - 11) > 1e-6
print('먼저 잡는 경우만 풀면 c^4-4c+2=0 (c>1), f(-1) ≈ %.3f ≠ 11 — 그리고 (가)로 탈락' % float(v_nat))

# ---------- 6) 선지
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 5
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print('정답 = 선지 ⑤, 선지 오름차순 등차', vs[1] - vs[0])

# ---------- 7) 오답 경로
a4 = sp.solve(sp.Eq(f.subs({b: 4, x: 1}), G1), a); assert a4 == [-2] and f.subs({a: -2, b: 4, x: ASK}) == 9   # ④ 조각 오독
assert f.subs({a: 0, b: 4, x: ASK}) == 7 and (M - f.subs({a: 0, b: 4, x: 1})) == 1                              # ③ a=0
assert f.subs({a: 4, b: 4, x: ASK}) == 3 and (M - f.subs({a: 4, b: 4, x: 1})) == -3                             # ① 부호
assert set(IT['wrongs']) == {'3', '7', '9'} and all(w in ch for w in IT['wrongs'])
print('오답 근거 OK: 9(조각 오독), 7(a=0), 3(부호)')
assert ANS not in {3, 4, 8, 1, 5, -1}
print('정답은 본문의 수와 다름')

# ---------- 8) 조건 빼 보기
print('ABLATION 17 (가): 필요(빼면 c=-a/4 꼴의 c≈%.3f도 (나)를 만족시켜 f(-1)이 둘)' % float(r1[0]))
assert all(S_set(av, 4, 0) == [] for av in (R(-4), R(-2), R(3)))
print('ABLATION 17 (나): 필요(빼면 c=0, b=4인 모든 a≠0이 (가)를 만족시켜 f(-1)=7-a가 정해지지 않음)')
print("ABLATION 17 미분가능: 필요(연속만이면 f'(c)=0이 없어 c가 정해지지 않음. 꺾인 이음점에서도 (가)는 성립)")
assert sp.solve(sp.Eq(M - f.subs({b: 4, x: 1}), 3), a) == [-2]
print('ABLATION 17 (나)의 값: 필요(3으로 바꾸면 a=-2, f(-1)=9)')

# ---------- 9) 원문 M33: f=x^4+ax^3+b, c=-3a/4, b=13/3, c=1 → f(2)=29/3
fo = x**4 - R(4, 3)*x**3 + R(13, 3)
assert fo.subs(x, 1) == 4 and sp.diff(fo, x).subs(x, 1) == 0 and fo.subs(x, 0) + 4 == R(25, 3) and fo.subs(x, 2) == R(29, 3)
print('원문 M33: b=13/3, c=1, f(2)=29/3 (원문 정답 ⑤)')
print('ALL OK')
