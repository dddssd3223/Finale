# -*- coding: utf-8 -*-
# 17번 후보 A17 (J39 3판: v1=12t^2-36t+15, v2=2at-30, 0<=t<=2에서 Q가 움직인 거리 26,
#  출발한 후 만나는 시각 중에 두 점의 운동 방향이 서로 다른 시각이 있음, t=0에서 그 시각까지 P가 움직인 거리) 검증 · author='claude'
import sympy as sp, os, re
from fractions import Fraction
t, a = sp.symbols('t a', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]

v1 = 12*t**2 - 36*t + 15
v2 = 2*a*t - 30
x1 = sp.integrate(v1, t); x2 = sp.integrate(v2, t)          # 원점 출발
assert sp.expand(x1 - (4*t**3 - 18*t**2 + 15*t)) == 0 and sp.expand(x2 - (a*t**2 - 30*t)) == 0
assert sp.expand(v1 - 3*(2*t - 1)*(2*t - 5)) == 0
D = sp.expand(x1 - x2)
assert sp.expand(D - t*(4*t**2 - (a + 18)*t + 45)) == 0


def travel(vexpr, T, T0=0):
    """T0<=t<=T 에서 움직인 거리 (정확한 값). 방향 전환 시각으로 구간을 나눠 위치 변화의 크기를 더함"""
    X = sp.integrate(vexpr, t)
    rs = sorted(r for r in sp.real_roots(sp.Poly(vexpr, t)) if T0 < r < T) if sp.Poly(vexpr, t).degree() > 0 else []
    pts = [sp.sympify(T0)] + rs + [sp.sympify(T)]
    return sum(abs(sp.nsimplify(X.subs(t, pts[i + 1]) - X.subs(t, pts[i]))) for i in range(len(pts) - 1))


def meets(av):
    """출발한 후 만나는 시각 (양의 실근)"""
    return sorted(r for r in sp.real_roots(sp.Poly(4*t**2 - (av + 18)*t + 45, t)) if r > 0)


def opp(av):
    """출발한 후 만나는 시각 가운데 두 점의 운동 방향이 서로 다른(v1*v2<0) 시각들"""
    return [r for r in meets(av) if sp.N((v1*v2).subs({a: av, t: r}), 50) < 0]


# ---------- 첫 조건: 경우별 식과 전수
for av in [R(-5), R(0), R(3), R(7), R(15, 2)]:
    assert travel(v2.subs(a, av), 2) == 60 - 4*av
for av in [R(8), R(17, 2), R(9), R(10), R(25, 2), R(15), R(43, 2), R(40)]:
    assert travel(v2.subs(a, av), 2) == R(450)/av + 4*av - 60
caseA = sp.solve(sp.Eq(60 - 4*a, 26), a); assert caseA == [R(17, 2)] and not (caseA[0] <= R(15, 2))
caseB = sorted(sp.solve(sp.Eq(450/a + 4*a - 60, 26), a)); assert caseB == [9, R(25, 2)] and all(s > R(15, 2) for s in caseB)
assert sp.expand(2*a**2 - 43*a + 225 - (a - 9)*(2*a - 25)) == 0
CAND = [av for av in [R(k, 4) for k in range(-80, 241)] if travel(v2.subs(a, av), 2) == 26]
assert CAND == [9, R(25, 2)], CAND
print('첫 조건: a<=15/2 → 17/2 (가정에 어긋남), a>15/2 → 9, 25/2 · 격자 전수(1/4 간격, -20..60):', CAND)

# ---------- 둘째 조건: 후보별 만나는 시각과 그 시각의 두 속도
sg = lambda av, r: (v1.subs(t, r), v2.subs({a: av, t: r}))
assert sp.expand(D.subs(a, 9) - t*(t - 3)*(4*t - 15)) == 0 and meets(9) == [3, R(15, 4)]
assert all(x > 0 and y > 0 for x, y in (sg(9, 3), sg(9, R(15, 4)))) and opp(9) == []
assert sp.expand(D.subs(a, R(25, 2)) - R(1, 2)*t*(t - 2)*(8*t - 45)) == 0 and meets(R(25, 2)) == [2, R(45, 8)]
assert sg(R(25, 2), 2) == (-9, 20) and all(x > 0 for x in sg(R(25, 2), R(45, 8))) and opp(R(25, 2)) == [2]
SOL = [av for av in CAND if opp(av)]; assert SOL == [R(25, 2)]
assert v1.subs(t, 0) * v2.subs(t, 0) < 0                       # t=0 에서는 방향이 다름 → '출발한 후' 필요
assert all(sp.N((v1*v2).subs({a: av, t: r}), 30) != 0 for av in CAND for r in meets(av))
print("둘째 조건: a=9 → 만나는 시각 3, 15/4 모두 같은 방향(불만족) · a=25/2 → t=2 에서 (v1,v2)=(-9,20) 다른 방향(만족), 그런 시각은 2 하나")

# ---------- 답
A0 = SOL[0]; T1 = opp(A0)[0]; assert T1 == 2 and A0.q != 1
assert x1.subs(t, R(1, 2)) == R(7, 2) and x1.subs(t, 2) == -10
ANS = travel(v1, T1); assert ANS == 17 and ANS == R(7, 2) + (R(7, 2) + 10)

# ---------- 선지
def val(c):
    c = re.sub(r'\\displaystyle|\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(c))
F = lambda x: Fraction(int(sp.Rational(x).p), int(sp.Rational(x).q))
ch = [val(c) for c in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and min(ch) > 0
assert ch[IT['ans'] - 1] == F(ANS) and IT['ans'] == 2
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != F(ANS)
body_nums = set(re.findall(r'\d+', IT['body'])); assert str(ANS) not in body_nums, body_nums
assert all(c != 26 for c in ch)                                 # 조건값 26 이 선지에 없음
assert ANS not in (R(7, 2), 10, R(27, 2), 9, 20, R(25, 2))      # 풀이 중간값과 다름

# ---------- 오답 경로
assert R(7, 2) + abs(x1.subs(t, 2)) == R(27, 2) and F(R(27, 2)) == ch[2]         # 되돌아오는 7/2 를 빠뜨림 → ③
assert abs(x1.subs(t, 2) - x1.subs(t, R(1, 2))) == R(27, 2)                      # 방향을 바꾼 뒤만
assert abs(x1.subs(t, 2)) == 10 and F(10) == ch[3]                               # 위치 변화의 크기 → ④
assert [val(w) for w in IT['wrongs']] == [ch[2], ch[3]]
# a=9 는 묻는 시각이 없음(방향 판정을 건너뛸 수 없음). 만나는 시각 3 까지로 밀면 23 (선지에 없음)
assert opp(9) == [] and travel(v1, 3) == 23 and F(23) not in ch
# Q 쪽 습관(움직인 거리 = 위치 변화): a=17/2, 43/2 → 만나지 않거나 만나는 시각이 무리수
habit = sorted(sp.solve(sp.Eq(sp.Abs(x2.subs(t, 2)), 26), a)); assert habit == [R(17, 2), R(43, 2)]
assert meets(R(17, 2)) == [] and all(not r.is_rational for r in meets(R(43, 2)))
assert travel(v2.subs(a, R(17, 2)), 2) != 26 and travel(v2.subs(a, R(43, 2)), 2) != 26
assert A0 not in habit
ints = [k for k in range(-20, 61) if travel(v2.subs(a, k), 2) == 26]; assert ints == [9] and opp(9) == []
print('오답 경로: 7/2+10=27/2(③), 위치 변화 10(④) · 정수 a 로 첫 조건을 만족시키는 값은 9 뿐이고 둘째 조건에서 탈락(묻는 시각 없음)')

# ---------- 원문 J39 확인
u1 = 2*t**3 - 2*t; u2 = t**2 + 4*t
dd = sp.integrate(u1 - u2, t)
crit = [r for r in sp.solve(sp.diff(dd, t), t) if 0 < r < 3]; assert crit == [2]
assert max(abs(dd.subs(t, 2)), abs(dd.subs(t, 3)), abs(dd.subs(t, 0))) == R(20, 3)
print('원문 답 20/3 확인')

# ---------- 조건 빼 보기
vals = set()
for av in [R(k, 4) for k in range(1, 161)]:
    for r in opp(av):
        if r.is_rational: vals.add(travel(v1, r))
assert len(vals) > 1
print("ABLATION 17 '움직인 거리가 26': 필요(둘째 조건을 만족시키는 a가 여럿이고 묻는 시각·거리가 정해지지 않음)")
assert [meets(av)[0] for av in CAND] == [3, 2] and travel(v1, 3) != travel(v1, 2)
print("ABLATION 17 '운동 방향이 서로 다른'(만나는 시각만 남김): 필요(a=9도 남고 만나는 시각이 3, 15/4, 2, 45/8로 여럿이라 값이 정해지지 않음)")
assert all(v1.subs(t, 0) * v2.subs({a: av, t: 0}) < 0 for av in CAND)
print("ABLATION 17 '출발한 후': 필요(t=0에서 두 점이 원점에 함께 있고 방향이 달라 a=9도 조건을 만족시키고 묻는 시각이 0도 됨)")
C3 = [av for av in [R(k, 4) for k in range(-80, 241)] if travel(v2.subs(a, av), 3) == 26]
assert C3 != CAND
print("ABLATION 17 구간 0<=t<=2: 필요(끝을 3으로 바꾸면 첫 조건을 만족시키는 a가 달라짐:", C3, ')')
C30 = [av for av in [R(k, 4) for k in range(-80, 241)] if travel(v2.subs(a, av), 2) == 30]
assert C30 == [R(15, 2), 15] and travel(v2.subs(a, R(15, 2)), 2) == abs(x2.subs({a: R(15, 2), t: 2}))
print('ABLATION 17 거리 26: 필요(30이면 a=15/2, 15이고 a=15/2는 방향을 바꾸지 않아 습관 풀이가 맞는 값이 됨)')
print('ALL OK')
