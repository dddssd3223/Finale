# -*- coding: utf-8 -*-
# 17번 후보 A17 (J44 1판: v1=2t-12, v2=-3(t-1)(t-k), (가) 운동 방향이 같은 모든 시간 동안 P가 움직인 거리 20,
#  (나) P가 방향을 바꾸는 시각에 Q의 위치가 양수, 0<=t<=5 에서 Q가 움직인 거리) 검증 · author='claude'
import sympy as sp, os, re
from fractions import Fraction
t, k = sp.symbols('t k', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]

v1 = 2*t - 12
v2 = -3*(t - 1)*(t - k)
x1 = sp.integrate(v1, (t, 0, t)); x2 = sp.integrate(v2, (t, 0, t))       # 원점 출발
assert sp.expand(x1 - (t**2 - 12*t)) == 0
assert sp.expand(x2 - (-t**3 + R(3, 2)*(k + 1)*t**2 - 3*k*t)) == 0


def travel(X, a, b):
    """a<=t<=b 에서 위치 X(t)인 점이 움직인 거리(정확)"""
    V = sp.diff(X, t)
    rs = sorted(r for r in sp.real_roots(sp.Poly(V, t)) if a < r < b) if sp.Poly(V, t).degree() > 0 else []
    pts = [sp.nsimplify(a)] + rs + [sp.nsimplify(b)]
    return sum(abs(sp.nsimplify(X.subs(t, pts[i + 1]) - X.subs(t, pts[i]))) for i in range(len(pts) - 1))


def same_dist(kv):
    """(가)의 값: v1*v2>0 인 모든 시간 동안 P가 움직인 거리 (t>=0 전체, 끝은 유한)"""
    w = v2.subs(k, kv)
    br = sorted({sp.Integer(0), sp.Integer(1), sp.Integer(6)} | ({sp.nsimplify(kv)} if kv > 0 else set()))
    br.append(br[-1] + 5)
    tot = 0
    for a, b in zip(br, br[1:]):
        m = (a + b) / 2
        if (v1*w).subs(t, m) > 0:
            tot += travel(x1, a, b)
    # 마지막 끝 뒤로는 v1>0, v2<0 (반대 방향) → 유한
    assert (v1*w).subs(t, br[-1]) < 0
    return sp.nsimplify(tot)


def cond_b(kv):
    """(나) P가 방향을 바꾸는 시각(t=6)에 Q의 위치가 양수"""
    return x2.subs({k: kv, t: 6}) > 0


def ask(kv, T=5):
    return travel(x2.subs(k, kv), 0, T)


# ---------- (가): 경우별 식과 전수
assert sp.integrate(-v1, (t, 0, 1)) == 11 and sp.integrate(-v1, (t, 1, 6)) == 25
for kv in [R(-7), R(-1), R(-1, 3), R(0)]:
    assert same_dist(kv) == 25
for kv in [R(1, 4), R(1, 2), R(3, 4)]:
    assert same_dist(kv) == 12*kv - kv**2 + 25
assert same_dist(1) == 36
for kv in [R(5, 4), R(2), R(3), R(9, 2), R(5), R(6), R(13, 2), R(8), R(9), R(12), R(20)]:
    assert same_dist(kv) == 11 + (kv - 6)**2, kv
assert sorted(sp.solve(12*k - k**2 + 25 - 20, k)) == sorted([6 - sp.sqrt(41), 6 + sp.sqrt(41)])
assert all(not (0 < r < 1) for r in [6 - sp.sqrt(41), 6 + sp.sqrt(41)])
assert sorted(sp.solve(11 + (k - 6)**2 - 20, k)) == [3, 9]
CAND = [kv for kv in [R(j, 4) for j in range(-60, 121)] if same_dist(kv) == 20]
assert CAND == [3, 9], CAND
print('(가): k<=0 → 25, 0<k<1 → 6±√41 (어긋남), k=1 → 36, k>1 → 11+(k-6)^2=20 → k=3, 9 · 격자 전수(1/4 간격, -15..30):', CAND)

# ---------- (나)
assert sp.expand(x2.subs(t, 6) - (36*k - 162)) == 0
assert x2.subs({k: 3, t: 6}) == -54 and x2.subs({k: 9, t: 6}) == 162
SOL = [kv for kv in CAND if cond_b(kv)]; assert SOL == [9]
print('(나): x2(6)=36k-162 → k=3 에서 -54 (탈락), k=9 에서 162 (만족)')

# ---------- 답
K0 = SOL[0]
X = x2.subs(k, K0); assert sp.expand(X - (-t**3 + 15*t**2 - 27*t)) == 0
assert X.subs(t, 1) == -13 and X.subs(t, 5) == 115
ANS = ask(K0); assert ANS == 141

# ---------- 선지
def val(c):
    c = re.sub(r'\\displaystyle|\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(c))
ch = [val(c) for c in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 1
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
assert all(c > 0 for c in ch)
assert all(val(c) != 20 for c in IT['choices'])                     # 조건값 20 이 선지에 없음

# ---------- 갈래 값·오답 경로
assert X.subs(t, 5) - X.subs(t, 1) == 128 == ch[1]                  # t=1 이전을 빠뜨림 → ②
assert X.subs(t, 5) - X.subs(t, 0) == 115 == ch[2]                  # 움직인 거리=위치 변화(습관) → ③
assert X.subs(t, 5) + X.subs(t, 1) == 102 == ch[3]                  # 채운 값
assert ask(3) == 28 and 28 not in ch                                # (나)에서 탈락하는 k=3
# 원문 습관(Q의 속도가 0 이상인 시간 동안 P가 움직인 거리)으로는 k 가 정해지지 않음/답과 다름
orig_q = lambda kv: travel(x1, 1, kv) if kv > 1 else None
assert orig_q(9) == 34 and orig_q(3) == 16
print('갈래 값: k=9 → 141(정답), k=3 → 28 (선지 없음), 습관(위치 변화) 115, t=1 이전 빠뜨림 128')

# ---------- 우회로 점검
# ① 정수 짐작: (나)만으로 k>9/2, 첫 정수 k=5 → 39 (선지 아님); (가)의 정수 후보 3 → 28 (선지 아님)
rng = sp.solve(36*k - 162 > 0, k); assert str(rng) in ('(9/2 < k) & (k < oo)', '(k > 9/2) & (k < oo)', '9/2 < k')
assert ask(5) == 39 and ask(5) not in ch and ask(6) not in ch and ask(7) not in ch
# ② 범위 논법: k>9/2 에서 묻는 값의 범위에 선지가 둘 이상
for kv in [R(9, 2) + R(1, 100), R(19, 4), R(5), R(6), R(8), R(9), R(15)]:
    assert ask(kv) > 26
assert all(sp.simplify(ask(kv) - (51*kv - 177)/2) == 0 for kv in [5, 6, 9, 12])
assert sum(1 for c in ch if c > 26) >= 2
# ③ 구간 끝 일치: 묻는 시각 5 가 조건에 나오는 시각(0, 1, 6, 후보 3, 9)과 다름
assert 5 not in (0, 1, 6, 3, 9)
print('우회로: 정수 짐작 k=5 → 39(선지 없음), 범위 k>9/2 → 값>26(선지 5개 모두 안), 묻는 시각 5 는 조건 시각과 다름')

# ---------- 원문 J44 확인
C = sp.symbols('C')
u2 = sp.integrate(1 - 2*t, t) + C
T = sp.symbols('T', positive=True)
assert sp.solve(sp.integrate(3*t**2 + 1, (t, 0, T)) - 10, T) == [2]
Cv = sp.solve(u2.subs(t, 2), C)[0]; assert Cv == 2
p1 = sp.integrate(3*t**2 + 1, (t, 0, 3)); q1 = sp.integrate(u2.subs(C, Cv), (t, 0, 3))
assert abs(p1 - q1) == R(57, 2)
print('원문 답 57/2 확인')

# ---------- 조건 빼 보기
okb = [kv for kv in [R(j, 2) for j in range(10, 40)] if cond_b(kv)]
assert len({ask(kv) for kv in okb}) > 1
print("ABLATION 17 (가) '운동 방향이 같은 시간 동안 P가 움직인 거리 20': 필요((나)만으로는 k>9/2 라 값이 정해지지 않음)")
assert sorted({ask(kv) for kv in CAND}) == [28, 141]
print("ABLATION 17 (나) 'P가 방향을 바꾸는 시각에 Q의 위치가 양수': 필요(k=3 도 남아 값이 28, 141 둘)")
# (가)를 원문식(Q의 속도가 0 이상인 시간)으로 바꾸면: k>1 에서 [1,k] 동안 P의 거리 = 20
alt = [kv for kv in [R(j, 4) for j in range(5, 121)] if travel(x1, 1, kv) == 20]
assert alt != CAND
print("ABLATION 17 '운동 방향이 서로 같은'(→Q의 속도가 0 이상): 필요(후보가 달라짐:", alt, ')')
alt2 = [kv for kv in [R(j, 4) for j in range(-60, 121)] if same_dist(kv) == 12]
assert alt2 == [5, 7] and cond_b(5) and cond_b(7)
print('ABLATION 17 거리 20: 필요(12이면 k=5, 7 이 (나)도 함께 만족시켜 답이 하나가 아님)')
print('ALL OK')
