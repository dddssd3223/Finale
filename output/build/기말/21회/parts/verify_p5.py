# -*- coding: utf-8 -*-
# 17번 후보 A17 (J44 2판: v1=2t-16, v2=-3(t-1)(t-k), k>1,
#  (가) 운동 방향이 같은 모든 시간 동안 P가 움직인 거리 24, (나) P가 방향을 바꾸기 전에 두 점이 다시 만남,
#  t=3에서 두 점 사이의 거리) 검증 · author='claude'
import sympy as sp, os, re
from fractions import Fraction
t, k = sp.symbols('t k', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]

v1 = 2*t - 16
v2 = -3*(t - 1)*(t - k)
x1 = sp.integrate(v1, (t, 0, t)); x2 = sp.integrate(v2, (t, 0, t))       # 원점 출발
assert sp.expand(x1 - (t**2 - 16*t)) == 0
assert sp.expand(x2 - (-t**3 + R(3, 2)*(k + 1)*t**2 - 3*k*t)) == 0
TP = 8                                                                   # P의 방향 전환 시각


def travel(X, a, b):
    V = sp.diff(X, t)
    rs = sorted(r for r in sp.real_roots(sp.Poly(V, t)) if a < r < b) if sp.Poly(V, t).degree() > 0 else []
    pts = [sp.nsimplify(a)] + rs + [sp.nsimplify(b)]
    return sum(abs(sp.nsimplify(X.subs(t, pts[i + 1]) - X.subs(t, pts[i]))) for i in range(len(pts) - 1))


def same_dist(kv):
    """(가)의 값: v1*v2>0 인 모든 시간 동안 P가 움직인 거리"""
    w = v2.subs(k, kv)
    br = sorted({sp.Integer(0), sp.Integer(1), sp.Integer(TP), sp.nsimplify(kv)})
    br.append(br[-1] + 5)
    tot = 0
    for a, b in zip(br, br[1:]):
        if (v1*w).subs(t, (a + b)/2) > 0:
            tot += travel(x1, a, b)
    assert (v1*w).subs(t, br[-1]) < 0                                    # 그 뒤로는 반대 방향
    return sp.nsimplify(tot)


g = sp.expand((x2 - x1)/t)
assert sp.expand(g - (-t**2 + (3*k + 1)/2*t + 16 - 3*k)) == 0
assert g.subs(t, 0) == 16 - 3*k and sp.expand(g.subs(t, TP) - (9*k - 44)) == 0


def cond_b(kv):
    """(나) 0<t<8 에서 x1=x2 (다시 만남)"""
    return any(0 < r < TP for r in sp.real_roots(sp.Poly(g.subs(k, kv), t)))


def gap(kv, T=3):
    return abs((x1 - x2).subs({k: kv, t: T}))


# ---------- (가)
assert sp.integrate(-v1, (t, 0, 1)) == 15
for kv in [R(9, 8), R(2), R(3), R(5), R(15, 2), R(8), R(17, 2), R(11), R(15), R(30)]:
    assert same_dist(kv) == 15 + (kv - 8)**2, kv
assert sorted(sp.solve(15 + (k - 8)**2 - 24, k)) == [5, 11]
CAND = [kv for kv in [R(j, 8) for j in range(9, 321)] if same_dist(kv) == 24]
assert CAND == [5, 11], CAND
print('(가): k>1 에서 거리 15+(k-8)^2=24 → k=5, 11 · 격자 전수(1/8 간격, 1<k<=40):', CAND)

# ---------- (나)
assert sp.expand(g.subs(k, 5) - (-t**2 + 8*t + 1)) == 0 and g.subs({k: 5, t: 0}) == 1 and g.subs({k: 5, t: 8}) == 1
assert sorted(sp.solve(g.subs(k, 5), t)) == sorted([4 - sp.sqrt(17), 4 + sp.sqrt(17)]) and 4 + sp.sqrt(17) > 8
assert sp.expand(g.subs(k, 11) - (-t**2 + 17*t - 17)) == 0 and g.subs({k: 11, t: 0}) == -17 and g.subs({k: 11, t: 8}) == 55
assert not cond_b(5) and cond_b(11)
SOL = [kv for kv in CAND if cond_b(kv)]; assert SOL == [11]
# (나)만의 범위: 1<k<44/9 또는 k>16/3 (격자로 확인)
for j in range(9, 321):
    kv = R(j, 8)
    if kv in (R(44, 9), R(16, 3)): continue
    assert cond_b(kv) == ((1 < kv < R(44, 9)) or kv > R(16, 3)), kv
assert not cond_b(R(44, 9)) and not cond_b(R(16, 3)) and R(44, 9) < 5 < R(16, 3)
print('(나): g(0)=16-3k, g(8)=9k-44 · k=5 → g(0)=g(8)=1, 근 4±√17 (탈락) · k=11 → -17, 55 (만족) · (나)의 범위 1<k<44/9 또는 k>16/3')

# ---------- 답
K0 = SOL[0]
assert x1.subs(t, 3) == -39 and x2.subs({k: K0, t: 3}) == 36
ANS = gap(K0); assert ANS == 75
assert all(sp.simplify(gap(kv) - (9*kv + 51)/2) == 0 for kv in [2, 3, 5, 7, 9, 11, 13])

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
assert all(val(c) != 24 for c in IT['choices'])                     # 조건값이 선지에 없음

# ---------- 갈래 값·오답 경로
assert gap(5) == 48 == ch[3]                                          # (나) 탈락 후보 → ④
orig = [kv for kv in [R(j, 8) for j in range(9, 321)] if travel(x1, 1, kv) == 24]   # 원문 원리 습관(Q>=0 인 [1,k])
assert orig == [3] and gap(3) == 39 == ch[4]                          # → ⑤
assert gap(9) == 66 and gap(7) == 57                                  # 채운 값
assert same_dist(8) == 15
print('갈래 값: k=11 → 75(정답), k=5 → 48(④, (나) 탈락), 원문 원리 습관 k=3 → 39(⑤)')

# ---------- 우회로 점검
# 선지 소거: (가)만의 후보 값이 모두 선지 → (나)를 건너뛸 수 없음
assert sorted(gap(kv) for kv in CAND) == [48, 75] and all(Fraction(int(gap(kv))) in ch for kv in CAND)
# ① 정수 짐작: (나)의 범위 각 갈래의 첫 정수 2, 6 → 선지 아님
assert gap(2) == R(69, 2) and gap(6) == R(105, 2) and all(Fraction(gap(kv).p, gap(kv).q) not in ch for kv in (2, 6))
# ② 범위 논법: (나)만으로 값의 범위 (30, 95/2) ∪ (99/2, ∞) → 선지 넷
lo1, hi1, lo2 = (9*1 + 51)/R(2), (9*R(44, 9) + 51)/R(2), (9*R(16, 3) + 51)/R(2)
assert (lo1, hi1, lo2) == (30, R(95, 2), R(99, 2))
inr = [c for c in ch if lo1 < c < hi1 or c > lo2]; assert len(inr) == 4 and 48 not in inr
# ③ 구간 끝 일치: 묻는 시각 3 은 조건 시각(0, 1, 8, 후보 5, 11)과 다름
assert 3 not in (0, 1, TP, 5, 11)
print('우회로: 선지 소거 (가) 후보 값 48, 75 모두 선지 · 정수 짐작 k=2,6 → 69/2, 105/2(선지 없음) · 범위 (나)만 → 선지 넷 · 묻는 시각 3 은 조건 시각 아님')

# ---------- 원문 J44 확인
C = sp.symbols('C')
u2 = sp.integrate(1 - 2*t, t) + C
T = sp.symbols('T', positive=True)
assert sp.solve(sp.integrate(3*t**2 + 1, (t, 0, T)) - 10, T) == [2]
Cv = sp.solve(u2.subs(t, 2), C)[0]; assert Cv == 2
assert abs(sp.integrate(3*t**2 + 1, (t, 0, 3)) - sp.integrate(u2.subs(C, Cv), (t, 0, 3))) == R(57, 2)
print('원문 답 57/2 확인')

# ---------- 조건 빼 보기
okb = [kv for kv in [R(j, 2) for j in range(3, 40)] if cond_b(kv)]
assert len({gap(kv) for kv in okb}) > 1
print("ABLATION 17 (가) '운동 방향이 같은 시간 동안 P가 움직인 거리 24': 필요((나)만으로는 k가 범위로만 정해짐)")
assert sorted({gap(kv) for kv in CAND}) == [48, 75]
print("ABLATION 17 (나) 'P가 방향을 바꿀 때까지 다시 만나는 시각이 있다': 필요(k=5 도 남아 값이 48, 75 둘)")
assert orig != CAND
print("ABLATION 17 '운동 방향이 서로 같은'(→Q의 속도가 0 이상): 필요(k=3 이 되어 값이 39)")
allm = [kv for kv in CAND if any(r > 0 for r in sp.real_roots(sp.Poly(g.subs(k, kv), t)))]
assert allm == CAND
print("ABLATION 17 '점 P가 운동 방향을 바꿀 때까지': 필요(빼면 k=5 도 t=4+√17 에서 다시 만나 답이 하나가 아님)")
print('ALL OK')
