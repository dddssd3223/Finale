# -*- coding: utf-8 -*-
# 17번 후보 A17 (I47 재출제: 최고차항 3인 삼차 f, g=f+∫_0^x(x-t)f'(t)dt, g(0)=2,
#  (가) f의 극솟값 2, (나) g가 x=1에서 극대, g(-2)) 검증 · author='claude'
import sympy as sp, numpy as np, os, re
from fractions import Fraction
x, t, p, q, r, m = sp.symbols('x t p q r m', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
LC, X0, G0, MINV, XM = 3, -2, 2, 2, 1

f = LC*x**3 + p*x**2 + q*x + r
fp = sp.diff(f, x)
g = sp.expand(f + sp.integrate((x - t)*fp.subs(x, t), (t, 0, x)))
gp = sp.diff(g, x)
F = f - r
assert sp.expand(gp - (fp + f - f.subs(x, 0))) == 0                    # g'=f'+f-f(0)
assert sp.expand(g.subs(x, 0) - r) == 0                                 # g(0)=f(0)
assert sp.expand(g - f - sp.integrate(F.subs(x, t), (t, 0, x))) == 0    # g-f=∫_0^x F
print("g'=f'+f-f(0), g(0)=f(0), g-f=∫_0^x(f-f(0))")

def fmin(pv, qv, rv=G0):
    """f의 극솟값(없으면 None)"""
    fx = f.subs({p: pv, q: qv, r: rv})
    rts = sorted(set(sp.real_roots(sp.Poly(sp.diff(fx, x), x))))
    if len(rts) < 2: return None
    return sp.simplify(fx.subs(x, rts[-1]))                             # 최고차항 양수: 큰 쪽이 극소

def kind(pv, qv, x0=XM, rv=G0):
    """g의 x0에서의 상태: '극대'·'극소'·'극값 아님'·None(g'(x0)≠0)"""
    d = sp.expand(gp.subs({p: pv, q: qv, r: rv}))
    if sp.simplify(d.subs(x, x0)) != 0: return None
    k, e = 0, d
    while sp.simplify(e.subs(x, x0)) == 0: k += 1; e = sp.diff(e, x)
    if k % 2 == 0: return '극값 아님'
    return '극대' if sp.simplify(e.subs(x, x0)) < 0 else '극소'

def Q(pv, qv, X=X0, rv=G0): return sp.simplify(g.subs({p: pv, q: qv, r: rv, x: X}))

# ---------- (가)+g(0)=2: F=f-2 는 F(0)=0, 극솟값 0 ⇒ F(m)=F'(m)=0 인 극소점 m
# (가)+(나)의 필요조건 F(m)=F'(m)=0, g'(1)=0 을 전수로 푼다
S = sp.solve([F.subs(x, m), sp.diff(F, x).subs(x, m), gp.subs(x, XM)], [p, q, m], dict=True)
S = sorted(S, key=lambda s: s[m])
assert [(s[m], s[p], s[q]) for s in S] == [(0, -4, 0), (1, -6, 3), (2, -12, 12)], S
rows = []
for s in S:
    pv, qv = s[p], s[q]
    rows.append((s[m], sp.factor(F.subs({p: pv, q: qv})), fmin(pv, qv), kind(pv, qv), Q(pv, qv)))
    print('m=%s: F=%s · f의 극솟값 %s · g는 x=1에서 %s · g(-2)=%s' % rows[-1])
# m=0: F=x^2(3x-4), 0은 극대인 점(극솟값은 2가 아님) → (가) 탈락
assert rows[0][2] != MINV and rows[0][3] == '극대'
# m=1: (가) 만족, g는 x=1에서 극소 → (나) 탈락 ; m=2: 둘 다 만족
assert rows[1][2] == MINV and rows[1][3] == '극소' and rows[1][4] == -18
assert rows[2][2] == MINV and rows[2][3] == '극대' and rows[2][4] == -26
ok = [s for s, rw in zip(S, rows) if rw[2] == MINV and rw[3] == '극대']
assert len(ok) == 1
PV, QV = ok[0][p], ok[0][q]
fsol = sp.expand(f.subs({p: PV, q: QV, r: G0})); gsol = sp.expand(g.subs({p: PV, q: QV, r: G0}))
assert sp.expand(fsol - (3*x*(x - 2)**2 + 2)) == 0
assert sp.expand(sp.diff(gsol, x) - 3*(x + 2)*(x - 1)*(x - 2)) == 0
ANS = Q(PV, QV); assert ANS == -26
assert fsol.subs(x, X0) == -94 and sp.integrate((fsol - 2).subs(x, t), (t, 0, X0)) == 68

# 꼴별 인수 꼴 확인(sol 의 식)
a, b = sp.symbols('a b', real=True)
FA = 3*x*(x - a)**2; FB = 3*x**2*(x - b)
assert sp.expand(FA + sp.diff(FA, x) - 3*(x - a)*(x**2 + (3 - a)*x - a)) == 0
assert sp.expand(FB + sp.diff(FB, x) - 3*x*(x**2 + (3 - b)*x - 2*b)) == 0
assert sp.solve((FA + sp.diff(FA, x)).subs(x, 1), a) == [1, 2] and sp.solve((FB + sp.diff(FB, x)).subs(x, 1), b) == [R(4, 3)]

# 격자 전수(독립 확인): 극솟값이 2 이고 g가 x=1에서 극대인 (p,q)
hits = []
for av in [R(j, 12) for j in range(1, 121)]:                             # F=3x(x-a)^2, a>0
    pv, qv = -6*av, 3*av**2
    assert fmin(pv, qv) == MINV
    if kind(pv, qv) == '극대': hits.append(('a', av))
for bv in [R(-j, 12) for j in range(1, 121)]:                            # F=3x^2(x-b), b<0
    pv, qv = -3*bv, 0
    assert fmin(pv, qv) == MINV
    if kind(pv, qv) == '극대': hits.append(('b', bv))
assert hits == [('a', 2)], hits
print('격자 확인: (가)의 두 꼴 가운데 (나)를 만족하는 것은 F=3x(x-2)^2 뿐')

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
assert ANS not in (LC, G0, MINV, X0, XM, -94, 68, -96, 0)                 # 본문 수·풀이 중간값과 다름
print('선지', [int(c) for c in ch], '정답 ③', ANS)

# ---------- 갈래 값·오답 경로
P1, Q1 = S[1][p], S[1][q]                                                 # a=1 갈래
habit = lambda pv, qv: (f + sp.integrate(f.subs(x, t), (t, 0, x))).subs({p: pv, q: qv, r: G0, x: X0})          # -xf(0) 누락
sign = lambda pv, qv: (f + sp.integrate(f.subs(x, t), (t, 0, x)) + x*r).subs({p: pv, q: qv, r: G0, x: X0})   # 부호 실수
assert sign(PV, QV) == -34 == ch[0]
assert habit(PV, QV) == -30 == ch[1]
assert habit(P1, Q1) == -22 == ch[3]
assert Q(P1, Q1) == -18 == ch[4]
print('갈래 값: a=2 → -26(정답) · a=1 → -18(⑤) · ⑤+습관 -22(④) · 습관(-xf(0) 누락) -30(②) · 부호 실수 -34(①)')

# ---------- 우회로 여섯 가지
# ① 정수 짐작: (가)만으로 a>0 → 첫 정수 a=1 의 값은 ⑤(오답)
assert Q(-6*1, 3*1) == -18 != ANS
# ② 범위 논법: (가)의 a>0 꼴에서 g(-2)=2+F(-2)+∫_0^{-2}F 의 범위에 선지가 모두 들어간다(범위로 못 줄임)
va = sp.expand(Q(-6*a, 3*a**2))
assert sp.expand(va - (-6*a**2 - 40*a + 78)) == 0
for c in ch: assert any(z.is_real and z > 0 for z in sp.solve(va - int(c), a))
# ③ 구간 끝 일치: 묻는 점 -2 는 조건에 쓰인 점(0, 1)·f의 극값점(2/3, 2)과 다름
assert X0 not in (0, XM, 2, R(2, 3))
# ④ 선지 소거: (가)+g'(1)=0 으로 남는 두 후보 값 -18, -26 이 모두 선지 → 극대·극소 판정을 건너뛸 수 없음
assert sorted([Q(P1, Q1), ANS]) == [-26, -18] and all(Fraction(int(v)) in ch for v in (Q(P1, Q1), ANS))
# ⑤ 선지 역대입: 선지 값마다 (가)의 꼴에 맞는 a 가 양수로 하나씩 있어 (나)를 그대로 검사해야 한다
for c in ch: assert len([z for z in sp.solve(va - int(c), a) if z.is_real and z > 0]) == 1
# ⑥ 첫 갈래 정답 금지: 두 함수가 함께 극값을 갖는 자리(a=1)·첫 정수(a=1)의 값은 ⑤
assert kind(P1, Q1) == '극소' and Q(P1, Q1) != ANS
print('우회로: 첫 정수 a=1 → ⑤ · (가)만의 범위에 선지 다섯 모두 · 묻는 점 -2 ≠ 조건 점 · 소거 후보 -18, -26 모두 선지 · 역대입은 선지마다 a 하나씩 · 첫 갈래 a=1 → ⑤')

# ---------- 원문 I47 확인
c1, c2 = sp.symbols('c1 c2')
fo = 4*x**3 + c1*x**2 + c2*x
go = sp.expand(fo + sp.integrate((x - t)*sp.diff(fo, x).subs(x, t), (t, 0, x)))
so = sp.solve([sp.expand(go - go.subs(x, -x)).coeff(x, k) for k in (1, 3)], [c1, c2], dict=True)[0]
assert sp.Poly(go, x).LC() == 1 and (fo + go).subs(so).subs(x, 1) == -19
print('원문 답 -19 확인')

# ---------- 조건 빼 보기
# (가) 빼기: g(0)=2, g가 x=1에서 극대 → g'(1)=0 인 한 덩어리
e1 = sp.solve(gp.subs({x: XM, r: G0}), q)[0]
vals = set()
for pv in [R(j, 2) for j in range(-40, 41)]:
    qv = e1.subs(p, pv)
    if kind(pv, qv) == '극대': vals.add(Q(pv, qv))
assert len(vals) > 5
print("ABLATION 17 (가) 'f의 극솟값 2': 필요((나)만으로는 g'(1)=0 인 한 덩어리, g(-2)가 여러 값)")
# (나) 빼기: a>0 또는 b<0 인 모든 꼴
assert len({Q(-6*av, 3*av**2) for av in (1, 2, 3)}) == 3
print("ABLATION 17 (나) 'g가 x=1에서 극대': 필요(빼면 F=3x(x-a)^2 (a>0), 3x^2(x-b) (b<0)가 모두 남아 값이 여럿)")
# (나)의 '극대'를 '극값'으로: a=1, 2 두 갈래
assert {kind(P1, Q1), kind(PV, QV)} == {'극소', '극대'}
print("ABLATION 17 (나)의 '극댓값': 필요('극값'이면 a=1, 2 두 갈래, 값 -18, -26)")
# g(0)=2 빼기: f(0)=c 가 자유 → (가)의 2가 f(0)과 묶이지 않음. 예: 같은 F 에 c 만 바꿔도, F 를 바꿔도 값이 달라짐
rr = sp.symbols('rr')
assert sp.diff(g.subs({p: PV, q: QV, r: rr, x: X0}), rr) != 0
# 예: f(0)=5, 극솟값 2, g가 x=1에서 극대인 다른 해가 존재(F 의 극솟값 -3)
ex = None
for pv in [R(j, 4) for j in range(-80, 1)]:
    qv = sp.solve(gp.subs({x: XM, p: pv}), q)[0]
    fx = f.subs({p: pv, q: qv, r: 0})
    rts = sorted(set(sp.real_roots(sp.Poly(sp.diff(fx, x), x))))
    if len(rts) == 2 and kind(pv, qv) == '극대':
        mv = float(fx.subs(x, rts[-1]))
        if mv < 0: ex = (pv, qv, mv); break
assert ex is not None
print("ABLATION 17 'g(0)=2': 필요(f(0)이 정해지지 않으면 f(0)=2-(F의 극솟값)인 다른 해가 생김, 예 (p,q)=(%s,%s))" % (ex[0], ex[1]))
# 최고차항의 계수 3 빼기(계수 k): 값이 k 에 따라 달라짐
kk = sp.symbols('kk')
Fk = kk*x*(x - 2)**2
assert sp.diff((2 + Fk + sp.integrate(Fk.subs(x, t), (t, 0, x))).subs(x, X0), kk) != 0
print("ABLATION 17 '최고차항의 계수 3': 필요(계수에 따라 g(-2)가 달라짐)")
print('ALL OK')
