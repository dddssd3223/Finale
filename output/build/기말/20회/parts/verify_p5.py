# -*- coding: utf-8 -*-
# 17번 후보 A17 (J39 1판: v1=15t^2-14t-6, v2=2at-12, 0<=t<=2에서 Q가 움직인 거리 10,
#  Q가 운동 방향을 바꾼 후에 두 점이 만남, t=2에서의 두 점 사이의 거리) 검증 · author='claude'
import sympy as sp, os, re
from fractions import Fraction
t, a = sp.symbols('t a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]

v1 = 15*t**2 - 14*t - 6
v2 = 2*a*t - 12
x1 = sp.integrate(v1, t); x2 = sp.integrate(v2, t)          # 원점 출발
assert sp.expand(x1 - (5*t**3 - 7*t**2 - 6*t)) == 0 and sp.expand(x2 - (a*t**2 - 12*t)) == 0
D = sp.expand(x1 - x2)
assert sp.expand(D - t*(5*t**2 - (a + 7)*t + 6)) == 0


def travel(vexpr, T):
    """0<=t<=T 에서 움직인 거리 (정확한 값). 방향 전환 시각으로 구간을 나눠 위치 변화의 크기를 더함"""
    X = sp.integrate(vexpr, t)
    rs = sorted(r for r in sp.real_roots(sp.Poly(vexpr, t)) if 0 < r < T) if sp.Poly(vexpr, t).degree() > 0 else []
    pts = [sp.Integer(0)] + rs + [sp.Integer(T)]
    return sum(abs(sp.nsimplify(X.subs(t, pts[i + 1]) - X.subs(t, pts[i]))) for i in range(len(pts) - 1))


def meets(av):
    """출발한 후 만나는 시각 (양의 실근)"""
    q = sp.Poly(5*t**2 - (av + 7)*t + 6, t)
    return sorted(r for r in sp.real_roots(q) if r > 0)


def cond_b(av):
    """(나) 점 Q가 운동 방향을 바꾼 후에 만난다: av>0 이고 만나는 시각 가운데 6/av 보다 큰 것이 있다"""
    if av <= 0: return False                      # Q는 방향을 바꾸지 않는다
    turn = R(6) / av
    return any(sp.N(r - turn, 50) > 0 for r in meets(av))


def dist(av, T=2):
    return abs(D.subs({a: av, t: T}))


# ---------- (가): 경우별 식과 전수
# a<=3: 방향을 바꾸지 않음 → 24-4a,  a>3: 72/a+4a-24
for av in [R(-5), R(-1), R(0), R(1), R(2), R(5, 2), R(3)]:
    assert travel(v2.subs(a, av), 2) == 24 - 4*av
for av in [R(13, 4), R(7, 2), R(4), R(17, 4), R(9, 2), R(5), R(6), R(17, 2), R(12), R(40)]:
    assert travel(v2.subs(a, av), 2) == R(72)/av + 4*av - 24
caseA = [s for s in sp.solve(sp.Eq(24 - 4*a, 10), a)]; assert caseA == [R(7, 2)] and not (caseA[0] <= 3)
caseB = sorted(sp.solve(sp.Eq(72/a + 4*a - 24, 10), a)); assert caseB == [4, R(9, 2)] and all(s > 3 for s in caseB)
assert sp.expand(2*a**2 - 17*a + 36 - (a - 4)*(2*a - 9)) == 0
# 단조성: a<=3 에서 24-4a 는 감소(>=12), a>3 에서 72/a+4a-24 는 a=3√2 에서 최소
m = sp.simplify((72/a + 4*a - 24).subs(a, 3*sp.sqrt(2))); assert sp.simplify(m - (24*sp.sqrt(2) - 24)) == 0 and m < 10 < 12
CAND = [av for av in [R(k, 4) for k in range(-80, 161)] if travel(v2.subs(a, av), 2) == 10]
assert CAND == [4, R(9, 2)], CAND
print('(가): a<=3 → 7/2 (가정에 어긋남), a>3 → 4, 9/2 · 격자 전수(1/4 간격, -20..40):', CAND)

# ---------- (나): 후보별 만나는 시각과 방향 전환 시각
assert sp.factor(D.subs(a, 4)) == t*(t - 1)*(5*t - 6) and meets(4) == [1, R(6, 5)] and R(6, 4) == R(3, 2)
assert sp.expand(D.subs(a, R(9, 2)) - R(1, 2)*t*(5*t - 4)*(2*t - 3)) == 0 and meets(R(9, 2)) == [R(4, 5), R(3, 2)] and R(6)/R(9, 2) == R(4, 3)
assert not cond_b(4) and cond_b(R(9, 2))
assert R(6, 5) < R(3, 2) and R(4, 3) < R(3, 2)
SOL = [av for av in CAND if cond_b(av)]; assert SOL == [R(9, 2)]
# (나) 는 a>30/7 과 같음(경계에서는 방향을 바꾸는 순간에 만남)
assert sp.expand((5*t**2 - (a + 7)*t + 6).subs({a: R(30, 7), t: R(7, 5)})) == 0 and R(6)/R(30, 7) == R(7, 5)
for av in [R(k, 28) for k in range(1, 600)]:
    if av == R(30, 7): continue
    assert cond_b(av) == (av > R(30, 7)), av
print("(나): a=4 → 만나는 시각 1, 6/5 < 방향 전환 3/2 (불만족) · a=9/2 → 4/5, 3/2 > 방향 전환 4/3 (만족) · 일반적으로 a>30/7")

# ---------- 답
A0 = SOL[0]
assert x1.subs(t, 2) == 0 and x2.subs({a: A0, t: 2}) == -6
ANS = dist(A0); assert ANS == 6
assert A0.q != 1                                     # 정답 a 는 정수가 아니다

# ---------- 선지
def val(c):
    c = re.sub(r'\\displaystyle|\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(c))
ch = [val(c) for c in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch[1] > ch[0]
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 2
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
# 본문 조건값(움직인 거리 10, 구간 끝 2)과 정답이 다름
assert ANS not in (10, 2)

# ---------- 갈래 값·오답 경로
assert dist(4) == 8 and '8' in IT['choices']                         # a=4 (정수 근, (나) 탈락)
assert dist(R(7, 2)) == 10 and dist(R(17, 2)) == 10 and '10' in IT['choices']   # a=7/2 (가정 위반), 17/2 (습관)
habit = sorted(sp.solve(sp.Eq(sp.Abs(x2.subs(t, 2)), 10), a)); assert habit == [R(7, 2), R(17, 2)]
assert travel(v2.subs(a, R(7, 2)), 2) == R(74, 7) and travel(v2.subs(a, R(17, 2)), 2) == R(314, 17)   # 둘 다 실제 거리는 10 이 아님
assert meets(R(7, 2)) == [] and cond_b(R(17, 2))                      # 습관 풀이는 (나) 에서 17/2 를 남김 → 10
assert dist(5) == 4 and dist(3) == 12                                 # 채운 값
# 습관 풀이·정수 짐작이 정답 a·정답 값에 닿지 않음
assert A0 not in habit and all(dist(h) != ANS for h in habit)
ints = [k for k in range(-20, 41) if travel(v2.subs(a, k), 2) == 10]; assert ints == [4] and dist(4) != ANS and not cond_b(4)
# 선지에서 a 를 거꾸로 정할 수 없음: 값 4|a-6| 은 선지마다 a 가 둘
assert sp.simplify(sp.Abs(D.subs(t, 2)) - 4*sp.Abs(a - 6)) == 0
print('갈래 값: a=9/2 → 6(정답), a=4 → 8, a=7/2·17/2 → 10 · 정수 a 로 (가) 를 만족시키는 값은 4 뿐이고 (나) 에서 탈락')

# ---------- 원문 J39 확인
u1 = 2*t**3 - 2*t; u2 = t**2 + 4*t
dd = sp.integrate(u1 - u2, t)
crit = [r for r in sp.solve(sp.diff(dd, t), t) if 0 < r < 3]; assert crit == [2]
assert max(abs(dd.subs(t, 2)), abs(dd.subs(t, 3)), abs(dd.subs(t, 0))) == R(20, 3)
print('원문 답 20/3 확인')

# ---------- 조건 빼 보기
okb = [av for av in [R(k, 4) for k in range(1, 81)] if cond_b(av)]
assert len({dist(av) for av in okb}) > 1
print("ABLATION 17 '움직인 거리가 10': 필요(a>30/7인 모든 a가 남아 거리가 정해지지 않음)")
assert sorted({dist(av) for av in CAND}) == [6, 8]
print("ABLATION 17 '운동 방향을 바꾼 후에 만날 때': 필요(a=4도 남아 거리가 6, 8 둘)")
anymeet = [av for av in CAND if meets(av)]; assert anymeet == CAND
print("ABLATION 17 '운동 방향을 바꾼 후에'(만난다만 남김): 필요(a=4도 t=1, 6/5에서 만나 답이 하나가 아님)")
C3 = [av for av in [R(k, 4) for k in range(-80, 161)] if travel(v2.subs(a, av), 3) == 10]
assert C3 != CAND
print("ABLATION 17 구간 0<=t<=2: 필요(끝을 3으로 바꾸면 (가)를 만족시키는 a가 달라짐:", C3, ')')
C12 = [av for av in [R(k, 4) for k in range(-80, 161)] if travel(v2.subs(a, av), 2) == 12]
assert C12 == [3, 6] and travel(v2.subs(a, 3), 2) == abs(x2.subs({a: 3, t: 2}))
print('ABLATION 17 거리 10: 필요(12이면 a=3, 6이고 a=3은 방향을 바꾸지 않아 습관 풀이가 맞는 값이 됨)')
print('ALL OK')
