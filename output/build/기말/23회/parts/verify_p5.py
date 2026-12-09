# -*- coding: utf-8 -*-
# 17번 후보 A17 (D48: f=(x-a)^3(x-b)+7, a≠b 실수, f'(x)=0 의 두 근 α<β, αβ=-2,
#  (가) f(β)-f(α)=27 (나) f(0)>0, lim_{x→3}(f(x)-f(3))/(x^2-2x-3)) 검증 · author='claude'
import sympy as sp, numpy as np, os, re
from fractions import Fraction
x, a, b, d = sp.symbols('x a b d', real=True)
R = sp.Rational
ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'p5.py')).read(), ns)
IT = ns['ITEMS'][17]
C7, PROD, GAP, X0 = 7, -2, 27, 3

def F(av, bv): return sp.expand((x - av)**3*(x - bv) + C7)
f = (x - a)**3*(x - b) + C7
fp = sp.diff(f, x)
assert sp.expand(fp - (x - a)**2*(4*x - a - 3*b)) == 0
m = (a + 3*b)/4
print("f'=(x-a)^2(4x-a-3b), 근 a, m=(a+3b)/4")

def roots_ab(av, bv):
    """f'(x)=0 의 서로 다른 두 실근 (α, β)"""
    rs = sorted(set(sp.real_roots(sp.Poly(sp.diff(F(av, bv), x), x))))
    assert len(rs) == 2
    return rs[0], rs[1]
def Q(av, bv):
    """묻는 값: lim_{x→3}(f(x)-f(3))/(x^2-2x-3)"""
    fx = F(av, bv)
    return sp.limit((fx - fx.subs(x, X0))/(x**2 - 2*x - 3), x, X0)
def condP(av, bv): al, be = roots_ab(av, bv); return sp.simplify(al*be - PROD) == 0
def condA(av, bv): al, be = roots_ab(av, bv); fx = F(av, bv); return sp.simplify(fx.subs(x, be) - fx.subs(x, al) - GAP) == 0
def condB(av, bv): return F(av, bv).subs(x, 0) > 0

# ---------- 원리: 극소는 m 하나, f(a)-f(m)=27(a-b)^4/256
gapexpr = sp.factor(f.subs(x, a) - f.subs(x, m))
assert sp.simplify(gapexpr - R(27, 256)*(a - b)**4) == 0
# f' 부호: x=a 좌우에서 같고 x=m 에서 음→양
for av, bv in [(1, -3), (-1, 3), (R(1, 2), 5)]:
    fpx = sp.diff(F(av, bv), x); mv = R(av + 3*bv, 4)
    assert sp.sign(fpx.subs(x, av - R(1, 100))) == sp.sign(fpx.subs(x, av + R(1, 100)))
    assert fpx.subs(x, mv - R(1, 100)) < 0 < fpx.subs(x, mv + R(1, 100))
print('f(a)-f(m)=27(a-b)^4/256 >0, 중근 a 에서 부호 불변')
# (가): α=a(평평한 점 왼쪽, b>a)이면 f(β)-f(α)=f(m)-f(a)<0 → 불가. α=m 이면 f(a)-f(m)=27 → a-b=4
assert sp.solve(sp.Eq(R(27, 256)*d**4, GAP), d) == [-4, 4]
print('(가): b<a, a-b=4 (α=a-3, β=a)')

# ---------- 갈래 후보 (αβ=-2 를 만족하는 폭 4 후보 넷)
sB = sorted(sp.solve((a - 3)*a - PROD, a)); sA = sorted(sp.solve(a*(a + 3) - PROD, a))
assert sB == [1, 2] and sA == [-2, -1]
CANDS = {'B1': (1, -3), 'B2': (2, -2), 'A1': (-1, 3), 'A2': (-2, 2)}
print('후보:', CANDS)
print('후보표(조건마다 따로 적용):')
print('  갈래   (a,b)    (α,β)     αβ=-2  (가)  (나)  값')
TAB = {}
for k, (av, bv) in CANDS.items():
    al, be = roots_ab(av, bv)
    row = (condP(av, bv), condA(av, bv), condB(av, bv), Q(av, bv))
    TAB[k] = row
    print(f'  {k}   {(av, bv)!s:9} {(al, be)!s:9} {row[0]!s:6} {row[1]!s:5} {row[2]!s:5} {row[3]}')
assert all(TAB[k][0] for k in TAB)
assert [k for k in TAB if TAB[k][1]] == ['B1', 'B2']          # (가)가 A1·A2 를 버림
assert [k for k in TAB if TAB[k][2]] == ['B1', 'A1']          # (나)가 B2·A2 를 버림
assert [k for k in TAB if TAB[k][1] and TAB[k][2]] == ['B1']
# 탈락 갈래마다 서로 다른 조건이 버림
assert TAB['B2'][1] and not TAB['B2'][2]                      # B2: (나)만
assert TAB['A1'][2] and not TAB['A1'][1]                      # A1: (가)만
assert F(-1, 3).subs(x, roots_ab(-1, 3)[1]) - F(-1, 3).subs(x, roots_ab(-1, 3)[0]) == -27

# 전수(연속): (가)+αβ=-2 의 해가 위 B1, B2 뿐 — 일반 a, b 에서 α=m, β=a, a-b=4 로 닫힘
# 반대 방향(α=a)에서는 f(β)-f(α)<0 이라 해 없음: 격자로도 확인
for av in [R(j, 4) for j in range(-24, 25)]:
    for bv in [R(j, 4) for j in range(-24, 25)]:
        if av == bv: continue
        fx = F(av, bv); mv = (av + 3*bv)/4
        al, be = min(av, mv), max(av, mv)
        if al*be == PROD and fx.subs(x, be) - fx.subs(x, al) == GAP:
            assert (av, bv) in [(1, -3), (2, -2)], (av, bv)
print('격자 확인: (가)+αβ=-2 → (1,-3), (2,-2) 뿐')

# ---------- 답
ANS = Q(1, -3); assert ANS == 20
assert sp.factor(sp.diff(F(1, -3), x)) == sp.factor((x - 1)**2*(4*x + 8))
assert sp.diff(F(1, -3), x).subs(x, 3) / 4 == ANS
qB = sp.expand((3 - a)**2*(6 - a))                             # B 갈래(b=a-4)에서 묻는 값
assert sp.expand(sp.diff(f.subs(b, a - 4), x).subs(x, 3)/4 - qB) == 0 and sp.degree(qB, a) == 3

# ---------- 선지
def val(c):
    c = re.sub(r'\\displaystyle|\s', '', str(c))
    mm = re.fullmatch(r'(-?)\\[dt]?frac\{?(\d+)\}?\{?(\d+)\}?', c)
    if mm: return Fraction(int(mm[2]), int(mm[3])) * (-1 if mm[1] else 1)
    return Fraction(int(c))
ch = [val(c) for c in IT['choices']]
assert len(set(ch)) == 5 and len({ch[i + 1] - ch[i] for i in range(4)}) == 1 and ch == sorted(ch)
assert ch[IT['ans'] - 1] == ANS and IT['ans'] == 5
for w in IT['wrongs']: assert w in IT['choices'] and val(w) != ANS
assert 0 not in ch
assert ANS not in (C7, PROD, GAP, X0, 4, 1, -3, -2, 0, -9)      # 본문 수·풀이 중간값과 다름
print('선지', [int(c) for c in ch], '정답 ⑤', ANS)

# ---------- 갈래 값·오답 경로
assert TAB['B2'][3] == 4 == ch[0]                              # (나) 미확인 → ①
assert TAB['A1'][3] == 16 == ch[3]                             # 원문 습관(평평한 점 왼쪽) → ④
assert TAB['A2'][3] == 50 and Fraction(50) not in ch           # 두 조건 모두 탈락
no3 = ((x - a)**2*(x - b) + (x - a)**3).subs({a: 1, b: -3, x: 3})/4
assert no3 == 8 == ch[1]                                       # 도함수 계수 3 누락 → ②
swp = ((x - a)**2*(4*x - 3*a - b)).subs({a: 1, b: -3, x: 3})/4
assert swp == 12 == ch[2]                                      # 인수 자리 바꿈 → ③
print('갈래 값: B1 20(정답 ⑤) · B2 4(①) · A1 16(④, 원문 함수) · A2 50(선지 밖) · 계수 3 누락 8(②) · 자리 바꿈 12(③)')

# ---------- (나)+αβ=-2 만의 덩어리: a≠0, m=-2/a, b=(4m-a)/3
bP = (4*(-2/a) - a)/3
f0 = sp.simplify((a**3*bP + C7))
assert sp.simplify(f0 - (21 - 8*a**2 - a**4)/3) == 0
amax = sp.sqrt(sp.sqrt(37) - 4)
qP = sp.simplify(((3 - a)**2*(12 - a - 3*bP))/4)
assert sp.simplify(qP - (3 - a)**2*(3 + 2/a)) == 0
AS = [s for s in np.linspace(-float(amax) + 1e-6, float(amax) - 1e-6, 40001) if abs(s) > 1e-6]
QS = [(3 - s)**2*(3 + 2/s) for s in AS]
assert min(QS) < -1000 and max(QS) > 1000

# ---------- 우회로 여섯 가지
# ① 정수 짐작: αβ=-2, (나)를 만족하는 정수 a 는 ±1 → 값 20, 16 두 개(둘 다 선지)
ints = []
for av in range(-10, 11):
    if av == 0: continue
    bv = R(4*R(-2, av) - av, 3)
    if bv == av: continue
    if condB(av, bv) and condP(av, bv): ints.append((av, bv, Q(av, bv)))
assert sorted(t[0] for t in ints) == [-1, 1] and sorted(t[2] for t in ints) == [16, 20]
# 정수 a, b 로만 짐작해도: αβ=-2 인 정수쌍 중 (나)를 만족하는 것은 (1,-3), (-1,3)
# ② 범위 논법: (나)+αβ=-2 에서 값의 범위가 모든 선지를 덮음
for c in ch:
    ok = False
    for s in sp.Poly(sp.expand(((3 - a)**2*(3*a + 2) - int(c)*a)), a).real_roots():
        if 0 < abs(float(s)) < float(amax): ok = True
    assert ok, c
# ③ 구간 끝 일치: 묻는 점 3 은 α, β, a, b, 0 과 다르고, 어느 후보에서도 근이 아님
for k in ('B1', 'B2'):                                         # (가)를 통과하는 두 갈래
    av, bv = CANDS[k]
    assert X0 not in roots_ab(av, bv) and X0 not in (av, bv, 0)
assert all(X0 not in roots_ab(*CANDS[k]) for k in CANDS)       # 어느 후보에서도 f'(3)≠0 (A1 은 b=3 이지만 단순근이라 f'(3)≠0)
# ④ 선지 소거: (가)+αβ 의 두 후보 값 4, 20 이 모두 선지, (나)+αβ 의 정수 후보 값 16, 20 도 모두 선지
assert {TAB['B1'][3], TAB['B2'][3]} <= set(ch) and {TAB['B1'][3], TAB['A1'][3]} <= set(ch)
# ⑤ 선지 역대입: 묻는 값은 a 의 삼차식이라 선지에서 a 가 바로 나오지 않음. 각 선지마다 αβ=-2 만 만족하는
#    (a,b)가 두 방향 모두 존재 → 역대입해도 (가)·(나) 판정이 그대로 남음
for c in ch:
    rts = [s for s in sp.Poly(sp.expand((3 - a)**2*(3*a + 2) - int(c)*a), a).real_roots()]
    assert len(rts) >= 2, c
    assert any(s > 0 for s in rts) and any(s < 0 for s in rts)
# B 방향(폭 4)으로만 역대입해도 (3-a)^2(6-a)=선지 는 선지 4 에서 a=2 가, 20 에서 a=1 이 나와 (나)를 봐야 함
assert 2 in sp.solve(qB - 4, a) and 1 in sp.solve(qB - 20, a)
# ⑥ 첫 갈래 정답 금지: 원문 습관(α=a, 평평한 점 왼쪽)의 값은 ④, (나) 없이 먼저 나오는 a=2 는 ①
assert TAB['A1'][3] != ANS and TAB['B2'][3] != ANS
print('우회로: 정수 짐작 a=±1 → 16, 20 둘 · 범위가 모든 선지를 덮음 · 묻는 점 3 ≠ 근·문자 · 선지 소거 불가 · 역대입은 선지마다 양쪽 방향 해 · 습관 갈래 → ④')

# ---------- 원문 D48 확인: 정수 a≠b, (가) (−∞,2] 감소 [2,∞) 증가, (나) t>2 에서 f'(t)≠0 → 근의 합 최댓값 1
best = None
for av in range(-30, 31):
    for bv in range(-30, 31):
        if av == bv: continue
        if R(av + 3*bv, 4) != 2: continue
        if av > 2: continue
        s = av + 2
        best = s if best is None else max(best, s)
assert best == 1
print('원문 답 1 확인')

# ---------- 조건 빼 보기
assert sorted([TAB['B1'][3], TAB['B2'][3]]) == [4, 20]
print("ABLATION 17 (나) 'f(0)>0': 필요((가)+αβ=-2 만으로는 a=1, 2 두 갈래, 값 20·4)")
assert sorted(t[2] for t in ints) == [16, 20]
print("ABLATION 17 (가) 'f(β)-f(α)=27': 필요(αβ=-2 와 (나)만으로는 |a|<1.44 인 덩어리, 정수만 봐도 값 20·16)")
fam = [(av, av - 4) for av in (R(1, 2), R(3, 4), 1, -1, -2)]
assert all(sp.simplify(F(*c).subs(x, 0)) > 0 for c in fam) and len({Q(*c) for c in fam}) == 5
print("ABLATION 17 'αβ=-2': 필요(빼면 a-b=4, a^3(a-4)+7>0 인 덩어리, 값이 여럿)")
assert not (F(1, -3).subs(x, 0) - C7 > 0) and not (F(2, -2).subs(x, 0) - C7 > 0)
print("ABLATION 17 상수 '+7': 필요(없으면 f(0)=a^3 b 가 두 갈래 모두 음수라 (나)를 만족하는 함수가 없음)")
print('ALL OK')
