# -*- coding: utf-8 -*-
# 17번 후보 A17 1판 (J46: f'의 그래프, P(-1,0), Q(k,0), R=y절편, S1(PQ)=8·S2(PR)) 검증 · author='claude'
import sympy as sp, os, itertools
x, a, k, c = sp.symbols('x a k c', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
F0, FK_GT, MIN = 1, 1, -3            # f(0)=1, f(k)>1, 극솟값 -3
ASK = -2                             # 묻는 점

fp = 3*a*(x + 1)*(x - k)             # f'(x)
line = fp.subs(x, 0)*(x + 1)         # 직선 PR: P(-1,0), R(0, f'(0))
f = sp.expand(sp.integrate(fp, x)) + c


# ---------- 1) 넓이 식
assert sp.expand(fp - line - 3*a*x*(x + 1)) == 0
print("f'(x) - (직선 PR) = 3a·x(x+1): 곡선과 선분 PR는 P, R에서만 만남")


def S1(av, kv):
    g = fp.subs({a: av, k: kv})
    return abs(sp.integrate(g, (x, -1, kv)))          # -1과 k 사이에서 부호 일정


def S2(av, kv):
    g = (fp - line).subs({a: av, k: kv})
    return abs(sp.integrate(g, (x, -1, 0)))           # -1과 0 사이에서 부호 일정


for av, kv in itertools.product((sp.Integer(-3), sp.Integer(-2), R(-1, 2), sp.Integer(1), R(5, 2)), (sp.Integer(-5), sp.Integer(-3), sp.Integer(-2), R(-1, 2), R(1, 3), sp.Integer(1), sp.Integer(4))):
    assert S1(av, kv) == sp.Abs(av)*sp.Abs(kv + 1)**3/sp.Integer(2) and S2(av, kv) == sp.Abs(av)/sp.Integer(2)
print('S1 = |a||k+1|^3/2, S2 = |a|/2 (a, k 여러 값에서 적분으로 확인)')

# ---------- 2) S1 = 8 S2 → k 전수
kc = sorted(set(sp.solve(sp.Eq((k + 1)**3, 8), k) + sp.solve(sp.Eq(-(k + 1)**3, 8), k)))
assert kc == [-3, 1], kc
grid = [R(j, 6) for j in range(-60, 61) if R(j, 6) != -1]
assert [kv for kv in grid if S1(1, kv) == 8*S2(1, kv)] == [-3, 1]
assert S1(1, 0) == S2(1, 0)                           # k=0이면 Q=R, S1=S2
print('S1 = 8 S2 ⇔ k = 1 또는 k = -3 (원문 범위 -1<k<0에는 해 없음)')


# ---------- 3) 갈래 전수: k × a의 부호
def solve_branch(kv, sign, use_ineq=True, f0=F0, mn=MIN):
    """k=kv, a의 부호 sign에서 f(0)=f0, 극솟값 mn(, f(k)>f(0))을 만족시키는 (a, f) 목록"""
    fk = f.subs(k, kv).subs(c, f0)                    # f(0)=f0
    lo, hi = min(-1, kv), max(-1, kv)
    xmin = hi if sign > 0 else lo                     # a>0이면 큰 쪽 임계점에서 극소
    out = []
    for av in sp.solve(sp.Eq(fk.subs(x, xmin), mn), a):
        if av == 0 or (av > 0) != (sign > 0):
            continue
        ff = fk.subs(a, av)
        if use_ineq and not (ff.subs(x, kv) > f0):
            continue
        out.append((av, sp.expand(ff)))
    return out


sols = {(kv, s): solve_branch(kv, s) for kv in kc for s in (1, -1)}
alive = [(key, v) for key, v in sols.items() if v]
assert len(alive) == 1 and alive[0][0] == (1, -1), sols
AV, FF = alive[0][1][0]
assert AV == -2 and sp.expand(FF - (-2*x**3 + 6*x + 1)) == 0
ANS = FF.subs(x, ASK); assert ANS == 5
# 정답 함수가 조건을 모두 만족시키는지 직접 확인
d1 = sp.diff(FF, x)
assert sp.solve(d1, x) == [-1, 1] and sp.diff(FF, x, 2).subs(x, -1) > 0 and FF.subs(x, -1) == MIN
assert FF.subs(x, 0) == F0 and FF.subs(x, 1) > FK_GT
assert S1(AV, 1) == 8*S2(AV, 1) == 8
print('갈래 전수: (k, a 부호) 네 가지 가운데 (1, 음)만 남음 → a = -2, f(x) = -2x^3+6x+1, f(-2) =', ANS)

# k=-3이면 a와 관계없이 f(k)=f(0)
assert sp.simplify(f.subs(k, -3).subs(x, -3) - f.subs(k, -3).subs(x, 0)) == 0
assert sp.expand(f.subs(k, -3) - c - a*x*(x + 3)**2) == 0
# k=1이면 f(1)-f(0) = -2a
assert sp.expand(f.subs(k, 1).subs(x, 1) - f.subs(k, 1).subs(x, 0) + 2*a) == 0
# f(-2) = c - 2a (k와 무관)
assert sp.expand(f.subs(x, ASK) - (c - 2*a)) == 0
print('k=-3: f(k)=f(0) (a와 무관), k=1: f(1)-f(0) = -2a, f(-2) = f(0) - 2a')

# ---------- 4) 선지
ch = IT['choices']; vs = [int(v) for v in ch]
assert ch[IT['ans'] - 1] == str(ANS) and IT['ans'] == 5
assert len(set(vs)) == 5 and len({vs[i + 1] - vs[i] for i in range(4)}) == 1 and vs == sorted(vs)
print('정답 = 선지 ⑤, 선지 오름차순 등차', vs[1] - vs[0])

# ---------- 5) 오답 경로
noineq = {(kv, s): solve_branch(kv, s, use_ineq=False) for kv in kc for s in (1, -1)}
vals = {key: [ff.subs(x, ASK) for _, ff in v] for key, v in noineq.items()}
assert vals == {(-3, 1): [-1], (-3, -1): [], (1, 1): [-3], (1, -1): [5]}, vals
assert noineq[(1, 1)][0][0] == 2 and noineq[(-3, 1)][0][0] == 1
# ④: k=1, a<0에서 극값의 차 4|a| = f(0) - (극솟값)으로 둔 값
a4 = [v for v in sp.solve(sp.Eq(4*sp.Abs(a), F0 - MIN), a) if v < 0]; assert a4 == [-1]
assert F0 - 2*a4[0] == 3
assert S1(1, 1) == 4                                   # S1 = 4|a| (k=1)
assert set(IT['wrongs']) == {'-3', '-1', '3'} and all(w in ch for w in IT['wrongs'])
print('오답 근거 OK: -3(k=1, a>0), -1(k=-3, a>0), 3(k=1에서 극값의 차를 f(0)-극솟값으로)')
assert ANS not in {-1, 0, 8, 1, -3, -2}
print('정답은 본문의 수와 다름')

# ---------- 6) 조건 빼 보기
# (a) f(k)>1 빼기
left = sorted(v for vv in vals.values() for v in vv); assert left == [-3, -1, 5]
print('ABLATION 17 f(k)>1: 필요(빼면 f(-2) = -3, -1, 5 셋이 남음)')
# (b) S1=8S2 빼기: k가 자유 → 예: k=2, k=3에서 답이 달라짐
alt = set()
for kv in (2, 3, R(1, 2)):
    for s in (1, -1):
        for _, ff in solve_branch(kv, s):
            alt.add(ff.subs(x, ASK))
assert len(alt | {ANS}) >= 2 and len(alt) >= 2
print('ABLATION 17 S1=8S2: 필요(빼면 k가 정해지지 않음. k = 1/2, 2, 3에서 f(-2) =', sorted(alt), ')')
# (c) f(0)=1 빼기: 상수항 자유
fam = f.subs(k, 1)                                     # a(x^3-3x)+c, a<0, 극솟값 2a+c=-3
cc = sp.solve(sp.Eq(fam.subs(x, -1), MIN), c)[0]
assert sp.expand(fam.subs(c, cc).subs(x, ASK) - (-3 - 4*a)) == 0
print('ABLATION 17 f(0)=1: 필요(빼면 f(-2) = -3-4a (a<0)로 정해지지 않음)')
# (d) 극솟값 빼기
assert sp.expand(fam.subs(c, F0).subs(x, ASK) - (1 - 2*a)) == 0
print('ABLATION 17 극솟값 -3: 필요(빼면 f(-2) = 1-2a (a<0)로 정해지지 않음)')
# (e) 비 8 → 1 (원문 꼴): k=-2 또는 k=0(Q=R, 넓이가 같은 것이 당연) → 답이 달라지거나 없음
k1 = sorted(set(sp.solve(sp.Eq((k + 1)**3, 1), k) + sp.solve(sp.Eq(-(k + 1)**3, 1), k))); assert k1 == [-2, 0]
r1 = {(-2, s): [ff.subs(x, ASK) for _, ff in solve_branch(-2, s)] for s in (1, -1)}
assert all(ANS not in v for v in r1.values())
print('ABLATION 17 비 8: 필요(1로 바꾸면 k = -2, 조건을 만족시키는 f(-2) =', r1, ')')
# (f) 최고차항의 계수를 양수로 고정(원문 꼴)하면 조건을 만족시키는 함수가 없음
assert not sols[(1, 1)] and not sols[(-3, 1)]
print('ABLATION 17 계수 a의 부호 미정: 필요(a>0으로 두면 조건을 만족시키는 함수가 없음)')

# ---------- 7) 원문 J46: f'=3(x+2)(x-k), S1=S2, 극댓값 2 → 극솟값 22/27
ko = sp.solve(sp.Eq(sp.integrate(3*(x + 2)*(x - k), (x, -2, 0)), 0), k); assert ko == [R(-2, 3)]
fo = sp.integrate(sp.expand(3*(x + 2)*(x + R(2, 3))), x)
co = sp.solve(sp.Eq(fo.subs(x, -2) + c, 2), c)[0]
assert (fo + co).subs(x, R(-2, 3)) == R(22, 27)
print('원문 J46: k = -2/3, 극솟값 22/27 (원문 정답 ⑤)')
print('ALL OK')
