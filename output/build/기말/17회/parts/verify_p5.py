# -*- coding: utf-8 -*-
# 17번 후보 A17 (I48 1판: 상수 p, 삼차함수 f, f(0)=15, f(1)=0, f(p)=-15,
#  (가) 모든 t에서 ∫_0^p f'(x+t)dx ≤ -30, (나) ∫_0^x f 는 x=5에서 극소, f(2)) 검증 · author='claude'
import sympy as sp, os
x, t = sp.symbols('x t', real=True)
A, B, C, P = sp.symbols('A B C P', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
F0, F1Z, FP, BOUND, XM, ASK = 15, 1, -15, -30, 5, 2      # f(0)=15, f(1)=0, f(p)=-15, ≤-30, x=5 극소, f(2)

f = A*x**3 + B*x**2 + C*x + F0                           # f(0)=15
# ∫_0^p f'(x+t)dx = f(t+p)-f(t)
u = sp.symbols('u', real=True)
chk = sp.integrate(sp.diff(f, x).subs(x, u + t), (u, 0, P)) - (f.subs(x, t + P) - f.subs(x, t))
assert sp.expand(chk) == 0
g = sp.expand(f.subs(x, t + P) - f.subs(x, t))
c2, c1, c0 = sp.Poly(g, t).all_coeffs()
assert sp.expand(c2 - 3*A*P) == 0 and sp.expand(c1 - (3*A*P**2 + 2*B*P)) == 0
print('g(t)=f(t+p)-f(t) =', sp.collect(g, t))

def kind_at(F, x0):
    """∫_0^x F 가 x0에서 극소/극대/극값 아님"""
    if F.subs(x, x0) != 0: return '극값 아님'
    e = R(1, 1000)
    l, r = F.subs(x, x0 - e), F.subs(x, x0 + e)
    return '극소' if l < 0 < r else ('극대' if l > 0 > r else '극값 아님')
def gmax(F, p):
    """t에 대한 f(t+p)-f(t)의 최댓값(없으면 None)"""
    G = sp.Poly(sp.expand(F.subs(x, t + p) - F.subs(x, t)), t)
    if G.degree() < 2: return None
    a2, a1, a0 = G.all_coeffs()
    if a2 >= 0: return None
    return a0 - a1**2/(4*a2)

# ---------- 1) 등식 전부: g(0)=f(p)-f(0)=-30 이므로 (가) ⇔ g(t)≤g(0) ⇔ (p≠0) 3ap<0 이고 일차항 0
# f(p)=-15≠f(0) 이므로 p≠0
eqs = [c1, f.subs(x, F1Z), f.subs(x, XM), f.subs(x, P) - FP]
SOL = [s for s in sp.solve(eqs, [A, B, C, P], dict=True) if s[A] != 0 and s[P] != 0]
assert len(SOL) == 3
TAB = []
for s in SOL:
    F = sp.expand(f.subs(s)); p = s[P]
    assert F.subs(x, 0) == F0 and F.subs(x, 1) == 0 and F.subs(x, p) == FP and F.subs(x, p/2) == 0
    G = sp.expand(F.subs(x, t + p) - F.subs(x, t))
    okA = bool(3*s[A]*p < 0)
    assert sp.expand(G - (3*s[A]*p*t**2 + BOUND)) == 0
    kd = kind_at(F, XM)
    TAB.append(dict(p=p, a=s[A], F=F, G=G, ga=okA, na=(kd == '극소'), kd=kd, val=F.subs(x, ASK), roots=sorted(sp.roots(sp.Poly(F, x)))))
    print('p =', p, '| f =', sp.factor(F), '| g(t) =', G, '| (가)', okA, '| x=5:', kd, '| f(2) =', F.subs(x, ASK))
OK = [r for r in TAB if r['ga'] and r['na']]
assert len(OK) == 1
T0 = OK[0]
assert T0['p'] == 10 and T0['a'] == R(-1, 3) and T0['roots'] == [1, 5, 9]
ANS = T0['val']; assert ANS == -7
# (가)를 실제 부등식으로도 확인
assert gmax(T0['F'], T0['p']) == BOUND
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 4
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print('조건을 모두 만족시키는 것은 하나: p=10, f(x)=-(1/3)(x-1)(x-5)(x-9) → f(2) =', ANS, '= 선지 ④ · 공차', vs[1] - vs[0])

# ---------- 2) 갈래별 값과 탈락 조건
by = {r['p']: r for r in TAB}
assert by[2]['val'] == -15 and by[2]['ga'] is False and by[2]['na'] is True and by[2]['a'] == 1 and by[2]['roots'] == [-3, 1, 5]
assert by[6]['val'] == -3 and by[6]['ga'] is True and by[6]['na'] is False and by[6]['kd'] == '극대' and by[6]['roots'] == [1, 3, 5]
assert all(str(r['val']) in ch for r in TAB)
print('갈래 p/2=1(-15, (가)의 방향에서만 탈락) · p/2=5(정답) · p/2=나머지 근(-3, (나)에서만 탈락) — 세 값이 모두 선지에 있음')
# 계수 양수 갈래는 (가)가 실제로 깨진다
G2 = by[2]['G']; assert G2.subs(t, 1) > BOUND
print('p=2: g(t)=6t^2-30 은 t=1에서', G2.subs(t, 1), '> -30 → (가) 불만족')
assert set(IT['wrongs']) == {'-15', '-3', '-11'} and all(w in ch for w in IT['wrongs'])
slip = sp.expand(R(1, 3)*(x - 1)*(x - 5)*(x + 9)); assert slip.subs(x, 0) == F0 and slip.subs(x, ASK) == -11
print('부호 실수 경로 f=(1/3)(x-1)(x-5)(x+9): f(2) =', slip.subs(x, ASK), '(선지 ③). ①은 채움')

# ---------- 3) 먼저 잡는 경우만 푼 값은 정답이 아님
assert by[2]['val'] != ANS and by[6]['val'] != ANS
print('먼저 잡는 경우: 주어진 근 1부터(p=2, 계수 1) → -15, 세 근 같은 간격(p=6, 계수 -1) → -3 — 둘 다 정답이 아님')
only_dir = sorted(r['val'] for r in TAB if r['ga']); only_min = sorted(r['val'] for r in TAB if r['na'])
assert only_dir == [-7, -3] and only_min == [-15, -7]
print('(가)의 방향만 쓰면', only_dir, '· (나)만 쓰면', only_min, '— 두 판정을 다 써야 하나로 줄어든다')

# ---------- 4) 선지 역대입
for v in vs:
    s = sp.solve([f.subs(x, 1), f.subs(x, XM), f.subs(x, ASK) - v], [A, B, C], dict=True)[0]
    Fv = sp.expand(f.subs(s))
    good = []
    for p in sp.real_roots(sp.Poly(Fv - FP, x)):
        p = sp.nsimplify(p)
        m = gmax(Fv, p)
        if m is not None and sp.simplify(m - BOUND) == 0 and kind_at(Fv, XM) == '극소': good.append(p)
    print('역대입 f(2) =', v, '→ f =', sp.factor(Fv), '| 조건을 만족시키는 p:', good)
    assert (len(good) == 1) == (v == ANS)

# ---------- 5) 조건 빼 보기
def fam(a_, r_): return sp.expand(a_*(x - 1)*(x - XM)*(x - r_))
def ps(F):       return [sp.nsimplify(z) if z.is_rational else z for z in sp.real_roots(sp.Poly(F - FP, x))]
# (가) 삭제: 근 1, 5, 7, 계수 -3/7
E1 = fam(R(-3, 7), 7); assert E1.subs(x, 0) == F0 and kind_at(E1, XM) == '극소' and len(ps(E1)) >= 1 and E1.subs(x, ASK) != ANS
print('ABLATION 17 (가): 필요(빼면 f=-(3/7)(x-1)(x-5)(x-7) 같은 함수도 남음, f(2) =', E1.subs(x, ASK), ')')
# -30 → -20: 등호가 사라져 다른 함수가 생김
ok20 = [pp for pp in ps(E1) if gmax(E1, pp) is not None and gmax(E1, pp) <= -20]
assert ok20, ps(E1)
print('ABLATION 17 (가)의 -30: 필요(-20으로 바꾸면 위 함수가 p ≈', sp.N(ok20[0], 5), '에서 조건을 만족시킴. 최댓값', sp.N(gmax(E1, ok20[0]), 5), ')')
assert all((gmax(E1, pp) is None) or sp.N(gmax(E1, pp)) > BOUND for pp in ps(E1))
# (가)의 방향 삭제
assert sorted(r['val'] for r in TAB if r['na']) == [-15, -7]
print('ABLATION 17 (가)의 방향: 필요(등호와 꼭짓점만 쓰면 p=2인 함수도 남아 -15, -7)')
# (나) 삭제 / 약화
assert sorted(r['val'] for r in TAB if r['ga']) == [-7, -3]
print('ABLATION 17 (나): 필요(f(5)=0으로만 읽으면 p=6인 함수도 남아 -7, -3. (나)를 통째로 빼면 근 5가 없어 정해지지 않음)')
E2 = sp.expand(-20*(x - 1)*((x - 1)**2 - R(1, 4)))      # (나) 없이: 중심 1, p=2
assert E2.subs(x, 0) == F0 and E2.subs(x, 1) == 0 and E2.subs(x, 2) == FP and gmax(E2, 2) == BOUND and E2.subs(x, XM) != 0
# f(1)=0 삭제: 중심 5, 근 2, 5, 8
E3 = sp.expand(R(-3, 16)*(x - 5)*((x - 5)**2 - 9))
assert E3.subs(x, 0) == F0 and E3.subs(x, 10) == FP and gmax(E3, 10) == BOUND and kind_at(E3, XM) == '극소' and E3.subs(x, 1) != 0 and E3.subs(x, ASK) != ANS
print('ABLATION 17 f(1)=0: 필요(빼면 f=-(3/16)(x-2)(x-5)(x-8), p=10도 남음, f(2) =', E3.subs(x, ASK), ')')
# f(0)=15 삭제: 정답 함수의 2배
E4 = sp.expand(2*T0['F'])
ok4 = [pp for pp in ps(E4) if gmax(E4, pp) is not None and sp.N(gmax(E4, pp)) <= BOUND]
assert ok4 and E4.subs(x, 1) == 0 and kind_at(E4, XM) == '극소' and E4.subs(x, ASK) != ANS
print('ABLATION 17 f(0)=15: 필요(빼면 f=-(2/3)(x-1)(x-5)(x-9)가 p ≈', sp.N(ok4[0], 5), '에서 조건을 만족시킴, f(2) =', E4.subs(x, ASK), ')')
# f(p)=-15 삭제: 근 1, 5, 7, p를 크게
m5 = gmax(E1, 20); assert m5 is not None and m5 <= BOUND
print('ABLATION 17 f(p)=-15: 필요(빼면 f=-(3/7)(x-1)(x-5)(x-7), p=20도 조건을 만족시킴, f(2) =', E1.subs(x, ASK), ')')

# ---------- 6) 본문의 수와 정답
assert ANS not in {15, -15, -30, 0, 1, 2, 5, 21}
print('정답 -7은 본문의 수·원문 답 21과 다름')

# ---------- 7) 원문 I48
m, n = sp.symbols('m n', real=True)
fo = m*x + n
assert sp.expand(fo.subs(x, t + 2) - fo.subs(x, t)) == 2*m
n0 = sp.solve(fo.subs(x, 3), n)[0]
lo, hi = [fo.subs(n, n0).subs(m, mm).subs(x, 6) for mm in (2, 5)]
assert lo + hi == 21
print('원문 I48: f=m(x-3), 2≤m≤5, f(6)=3m → 6+15 =', lo + hi)
print('ALL OK')
