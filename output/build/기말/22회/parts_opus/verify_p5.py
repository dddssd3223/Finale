# -*- coding: utf-8 -*-
# 17번 후보 A17 (I47: 최고차항 1인 삼차 f, f+∫_0^x(x-t)f'(t)dt=g, g(0)=-6, f의 극솟값 -38,
#  (가) 두 함수가 같은 점 x=a 에서 극값, (나) 모든 x 에서 f<=g, g(-4)) 검증 · author='claude'
import sympy as sp, numpy as np, os, re
from fractions import Fraction
x, t, p, q, r, a, b = sp.symbols('x t p q r a b', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
X0, G0, MINV = -4, -6, -38

f = x**3 + p*x**2 + q*x + r
fp = sp.diff(f, x)
g = sp.expand(f + sp.integrate(((x - t)*fp.subs(x, t)), (t, 0, x)))
gp = sp.diff(g, x)
assert sp.expand(gp - (fp + f - f.subs(x, 0))) == 0                    # g'=f'+f-f(0)
assert sp.expand(g.subs(x, 0) - r) == 0                                 # g(0)=f(0)
F = f - r
assert sp.expand(g - f - sp.integrate(F.subs(x, t), (t, 0, x))) == 0    # g-f=∫_0^x F
print("g'=f'+f-f(0), g(0)=f(0), g-f=∫_0^x(f-f(0))")

# ---------- 데이터: g(0)=-6 → r=-6
RV = G0
def minval(pv, qv):
    """f의 극솟값(극값이 없으면 None)"""
    fx = f.subs({p: pv, q: qv, r: RV})
    cr = sp.Poly(sp.diff(fx, x), x)
    rts = [z for z in sp.real_roots(cr)]
    if len(set(rts)) < 2: return None
    return sp.nsimplify(fx.subs(x, max(rts)))

def cond_A(pv, qv):
    """(가) 두 함수가 모두 극값을 갖는 a 가 존재"""
    fx = f.subs({p: pv, q: qv, r: RV}); gx = g.subs({p: pv, q: qv, r: RV})
    out = []
    for z in set(sp.real_roots(sp.Poly(sp.diff(fx, x), x))):
        if sp.Poly(sp.diff(fx, x), x).as_expr().subs(x, z) != 0: continue
        dg = sp.Poly(sp.diff(gx, x), x)
        if sp.simplify(dg.as_expr().subs(x, z)) != 0: continue
        # 부호 변화: 홀수 중복도
        mult = 0; P = dg
        while sp.simplify(P.as_expr().subs(x, z)) == 0:
            mult += 1; P = sp.Poly(sp.diff(P.as_expr(), x), x)
        fm = 0; Pf = sp.Poly(sp.diff(fx, x), x)
        while sp.simplify(Pf.as_expr().subs(x, z)) == 0:
            fm += 1; Pf = sp.Poly(sp.diff(Pf.as_expr(), x), x)
        if mult % 2 == 1 and fm % 2 == 1: out.append(z)
    return out

def cond_B(pv, qv):
    """(나) 모든 x 에서 g-f=∫_0^x F >= 0"""
    h = sp.expand(sp.integrate(F.subs({p: pv, q: qv, r: RV, x: t}), (t, 0, x)))
    # h=x^2*(x^2/4+p x/3+q/2): 이차식 판별
    k = sp.cancel(h/x**2)
    return sp.discriminant(k, x) <= 0

def Q(pv, qv, X=X0):
    return g.subs({p: pv, q: qv, r: RV, x: X})

# ---------- (가)+극솟값: 다항 연립 전수
# f'(a)=0, g'(a)=0 ⇒ F(a)=0 ; F(0)=0
assert sp.expand((gp - fp).subs(x, a) - F.subs(x, a)) == 0
S1 = sp.solve([fp.subs(x, a), F.subs(x, a)], [p, q], dict=True)       # a≠0 갈래
S0 = {q: 0}                                                             # a=0 갈래(f'(0)=q=0)
print('(가): a=0 → q=0 ;  a≠0 →', S1)
cands = []
# a=0 갈래: F=x^2(x+p), 극솟값 -38 → 풀기
for pv in sp.real_roots(sp.Poly(4*p**3/27 + 32, p)):                     # p<0 이면 극솟값 = F(-2p/3)+r = 4p^3/27 - 6
    cands.append((pv, 0))
# p>0 이면 극솟값은 x=0 에서 r=-6 ≠ -38 → 해 없음
assert minval(3, 0) == -6
# a≠0 갈래: F=x(x-a)^2 → (p,q)=(-2a,a^2); a<0 이면 극솟값 F(a/3)= 4a^3/27, a>0 이면 F(a)=0
for av in sp.real_roots(sp.Poly(4*a**3/27 + 32, a)):
    cands.append((-2*av, av**2))
assert minval(-2*3, 9) == -6
cands = sorted(set(cands))
assert cands == [(-6, 0), (12, 36)], cands
for pv, qv in cands:
    assert minval(pv, qv) == MINV and cond_A(pv, qv)
print('(가)+극솟값 후보 (p,q):', cands, '· 공통 극값점', [cond_A(*c) for c in cands])

# 격자 전수(수치): (가)+극솟값을 만족하는 (p,q)가 위 둘뿐 — q 를 a 로 매개(두 갈래 밖의 해 없음 확인)
for pv in [R(j, 4) for j in range(-80, 81)]:
    for qv in [0]:
        mv = minval(pv, qv)
        if mv == MINV: assert (pv, qv) == (-6, 0)
for av in [R(j, 4) for j in range(-60, 61) if j]:
    pv, qv = -2*av, av**2
    if minval(pv, qv) == MINV: assert av == -6
print('격자 확인: a=0 갈래 p=-6, a≠0 갈래 a=-6 뿐')

# ---------- (나)
okB = [c for c in cands if cond_B(*c)]
assert okB == [(12, 36)]
hA = sp.factor(sp.integrate(F.subs({p: -6, q: 0, x: t}), (t, 0, x)))
assert sp.expand(hA - x**3*(x - 8)/4) == 0
hB = sp.integrate(F.subs({p: 12, q: 36, x: t}), (t, 0, x))
assert sp.expand(hB - x**2*(x**2 + 16*x + 72)/4) == 0 and 16**2 - 4*72 < 0
print('(나): a=0 갈래 g-f=x^3(x-8)/4 (0<x<8 음수, 탈락) · a=-6 갈래 g-f=x^2(x^2+16x+72)/4>=0 (만족)')

# ---------- 답
PV, QV = okB[0]
fsol = sp.expand(f.subs({p: PV, q: QV, r: RV})); gsol = sp.expand(g.subs({p: PV, q: QV, r: RV}))
assert fsol == x**3 + 12*x**2 + 36*x - 6
assert sp.factor(sp.diff(gsol, x)) == sp.factor((x + 6)*(x**2 + 9*x + 6))
ANS = Q(PV, QV); assert ANS == 74
assert fsol.subs(x, -4) == -22 and sp.integrate(F.subs({p: PV, q: QV, x: t}), (t, 0, -4)) == 96

# ---------- 선지
def val(c):
    c = re.sub(r'\\displaystyle|\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(c))
ch = [val(c) for c in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch == sorted(ch)
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 3
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
assert ANS not in (G0, MINV, X0, -32, -16, 96, -22, 6, 12, 36, 0)          # 본문 수·풀이 중간값과 다름
print('선지', [int(c) for c in ch], '정답 ③', ANS)

# ---------- 갈래 값·오답 경로
VA = Q(-6, 0); assert VA == 26 == ch[0]                                   # 첫 갈래(a=0) → ①
habit = lambda pv, qv: (f + sp.integrate(f.subs(x, t), (t, 0, x))).subs({p: pv, q: qv, r: RV, x: X0})   # -xf(0) 누락
sign = lambda pv, qv: (f + sp.integrate(f.subs(x, t), (t, 0, x)) + x*r).subs({p: pv, q: qv, r: RV, x: X0})
assert habit(-6, 0) == 50 == ch[1]
assert habit(PV, QV) == 98 == ch[3]
assert sign(PV, QV) == 122 == ch[4]
print('갈래 값: a=-6 → 74(정답) · a=0 → 26(①) · ①+습관 50(②) · 습관(-xf(0) 누락) 98(④) · 부호 실수 122(⑤)')

# ---------- (나)+극솟값만의 덩어리: q ∈ [2p²/9, p²/3), 극솟값 -38
def fam():
    out = []
    for pv in np.linspace(-80, 80, 16001):
        lo, hi = 2*pv*pv/9, pv*pv/3 - 1e-12
        if hi <= lo: continue
        def mv(qv):
            x2 = (-2*pv + np.sqrt(4*pv*pv - 12*qv))/6
            return x2**3 + pv*x2**2 + qv*x2 + 32
        A_, B_ = mv(lo), mv(hi)
        if A_*B_ > 0: continue
        u, w = lo, hi
        for _ in range(70):
            m = (u + w)/2
            if mv(u)*mv(m) <= 0: w = m
            else: u = m
        out.append((pv, (u + w)/2))
    return out
FAM = fam()
assert len(FAM) > 100
QS = [RV + X0**3 + pv*X0**2 + qv*X0 + X0**4/4 + pv*X0**3/3 + qv*X0**2/2 for pv, qv in FAM]
lo = min(QS)
assert 64 < lo < 65 and max(QS) > 1000
assert any(abs(pv - 12) < 1e-9 for pv, _ in FAM)
# 두 번째 해 예: (나)+극솟값을 만족하지만 (가)를 만족하지 않는 것
pv2, qv2 = FAM[len(FAM)//3]
assert abs(QS[len(FAM)//3] - 74) > 1

# ---------- 우회로 여섯 가지
# ① 정수 짐작: (나)+극솟값으로 묻는 값은 약 64.2 이상 → 첫 정수 65, 선지 아님
assert int(np.ceil(lo)) == 65 and Fraction(65) not in ch
# ② 범위 논법: 그 범위에 드는 선지 셋(74, 98, 122)
inr = [c for c in ch if c >= lo]; assert len(inr) == 3
# ③ 구간 끝 일치: 묻는 점 -4 는 조건에 쓰인 점(0, 공통 극값점 0·-6, 극솟값을 갖는 점 4·-2)과 다름
assert X0 not in (0, -6, -2, 4)
# ④ 선지 소거: (가)+극솟값의 두 후보 값 26, 74 모두 선지 → (나)를 건너뛸 수 없음
assert sorted(Q(*c) for c in cands) == [26, 74] and all(Fraction(int(Q(*c))) in ch for c in cands)
# ⑤ 선지 역대입: g(-4)=-6-16p/3+4q 를 먼저 세워야 하고, 각 선지 직선 위에 (가)의 두 갈래 점이 다시 있어 극솟값·(나) 판정이 그대로 든다
assert sp.expand(g.subs({r: RV, x: X0}) - (-6 - R(16, 3)*p + 4*q)) == 0
inter = {}
for c in ch:
    ln = -6 - R(16, 3)*p + 4*q - int(c)
    s0 = sp.solve(ln.subs(q, 0), p)                                       # a=0 갈래와 교점
    s1 = [sv for sv in sp.solve(ln.subs({p: -2*a, q: a**2}), a) if sv.is_real]
    inter[int(c)] = (s0, s1)
    assert len(s0) + len(s1) >= 2                                         # 선지마다 (가)를 만족하는 후보가 둘 이상 → 극솟값으로 다시 가려야 함
# ⑥ 첫 갈래 정답 금지: 가장 쉬운 갈래 a=0(q=0)의 값은 ①
assert VA != ANS
print('우회로: 정수 짐작 첫 정수 65(선지 아님) · 범위 약 %.2f 이상에 선지 셋 · 묻는 점 -4 ≠ 조건 점 · 선지 소거 26, 74 모두 선지 · 역대입은 선지마다 (가) 후보 둘 이상 · 첫 갈래 a=0 → ①' % lo)

# ---------- 원문 I47 확인
c1, c2, c3 = sp.symbols('c1 c2 c3')
fo = 4*x**3 + c1*x**2 + c2*x
go = sp.expand(fo + sp.integrate((x - t)*sp.diff(fo, x).subs(x, t), (t, 0, x)))
so = sp.solve([sp.expand(go - go.subs(x, -x)).coeff(x, k) for k in (1, 3)], [c1, c2], dict=True)[0]
assert sp.Poly(go, x).LC() == 1 and (fo + go).subs(so).subs(x, 1) == -19
print('원문 답 -19 확인')

# ---------- 조건 빼 보기
assert abs(QS[len(FAM)//3] - 74) > 1 and not cond_A(sp.nsimplify(round(pv2, 6)), sp.nsimplify(round(qv2, 6)))
print("ABLATION 17 (가) '두 함수가 같은 점에서 극값': 필요((나)+극솟값만으로는 한 덩어리, g(-4)는 약 64.2 이상 여러 값)")
assert sorted(Q(*c) for c in cands) == [26, 74]
print("ABLATION 17 (나) '모든 x 에서 f<=g': 필요(a=0 갈래도 남아 값이 26, 74 둘)")
sB = [(-2*av, av**2) for av in (-3, -6, -9)]
assert len({sp.simplify(g.subs({p: pv, q: qv, r: RV, x: X0})) for pv, qv in sB}) == 3 and all(cond_B(*c) for c in sB)
print("ABLATION 17 '극솟값 -38': 필요(빼면 a<0 인 모든 F=x(x-a)^2 가 (가)(나)를 만족, 값이 여럿)")
rr = sp.symbols('rr')
assert sp.diff(g.subs({p: PV, q: QV, r: rr, x: X0}), rr) != 0
print("ABLATION 17 'g(0)=-6': 필요(f(0)이 정해지지 않아 g(-4)가 정해지지 않음; f(0)=0 이면 -xf(0) 함정도 사라짐)")
print('ALL OK')
